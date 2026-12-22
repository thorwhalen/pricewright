"""Yearly scenarios: the year's arithmetic, its seams, and the comparison table."""

import math

import pytest

from pricewright import Cost, Effort, Offering, Rates, price
from pricewright.scenario import Scenario, Stream, Takings, run_year, scenario_table, sensitivity, with_stream
from pricewright.specialties.training import open_workshop, private_workshop

RATES = Rates({"founder": 800, "facilitator": 560})
DAY = Offering(
    "workshop day",
    "training",
    "per_session",
    contact_hours=7,
    efforts=(Effort("delivery", 7), Effort("preparation", 3), Effort("course design", 70, per="development")),
    costs=(Cost("room", 150, markup=0.2),),
    amortize_runs=2,
)


def year(**fixed):
    return Scenario(
        "mixed",
        (
            Stream(
                "subcontracted",
                DAY,
                runs=40,
                revenue_per_run=1200,
                fees_per_run=0,
                direct_cost_per_run=0,
                channel="partner",
            ),
            Stream("direct", DAY, runs=20, channel="own clients"),
        ),
        **fixed,
    )


def test_development_once_costs_without_markup_and_a_channel_rate():
    r = run_year(year(fixed_costs=3000, fixed_hours=70), rates=RATES)
    sub, direct = r.streams
    assert sub.revenue == 40 * 1200 and sub.direct_costs == 0 and sub.fees == 0
    assert sub.hours == 40 * 10 + 70 and direct.hours == 20 * 10  # development once per offering, by its first stream
    assert direct.direct_costs == 20 * 150  # paid out: the markup is margin, not cost
    assert r.hours_worked == 40 * 10 + 20 * 10 + 70 + 70
    assert r.delivered_days == pytest.approx(60)
    assert r.net == pytest.approx(r.revenue - r.fees - r.direct_costs - 3000)


def test_fees_follow_who_sets_the_price():
    seats = Offering(
        "open seat",
        "training",
        "per_person",
        contact_hours=7,
        participants_expected=10,
        efforts=(Effort("delivery", 7),),
        fees_pct=0.03,
        fees_fixed_per_txn=0.25,
    )
    own = run_year(Scenario("s", (Stream("own", seats, runs=1),)), rates=RATES).streams[0]
    assert own.fees == pytest.approx(own.revenue * 0.03 + 0.25 * 10)
    launch = run_year(
        Scenario("s", (Stream("launch price", seats, runs=1, revenue_per_run=800),)), rates=RATES
    ).streams[0]
    assert launch.fees == pytest.approx(800 * 0.03 + 0.25 * 10)  # own sales at another price still pay card fees
    invoiced = run_year(
        Scenario("s", (Stream("partner", seats, runs=1, revenue_per_run=1200, fees_per_run=0),)), rates=RATES
    ).streams[0]
    assert invoiced.fees == 0 and isinstance(invoiced.fees, float)
    assert (
        run_year(Scenario("s", (Stream("p", seats, runs=2, revenue_per_run=1200, fees_per_run=30),)), rates=RATES).fees
        == 60
    )


def test_contributions_are_a_rate_or_a_function_of_the_takings():
    flat = run_year(year(), rates=RATES, contributions=0.2)
    assert flat.contributions == pytest.approx(0.2 * flat.revenue)
    on_profit = run_year(year(fixed_costs=5000), rates=RATES, contributions=lambda t: 0.4 * max(t.profit, 0.0))
    assert on_profit.contributions == pytest.approx(0.4 * on_profit.takings.profit)
    assert isinstance(on_profit.takings, Takings)
    minimum = run_year(
        Scenario("small", (Stream("one", DAY, runs=1, revenue_per_run=500, develop=False),)),
        rates=RATES,
        contributions=lambda t: max(1100.0, 0.25 * t.revenue),
    )
    assert minimum.contributions == 1100 and minimum.net < 0  # a minimum may exceed a small year's revenue
    for bad in (-1000, math.nan, lambda t: -1.0, lambda t: math.nan, 1.5):
        with pytest.raises(ValueError, match="contributions"):
            run_year(year(), rates=RATES, contributions=bad)


def test_other_roles_are_paid_and_their_hours_are_not_the_owners():
    team = Offering(
        "team day",
        "training",
        "per_session",
        contact_hours=7,
        efforts=(Effort("lead", 8), Effort("second trainer", 8, role="facilitator")),
    )
    r = run_year(Scenario("t", (Stream("t", team, runs=10, revenue_per_run=3000),)), rates=RATES, own_roles={"founder"})
    assert r.hours_worked == 80 and r.paid_to_others == pytest.approx(80 * 560 / RATES.hours_per_day)
    assert r.net == pytest.approx(30000 - r.paid_to_others)


def test_unknown_delivered_days_say_so():
    film = Offering("short film", "av_production", "per_project", efforts=(Effort("edit", 30),))
    r = run_year(
        Scenario("f", (Stream("film", film, runs=2, revenue_per_run=4000), Stream("day", DAY, runs=5))), rates=RATES
    )
    assert math.isnan(r.delivered_days) and math.isnan(r.net_per_delivered_day) and not math.isnan(r.net_per_hour)
    given = run_year(
        Scenario("f", (Stream("film", film, runs=2, revenue_per_run=4000, delivered_days_per_run=1),)), rates=RATES
    )
    assert given.delivered_days == 2


def test_sensitivity_varies_one_input_and_holds_the_rest():
    rows = sensitivity(year(), lambda s, v: with_stream(s, "direct", runs=v), [0, 20, 40], rates=RATES)
    nets = [r.net for _, r in rows]
    assert nets == sorted(nets) and rows[0][1].streams[0].runs == 40
    with pytest.raises(KeyError, match="no stream"):
        with_stream(year(), "nope", runs=1)


def test_inputs_are_checked():
    for bad in ({"runs": -1}, {"runs": math.nan}, {"revenue_per_run": -5}):
        with pytest.raises(ValueError, match="must be a finite number"):
            Stream("x", DAY, **({"runs": 1} | bad))
    with pytest.raises(ValueError, match="share a name"):
        Scenario("y", (Stream("a", DAY, runs=1), Stream("a", DAY, runs=2)))
    with pytest.raises(ValueError, match="hours_per_day"):
        run_year(year(), rates=Rates({"founder": 800}, hours_per_day=0))


def test_the_table_compares_scenarios():
    table = scenario_table(
        [run_year(year(), rates=RATES), run_year(with_stream(year(), "direct", runs=0), rates=RATES)], currency="EUR"
    )
    lines = table.splitlines()
    assert lines[0] == "| | mixed | mixed |" and any(line.startswith("| net per day worked |") for line in lines)
    assert "EUR" in table


def test_an_empty_year_says_nothing_rather_than_dividing_by_zero():
    r = run_year(Scenario("idle", ()), rates=RATES)
    assert r.net == 0 and math.isnan(r.net_per_hour)
    assert "n/a" in scenario_table([r])


def test_development_is_counted_once_per_course_and_even_before_any_run():
    two = run_year(Scenario("two channels", (Stream("a", DAY, runs=5), Stream("b", DAY, runs=5))), rates=RATES)
    assert two.hours_worked == 10 * 10 + 70
    licensed = Offering(
        "licensed day",
        "training",
        "per_session",
        contact_hours=7,
        efforts=(Effort("delivery", 7),),
        costs=(Cost("licence", 2000, per="development"), Cost("room", 150)),
    )
    r = run_year(Scenario("l", (Stream("l", licensed, runs=4, direct_cost_per_run=100),)), rates=RATES)
    assert r.direct_costs == 2000 + 4 * 100  # the override replaces per-run costs, not development
    ahead = run_year(Scenario("next year's course", (Stream("build", DAY, runs=0),)), rates=RATES)
    assert ahead.hours_worked == 70 and ahead.revenue == 0


def test_one_course_in_two_formats_is_developed_once_when_named_as_one():
    intra, seats = private_workshop(), open_workshop()
    assert intra.name != seats.name and Stream("i", intra, runs=1).development == Stream("o", seats, runs=1).development
    apart = run_year(Scenario("y", (Stream("intra", intra, runs=3), Stream("open", seats, runs=2))), rates=RATES)
    one = run_year(
        Scenario(
            "y", (Stream("intra", intra, runs=3, material="course"), Stream("open", seats, runs=2, material="course"))
        ),
        rates=RATES,
    )
    development = sum(e.hours for e in intra.efforts if e.per == "development")
    assert development > 0 and apart.hours_worked - one.hours_worked == pytest.approx(development)


def test_one_material_with_different_development_is_refused():
    short, long = private_workshop(contact_hours=7), private_workshop(contact_hours=14)
    for first_develops in (True, False):
        with pytest.raises(ValueError, match="different development lines"):
            run_year(
                Scenario(
                    "y",
                    (
                        Stream("a", short, runs=1, material="m", develop=first_develops),
                        Stream("b", long, runs=1, material="m"),
                    ),
                ),
                rates=RATES,
            )


def test_a_templates_default_name_never_merges_two_courses():
    short, long = private_workshop(contact_hours=7), private_workshop(contact_hours=14)
    assert short.name == long.name
    both = run_year(Scenario("y", (Stream("a", short, runs=2), Stream("b", long, runs=2))), rates=RATES)
    each = sum(run_year(Scenario("y", (Stream("x", o, runs=2),)), rates=RATES).hours_worked for o in (short, long))
    assert both.hours_worked == each
    flipped = run_year(Scenario("y", (Stream("b", long, runs=2), Stream("a", short, runs=2))), rates=RATES)
    assert flipped.hours_worked == both.hours_worked  # stream order does not decide


def _course(**kw):
    return Offering(
        "course",
        "training",
        "per_person",
        contact_hours=7,
        participants_expected=10,
        efforts=(Effort("make", 10, per="development"), Effort("teach", 7)),
        costs=(Cost("handout", 5, per="participant"),),
        fees_fixed_per_txn=1,
        **kw,
    )


def test_seats_move_revenue_costs_and_fees():
    unit = price(_course(), Rates()).unit_price
    year = run_year(Scenario("y", (Stream("a", _course(), runs=2, seats=4),)))
    assert (year.revenue, year.direct_costs, year.fees) == (2 * 4 * unit, 2 * 4 * 5, 2 * 4 * 1)


def test_one_course_with_and_without_a_material_is_refused():
    streams = (Stream("a", _course(), runs=1, material="m"), Stream("b", _course(), runs=1))
    with pytest.raises(ValueError, match="count twice"):
        run_year(Scenario("y", streams))
    reused = (streams[0], Stream("b", _course(), runs=1, develop=False))
    assert run_year(Scenario("y", reused)).hours_worked == 10 + 2 * 7


def test_borrowing_material_needs_no_development_lines():
    bare = _course().with_(efforts=(Effort("teach", 7),))
    for order in (1, -1):
        streams = (Stream("a", _course(), runs=1, material="m"), Stream("b", bare, runs=1, material="m", develop=False))
        assert run_year(Scenario("y", streams[::order])).hours_worked == 10 + 2 * 7


def test_development_lines_are_rounded_when_compared():
    a = _course().with_(efforts=(Effort("make", 0.1 + 0.2, per="development"),))
    b = _course().with_(efforts=(Effort("make", 0.3, per="development"),))
    year = run_year(Scenario("y", (Stream("a", a, runs=1), Stream("b", b, runs=1))))
    assert year.hours_worked == pytest.approx(0.3)


@pytest.mark.parametrize("bad", [0, -1, float("nan"), float("inf")])
def test_contact_day_hours_must_be_positive(bad):
    with pytest.raises(ValueError, match="contact_day_hours"):
        run_year(Scenario("y", ()), contact_day_hours=bad)


def test_no_seats_and_per_group_seats():
    empty = run_year(Scenario("y", (Stream("a", _course(), runs=1, seats=0),)))
    assert (empty.revenue, empty.direct_costs, empty.fees) == (0, 0, 0)
    group = _course().with_(unit="per_group")
    full, small = (run_year(Scenario("y", (Stream("a", group, runs=1, seats=n),))) for n in (None, 2))
    assert (small.revenue, small.fees) == (full.revenue, full.fees) and small.direct_costs == 2 * 5


def test_development_costs_are_rounded_when_compared():
    a, b = (_course().with_(costs=(Cost("venue", x, per="development"),)) for x in (0.1 + 0.2, 0.3))
    year = run_year(Scenario("y", (Stream("a", a, runs=1), Stream("b", b, runs=1))))
    assert year.direct_costs == pytest.approx(0.3)
