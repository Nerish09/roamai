import httpx

from app.engine.geocode import geocode


def fake_client(payload):
    def handler(request):
        assert request.url.host == "nominatim.openstreetmap.org"
        assert request.headers["User-Agent"].startswith("RoamAI")
        return httpx.Response(200, json=payload)
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_geocode_returns_lat_lon():
    client = fake_client([{"lat": "41.8755616", "lon": "-87.6244212"}])
    lat, lon = geocode("Chicago", client)
    assert round(lat, 2) == 41.88
    assert round(lon, 2) == -87.62
