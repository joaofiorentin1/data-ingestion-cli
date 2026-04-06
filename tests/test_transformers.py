from datetime import datetime
from ingestion.models.schemas import WeatherData, IBGEPopulation, IngestionResult


def test_weather_data_model_validates_correctly():
    record = WeatherData(
        city="Florianopolis",
        latitude=-27.5935,
        longitude=-48.5585,
        temperature_celsius=22.5,
        humidity_percent=78.0,
        wind_speed_kmh=15.2,
    )
    assert record.city == "Florianopolis"
    assert record.temperature_celsius == 22.5
    assert record.collected_at is not None


def test_ibge_population_model_validates_correctly():
    record = IBGEPopulation(
        municipality_id="4205407",
        municipality_name="Florianópolis",
        state_code="SC",
        population=516_524,
        year=2022,
    )
    assert record.municipality_id == "4205407"
    assert record.population == 516_524
    assert record.year == 2022


def test_ingestion_result_duration():
    start = datetime(2024, 1, 1, 10, 0, 0)
    end = datetime(2024, 1, 1, 10, 0, 30)
    result = IngestionResult(
        source="weather",
        records_extracted=5,
        records_loaded=5,
        started_at=start,
        finished_at=end,
        status="success",
    )
    assert result.duration_seconds == 30.0
    assert result.status == "success"
    assert result.error is None
