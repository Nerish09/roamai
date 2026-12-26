from dataclasses import asdict
from datetime import UTC, datetime, timedelta

from app.engine.errors import ServiceUnavailable
from app.engine.places import Place
from app.models.cache import PlacesCacheEntry

CACHE_TTL = timedelta(days=7)


def _cache_key(lat, lon, interests):
    return f"{lat:.2f},{lon:.2f}|{','.join(sorted(interests))}"


def places_with_cache(db, lat, lon, interests, fetch, now=None):
    now = now or datetime.now(UTC).replace(tzinfo=None)
    key = _cache_key(lat, lon, interests)
    entry = db.get(PlacesCacheEntry, key)

    if entry and now - entry.fetched_at < CACHE_TTL:
        return [Place(**p) for p in entry.places]

    try:
        places = fetch(lat, lon, interests)
    except ServiceUnavailable:
        if entry:
            return [Place(**p) for p in entry.places]  # stale beats an error page
        raise

    data = [asdict(p) for p in places]
    if entry:
        entry.places, entry.fetched_at = data, now
    else:
        db.add(PlacesCacheEntry(key=key, places=data, fetched_at=now))
    db.commit()
    return places
