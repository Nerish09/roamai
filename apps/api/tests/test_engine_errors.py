import httpx
import pytest

from app.engine.errors import DestinationNotFound, ServiceUnavailable
from app.engine.geocode import geocode
from app.engine.places import fetch_places


def client_returning(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_unknown_city_raises_destination_not_found():
    client = client_returning(lambda r: httpx.Response(200, json=[]))
    with pytest.raises(DestinationNotFound):
        geocode("Notarealcityville", client)


def test_timeout_raises_service_unavailable():
    def slow(request):
        raise httpx.ReadTimeout("too slow", request=request)
    with pytest.raises(ServiceUnavailable, match="Nominatim"):
        geocode("Chicago", client_returning(slow))


def test_server_error_raises_service_unavailable():
    client = client_returning(lambda r: httpx.Response(500))
    with pytest.raises(ServiceUnavailable, match="Overpass"):
        fetch_places(41.88, -87.63, ["food"], client)
