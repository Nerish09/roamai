from math import asin, ceil, cos, radians, sin, sqrt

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


def _distance(a, b):
    return haversine_km(a.lat, a.lon, b.lat, b.lon)


def group_into_days(places, days):
    remaining = list(places)
    result = []
    for day in range(days):
        if not remaining:
            result.append([])
            continue
        size = ceil(len(remaining) / (days - day))
        mid_lat = sum(p.lat for p in remaining) / len(remaining)
        mid_lon = sum(p.lon for p in remaining) / len(remaining)
        seed = max(remaining, key=lambda p: haversine_km(p.lat, p.lon, mid_lat, mid_lon))
        group = sorted(remaining, key=lambda p: _distance(seed, p))[:size]
        result.append(group)
        taken = {id(p) for p in group}
        remaining = [p for p in remaining if id(p) not in taken]
    return result


def order_route(stops):
    if not stops:
        return []
    route = [stops[0]]
    left = list(stops[1:])
    while left:
        nearest = min(left, key=lambda p: _distance(route[-1], p))
        route.append(nearest)
        left.remove(nearest)
    return route


def route_km(stops):
    return sum(_distance(a, b) for a, b in zip(stops, stops[1:]))
