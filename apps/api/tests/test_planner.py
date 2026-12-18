import pytest

from app.engine.planner import haversine_km

WILLIS = (41.8789, -87.6359)
NAVY_PIER = (41.8917, -87.6086)


def test_haversine_known_distance():
    assert haversine_km(*WILLIS, *NAVY_PIER) == pytest.approx(2.65, abs=0.1)


def test_haversine_same_point_is_zero():
    assert haversine_km(*WILLIS, *WILLIS) == 0


from app.engine.places import Place
from app.engine.planner import STOPS_PER_DAY, pick_stops


def make(name, category, lat=41.88, lon=-87.63):
    return Place(name, category, lat, lon)


def test_stops_per_day_by_pace():
    assert STOPS_PER_DAY == {"relaxed": 3, "balanced": 4, "packed": 6}


def test_pick_stops_takes_turns_across_interests():
    places = [make(f"Food {i}", "food") for i in range(10)] + [make("Water Tower", "architecture")]
    picked = pick_stops(places, ["food", "architecture"], days=1, pace="relaxed")
    assert [p.category for p in picked] == ["food", "architecture", "food"]


def test_pick_stops_returns_all_when_not_enough():
    places = [make("Only One", "food")]
    picked = pick_stops(places, ["food"], days=2, pace="packed")
    assert len(picked) == 1
