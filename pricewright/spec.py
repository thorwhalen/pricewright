"""A rate card as data: one YAML spec in, priced and checked card out.

The spec names the provider's rates, the offerings (each a specialty template plus
parameters), the research packets to compare against, travel scenarios, the day
rates to test for sensitivity, and yearly scenarios. :func:`build_card` does the rest. Everything a user
must decide sits in the spec, never in code.

Minimal spec::

    title: My rate card
    rates: {day_rates: {founder: 900}}
    offerings:
      - {id: talk, specialty: training, template: talk}

A ``scenarios:`` list adds years of mixed work (see :mod:`pricewright.scenario`)::

    scenarios:
      - name: mixed
        contributions: 0.25          # share of revenue (default 0)
        own_roles: [founder]         # whose hours are yours (default: every role)
        fixed_costs: 3000
        fixed_hours: 100
        streams:
          - {offering: talk, runs: 10}                  # sold at the card's price
          - {offering: talk, name: partner, runs: 5, revenue_per_run: 600}

A stream's ``offering`` is an offering's ``id``, its ``name`` defaults to that id, and
its other keys are the fields of :class:`~pricewright.scenario.Stream` (``seats``, say).
Development is counted once per course. Offerings with the same name (a template's default
name counts) and identical development lines are one course, whatever their ids: give
different courses their own ``name`` (on the offering) or ``material`` (on the stream), and
give formats of one course (online and on site) the same ``material``.
``rates.contact_day_hours`` sets the contact hours in one delivered day (default:
``rates.hours_per_day``). A spec built in Python may give ``contributions`` as a function.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, fields, replace
from datetime import date
from pathlib import Path
from typing import Any

from pricewright.base import Offering, Rates
from pricewright.model import Quote, price
from pricewright.ratecard import DFLT_CHECKS, Finding, check_card
from pricewright.research import Comparable, Position, load_packet, position, select
from pricewright.rounding import Rounder
from pricewright.scenario import Scenario, Stream, YearResult, run_year
from pricewright.specialties import get_specialty, template
from pricewright.travel import TravelPolicy, TravelQuote, Trip, travel_addon

_OFFERING_FIELDS = {
    "positioning",
    "contingency",
    "margin",
    "fees_pct",
    "fees_fixed_per_txn",
    "amortize_runs",
    "family",
    "terms",
    "includes",
    "notes",
    "rounding",
}
_RATES_KEYS = {"day_rates", "hours_per_day", "contact_day_hours"}
_SCENARIO_KEYS = {"name", "streams", "fixed_costs", "fixed_hours", "contributions", "own_roles"}
_STREAM_KEYS = {f.name for f in fields(Stream)}
_NUMBER_KEYS = {
    "runs",
    "revenue_per_run",
    "fees_per_run",
    "direct_cost_per_run",
    "delivered_days_per_run",
    "fixed_costs",
    "fixed_hours",
    "contributions",
    "seats",
}


@dataclass(frozen=True)
class Entry:
    id: str
    specialty: str
    template: str
    quote: Quote
    position: Position | None = None
    rationale: str = ""
    market_value: str = ""  # which Quote attribute the position compares


@dataclass(frozen=True)
class Card:
    title: str
    spec: Mapping[str, Any]
    rates: Rates
    entries: tuple[Entry, ...]
    findings: tuple[Finding, ...]
    travel: tuple[tuple[str, TravelQuote], ...] = ()
    sensitivity: Mapping[float, Mapping[str, float]] = field(default_factory=dict)
    years: tuple[YearResult, ...] = ()

    @property
    def quotes(self) -> list[Quote]:
        return [e.quote for e in self.entries]

    def __getitem__(self, entry_id: str) -> Entry:
        for e in self.entries:
            if e.id == entry_id:
                return e
        raise KeyError(f"No entry {entry_id!r}; entries: {[e.id for e in self.entries]}")


def load_spec(path: str | Path) -> dict:
    import yaml

    path = Path(path)
    spec = yaml.safe_load(path.read_text())
    spec.setdefault("_base_dir", str(path.parent))
    return spec


def _rates(spec: Mapping) -> Rates:
    r = spec.get("rates", {})
    unknown = sorted(str(k) for k in set(r) - _RATES_KEYS)
    if unknown:
        raise ValueError(f"rates: unknown keys {unknown}; allowed: {sorted(_RATES_KEYS)}")
    return Rates(
        day_rates=r.get("day_rates", {"founder": 900.0}),
        hours_per_day=r.get("hours_per_day", 7.0),
        currency=spec.get("currency", "EUR"),
    )


def make_offering(item: Mapping, *, defaults: Mapping[str, Mapping] = {}) -> Offering:
    """Build one offering from a spec item: ``{specialty, template, params, positioning, ...}``."""
    tpl = template(item["specialty"], item["template"])
    params = dict(item.get("params", {}))
    sdefaults = defaults.get(item["specialty"])
    if sdefaults:
        params["defaults"] = {**sdefaults, **params.get("defaults", {})}
    if "name" in item:
        params["name"] = item["name"]
    o = tpl(**params)
    extra = {k: (tuple(v) if isinstance(v, list) else v) for k, v in item.items() if k in _OFFERING_FIELDS}
    return o.with_(**extra) if extra else o


BASELINE_PACKETS = Path(__file__).parent / "data" / "packets"


def _resolve_packet(p: str, base: Path) -> Path:
    """A packet path: absolute, relative to the spec, or the name of a baseline packet shipped here."""
    for cand in (Path(p), base / p, BASELINE_PACKETS / p):
        if cand.exists():
            return cand
    shipped = sorted(x.name for x in BASELINE_PACKETS.glob("*.yaml"))
    raise FileNotFoundError(f"No packet {p!r} next to the spec ({base}) or among the baseline packets {shipped}")


def _packets(spec: Mapping) -> list[Comparable]:
    m = spec.get("market") or {}
    base = Path(spec.get("_base_dir", "."))
    paths = [_resolve_packet(p, base) for p in m.get("packets", [])]
    return load_packet(*paths) if paths else []


def _position(quote: Quote, item: Mapping, comps: Sequence[Comparable], spec: Mapping) -> Position | None:
    if not comps:
        return None
    s = get_specialty(item["specialty"])
    ref = s.market.get(item["template"])
    if ref is None:
        return None
    over = item.get("market", {})
    exclude_ids = set(over.get("exclude_ids", ()))
    chosen = [
        c
        for c in (
            select(
                comps,
                specialty=s.name,
                offerings=over.get("offerings", ref.offerings),
                units=over.get("units", ref.units) or None,
                delivery=over.get("delivery"),
                exclude_tiers=over.get("exclude_tiers", spec.get("market", {}).get("exclude_tiers", ())),
            )
        )
        if c.id not in exclude_ids
    ]
    value = _quote_value(quote, over.get("value", ref.value))
    metric = over.get("metric", ref.metric)
    if ref.match is not None and "metric" not in over:

        def metric(c, *, _match=ref.match, _o=quote.offering):
            return _match(c, _o)

    return position(value, chosen, metric=metric, fx=spec.get("market", {}).get("fx"), currency=quote.rates.currency)


def _value_attr(item: Mapping) -> str:
    ref = get_specialty(item["specialty"]).market.get(item["template"])
    return item.get("market", {}).get("value", ref.value if ref else "")


def _quote_value(quote: Quote, attr: str) -> float:
    return getattr(quote, attr)


def _check_keys(item: Any, allowed: set[str], where: str) -> dict:
    """``item`` without its empty (``None``) values; a shape or key that would change the figures silently is refused."""
    if not isinstance(item, Mapping):
        raise TypeError(f"{where}: expected a mapping; got {item!r}")
    unknown = sorted(str(k) for k in set(item) - allowed)
    if unknown:
        raise ValueError(f"{where}: unknown keys {unknown}; allowed: {sorted(allowed)}")
    out = {k: v for k, v in item.items() if v is not None}
    for k in sorted(_NUMBER_KEYS & set(out)):
        if k == "contributions" and callable(out[k]):  # a spec built in Python
            continue
        if isinstance(out[k], bool) or not isinstance(out[k], (int, float)):
            raise TypeError(f"{where}: {k} must be a number; got {out[k]!r}")
    return out


def _list(value: Any, where: str) -> list:
    if not isinstance(value, list):
        raise TypeError(f"{where}: expected a list; got {value!r}")
    return value


def _stream(item: Any, entries: Mapping[str, Entry], where: str) -> Stream:
    item = _check_keys(item, _STREAM_KEYS, where)
    missing = sorted({"offering", "runs"} - set(item))
    if missing:
        raise ValueError(f"{where}: a stream needs {missing}")
    if not isinstance(item.get("develop", True), bool):
        raise TypeError(f"{where}: develop must be true or false; got {item['develop']!r}")
    key = item["offering"]
    if key not in entries:
        raise KeyError(f"{where}: no offering {key!r}; offerings: {list(entries)}")
    quote = entries[key].quote
    material = item.get("material")
    if material is not None:
        if isinstance(material, bool) or not isinstance(material, (str, int, float, date)):
            raise TypeError(f"{where}: material must be a name; got {material!r}")
        if isinstance(material, float) and material.is_integer():
            material = int(material)
        item["material"] = str(material)  # 2026, 2026.0 and "2026" are one course
    kwargs = {**item, "offering": quote.offering, "name": str(item.get("name", key))}
    stream = Stream(**kwargs)  # validates seats before any revenue is derived from it
    if stream.revenue_per_run is None:  # the price the card prints, not run_year's own rounding
        stream = replace(stream, revenue_per_run=quote.revenue_for(stream.seats))
    return stream


def _years(spec: Mapping, rates: Rates, entries: Sequence[Entry]):
    contact_day_hours = spec.get("rates", {}).get("contact_day_hours")  # one per card: the years share a table
    if contact_day_hours is not None and (
        isinstance(contact_day_hours, bool) or not isinstance(contact_day_hours, (int, float))
    ):
        raise TypeError(f"rates: contact_day_hours must be a number; got {contact_day_hours!r}")
    scenarios = _list(spec.get("scenarios") or [], "scenarios")
    by_id = {e.id: e for e in entries}
    if scenarios and len(by_id) != len(entries):
        raise ValueError(f"two offerings share an id: {[e.id for e in entries]}")
    seen: set[str] = set()
    for i, item in enumerate(scenarios, 1):
        sc = _check_keys(item, _SCENARIO_KEYS, f"scenario {i}")
        name = str(sc.get("name", "")).strip()
        if not name or not sc.get("streams"):
            raise ValueError(f"scenario {i}: a scenario needs a name and streams")
        where = f"scenario {name!r}"
        if name in seen:
            raise ValueError(f"two scenarios are named {name!r}")
        seen.add(name)
        own_roles = sc.get("own_roles")
        if own_roles is not None:
            unknown = [r for r in _list(own_roles, f"{where}: own_roles") if r not in rates.day_rates]
            if unknown or not own_roles:
                raise ValueError(f"{where}: own_roles must name roles of rates.day_rates {list(rates.day_rates)}")
        streams = _list(sc["streams"], f"{where}: streams")
        scenario = Scenario(
            name,
            tuple(_stream(s, by_id, f"{where}, stream {j}") for j, s in enumerate(streams, 1)),
            fixed_costs=sc.get("fixed_costs", 0.0),
            fixed_hours=sc.get("fixed_hours", 0.0),
        )
        yield run_year(
            scenario,
            rates=rates,
            contributions=sc.get("contributions", 0.0),
            own_roles=own_roles,
            contact_day_hours=contact_day_hours,
        )


def build_card(spec: Mapping, *, rounder: Rounder | None = None) -> Card:
    """Price, check, position and stress-test every offering of a spec.

    ``rounder`` rounds every price; without it, each offering's own rounding holds.
    """
    rates = _rates(spec)
    defaults = spec.get("defaults", {})
    comps = _packets(spec)
    items = spec.get("offerings", [])
    entries = []
    for item in items:
        q = price(make_offering(item, defaults=defaults), rates, rounder=rounder)
        entries.append(
            Entry(
                item["id"],
                item["specialty"],
                item["template"],
                q,
                _position(q, item, comps, spec),
                item.get("rationale", ""),
                _value_attr(item),
            )
        )
    extra_checks = tuple(c for name in dict.fromkeys(i["specialty"] for i in items) for c in get_specialty(name).checks)
    findings = check_card([e.quote for e in entries], checks=DFLT_CHECKS + extra_checks)
    travel = tuple(_travel(spec, rates))
    sens = {}
    for dr in spec.get("sensitivity", {}).get("day_rates", []):
        r = Rates(
            {k: dr * v / rates.day_rates.get("founder", v) for k, v in rates.day_rates.items()},
            rates.hours_per_day,
            rates.currency,
        )
        sens[dr] = {
            item["id"]: price(make_offering(item, defaults=defaults), r, rounder=rounder).unit_price for item in items
        }
    years = tuple(_years(spec, rates, entries))
    return Card(spec.get("title", "Rate card"), spec, rates, tuple(entries), tuple(findings), travel, sens, years)


def _travel(spec: Mapping, rates: Rates):
    t = spec.get("travel") or {}
    policy = TravelPolicy(**t.get("policy", {}))
    for sc in t.get("scenarios", []):
        yield sc["name"], travel_addon(Trip(**sc["trip"]), policy=policy, rates=rates)
