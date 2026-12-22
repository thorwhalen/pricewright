"""What the Python and spec entry points of yearly scenarios must both refuse."""

import pytest

from pricewright import Rates, template
from pricewright.scenario import Scenario, Stream, run_year
from pricewright.spec import build_card


def _talk(**params):
    return template("training", "talk")(**params)


def _spec(rates=None, streams=None):
    spec = {
        "rates": {"day_rates": {"founder": 900}, **(rates or {})},
        "offerings": [{"id": "talk", "specialty": "training", "template": "talk"}],
    }
    if streams:
        spec["scenarios"] = [{"name": "y", "streams": streams}]
    return spec


def test_expected_fill_above_the_cap_is_refused_like_explicit_seats():
    offering = _talk(participants_expected=10, participants_cap=8)
    with pytest.raises(ValueError, match="participants_cap=8"):
        Stream("s", offering, runs=1)
    Stream("s", offering, runs=1, seats=8)


@pytest.mark.parametrize("own_roles, error", [(["foundr"], ValueError), ("founder", TypeError)])
def test_run_year_refuses_bad_own_roles(own_roles, error):
    year = Scenario("y", (Stream("s", _talk(), runs=1),))
    with pytest.raises(error):
        run_year(year, rates=Rates({"founder": 900}), own_roles=own_roles)


def test_misspelt_rates_key_is_refused():
    with pytest.raises(ValueError, match="contact_day_hour"):
        build_card(_spec(rates={"contact_day_hour": 1}))


def test_a_numeric_and_a_text_material_are_one_course():
    def hours(a, b):
        streams = [
            {"offering": "talk", "name": "a", "runs": 1, "material": a},
            {"offering": "talk", "name": "b", "runs": 1, "material": b},
        ]
        return build_card(_spec(streams=streams)).years[0].hours_worked

    one_course = hours("2026", "2026")
    assert hours(2026, "2026") == hours(2026.0, "2026") == one_course
    for bad in ([1], True):
        with pytest.raises(TypeError, match="material"):
            hours(bad, bad)
