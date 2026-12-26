from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


Interest = Literal["food", "sightseeing", "architecture", "nature", "nightlife"]


class TripCreate(BaseModel):
    model_config = {"str_strip_whitespace": True}

    destination: str = Field(min_length=1, max_length=100)
    days: int = Field(ge=1, le=7)
    budget_usd: float = Field(ge=0)
    travelers: int = Field(ge=1, le=10)
    interests: list[Interest] = Field(min_length=1, max_length=5)
    pace: Literal["relaxed", "balanced", "packed"]


class StopOut(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    day: int
    position: int
    name: str
    category: str
    lat: float
    lon: float
    est_cost_usd: float
    description: str | None


class TripOut(TripCreate):
    model_config = {"from_attributes": True}

    id: int
    created_at: datetime
    stops: list[StopOut]


class DayWeatherOut(BaseModel):
    model_config = {"from_attributes": True}

    date: str
    temp_max_f: float
    rain_chance: int
    rain_warning: bool


class GenerateOut(BaseModel):
    trip: TripOut
    total_cost_usd: float
    over_budget: bool
    budget_gap_usd: float
    short_days: list[int]
    day_km: list[float]
    weather: list[DayWeatherOut] | None
