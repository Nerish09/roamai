import httpx

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "RoamAI/0.1 (github.com/Nerish09/roamai)"


def geocode(destination: str, client: httpx.Client) -> tuple[float, float]:
    response = client.get(
        NOMINATIM_URL,
        params={"q": destination, "format": "json", "limit": 1},
        headers={"User-Agent": USER_AGENT},
        timeout=10,
    )
    response.raise_for_status()
    first = response.json()[0]
    return float(first["lat"]), float(first["lon"])
