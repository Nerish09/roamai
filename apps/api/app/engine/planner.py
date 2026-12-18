from math import asin, cos, radians, sin, sqrt

EARTH_RADIUS_KM = 6371


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(a))


STOPS_PER_DAY = {"relaxed": 3, "balanced": 4, "packed": 6}


def pick_stops(places, interests, days, pace):
    target = days * STOPS_PER_DAY[pace]
    queues = {interest: [p for p in places if p.category == interest] for interest in interests}
    picked = []
    while len(picked) < target and any(queues.values()):
        for interest in interests:
            if queues[interest] and len(picked) < target:
                picked.append(queues[interest].pop(0))
    return picked
