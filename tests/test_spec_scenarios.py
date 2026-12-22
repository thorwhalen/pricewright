"""The ``scenarios:`` section of a YAML spec. All offerings and figures are invented."""

import pytest
import yaml

from pricewright import build_card, render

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
        (lambda s: s["scenarios"][0].update(own_roles="founder"), TypeError, "list of roles"),
    ],
)
def test_a_wrong_spec_is_refused(break_it, error, message):
    spec = _spec()
    break_it(spec)
    with pytest.raises(error, match=message):
        build_card(spec)
