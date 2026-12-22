"""
PostgreSQL Loader using SQLAlchemy.
"""
from datetime import datetime
from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from ingestion.config import settings
from ingestion.models.schemas import IBGEPopulation, IngestionResult, WeatherData

CREATE_WEATHER_TABLE = """
CREATE TABLE IF NOT EXISTS weather_data (
    id                  SERIAL PRIMARY KEY,
    city                VARCHAR(100) NOT NULL,
    latitude            DOUBLE PRECISION,
    longitude           DOUBLE PRECISION,
    temperature_celsius DOUBLE PRECISION,
    humidity_percent    DOUBLE PRECISION,
    wind_speed_kmh      DOUBLE PRECISION,
    precipitation_mm    DOUBLE PRECISION,
    weather_code        INTEGER,
    collected_at        TIMESTAMP DEFAULT NOW()
);
"""

CREATE_IBGE_TABLE = """
CREATE TABLE IF NOT EXISTS ibge_population (
    id                  SERIAL PRIMARY KEY,
    municipality_id     VARCHAR(20) NOT NULL,
    municipality_name   VARCHAR(200),
    state_code          VARCHAR(5),
    population          INTEGER,
    year                INTEGER,
    collected_at        TIMESTAMP DEFAULT NOW(),
    UNIQUE (municipality_id, year)
);
"""


class PostgresLoader:
    def __init__(self, database_url: str | None = None):
        url = database_url or settings.database_url
        self._engine = create_engine(url)
        self._ensure_tables()

    def _ensure_tables(self) -> None:
        with self._engine.connect() as conn:
            conn.execute(text(CREATE_WEATHER_TABLE))
            conn.execute(text(CREATE_IBGE_TABLE))
            conn.commit()

    def load_weather(self, records: list[WeatherData]) -> int:
        if not records:
            return 0
        with Session(self._engine) as session:
            for r in records:
                session.execute(
                    text("""
                        INSERT INTO weather_data
                            (city, latitude, longitude, temperature_celsius,
                             humidity_percent, wind_speed_kmh, precipitation_mm,
                             weather_code, collected_at)
                        VALUES (:city, :lat, :lon, :temp, :humidity, :wind, :precip, :code, :ts)
                    """),
                    {
                        "city": r.city, "lat": r.latitude, "lon": r.longitude,
                        "temp": r.temperature_celsius, "humidity": r.humidity_percent,
                        "wind": r.wind_speed_kmh, "precip": r.precipitation_mm,
                        "code": r.weather_code, "ts": r.collected_at,
                    },
                )
            session.commit()
        return len(records)

    def load_ibge(self, records: list[IBGEPopulation]) -> int:
        if not records:
            return 0
        loaded = 0
        with Session(self._engine) as session:
            for r in records:
                result = session.execute(
                    text("""
                        INSERT INTO ibge_population
                            (municipality_id, municipality_name, state_code, population, year, collected_at)
                        VALUES (:muni_id, :muni_name, :state, :pop, :year, :ts)
                        ON CONFLICT (municipality_id, year) DO UPDATE SET
                            population = EXCLUDED.population,
                            collected_at = EXCLUDED.collected_at
                    """),
                    {
                        "muni_id": r.municipality_id, "muni_name": r.municipality_name,
                        "state": r.state_code, "pop": r.population,
                        "year": r.year, "ts": r.collected_at,
                    },
                )
                loaded += result.rowcount
            session.commit()
        return loaded
