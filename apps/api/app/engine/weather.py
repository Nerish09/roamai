from dataclasses import dataclass

import httpx

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
RAIN_WARNING_PERCENT = 60


@dataclass
class DayWeather:
    date: str
    temp_max_f: float
    rain_chance: int
    rain_warning: bool


def get_forecast(lat: float, lon: float, days: int, client: httpx.Client) -> list[DayWeather] | None:
    try:
        response = client.get(
            OPEN_METEO_URL,
            params={
                "latitude": lat,
                "longitude": lon,
                "daily": "temperature_2m_max,precipitation_probability_max",
                "temperature_unit": "fahrenheit",
                "timezone": "auto",
                "forecast_days": days,
            },
            timeout=10,
        )
        response.raise_for_status()
        daily = response.json()["daily"]
    except (httpx.HTTPError, ValueError, KeyError):
        return None  # weather is optional, a trip still works without it

    return [
        DayWeather(date, temp, rain, rain >= RAIN_WARNING_PERCENT)
        for date, temp, rain in zip(
            daily["time"], daily["temperature_2m_max"], daily["precipitation_probability_max"]
        )
    ]
