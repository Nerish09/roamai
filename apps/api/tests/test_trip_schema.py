import pytest
from pydantic import ValidationError

from app.schemas.trip import TripCreate

VALID = {
    "destination": "Chicago",
    "days": 3,
    "budget_usd": 500,
    "travelers": 2,
    "interests": ["food", "architecture"],
    "pace": "balanced",
}


def test_valid_trip_passes():
    trip = TripCreate(**VALID)
    assert trip.destination == "Chicago"
    assert trip.pace == "balanced"


def test_days_over_7_rejected():
    with pytest.raises(ValidationError):
        TripCreate(**{**VALID, "days": 8})


def test_bad_pace_rejected():
    with pytest.raises(ValidationError):
        TripCreate(**{**VALID, "pace": "super fast"})


def test_negative_budget_rejected():
    with pytest.raises(ValidationError):
        TripCreate(**{**VALID, "budget_usd": -10})


def test_blank_destination_rejected():
    with pytest.raises(ValidationError):
        TripCreate(**{**VALID, "destination": "   "})


def test_unknown_interest_rejected():
    with pytest.raises(ValidationError):
        TripCreate(**{**VALID, "interests": ["pizza"]})


def test_schema_interests_match_engine():
    from typing import get_args

    from app.engine.places import INTERESTS
    from app.schemas.trip import Interest

    assert set(get_args(Interest)) == set(INTERESTS)
