"""The ``scenarios:`` section of a YAML spec. All offerings and figures are invented."""

import pytest
import yaml

from pricewright import Rates, build_card, render
from pricewright.scenario import Scenario, Stream, run_year

SPEC = """
rates: {day_rates: {founder: 800}}
offerings:
  - {id: talk, specialty: training, template: talk}
scenarios:
  - name: quiet
    contributions: 0.25
    fixed_costs: 1000
    fixed_hours: 70
    streams:
      - {offering: talk, runs: 10}
  - name: partnered
    streams:
      - {offering: talk, runs: 10}
      - {offering: talk, name: partner, runs: 5, revenue_per_run: 500, fees_per_run: 0}
"""


def _spec():
    return yaml.safe_load(SPEC)


def test_scenarios_render_beside_the_rate_card():
    card = build_card(_spec())
    quiet, partnered = card.years
    printed = card["talk"].quote.revenue
    assert quiet.revenue == 10 * printed
    assert quiet.contributions == 0.25 * quiet.revenue
    assert quiet.fixed_costs == 1000
    assert partnered.revenue == 10 * printed + 5 * 500
    assert [s.name for s in partnered.streams] == ["talk", "partner"]
    md = render(card)
    assert "## The year, by scenario" in md and "| quiet | partnered |" in md


def test_the_card_rounder_sets_the_default_price():
    card = build_card(_spec(), rounder=lambda x: 1234)
    assert card.years[0].revenue == 10 * card["talk"].quote.revenue
    assert card.years[0].revenue != build_card(_spec()).years[0].revenue


def test_no_scenarios_no_section():
    spec = _spec()
    del spec["scenarios"]
    card = build_card(spec)
    assert card.years == () and "The year, by scenario" not in render(card)


def test_every_setting_reaches_the_year():
    spec = {
        "rates": {"day_rates": {"founder": 800, "helper": 400}, "hours_per_day": 8},
        "offerings": [{"id": "day", "specialty": "training", "template": "private_workshop", "params": {"group": 16}}],
        "scenarios": [
            {
                "name": 2030,
                "contributions": 0.2,
                "own_roles": ["founder"],
                "fixed_costs": None,
                "fixed_hours": 40,
                "streams": [
                    {
                        "offering": "day",
                        "name": "partner",
                        "runs": 3,
                        "revenue_per_run": 2000,
                        "fees_per_run": 11,
                        "direct_cost_per_run": 70,
                        "delivered_days_per_run": 2,
                        "develop": False,
                        "channel": "agency",
                        "material": "m",
                    }
                ],
            }
        ],
    }
    card = build_card(spec)
    offering = card["day"].quote.offering
    stream = Stream(
        "partner",
        offering,
        3,
        revenue_per_run=2000,
        fees_per_run=11,
        direct_cost_per_run=70,
        delivered_days_per_run=2,
        develop=False,
        channel="agency",
        material="m",
    )
    expected = run_year(
        Scenario("2030", (stream,), fixed_hours=40),
        rates=Rates({"founder": 800, "helper": 400}, 8),
        contributions=0.2,
        own_roles=["founder"],
    )
    assert card.years[0] == expected
    assert "| 2030 |" in render(card)


def test_a_pipe_in_a_name_stays_in_its_cell():
    spec = _spec()
    spec["scenarios"][0]["name"] = "a|b"
    assert "| a\\|b | partnered |" in render(build_card(spec))


def _first_stream(spec):
    return spec["scenarios"][0]["streams"][0]


@pytest.mark.parametrize(
    "break_it, error, message",
    [
        (lambda s: _first_stream(s).update(offering="tlak"), KeyError, "no offering 'tlak'"),
        (lambda s: _first_stream(s).update(revenue_per_runs=5), ValueError, "revenue_per_runs"),
        (lambda s: _first_stream(s).pop("runs"), ValueError, "needs \\['runs'\\]"),
        (lambda s: s["scenarios"][0].update(contribution=0.2), ValueError, "contribution"),
        (lambda s: s["scenarios"][0].pop("streams"), ValueError, "name and streams"),
        (lambda s: s["scenarios"][1].update(name="quiet"), ValueError, "two scenarios"),
        (lambda s: s["scenarios"][0].update(own_roles="founder"), TypeError, "expected a list"),
        (lambda s: s["scenarios"][0].update(own_roles=["foundr"]), ValueError, "own_roles"),
        (lambda s: s["scenarios"][0].update(own_roles=[]), ValueError, "own_roles"),
        (lambda s: s["scenarios"][0].update(name=None), ValueError, "name and streams"),
        (lambda s: s["scenarios"][0].update(contributions="25%"), TypeError, "contributions must be a number"),
        (lambda s: _first_stream(s).update(runs=True), TypeError, "runs must be a number"),
        (lambda s: _first_stream(s).update(develop="false"), TypeError, "true or false"),
        (lambda s: s.update(scenarios={"name": "x"}), TypeError, "expected a list"),
        (lambda s: s["scenarios"].append(None), TypeError, "expected a mapping"),
        (lambda s: s["offerings"].append(dict(s["offerings"][0])), ValueError, "share an id"),
    ],
)
def test_a_wrong_spec_is_refused(break_it, error, message):
    spec = _spec()
    break_it(spec)
    with pytest.raises(error, match=message):
        build_card(spec)


def test_own_roles_and_material_change_the_year():
    """Each of these settings, dropped by the loader, must show in the figures."""
    spec = {
        "rates": {"day_rates": {"founder": 800, "helper": 400}},
        "offerings": [{"id": "day", "specialty": "training", "template": "private_workshop"}],
        "scenarios": [
            {
                "name": "y",
                "own_roles": ["helper"],
                "fixed_hours": 3,
                "streams": [
                    {"offering": "day", "name": "one", "runs": 1, "material": "m"},
                    {"offering": "day", "name": "two", "runs": 1, "material": "n"},
                ],
            }
        ],
    }
    year = build_card(spec).years[0]
    assert year.hours_worked == 3 and year.paid_to_others > 0  # every offering hour is someone else's
    spec["scenarios"][0]["streams"][1]["material"] = "m"
    assert build_card(spec).years[0].paid_to_others < year.paid_to_others  # developed once, not twice


def test_seats_and_contact_day_and_callable_contributions():
    spec = _spec()
    spec["scenarios"][0].update(contributions=lambda t: 5.0)
    spec["rates"]["contact_day_hours"] = 1
    year = build_card(spec).years[0]
    assert year.contributions == 5.0
    assert year.delivered_days == 10 * build_card(spec)["talk"].quote.offering.contact_hours


@pytest.mark.parametrize("template, per_seat", [("open_workshop", True), ("private_workshop", False)])
def test_seats_in_a_spec_move_only_per_person_revenue(template, per_seat):
    spec = {
        "offerings": [{"id": "o", "specialty": "training", "template": template}],
        "scenarios": [{"name": "y", "streams": [{"offering": "o", "runs": 2, "seats": 4}]}],
    }
    card = build_card(spec, rounder=lambda x: 1234)
    assert card.years[0].revenue == 2 * 1234 * (4 if per_seat else 1)


@pytest.mark.parametrize("seats", [-1, float("nan"), 10_000])
def test_bad_seats_are_reported_as_seats(seats):
    spec = _spec()
    spec["offerings"] = [{"id": "talk", "specialty": "training", "template": "open_workshop"}]
    _first_stream(spec)["seats"] = seats
    with pytest.raises(ValueError, match="seats"):
        build_card(spec)


@pytest.mark.parametrize("bad", ["7", True])
def test_contact_day_hours_of_a_spec_must_be_a_number(bad):
    spec = _spec()
    spec["rates"]["contact_day_hours"] = bad
    with pytest.raises(TypeError, match="contact_day_hours"):
        build_card(spec)
