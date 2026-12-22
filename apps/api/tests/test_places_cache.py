from datetime import datetime, timedelta

import pytest

from app.engine.errors import ServiceUnavailable
from app.engine.places import Place
from app.engine.places_cache import places_with_cache

NOW = datetime(2026, 12, 22, 12, 0)
CAFE = Place("Cafe", "food", 41.88, -87.63)


def counting_fetch(result):
    calls = []

    def fetch(lat, lon, interests):
        calls.append(interests)
        if isinstance(result, Exception):
            raise result
        return result
    return fetch, calls


def test_miss_fetches_and_saves(db):
    fetch, calls = counting_fetch([CAFE])
    assert places_with_cache(db, 41.88, -87.63, ["food"], fetch, now=NOW) == [CAFE]
    assert len(calls) == 1


def test_fresh_hit_skips_fetch(db):
    fetch, _ = counting_fetch([CAFE])
    places_with_cache(db, 41.88, -87.63, ["food"], fetch, now=NOW)
    fetch2, calls2 = counting_fetch([])
    result = places_with_cache(db, 41.88, -87.63, ["food"], fetch2, now=NOW + timedelta(days=2))
    assert result == [CAFE]
    assert calls2 == []


def test_stale_copy_used_when_service_down(db):
    fetch, _ = counting_fetch([CAFE])
    places_with_cache(db, 41.88, -87.63, ["food"], fetch, now=NOW)
    down, calls = counting_fetch(ServiceUnavailable("Overpass failed"))
    result = places_with_cache(db, 41.88, -87.63, ["food"], down, now=NOW + timedelta(days=30))
    assert result == [CAFE]
    assert len(calls) == 1


def test_no_copy_and_service_down_raises(db):
    down, _ = counting_fetch(ServiceUnavailable("Overpass failed"))
    with pytest.raises(ServiceUnavailable):
        places_with_cache(db, 41.88, -87.63, ["food"], down, now=NOW)
