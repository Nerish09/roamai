import httpx

from app.engine.places import fetch_places

SAMPLE = {
    "elements": [
        {"type": "node", "lat": 41.89, "lon": -87.63,
         "tags": {"name": "Lou Malnati's", "amenity": "restaurant"}},
        {"type": "way", "center": {"lat": 41.88, "lon": -87.62},
         "tags": {"name": "Chicago Water Tower", "historic": "building"}},
        {"type": "node", "lat": 41.87, "lon": -87.64,
         "tags": {"amenity": "cafe"}},
    ]
}


def fake_client():
    def handler(request):
        assert request.url.host == "overpass-api.de"
        body = request.content.decode()
        assert "around" in body
        return httpx.Response(200, json=SAMPLE)
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_fetch_places_parses_and_categorizes():
    places = fetch_places(41.88, -87.63, ["food", "architecture"], fake_client())
    assert [(p.name, p.category) for p in places] == [
        ("Lou Malnati's", "food"),
        ("Chicago Water Tower", "architecture"),
    ]
    assert places[1].lat == 41.88


def test_query_limits_each_interest_separately():
    seen = {}

    def handler(request):
        seen["body"] = request.content.decode()
        return httpx.Response(200, json={"elements": []})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    fetch_places(41.88, -87.63, ["food", "nature", "nightlife"], client)
    assert seen["body"].count("out+center+60") == 3


def test_failover_to_next_server_when_first_fails():
    calls = []

    def handler(request):
        calls.append(request.url.host)
        if len(calls) == 1:
            return httpx.Response(500)
        return httpx.Response(200, json=SAMPLE)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    places = fetch_places(41.88, -87.63, ["food"], client, urls=["https://a.test/api", "https://b.test/api"])
    assert calls == ["a.test", "b.test"]
    assert places[0].name == "Lou Malnati's"


def test_html_error_page_with_200_counts_as_failure():
    import pytest

    from app.engine.errors import ServiceUnavailable

    client = httpx.Client(transport=httpx.MockTransport(
        lambda r: httpx.Response(200, text="<html>Error: runtime error</html>")
    ))
    with pytest.raises(ServiceUnavailable, match="Overpass"):
        fetch_places(41.88, -87.63, ["food"], client, urls=["https://a.test/api"])
