from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class WeatherData(BaseModel):
    city: str
    latitude: float
    longitude: float
    temperature_celsius: float
    humidity_percent: Optional[float] = None
    wind_speed_kmh: Optional[float] = None
    precipitation_mm: Optional[float] = None
    weather_code: Optional[int] = None
    collected_at: datetime = Field(default_factory=datetime.utcnow)


class IBGEPopulation(BaseModel):
    municipality_id: str
    municipality_name: str
    state_code: str
    population: int
    year: int
    collected_at: datetime = Field(default_factory=datetime.utcnow)


class IngestionResult(BaseModel):
    source: str
    records_extracted: int
    records_loaded: int
    started_at: datetime
    finished_at: datetime
    status: str
    error: Optional[str] = None

    @property
    def duration_seconds(self) -> float:
        return (self.finished_at - self.started_at).total_seconds()
