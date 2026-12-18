import pytest

from app.engine.planner import haversine_km

WILLIS = (41.8789, -87.6359)
NAVY_PIER = (41.8917, -87.6086)


def test_haversine_known_distance():
    assert haversine_km(*WILLIS, *NAVY_PIER) == pytest.approx(2.65, abs=0.1)


def test_haversine_same_point_is_zero():
    assert haversine_km(*WILLIS, *WILLIS) == 0
