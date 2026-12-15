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
