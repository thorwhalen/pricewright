"""Behavioural tests: the model's arithmetic, the travel rules, the card checks, the spec round trip."""

import json
import math
from dataclasses import asdict

import pytest

from pricewright import (
    Cost,
    Effort,
    Offering,
    Rates,
    Trip,
    TravelPolicy,
    build_card,
    check_card,
    price,
    render,
    specialties,
    travel_addon,
)
from pricewright.research import Comparable, position
from pricewright.rounding import no_round
from pricewright.specialties.software import credit_pack, plan
from pricewright.specialties.training import open_workshop, private_workshop, talk

R = Rates({"founder": 700})  # 100 per hour


def test_price_is_hours_times_rate_then_contingency_margin_fees():
    o = Offering("x", "training", "per_group", efforts=(Effort("w", 10),), contingency=0.1, margin=0.2, fees_pct=0.05)
    q = price(o, R, rounder=no_round)
    assert q.unit_price == pytest.approx(1000 * 1.1 / 0.8 / 0.95)


def test_effective_rate_meets_target_without_margin_or_rounding():
    o = Offering("x", "training", "per_group", efforts=(Effort("w", 10),), contingency=0, margin=0)
    q = price(o, R, rounder=no_round)
    assert q.effective_hourly == pytest.approx(q.target_hourly)


def test_development_is_amortised_and_participant_effort_scales():
    o = Offering(
        "x",
        "training",
        "per_person",
        participants_expected=4,
        efforts=(Effort("dev", 40, per="development"), Effort("fb", 1, per="participant")),
        amortize_runs=10,
        contingency=0,
        margin=0,
    )
    q = price(o, R, rounder=no_round)
    assert q.hours_total == pytest.approx(4 + 4)
    assert q.unit_price == pytest.approx(800 / 4)


def test_break_even_seats_below_expected_when_margin_positive():
    q = price(open_workshop(), R)
    assert q.break_even_participants < q.offering.participants_expected


def test_invalid_margin_raises_with_name():
    with pytest.raises(ValueError, match="bad"):
        Offering("bad", "training", "per_group", margin=1.2)


def test_travel_local_is_free_and_far_needs_nights():
    assert travel_addon(Trip(one_way_hours=0.75), rates=R).total == 0
    far = travel_addon(Trip(one_way_hours=5, transport_round_trip=200, working_days=1), rates=R)
    assert far.nights == 2 and far.time_fee > 0 and far.expenses > 200


def test_a_local_job_of_several_days_has_no_night_away():
    assert travel_addon(Trip(one_way_hours=0.75, working_days=2), rates=R).total == 0
    near = travel_addon(Trip(one_way_hours=1.25, working_days=2), rates=R)
    assert (near.nights, near.days_away) == (0, 2)


@pytest.mark.parametrize("free", [0, 0.5, 1, 4])
def test_what_is_billed_does_not_decide_where_people_sleep(free):
    policy = TravelPolicy(free_hours_each_way=free)
    for hours, nights in ((0.75, 0), (2, 3)):
        trip = Trip(one_way_hours=hours, working_days=3)
        assert travel_addon(trip, rates=R, policy=policy).nights == nights


def test_a_local_job_has_a_round_trip_every_day():
    def quote(**trip):
        return travel_addon(Trip(transport_round_trip=40, **trip), rates=R)

    def of(q, kind):
        return sum(line.amount for line in q.lines if line.kind == kind)

    one, five = quote(one_way_hours=1.5), quote(one_way_hours=1.5, working_days=5)
    for kind in ("travel_time", "transport"):
        assert of(five, kind) == pytest.approx(5 * of(one, kind)) and of(one, kind) > 0
    assert five.billable_travel_hours == 5 * one.billable_travel_hours
    assert of(quote(one_way_hours=3, working_days=5), "transport") == 40


def test_a_night_away_is_a_day_away():
    policy = TravelPolicy(free_hours_each_way=6, overnight_threshold_hours=6)
    q = travel_addon(Trip(one_way_hours=5, working_days=3), rates=R, policy=policy)
    assert (q.nights, q.days_away) == (4, 5)


def test_hours_that_are_not_billed_do_not_make_a_far_job_local():
    policy = TravelPolicy(free_hours_each_way=4)
    q = travel_addon(Trip(one_way_hours=3, working_days=2), rates=R, policy=policy)
    assert (q.nights, q.days_away, q.time_fee) == (2, 3, 0)


def test_travel_only_day_is_capped_at_fraction_of_day_rate():
    q = travel_addon(Trip(one_way_hours=7.9), rates=R, policy=TravelPolicy(no_work_flight_hours=99))
    cap = 0.5 * 700
    assert q.time_fee <= 2 * cap + 1e-9


def test_onsite_talk_costs_more_than_online_and_less_than_a_private_day():
    on, off, day = (price(o, R) for o in (talk(delivery="online"), talk(delivery="onsite"), private_workshop()))
    assert on.unit_price < off.unit_price < day.unit_price


def test_card_flags_a_talk_dearer_than_a_day():
    expensive_talk = talk().with_(positioning=12.0, name="Talk at 10k")
    found = check_card([price(expensive_talk, R), price(private_workshop(), R)])
    assert any(f.check == "dominance" and f.severity == "error" for f in found)


@pytest.mark.parametrize("cost", [0.05, 0.7, 4.51, 12.3, 37.0, 431.0, 2310.0, 60_000.0])
def test_a_software_price_is_not_below_its_floor(cost):
    for o in (plan(fixed_cost_per_user_month=cost), credit_pack(credits=1, cost_per_credit=cost)):
        q = price(o, R)
        assert q.unit_price_raw <= q.unit_price <= max(q.unit_price_raw * 1.2, q.unit_price_raw + 0.5)
        assert 1 - (cost + q.fees_at_price) / q.unit_price >= 0.6 * (1 - 0.05) - 0.5 / q.unit_price


def test_a_given_rounder_wins_over_the_offering_s_own():
    o = plan(fixed_cost_per_user_month=4.51)
    assert price(o, R, rounder=no_round).unit_price == price(o, R).unit_price_raw
    assert price(o.with_(rounding="none"), R).unit_price == price(o, R).unit_price_raw
    assert price(plan(fixed_cost_per_user_month=4.51, rounding="nice"), R).unit_price == 10
    for wrong in ("down", False, None):  # YAML reads "no" as False
        with pytest.raises(ValueError, match="rounding must be one of"):
            o.with_(rounding=wrong)


def test_an_offering_can_still_be_serialised():
    o = plan(fixed_cost_per_user_month=4.51)
    assert json.loads(json.dumps(asdict(o)))["rounding"] == "up"


def test_a_card_prints_the_cents_of_a_small_price():
    item = {"id": "p", "specialty": "software", "template": "plan", "name": "Small"}
    spec = {"title": "t", "currency": "EUR", "offerings": [{**item, "params": {"fixed_cost_per_user_month": 0.7}}]}
    card = build_card({**spec, "sensitivity": {"day_rates": [700]}})
    assert card.entries[0].quote.unit_price == 2.5
    assert render(card).count("2.50") == 3
    assert build_card(spec, rounder=lambda x: 7).entries[0].quote.unit_price == 7
    nice = {**spec, "offerings": [{**spec["offerings"][0], "rounding": "nice"}]}
    assert build_card(nice).entries[0].quote.unit_price == 0


def _found(check, *offerings):
    return [f.offerings for f in check_card([price(o, R) for o in offerings]) if f.check == check]


def _job(name, *, hours, cost=0.0, kind="venue", markup=0.0, **more):
    costs = (Cost("bought", cost, kind=kind, markup=markup),)
    return Offering(name, "x", "per_project", efforts=(Effort("work", hours),), costs=costs, **more)


def test_the_larger_of_two_credit_packs_may_cost_more():
    packs = [credit_pack(credits=n, cost_per_credit=0.02) for n in (1000, 5000)]
    assert not _found("dominance", *packs)
    assert not _found("dominance", packs[1], _job("work", hours=1))


def test_a_dear_venue_is_no_contradiction_but_dear_work_is():
    longer = _job("longer", hours=20)
    assert not _found("dominance", _job("venue", hours=10, cost=5000), longer)
    for dear in (
        _job("dear", hours=10, cost=5000, positioning=3),
        _job("dear", hours=1, cost=6000, kind="subcontract"),
        _job("dear", hours=2, cost=5000, markup=1),
    ):
        assert _found("dominance", dear, longer) == [("dear", "longer")]


def test_an_offering_that_costs_less_is_no_contradiction():
    assert not _found("dominance", _job("a", hours=18), _job("b", hours=20, cost=2500, positioning=0.8))


@pytest.mark.parametrize("hours, flagged", [(3, True), (6, True), (7, True), (14, False), (0, True)])
def test_a_private_day_is_set_against_seats_for_the_same_hours(hours, flagged):
    seats = Offering(
        "open", "x", "per_person", contact_hours=6 if hours else 0, participants_expected=2,
        participants_cap=4, efforts=(Effort("work", 20),), family="f",
    )  # fmt: skip
    private = Offering("private", "x", "per_group", contact_hours=hours or 7, family="f", efforts=(Effort("work", 60),))
    assert bool(_found("private_vs_seats", seats, private)) is flagged
    absurd = private.with_(positioning=10)
    assert _found("private_vs_seats", seats, absurd) == [("private", "open")]


def test_position_skips_unknown_currency():
    cs = [Comparable("a", "training", "x", price=50, unit="per_person", contact_hours=1, currency="USD")]
    assert position(50, cs) is None
    assert position(50, cs, fx={"USD": 0.9}).median == pytest.approx(45)


def test_registry_has_the_three_specialties():
    assert {"training", "av_production", "software"} <= set(specialties())


def test_spec_round_trip_renders_markdown():
    spec = {
        "title": "t",
        "rates": {"day_rates": {"founder": 800}},
        "offerings": [
            {"id": "a", "specialty": "training", "template": "talk"},
            {"id": "b", "specialty": "training", "template": "private_workshop"},
            {
                "id": "c",
                "specialty": "av_production",
                "template": "production",
                "params": {"style": "explainer", "seconds": 60},
            },
        ],
        "travel": {"scenarios": [{"name": "far", "trip": {"one_way_hours": 3}}]},
        "sensitivity": {"day_rates": [600, 1000]},
    }
    card = build_card(spec)
    md = render(card)
    assert "# t" in md and "Travel and on-site add-on" in md
    assert card.sensitivity[1000]["a"] > card.sensitivity[600]["a"]
    assert not math.isnan(card["c"].quote.per_finished_minute)


def test_shipped_example_spec_builds_with_baseline_packets():
    from importlib.resources import files

    from pricewright import load_spec

    path = files("pricewright") / "data" / "skills" / "pricing-expert" / "references" / "example-spec.yaml"
    card = build_card(load_spec(str(path)))
    assert card["talk_online"].position is not None
    assert not [f for f in card.findings if f.severity == "error"]
