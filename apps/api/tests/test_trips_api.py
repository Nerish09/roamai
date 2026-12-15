VALID = {
    "destination": "Chicago",
    "days": 3,
    "budget_usd": 500,
    "travelers": 2,
    "interests": ["food", "architecture"],
    "pace": "balanced",
}


def test_create_trip_returns_201_with_id(client):
    response = client.post("/trips", json=VALID)
    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["destination"] == "Chicago"
    assert body["stops"] == []


def test_create_trip_invalid_returns_422(client):
    response = client.post("/trips", json={**VALID, "days": 8})
    assert response.status_code == 422


def test_get_trip_returns_trip_with_ordered_stops(client, db):
    from app.models.trip import Stop, Trip

    trip = Trip(**VALID)
    trip.stops = [
        Stop(day=2, position=1, name="Navy Pier", category="landmark", lat=41.89, lon=-87.60),
        Stop(day=1, position=2, name="The Bean", category="landmark", lat=41.88, lon=-87.62),
        Stop(day=1, position=1, name="Willis Tower", category="landmark", lat=41.88, lon=-87.64),
    ]
    db.add(trip)
    db.commit()

    response = client.get(f"/trips/{trip.id}")
    assert response.status_code == 200
    names = [s["name"] for s in response.json()["stops"]]
    assert names == ["Willis Tower", "The Bean", "Navy Pier"]


def test_get_missing_trip_returns_404(client):
    response = client.get("/trips/9999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Trip not found"}
