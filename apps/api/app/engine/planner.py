from dataclasses import dataclass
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


# shortcut: rough placeholder prices per person, replace with real price data when a free source turns up
COST_PER_PERSON = {"food": 25, "sightseeing": 20, "architecture": 5, "nature": 0, "nightlife": 15}
DAILY_EXTRA_PER_PERSON = 20


@dataclass
class Plan:
    days: list
    day_km: list
    total_cost_usd: float
    over_budget: bool
    budget_gap_usd: float
    short_days: list


def build_plan(places, interests, days, pace, budget_usd, travelers):
    stops = pick_stops(places, interests, days, pace)
    grouped = [order_route(day) for day in group_into_days(stops, days)]

    per_person = sum(COST_PER_PERSON[p.category] for p in stops) + DAILY_EXTRA_PER_PERSON * days
    total = per_person * travelers

    return Plan(
        days=grouped,
        day_km=[round(route_km(day), 2) for day in grouped],
        total_cost_usd=total,
        over_budget=total > budget_usd,
        budget_gap_usd=max(0, total - budget_usd),
        short_days=[i + 1 for i, day in enumerate(grouped) if len(day) < STOPS_PER_DAY[pace]],
    )
