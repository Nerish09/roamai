import httpx

from app.engine.errors import DestinationNotFound, ServiceUnavailable

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "RoamAI/0.1 (github.com/Nerish09/roamai)"


def geocode(destination: str, client: httpx.Client) -> tuple[float, float]:
    try:
        response = client.get(
            NOMINATIM_URL,
            params={"q": destination, "format": "json", "limit": 1},
            headers={"User-Agent": USER_AGENT},
            timeout=10,
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise ServiceUnavailable(f"Nominatim failed: {exc}") from exc

    results = response.json()
    if not results:
        raise DestinationNotFound(destination)
    return float(results[0]["lat"]), float(results[0]["lon"])
