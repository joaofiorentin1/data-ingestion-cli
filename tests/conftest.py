import pytest


MOCK_GEOCODING_RESPONSE = {
    "results": [
        {
            "id": 3463237,
            "name": "Florianopolis",
            "latitude": -27.5935,
            "longitude": -48.55854,
            "country_code": "BR",
        }
    ]
}

MOCK_WEATHER_RESPONSE = {
    "latitude": -27.5935,
    "longitude": -48.55854,
    "current": {
        "temperature_2m": 22.5,
        "relative_humidity_2m": 78,
        "wind_speed_10m": 15.2,
        "precipitation": 0.0,
        "weather_code": 1,
    },
}
