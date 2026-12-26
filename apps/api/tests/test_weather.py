import httpx

from app.engine.weather import get_forecast

SAMPLE = {
    "daily": {
        "time": ["2026-12-22", "2026-12-23"],
        "temperature_2m_max": [41.2, 35.0],
        "precipitation_probability_max": [10, 70],
    }
}


def client_with(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_forecast_parses_days_and_flags_rain():
    def handler(request):
        assert request.url.host == "api.open-meteo.com"
        assert request.url.params["forecast_days"] == "2"
        return httpx.Response(200, json=SAMPLE)

    days = get_forecast(41.88, -87.63, 2, client_with(handler))
    assert [d.date for d in days] == ["2026-12-22", "2026-12-23"]
    assert days[0].rain_warning is False
    assert days[1].rain_warning is True
    assert days[1].temp_max_f == 35.0


def test_forecast_returns_none_when_service_fails():
    assert get_forecast(41.88, -87.63, 2, client_with(lambda r: httpx.Response(503))) is None
