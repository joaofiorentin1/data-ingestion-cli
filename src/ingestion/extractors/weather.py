"""
Open-Meteo Weather Extractor
API docs: https://open-meteo.com/en/docs
No API key required.
"""
import httpx

from ingestion.extractors.base import BaseExtractor
from ingestion.models.schemas import WeatherData

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


class WeatherExtractor(BaseExtractor):
    source_name = "weather"

    def __init__(self, timeout: int = 30):
        self._timeout = timeout

    def _geocode(self, city: str) -> tuple[float, float]:
        """Resolves city name to latitude/longitude."""
        with httpx.Client(timeout=self._timeout) as client:
            response = client.get(
                GEOCODING_URL,
                params={"name": city, "count": 1, "language": "pt", "format": "json"},
            )
            response.raise_for_status()
            data = response.json()

        results = data.get("results", [])
        if not results:
            raise ValueError(f"City not found: '{city}'")

        return results[0]["latitude"], results[0]["longitude"]

    def extract(self, city: str = "Florianopolis", **kwargs) -> list[WeatherData]:
        latitude, longitude = self._geocode(city)

        with httpx.Client(timeout=self._timeout) as client:
            response = client.get(
                FORECAST_URL,
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "current": [
                        "temperature_2m",
                        "relative_humidity_2m",
                        "wind_speed_10m",
                        "precipitation",
                        "weather_code",
                    ],
                    "timezone": "America/Sao_Paulo",
                    "forecast_days": 1,
                },
            )
            response.raise_for_status()
            data = response.json()

        current = data["current"]
        record = WeatherData(
            city=city,
            latitude=latitude,
            longitude=longitude,
            temperature_celsius=current["temperature_2m"],
            humidity_percent=current.get("relative_humidity_2m"),
            wind_speed_kmh=current.get("wind_speed_10m"),
            precipitation_mm=current.get("precipitation"),
            weather_code=current.get("weather_code"),
        )
        return [record]
