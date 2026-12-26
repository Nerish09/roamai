import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.engine.geocode import geocode
from app.engine.places import fetch_places
from app.engine.places_cache import places_with_cache
from app.engine.planner import COST_PER_PERSON, build_plan
from app.engine.weather import get_forecast
from app.http import get_http_client
from app.models.trip import Stop, Trip
from app.schemas.trip import GenerateOut, TripCreate, TripOut

router = APIRouter(prefix="/trips", tags=["trips"])


@router.post("", response_model=TripOut, status_code=201)
def create_trip(payload: TripCreate, db: Session = Depends(get_db)):
    trip = Trip(**payload.model_dump())
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip


@router.get("/{trip_id}", response_model=TripOut)
def get_trip(trip_id: int, db: Session = Depends(get_db)):
    trip = db.get(Trip, trip_id)
    if trip is None:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip


@router.post("/{trip_id}/generate", response_model=GenerateOut)
def generate_trip(
    trip_id: int, db: Session = Depends(get_db), client: httpx.Client = Depends(get_http_client)
):
    trip = db.get(Trip, trip_id)
    if trip is None:
        raise HTTPException(status_code=404, detail="Trip not found")

    lat, lon = geocode(trip.destination, client)
    places = places_with_cache(
        db, lat, lon, trip.interests, lambda la, lo, ints: fetch_places(la, lo, ints, client)
    )
    plan = build_plan(places, trip.interests, trip.days, trip.pace, trip.budget_usd, trip.travelers)

    # assigning a new list replaces the old stops, delete-orphan removes them from the database
    trip.stops = [
        Stop(
            day=day_no + 1, position=pos + 1, name=p.name, category=p.category, lat=p.lat, lon=p.lon,
            est_cost_usd=COST_PER_PERSON[p.category] * trip.travelers,
        )
        for day_no, day in enumerate(plan.days)
        for pos, p in enumerate(day)
    ]
    db.commit()
    db.refresh(trip)

    return GenerateOut.model_validate(
        {
            "trip": trip,
            "total_cost_usd": plan.total_cost_usd,
            "over_budget": plan.over_budget,
            "budget_gap_usd": plan.budget_gap_usd,
            "short_days": plan.short_days,
            "day_km": plan.day_km,
            "weather": get_forecast(lat, lon, trip.days, client),
        },
        from_attributes=True,
    )
