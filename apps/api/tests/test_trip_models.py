from app.models.trip import Stop, Trip


def test_trip_with_stops_saves_and_loads(db):
    trip = Trip(
        destination="Chicago", days=2, budget_usd=500, travelers=2,
        interests=["food"], pace="relaxed",
    )
    trip.stops = [
        Stop(day=2, position=1, name="Art Institute", category="museum", lat=41.88, lon=-87.62),
        Stop(day=1, position=1, name="Millennium Park", category="park", lat=41.88, lon=-87.62),
    ]
    db.add(trip)
    db.commit()

    loaded = db.get(Trip, trip.id)
    assert loaded.interests == ["food"]
    assert [s.name for s in loaded.stops] == ["Millennium Park", "Art Institute"]
    assert loaded.stops[0].trip_id == trip.id
