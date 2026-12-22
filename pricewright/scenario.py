"""Yearly scenarios: a year's mix of offerings and channels, and what is left per day delivered and per day worked.

A rate card says what one run of an offering costs. A plan also needs what a year of a
given mix earns per hour actually worked, because channels pay very different amounts
for the same delivered day (a day subcontracted at someone else's rate, a day sold
directly, seats sold one by one). A :class:`Scenario` is that year: a few
:class:`Stream` (an offering, how many runs, and what the channel pays per run), plus
the fixed costs and hours of the year that belong to no single run. :func:`run_year`
returns a :class:`YearResult`.

The year is counted from the offering's own efforts and costs, not from its quote: a
quote spreads development over ``amortize_runs`` and adds contingency, margin and
markup, which a year must not count. Here development is counted once per course (a
stream's ``material`` when given, else its offering's name and development lines), by the
first stream that sells it (``develop=False`` when the material was made in an earlier
year or is someone else's; a stream with no runs still counts it, for material made this
year and sold next),
delivery and preparation once per run, costs at what is paid out (no markup), and the
hours of roles other than the owner's are paid to others at their rate.

What the channel pays defaults to the offering's own price; give ``seats`` when a
channel fills the room differently from the offering's expected fill (the price per seat
stays; per-participant costs and fees follow), and ``revenue_per_run``
when the channel sets it (the whole run's revenue, not a seat's). Social contributions
are a seam: ``contributions=`` is a share of revenue, or a function of the year's
:class:`Takings` (so a regime levied on profit can be written).

>>> from pricewright import Offering, Effort, Rates
>>> day = Offering("workshop day", "training", "per_session", contact_hours=7,
...                efforts=(Effort("delivery", 7), Effort("preparation", 3)))
>>> year = Scenario("mixed", (
...     Stream("subcontracted", day, runs=40, revenue_per_run=1200),
...     Stream("direct", day, runs=20, revenue_per_run=2400),
... ), fixed_costs=3000, fixed_hours=100)
>>> r = run_year(year, rates=Rates({"founder": 800}), contributions=0.25)
>>> r.revenue, r.net, round(r.days_worked, 1), round(r.net_per_day_worked)
(96000.0, 69000.0, 100.0, 690)
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterable, Sequence
from dataclasses import dataclass, replace
from math import isfinite, isnan, nan

from pricewright.base import Offering, Rates
from pricewright.model import price


def _check_amount(name: str, value: float | None, label: str) -> None:
    if value is not None and not (isfinite(value) and value >= 0):
        raise ValueError(f"{label}: {name} must be a finite number >= 0; got {value}")


@dataclass(frozen=True)
class Stream:
    """One line of the year's mix: ``runs`` runs of ``offering``, sold through ``channel``.

    ``revenue_per_run``: what the channel pays for one whole run (for an offering sold per
    seat, the seats' total), before contributions; ``None`` takes the offering's own price.
    ``fees_per_run``: fees on one run; ``None`` applies the offering's fees to the revenue
    (give ``0`` for a partner who pays by invoice). ``direct_cost_per_run``: paid out per
    run, in place of the offering's per-run and per-participant costs (its development
    costs still count); ``None`` takes them, without markup. ``delivered_days_per_run``:
    ``None`` takes the contact hours over ``contact_day_hours``, and stays unknown for an
    offering with no contact hours (a film, a subscription). ``seats``: how many attend a run sold
    through this channel (``None``: the offering's ``participants_expected``). Per-participant
    hours, costs and per-seat fees use it, and a per-person offering's default revenue is its
    price per seat (quoted at the expected fill) times ``seats``. ``seats`` may not exceed
    ``participants_cap``; ``seats=0`` is a run held empty: its hours and per-run costs
    still count, and a per-person offering earns nothing.

    A stream with ``runs=0`` still counts its development: a sensitivity sweep over ``runs`` keeps the cost of a course made
    this year (give ``develop=False`` to drop it). ``develop``: whether the
    offering's development is done (and counted) this year; it is counted once per course,
    however many streams sell it, and the first stream that develops it carries it in its own
    figures (the year's totals do not depend on the order). ``material`` names the course: give one ``material`` to an
    intra day and an open seat of one course so they share one development (without it,
    streams share development only when their offering's name and development lines match).
    """

    name: str
    offering: Offering
    runs: float
    revenue_per_run: float | None = None
    fees_per_run: float | None = None
    direct_cost_per_run: float | None = None
    delivered_days_per_run: float | None = None
    develop: bool = True
    channel: str = ""
    material: str | None = None
    seats: float | None = None

    @property
    def development(self) -> tuple:
        """The offering's development lines: what a course costs to make once."""
        o = self.offering
        return tuple((e.label, round(e.hours, 6), e.role) for e in o.efforts if e.per == "development") + tuple(
            (c.label, round(c.amount, 6)) for c in o.costs if c.per == "development"
        )

    @property
    def course(self) -> tuple:
        """What groups development: ``material`` when given, else the offering's name and development lines.

        A template's default name is shared by different courses, so the name alone never merges them.
        """
        return ("material", self.material) if self.material is not None else (self.offering.name, self.development)

    def __post_init__(self):
        _check_amount("seats", self.seats, self.name)  # first: the default revenue derives from it
        cap = self.offering.participants_cap
        given = self.seats is not None
        filled = self.seats if given else self.offering.participants_expected  # what run_year books
        if cap is not None and filled > cap:
            what = "seats" if given else "no seats given and participants_expected"
            hint = "" if given else " (give the stream `seats`, or set the offering's `expected`)"
            raise ValueError(f"{self.name}: {what}={filled} exceeds the offering's participants_cap={cap}{hint}")
        for attr in (
            "runs",
            "revenue_per_run",
            "fees_per_run",
            "direct_cost_per_run",
            "delivered_days_per_run",
        ):
            _check_amount(attr, getattr(self, attr), self.name)


@dataclass(frozen=True)
class Scenario:
    """A year: its streams, plus the costs and hours that belong to no single run (tools, audits, outreach)."""

    name: str
    streams: tuple[Stream, ...]
    fixed_costs: float = 0.0
    fixed_hours: float = 0.0
    notes: tuple[str, ...] = ()

    def __post_init__(self):
        _check_amount("fixed_costs", self.fixed_costs, self.name)
        _check_amount("fixed_hours", self.fixed_hours, self.name)
        names = [s.name for s in self.streams]
        if len(set(names)) != len(names):
            raise ValueError(f"{self.name}: two streams share a name: {names}")


@dataclass(frozen=True)
class StreamResult:
    """One stream's year."""

    name: str
    channel: str
    runs: float
    delivered_days: float  # nan when unknown
    revenue: float
    fees: float
    direct_costs: float
    paid_to_others: float  # the hours of roles other than the owner's, at their rate
    hours: float  # the owner's hours

    @property
    def earned(self) -> float:
        """Revenue less fees, direct costs and what is paid to others, before contributions and fixed costs."""
        return self.revenue - self.fees - self.direct_costs - self.paid_to_others

    @property
    def earned_per_hour(self) -> float:
        return self.earned / self.hours if self.hours else nan


@dataclass(frozen=True)
class Takings:
    """The year before contributions: what a contributions function is given."""

    revenue: float
    fees: float
    direct_costs: float
    paid_to_others: float
    fixed_costs: float

    @property
    def profit(self) -> float:
        return self.revenue - self.fees - self.direct_costs - self.paid_to_others - self.fixed_costs


Contributions = float | Callable[[Takings], float]
"""A share of revenue in [0, 1), or a function from the year's :class:`Takings` to what is owed on it."""


@dataclass(frozen=True)
class YearResult:
    """What a scenario leaves, in total and per day delivered, per day worked and per hour."""

    scenario: str
    streams: tuple[StreamResult, ...]
    takings: Takings
    contributions: float
    hours_worked: float  # the owner's
    hours_per_day: float

    @property
    def revenue(self) -> float:
        return self.takings.revenue

    @property
    def fees(self) -> float:
        return self.takings.fees

    @property
    def direct_costs(self) -> float:
        return self.takings.direct_costs

    @property
    def paid_to_others(self) -> float:
        return self.takings.paid_to_others

    @property
    def fixed_costs(self) -> float:
        return self.takings.fixed_costs

    @property
    def net(self) -> float:
        """Left after contributions, fees, direct, others' and fixed costs (before income tax)."""
        return self.takings.profit - self.contributions

    @property
    def delivered_days(self) -> float:
        """Days delivered; ``nan`` when a stream that ran has no known delivered days."""
        return sum(s.delivered_days for s in self.streams if s.runs)

    @property
    def days_worked(self) -> float:
        return self.hours_worked / self.hours_per_day

    @property
    def net_per_delivered_day(self) -> float:
        days = self.delivered_days
        return self.net / days if days and not isnan(days) else nan

    @property
    def net_per_day_worked(self) -> float:
        return self.net / self.days_worked if self.hours_worked else nan

    @property
    def net_per_hour(self) -> float:
        return self.net / self.hours_worked if self.hours_worked else nan


def _owed(contributions: Contributions, takings: Takings) -> float:
    if callable(contributions):
        owed = float(contributions(takings))
        if not (isfinite(owed) and owed >= 0):  # a minimum may exceed a small year's revenue
            raise ValueError(f"contributions must be finite and >= 0; got {owed}")
        return owed
    if not 0 <= contributions < 1:
        raise ValueError(
            f"contributions is a share of revenue in [0, 1) or a function of the takings; got {contributions}"
        )
    return takings.revenue * contributions


def _stream_year(
    s: Stream, rates: Rates, own_roles: Collection[str] | None, *, develop: bool, contact_day_hours: float
) -> StreamResult:
    o = s.offering
    seats = o.participants_expected if s.seats is None else s.seats
    transactions = seats if o.unit == "per_person" else o.transactions

    def times(per: str) -> float:
        """How often a line counts in the year: development once (if done here), the rest per run."""
        if per == "development":
            return 1.0 if develop else 0.0
        return s.runs * (seats if per == "participant" else 1.0)

    own = paid = 0.0
    for e in o.efforts:
        hours = e.hours * times(e.per)
        if own_roles is None or e.role in own_roles:
            own += hours
        else:
            paid += hours * rates.hourly(e.role)
    per_run = price(o, rates).revenue_for(s.seats) if s.revenue_per_run is None else s.revenue_per_run
    fees = per_run * o.fees_pct + o.fees_fixed_per_txn * transactions if s.fees_per_run is None else s.fees_per_run
    development_costs = sum(c.amount * times(c.per) for c in o.costs if c.per == "development")
    if s.direct_cost_per_run is None:
        direct = sum(c.amount * times(c.per) for c in o.costs if c.per != "development")  # paid out: no markup
    else:
        direct = s.direct_cost_per_run * s.runs
    if s.delivered_days_per_run is not None:
        days = s.delivered_days_per_run * s.runs
    else:
        days = s.runs * o.contact_hours / contact_day_hours if o.contact_hours else (0.0 if not s.runs else nan)
    return StreamResult(
        name=s.name,
        channel=s.channel,
        runs=s.runs,
        delivered_days=days,
        revenue=s.runs * per_run,
        fees=float(s.runs * fees),
        direct_costs=float(direct + development_costs),
        paid_to_others=paid,
        hours=own,
    )


def _refuse_split_course(streams: Sequence[Stream]) -> None:
    """Refuse one course developed twice: some of its streams name a ``material``, others do not.

    Only streams whose offerings share a name and development lines are compared: two formats of one
    course under different names still need the same ``material`` to share its development.
    """
    named: dict[tuple, set[bool]] = {}
    for s in streams:
        if s.develop and s.development:
            named.setdefault((s.offering.name, s.development), set()).add(s.material is not None)
    for (name, _), kinds in named.items():
        if len(kinds) > 1:
            raise ValueError(
                f"offering {name!r}: some streams name a material and others do not, so its development would count"
                " twice. If it is one course, give them all the same material (or set develop=False on those that reuse it);"
                " if they are different courses, give each its own material"
            )


def run_year(
    scenario: Scenario,
    *,
    rates: Rates | None = None,
    contributions: Contributions = 0.0,
    own_roles: Collection[str] | None = None,
    contact_day_hours: float | None = None,
) -> YearResult:
    """The year of ``scenario``.

    ``own_roles``: the roles (of ``rates.day_rates``) whose hours are the owner's (``None``: every role); the
    hours of the others are paid to them at their rate in ``rates``.

    ``contact_day_hours``: the contact hours that make one delivered day (``None``:
    ``rates.hours_per_day``, so a 7-hour day of an 8-hour working day counts 0.875).
    """
    rates = rates or Rates()
    if not rates.hours_per_day > 0:
        raise ValueError(f"rates.hours_per_day must be > 0; got {rates.hours_per_day}")
    contact_day_hours = rates.hours_per_day if contact_day_hours is None else contact_day_hours
    if not (isfinite(contact_day_hours) and contact_day_hours > 0):
        raise ValueError(f"contact_day_hours must be a finite number > 0; got {contact_day_hours}")
    if own_roles is not None:
        if isinstance(own_roles, str):  # "co-founder" would also match "founder"
            raise TypeError(f"own_roles is a collection of roles, not a string: {own_roles!r}")
        own_roles = tuple(own_roles)
        unknown = [r for r in own_roles if r not in rates.day_rates]
        if unknown:
            raise ValueError(f"own_roles {unknown} are not roles of rates.day_rates {list(rates.day_rates)}")
    _refuse_split_course(scenario.streams)
    developed: set[tuple] = set()

    seen: dict[tuple, tuple] = {}

    def develop_here(s: Stream) -> bool:
        if not s.develop and not s.development:  # borrows the material: nothing to compare or count
            return False
        if seen.setdefault(s.course, s.development) != s.development:
            raise ValueError(
                f"streams of material {s.material!r} have different development lines; give them the same offering"
                " development, or different materials"
            )
        if not s.develop or s.course in developed:
            return False
        developed.add(s.course)
        return True

    streams = tuple(
        _stream_year(s, rates, own_roles, develop=develop_here(s), contact_day_hours=contact_day_hours)
        for s in scenario.streams
    )
    takings = Takings(
        revenue=float(sum(r.revenue for r in streams)),
        fees=sum(r.fees for r in streams),
        direct_costs=sum(r.direct_costs for r in streams),
        paid_to_others=sum(r.paid_to_others for r in streams),
        fixed_costs=scenario.fixed_costs,
    )
    return YearResult(
        scenario=scenario.name,
        streams=streams,
        takings=takings,
        contributions=_owed(contributions, takings),
        hours_worked=sum(r.hours for r in streams) + scenario.fixed_hours,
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
    return [(v, run_year(vary(scenario, v), **run_kwargs)) for v in values]


def scenario_table(results: Sequence[YearResult], *, currency: str = "") -> str:
    """A Markdown table comparing years, one column per scenario."""
    cur = f" {currency}" if currency else ""

    def m(x: float) -> str:
        return "n/a" if isnan(x) else f"{x:,.0f}{cur}"

    def d(x: float) -> str:
        return "n/a" if isnan(x) else f"{x:,.1f}"

    rows = [
        ("delivered days", lambda r: d(r.delivered_days)),
        ("revenue", lambda r: m(r.revenue)),
        ("contributions", lambda r: m(r.contributions)),
        ("fees and direct costs", lambda r: m(r.fees + r.direct_costs)),
        ("paid to others", lambda r: m(r.paid_to_others)),
        ("fixed costs", lambda r: m(r.fixed_costs)),
        ("net", lambda r: m(r.net)),
        ("days worked", lambda r: d(r.days_worked)),
        ("net per delivered day", lambda r: m(r.net_per_delivered_day)),
        ("net per day worked", lambda r: m(r.net_per_day_worked)),
        ("net per hour", lambda r: m(r.net_per_hour)),
    ]
    names = (" ".join(r.scenario.split()).replace("|", "\\|") for r in results)  # one cell each
    head = "| | " + " | ".join(names) + " |"
    sep = "|---|" + "---:|" * len(results)
    body = [f"| {label} | " + " | ".join(f(r) for r in results) + " |" for label, f in rows]
    return "\n".join([head, sep, *body])
