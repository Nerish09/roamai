import pytest

from app.engine.planner import haversine_km

WILLIS = (41.8789, -87.6359)
NAVY_PIER = (41.8917, -87.6086)


def test_haversine_known_distance():
    assert haversine_km(*WILLIS, *NAVY_PIER) == pytest.approx(2.65, abs=0.1)


def test_haversine_same_point_is_zero():
    assert haversine_km(*WILLIS, *WILLIS) == 0


from app.engine.places import Place
from app.engine.planner import STOPS_PER_DAY, pick_stops


def make(name, category, lat=41.88, lon=-87.63):
    return Place(name, category, lat, lon)


def test_stops_per_day_by_pace():
    assert STOPS_PER_DAY == {"relaxed": 3, "balanced": 4, "packed": 6}


def test_pick_stops_takes_turns_across_interests():
    places = [make(f"Food {i}", "food") for i in range(10)] + [make("Water Tower", "architecture")]
    picked = pick_stops(places, ["food", "architecture"], days=1, pace="relaxed")
    assert [p.category for p in picked] == ["food", "architecture", "food"]


def test_pick_stops_returns_all_when_not_enough():
    places = [make("Only One", "food")]
    picked = pick_stops(places, ["food"], days=2, pace="packed")
    assert len(picked) == 1


from app.engine.planner import group_into_days


def test_group_keeps_nearby_places_together():
    north = [make(f"N{i}", "food", 41.95 + i * 0.001, -87.65) for i in range(4)]
    south = [make(f"S{i}", "food", 41.80 + i * 0.001, -87.60) for i in range(4)]
    days = group_into_days(north + south, days=2)
    groups = sorted(sorted(p.name[0] for p in day) for day in days)
    assert groups == [["N", "N", "N", "N"], ["S", "S", "S", "S"]]


def test_group_balances_day_sizes():
    places = [make(f"P{i}", "food", 41.88 + i * 0.01, -87.63) for i in range(7)]
    sizes = sorted(len(day) for day in group_into_days(places, days=3))
    assert sizes == [2, 2, 3]


def test_group_with_fewer_places_than_days():
    days = group_into_days([make("Only", "food")], days=3)
    assert len(days) == 3
    assert sum(len(d) for d in days) == 1


from app.engine.planner import order_route, route_km


def test_order_route_walks_to_nearest_each_time():
    a = make("A", "food", 41.880, -87.63)
    b = make("B", "food", 41.890, -87.63)
    c = make("C", "food", 41.900, -87.63)
    d = make("D", "food", 41.910, -87.63)
    assert [p.name for p in order_route([a, c, d, b])] == ["A", "B", "C", "D"]


def test_route_km_adds_up_each_leg():
    a = make("A", "food", 41.88, -87.63)
    b = make("B", "food", 41.89, -87.63)
    assert route_km([a, b, a]) == pytest.approx(2 * haversine_km(41.88, -87.63, 41.89, -87.63))


def test_order_route_handles_empty_and_single():
    assert order_route([]) == []
    one = make("Solo", "food")
    assert order_route([one]) == [one]


from app.engine.planner import COST_PER_PERSON, DAILY_EXTRA_PER_PERSON, build_plan


def test_build_plan_costs_and_budget_flags():
    places = [make("Cafe", "food"), make("Park", "nature")]
    plan = build_plan(places, ["food", "nature"], days=1, pace="relaxed", budget_usd=10, travelers=2)
    expected = 2 * (COST_PER_PERSON["food"] + COST_PER_PERSON["nature"] + DAILY_EXTRA_PER_PERSON)
    assert plan.total_cost_usd == expected
    assert plan.over_budget is True
    assert plan.budget_gap_usd == expected - 10


def test_build_plan_marks_short_days():
    places = [make("Only", "food")]
    plan = build_plan(places, ["food"], days=2, pace="relaxed", budget_usd=1000, travelers=1)
    assert plan.short_days == [1, 2]
    assert plan.over_budget is False
    assert plan.budget_gap_usd == 0


def test_build_plan_end_to_end_shape():
    north = [make(f"N{i}", "food", 41.95 + i * 0.002, -87.65) for i in range(4)]
    south = [make(f"S{i}", "architecture", 41.80 + i * 0.002, -87.60) for i in range(4)]
    plan = build_plan(north + south, ["food", "architecture"], days=2, pace="balanced", budget_usd=2000, travelers=2)
    assert [len(day) for day in plan.days] == [4, 4]
    assert len(plan.day_km) == 2
    assert plan.short_days == []
