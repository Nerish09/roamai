import os
from dataclasses import dataclass

import httpx

from app.engine.errors import ServiceUnavailable
from app.engine.geocode import USER_AGENT

DEFAULT_OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
RADIUS_M = 5000
PER_INTEREST = 60
SERVER_TIMEOUT_S = 15

# interest -> (OpenStreetMap tag key, allowed values); empty means any value
INTERESTS = {
    "food": ("amenity", ("restaurant", "cafe")),
    "sightseeing": ("tourism", ("attraction", "viewpoint", "museum")),
    "architecture": ("historic", ()),
    "nature": ("leisure", ("park", "garden")),
    "nightlife": ("amenity", ("bar", "pub")),
}


@dataclass
class Place:
    name: str
    category: str
    lat: float
    lon: float


def _tag_filter(key, values):
    if not values:
        return f'["{key}"]'
    return f'["{key}"~"^({"|".join(values)})$"]'


def _category(tags, interests):
    for interest in interests:
        key, values = INTERESTS[interest]
        if key in tags and (not values or tags[key] in values):
            return interest
    return None


def _overpass_urls():
    configured = os.getenv("OVERPASS_URLS")
    return configured.split(",") if configured else DEFAULT_OVERPASS_URLS


def _post_with_failover(client, query, urls):
    failures = []
    for url in urls:
        try:
            response = client.post(
                url, data={"data": query}, headers={"User-Agent": USER_AGENT},
                timeout=SERVER_TIMEOUT_S,
            )
            response.raise_for_status()
            return response.json()
        except (httpx.HTTPError, ValueError) as exc:
            failures.append(f"{httpx.URL(url).host}: {exc}")
    raise ServiceUnavailable("Overpass failed on every server: " + "; ".join(failures))


def fetch_places(
    lat: float, lon: float, interests: list[str], client: httpx.Client, urls: list[str] | None = None
) -> list[Place]:
    parts = "".join(
        f"nwr{_tag_filter(*INTERESTS[i])}(around:{RADIUS_M},{lat},{lon});out center {PER_INTEREST};"
        for i in interests
    )
    query = f"[out:json][timeout:12];{parts}"
    data = _post_with_failover(client, query, urls or _overpass_urls())

    places, seen = [], set()
    for element in data.get("elements", []):
        tags = element.get("tags", {})
        name = tags.get("name")
        category = _category(tags, interests)
        point = element.get("center", element)
        if not name or not category or name in seen or "lat" not in point:
            continue
        seen.add(name)
        places.append(Place(name, category, point["lat"], point["lon"]))
    return places
