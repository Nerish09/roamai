from dataclasses import dataclass

import httpx

from app.engine.errors import ServiceUnavailable
from app.engine.geocode import USER_AGENT

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
RADIUS_M = 5000
PER_INTEREST = 60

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


def fetch_places(lat: float, lon: float, interests: list[str], client: httpx.Client) -> list[Place]:
    parts = "".join(
        f"nwr{_tag_filter(*INTERESTS[i])}(around:{RADIUS_M},{lat},{lon});out center {PER_INTEREST};"
        for i in interests
    )
    query = f"[out:json][timeout:25];{parts}"
    try:
        response = client.post(
            OVERPASS_URL, data={"data": query}, headers={"User-Agent": USER_AGENT}, timeout=30
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise ServiceUnavailable(f"Overpass failed: {exc}") from exc

    places, seen = [], set()
    for element in response.json()["elements"]:
        tags = element.get("tags", {})
        name = tags.get("name")
        category = _category(tags, interests)
        point = element.get("center", element)
        if not name or not category or name in seen or "lat" not in point:
            continue
        seen.add(name)
        places.append(Place(name, category, point["lat"], point["lon"]))
    return places
