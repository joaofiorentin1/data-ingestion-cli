import pytest
import httpx
from pytest_httpx import HTTPXMock

from ingestion.extractors.weather import WeatherExtractor, GEOCODING_URL, FORECAST_URL
from ingestion.models.schemas import WeatherData
from conftest import MOCK_GEOCODING_RESPONSE, MOCK_WEATHER_RESPONSE


def test_weather_extractor_returns_weather_data(httpx_mock: HTTPXMock):
    httpx_mock.add_response(
        url=f"{GEOCODING_URL}?name=Florianopolis&count=1&language=pt&format=json",
        json=MOCK_GEOCODING_RESPONSE,
        method="GET",
    )
    httpx_mock.add_response(
        method="GET",
        json=MOCK_WEATHER_RESPONSE,
    )

    extractor = WeatherExtractor()
    records = extractor.extract(city="Florianopolis")

    assert len(records) == 1
    record = records[0]
    assert isinstance(record, WeatherData)
    assert record.city == "Florianopolis"
    assert record.temperature_celsius == 22.5
    assert record.humidity_percent == 78
    assert record.latitude == -27.5935


def test_weather_extractor_raises_for_unknown_city(httpx_mock: HTTPXMock):
    httpx_mock.add_response(
        method="GET",
        json={"results": []},
    )

    extractor = WeatherExtractor()
    with pytest.raises(ValueError, match="City not found"):
        extractor.extract(city="CidadeInexistente12345")


def test_weather_extractor_raises_on_http_error(httpx_mock: HTTPXMock):
    httpx_mock.add_response(
        method="GET",
        status_code=500,
    )

    extractor = WeatherExtractor()
    with pytest.raises(httpx.HTTPStatusError):
        extractor.extract(city="Florianopolis")
