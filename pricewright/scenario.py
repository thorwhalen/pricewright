"""Yearly scenarios: a year's mix of offerings and channels, and what is left per day delivered and per day worked.

A rate card says what one run of an offering costs. A plan also needs what a year of a
given mix earns per hour actually worked, because channels pay very different amounts
for the same delivered day (a day subcontracted at someone else's rate, a day sold
directly, seats sold one by one). A :class:`Scenario` is that year: a few
:class:`Stream` (an offering, how many runs, and what the channel pays per run), plus
the fixed costs and hours of the year that belong to no single run. :func:`run`
prices each offering with :func:`~pricewright.model.price` for its hours, so the effort
model is the one of the rate card, and returns a :class:`YearResult`.

What the channel pays defaults to the offering's own price; give ``revenue_per_run``
when the channel sets it. Social contributions (or any levy on revenue) are a seam:
``contributions=`` is a share of revenue or a function of it, so a real tax model can
replace the flat rate.

>>> from pricewright import Offering, Effort, Rates
>>> day = Offering("workshop day", "training", "per_session", contact_hours=7,
...                efforts=(Effort("delivery", 7), Effort("preparation", 3)))
>>> year = Scenario("mixed", (
...     Stream("subcontracted", day, runs=40, revenue_per_run=1200),
...     Stream("direct", day, runs=20, revenue_per_run=2400),
... ), fixed_costs=3000, fixed_hours=100)
>>> r = run(year, rates=Rates({"founder": 800}), contributions=0.25)
>>> r.revenue, r.net, round(r.days_worked, 1), round(r.net_per_day_worked)
(96000.0, 69000.0, 100.0, 690)
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field, replace
from math import isnan, nan

from pricewright.base import Offering, Rates
from pricewright.model import Quote, price

Contributions = float | Callable[[float], float]
"""A share of revenue in [0, 1), or a function from a year's revenue to what is owed on it."""


@dataclass(frozen=True)
class Stream:
    """One line of the year's mix: ``runs`` runs of ``offering``, sold through ``channel``.

    ``revenue_per_run``: what the channel pays for one run, before contributions; ``None``
    takes the offering's own price. ``direct_cost_per_run``: third-party costs of one run;
    ``None`` takes the offering's own direct costs. Fees (``fees_pct``, ``fees_fixed_per_txn``
    of the offering) are taken on the revenue the channel pays.
    """

    name: str
    offering: Offering
    runs: float
    revenue_per_run: float | None = None
    direct_cost_per_run: float | None = None
    channel: str = ""

    def __post_init__(self):
        if self.runs < 0:
            raise ValueError(f"{self.name}: runs must be >= 0; got {self.runs}")


@dataclass(frozen=True)
class Scenario:
    """A year: its streams, plus the costs and hours that belong to no single run (tools, audits, outreach)."""

    name: str
    streams: tuple[Stream, ...]
    fixed_costs: float = 0.0
    fixed_hours: float = 0.0
    notes: tuple[str, ...] = ()


@dataclass(frozen=True)
class StreamResult:
    """One stream's year."""

    name: str
    channel: str
    runs: float
    delivered_days: float
    revenue: float
    fees: float
    direct_costs: float
    hours: float
    quote: Quote = field(repr=False, compare=False)

    @property
    def earned(self) -> float:
        """Revenue less fees and direct costs, before contributions and the year's fixed costs."""
        return self.revenue - self.fees - self.direct_costs

    @property
    def earned_per_hour(self) -> float:
        return self.earned / self.hours if self.hours else nan


@dataclass(frozen=True)
class YearResult:
    """What a scenario leaves, in total and per day delivered, per day worked and per hour."""

    scenario: str
    streams: tuple[StreamResult, ...]
    revenue: float
    contributions: float
    fees: float
    direct_costs: float
    fixed_costs: float
    hours_worked: float
    hours_per_day: float

    @property
    def net(self) -> float:
        """Left after contributions, fees, direct and fixed costs (before income tax)."""
        return self.revenue - self.contributions - self.fees - self.direct_costs - self.fixed_costs

    @property
    def delivered_days(self) -> float:
        return sum(s.delivered_days for s in self.streams)

    @property
    def days_worked(self) -> float:
        return self.hours_worked / self.hours_per_day

    @property
    def net_per_delivered_day(self) -> float:
        return self.net / self.delivered_days if self.delivered_days else nan

    @property
    def net_per_day_worked(self) -> float:
        return self.net / self.days_worked if self.hours_worked else nan

    @property
    def net_per_hour(self) -> float:
        return self.net / self.hours_worked if self.hours_worked else nan


def _owed(contributions: Contributions, revenue: float) -> float:
    if callable(contributions):
        return float(contributions(revenue))
    if not 0 <= contributions < 1:
        raise ValueError(f"contributions is a share of revenue in [0, 1) or a function of revenue; got {contributions}")
    return revenue * contributions


def run(
    scenario: Scenario,
    *,
    rates: Rates | None = None,
    contributions: Contributions = 0.0,
    pricer: Callable[..., Quote] = price,
) -> YearResult:
    """The year of ``scenario``: each stream priced by ``pricer`` for its hours, then summed with the year's fixed parts."""
    rates = rates or Rates()
    results = []
    for s in scenario.streams:
        q = pricer(s.offering, rates)
        per_run = q.revenue if s.revenue_per_run is None else s.revenue_per_run
        o = s.offering
        fees = per_run * o.fees_pct + o.fees_fixed_per_txn * o.transactions
        direct = q.direct_total if s.direct_cost_per_run is None else s.direct_cost_per_run
        results.append(
            StreamResult(
                name=s.name,
                channel=s.channel,
                runs=s.runs,
                delivered_days=s.runs * o.contact_hours / rates.hours_per_day,
                revenue=s.runs * per_run,
                fees=s.runs * fees,
                direct_costs=s.runs * direct,
                hours=s.runs * q.hours_total,
                quote=q,
            )
        )
    revenue = float(sum(r.revenue for r in results))
    return YearResult(
        scenario=scenario.name,
        streams=tuple(results),
        revenue=revenue,
        contributions=_owed(contributions, revenue),
        fees=sum(r.fees for r in results),
        direct_costs=sum(r.direct_costs for r in results),
        fixed_costs=scenario.fixed_costs,
        hours_worked=sum(r.hours for r in results) + scenario.fixed_hours,
        hours_per_day=rates.hours_per_day,
    )


def with_stream(scenario: Scenario, name: str, **changes) -> Scenario:
    """``scenario`` with one stream changed (``runs=``, ``revenue_per_run=``...), for variants and sensitivity.

    >>> from pricewright import Offering
    >>> s = Scenario("y", (Stream("a", Offering("x", "training", "per_session"), runs=10),))
    >>> with_stream(s, "a", runs=12).streams[0].runs
    12
    """
    if name not in {s.name for s in scenario.streams}:
        raise KeyError(f"no stream {name!r} in {scenario.name!r}: {[s.name for s in scenario.streams]}")
    return replace(scenario, streams=tuple(replace(s, **changes) if s.name == name else s for s in scenario.streams))


def sensitivity(
    scenario: Scenario,
    vary: Callable[[Scenario, float], Scenario],
    values: Iterable[float],
    **run_kwargs,
) -> list[tuple[float, YearResult]]:
    """The year at each of ``values`` of one input, the rest held: ``vary(scenario, value)`` makes each variant.

    For instance ``sensitivity(year, lambda s, v: with_stream(s, "direct", runs=v), [10, 20, 30], rates=...)``.
    """
    return [(v, run(vary(scenario, v), **run_kwargs)) for v in values]


def scenario_table(results: Sequence[YearResult], *, currency: str = "") -> str:
    """A Markdown table comparing years, one column per scenario."""
    cur = f" {currency}" if currency else ""

    def m(x: float) -> str:
        return "n/a" if isnan(x) else f"{x:,.0f}{cur}"

    rows = [
        ("delivered days", lambda r: f"{r.delivered_days:,.1f}"),
        ("revenue", lambda r: m(r.revenue)),
        ("contributions", lambda r: m(r.contributions)),
        ("fees and direct costs", lambda r: m(r.fees + r.direct_costs)),
        ("fixed costs", lambda r: m(r.fixed_costs)),
        ("net", lambda r: m(r.net)),
        ("days worked", lambda r: f"{r.days_worked:,.1f}"),
        ("net per delivered day", lambda r: m(r.net_per_delivered_day)),
        ("net per day worked", lambda r: m(r.net_per_day_worked)),
        ("net per hour", lambda r: m(r.net_per_hour)),
    ]
    head = "| | " + " | ".join(r.scenario for r in results) + " |"
    sep = "|---|" + "---:|" * len(results)
    body = [f"| {label} | " + " | ".join(f(r) for r in results) + " |" for label, f in rows]
    return "\n".join([head, sep, *body])
