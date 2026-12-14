from typing import Literal

from pydantic import BaseModel, Field


class TripCreate(BaseModel):
    destination: str = Field(min_length=1, max_length=100)
    days: int = Field(ge=1, le=7)
    budget_usd: float = Field(ge=0)
    travelers: int = Field(ge=1, le=10)
    interests: list[str] = Field(min_length=1)
    pace: Literal["relaxed", "balanced", "packed"]
