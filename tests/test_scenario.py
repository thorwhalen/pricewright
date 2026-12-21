"""Yearly scenarios: the year's arithmetic, its seams, and the comparison table."""

import math

import pytest

from pricewright import Cost, Effort, Offering, Rates
from pricewright.scenario import Scenario, Stream, run, scenario_table, sensitivity, with_stream
from pricewright.specialties.training import private_workshop

RATES = Rates({"founder": 800})
DAY = Offering("workshop day", "training", "per_session", contact_hours=7,
               efforts=(Effort("delivery", 7), Effort("preparation", 3)), costs=(Cost("room", 150),))


def year(**fixed):
    return Scenario("mixed", (
        Stream("subcontracted", DAY, runs=40, revenue_per_run=1200, direct_cost_per_run=0, channel="partner"),
        Stream("direct", DAY, runs=20, channel="own clients"),
    ), **fixed)


def test_a_channel_rate_and_the_offerings_own_price_and_costs():
    r = run(year(fixed_costs=3000, fixed_hours=70), rates=RATES)
    sub, direct = r.streams
    assert sub.revenue == 40 * 1200 and sub.direct_costs == 0
    assert direct.revenue == 20 * direct.quote.revenue and direct.direct_costs == 20 * direct.quote.direct_total > 0
    assert r.hours_worked == pytest.approx(60 * 10 + 70)
    assert r.delivered_days == pytest.approx(60) and r.days_worked == pytest.approx(670 / RATES.hours_per_day)
    assert r.net == pytest.approx(r.revenue - r.direct_costs - 3000)
    assert r.net_per_hour == pytest.approx(r.net / 670)


def test_contributions_are_a_rate_or_a_function():
    flat = run(year(), rates=RATES, contributions=0.2)
    assert flat.contributions == pytest.approx(0.2 * flat.revenue)
    banded = run(year(), rates=RATES, contributions=lambda rev: max(0.0, rev - 50_000) * 0.3)
    assert banded.contributions == pytest.approx((banded.revenue - 50_000) * 0.3)
    with pytest.raises(ValueError, match="share of revenue"):
        run(year(), rates=RATES, contributions=1.5)


def test_hours_come_from_the_rate_cards_effort_model():
    """Delivery on someone else's material: no development hours, so fewer hours per day than one's own workshop."""
    own = private_workshop(delivery="onsite", group=8, runs=4)
    theirs = private_workshop(delivery="onsite", group=8, dev_ratio=0.0, customisation_hours=2.0, discovery_hours=0.5)
    r = run(Scenario("two", (Stream("own", own, runs=10), Stream("theirs", theirs, runs=10, revenue_per_run=1000))), rates=RATES)
    assert r.streams[0].hours > r.streams[1].hours > 0


def test_sensitivity_varies_one_input_and_holds_the_rest():
    rows = sensitivity(year(), lambda s, v: with_stream(s, "direct", runs=v), [0, 20, 40], rates=RATES)
    nets = [r.net for _, r in rows]
    assert nets == sorted(nets) and rows[0][1].streams[0].runs == 40
    with pytest.raises(KeyError, match="no stream"):
        with_stream(year(), "nope", runs=1)


def test_the_table_compares_scenarios():
    table = scenario_table([run(year(), rates=RATES), run(with_stream(year(), "direct", runs=0), rates=RATES)], currency="EUR")
    lines = table.splitlines()
    assert lines[0] == "| | mixed | mixed |" and any(line.startswith("| net per day worked |") for line in lines)
    assert "EUR" in table


def test_an_empty_year_says_nothing_rather_than_dividing_by_zero():
    r = run(Scenario("idle", ()), rates=RATES)
    assert r.net == 0 and math.isnan(r.net_per_hour)
    assert "n/a" in scenario_table([r])
