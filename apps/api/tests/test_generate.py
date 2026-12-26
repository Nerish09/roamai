import httpx

from app.http import get_http_client
from app.main import app

TRIP = {"destination": "Chicago", "days": 2, "budget_usd": 1000, "travelers": 2,
        "interests": ["food", "architecture"], "pace": "relaxed"}


def fake_services():
    def handler(request):
        host = request.url.host
        if host == "nominatim.openstreetmap.org":
            return httpx.Response(200, json=[{"lat": "41.88", "lon": "-87.63"}])
        if host == "overpass-api.de":
            elements = [
                {"type": "node", "lat": 41.88 + i * 0.003, "lon": -87.63,
                 "tags": {"name": f"Spot {i}", "amenity": "restaurant"} if i % 2 else
                         {"name": f"Spot {i}", "historic": "building"}}
                for i in range(10)
            ]
            return httpx.Response(200, json={"elements": elements})
        if host == "api.open-meteo.com":
            return httpx.Response(200, json={"daily": {
                "time": ["2026-12-27", "2026-12-28"],
                "temperature_2m_max": [40.0, 33.0],
                "precipitation_probability_max": [5, 80]}})
        return httpx.Response(404)
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_generate_builds_saves_and_returns_plan(client):
    app.dependency_overrides[get_http_client] = fake_services
    trip_id = client.post("/trips", json=TRIP).json()["id"]

    body = client.post(f"/trips/{trip_id}/generate").json()
    stops = body["trip"]["stops"]
    assert len(stops) == 6
    assert {s["day"] for s in stops} == {1, 2}
    assert body["weather"][1]["rain_warning"] is True
    assert body["over_budget"] is False

    again = client.post(f"/trips/{trip_id}/generate").json()
    assert len(again["trip"]["stops"]) == 6


def broken_services(nominatim_json):
    def handler(request):
        if request.url.host == "nominatim.openstreetmap.org":
            return httpx.Response(200, json=nominatim_json)
        return httpx.Response(502)
    return lambda: httpx.Client(transport=httpx.MockTransport(handler))


def test_generate_unknown_destination_returns_404(client):
    app.dependency_overrides[get_http_client] = broken_services([])
    trip_id = client.post("/trips", json={**TRIP, "destination": "Atlantis"}).json()["id"]

    r = client.post(f"/trips/{trip_id}/generate")
    assert r.status_code == 404
    assert r.json()["detail"] == "We couldn't find that destination"


def test_generate_map_service_down_returns_503(client):
    app.dependency_overrides[get_http_client] = broken_services([{"lat": "41.88", "lon": "-87.63"}])
    trip_id = client.post("/trips", json=TRIP).json()["id"]

    r = client.post(f"/trips/{trip_id}/generate")
    assert r.status_code == 503
    assert "try again" in r.json()["detail"]
