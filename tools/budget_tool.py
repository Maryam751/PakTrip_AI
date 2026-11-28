"""
Tool 2: Budget Calculator Tool.
Estimates Pakistani domestic travel expenses across Transportation, Accommodation,
Food, Activities, and Other contingency costs. Clearly labels estimates as sample rates.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

from services.places_service import PlacesService
from services.routing_service import RoutingService

_places_service = PlacesService()
_routing_service = RoutingService()

# Approximate sample rates in PKR (clearly labeled as estimates, not live prices)
ACCOMMODATION_RATES_PER_ROOM_NIGHT_PKR = {
    "Budget / Guesthouse": 3500,
    "Mid-Range Hotel": 7500,
    "Luxury Resort": 18000,
    "Camping / Glamping": 4500,
}

TRANSPORT_COST_PER_KM_PKR = {
    "Public Bus / Daewoo": 6.5,       # per person per km (round trip handled below)
    "Shared Coaster / Van": 9.0,      # per person per km
    "Private Car / Coach": 28.0,      # per vehicle per km
    "4x4 Jeep (Mountain)": 38.0,      # per vehicle per km
    "Domestic Flight + Local": 45.0,  # blended estimate
}

FOOD_DAILY_PER_PERSON_PKR = {
    "Budget": 1200,
    "Luxury": 4200,
    "Default": 2000,
}


def calculate_trip_budget(
    origin: str,
    destination: str,
    num_days: int,
    num_travelers: int,
    budget_pkr: float,
    travel_style: str = "Nature",
    accommodation_pref: str = "Mid-Range Hotel",
    transport_pref: str = "Private Car / Coach",
    attractions: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Calculate estimated travel expenses in PKR and compare against the user's budget.
    """
    days = max(1, int(num_days))
    travelers = max(1, int(num_travelers))
    user_budget = max(0.0, float(budget_pkr))
    nights = max(1, days - 1) if days > 1 else 1

    # 1. Estimate distance using our Pakistan RoadGraph
    route = _routing_service.calculate_graph_route(origin, destination, algorithm="astar")
    one_way_km = float(route["total_distance_km"]) if route.get("found") and route.get("total_distance_km") else 320.0
    round_trip_km = one_way_km * 2.0

    # 2. Transportation calculation
    t_pref = transport_pref if transport_pref in TRANSPORT_COST_PER_KM_PKR else "Private Car / Coach"
    rate = TRANSPORT_COST_PER_KM_PKR[t_pref]

    if t_pref in ("Public Bus / Daewoo", "Shared Coaster / Van"):
        intercity_transport = round_trip_km * rate * travelers
    elif t_pref == "Domestic Flight + Local":
        # Sample round-trip domestic airfare per traveler + local transfers
        intercity_transport = (34000 * travelers) + (one_way_km * 8.0)
    else:
        vehicles = math.ceil(travelers / 4)
        intercity_transport = round_trip_km * rate * vehicles

    # Local sightseeing transport inside destination
    local_transport = days * 1800 * math.ceil(travelers / 4)
    if travel_style == "Budget":
        local_transport *= 0.65
    elif travel_style == "Luxury":
        local_transport *= 1.5

    transportation_cost = round(intercity_transport + local_transport, -1)

    # 3. Accommodation calculation
    acc_pref = accommodation_pref if accommodation_pref in ACCOMMODATION_RATES_PER_ROOM_NIGHT_PKR else "Mid-Range Hotel"
    room_rate = ACCOMMODATION_RATES_PER_ROOM_NIGHT_PKR[acc_pref]
    if travel_style == "Budget" and acc_pref == "Mid-Range Hotel":
        room_rate = 5000
    elif travel_style == "Luxury" and acc_pref != "Luxury Resort":
        room_rate = max(room_rate, 14000)

    rooms_needed = math.ceil(travelers / 2)
    accommodation_cost = round(rooms_needed * nights * room_rate, -1)

    # 4. Food calculation
    if travel_style == "Budget":
        daily_food = FOOD_DAILY_PER_PERSON_PKR["Budget"]
    elif travel_style == "Luxury":
        daily_food = FOOD_DAILY_PER_PERSON_PKR["Luxury"]
    else:
        daily_food = FOOD_DAILY_PER_PERSON_PKR["Default"]
    food_cost = round(daily_food * days * travelers, -1)

    # 5. Activities & entry tickets
    dest_data = _places_service.get_destination(destination)
    attr_list = attractions if attractions is not None else (dest_data.get("attractions", []) if dest_data else [])
    entry_sum_per_person = sum(float(a.get("est_entry_pkr", 0)) for a in attr_list[:6])
    activity_buffer = 800 * days
    if travel_style == "Adventure":
        activity_buffer = 1800 * days
    elif travel_style == "Luxury":
        activity_buffer = 2500 * days
    activities_cost = round((entry_sum_per_person + activity_buffer) * travelers, -1)

    # 6. Other / contingency expenses (~8% of subtotal)
    subtotal = transportation_cost + accommodation_cost + food_cost + activities_cost
    other_cost = round(subtotal * 0.08, -1)

    total_estimated = round(subtotal + other_cost, -1)
    per_person = round(total_estimated / travelers, -1)
    remaining = round(user_budget - total_estimated, -1)
    exceeded = total_estimated > user_budget

    suggestions: List[str] = []
    if exceeded:
        deficit = abs(remaining)
        suggestions.append(
            f"Estimated total (PKR {total_estimated:,.0f}) exceeds your budget (PKR {user_budget:,.0f}) "
            f"by PKR {deficit:,.0f}."
        )
        if t_pref in ("Private Car / Coach", "4x4 Jeep (Mountain)", "Domestic Flight + Local"):
            suggestions.append("Switch intercity travel to Public Bus / Daewoo or Shared Coaster to lower transport costs.")
        if acc_pref in ("Luxury Resort", "Mid-Range Hotel"):
            suggestions.append("Consider Budget / Guesthouse stays or shared triple rooms to reduce lodging expenses.")
        if days > 2:
            suggestions.append(f"Shortening the trip from {days} to {days - 1} days can save ~PKR {total_estimated / days:,.0f}.")
        suggestions.append("Focus on free scenic viewpoints and natural trails instead of paid adventure parks.")
    else:
        suggestions.append(
            f"Your trip fits comfortably within budget with an estimated buffer of PKR {remaining:,.0f}."
        )

    return {
        "origin": origin,
        "destination": destination,
        "num_days": days,
        "num_nights": nights,
        "num_travelers": travelers,
        "user_budget_pkr": user_budget,
        "estimated_one_way_km": one_way_km,
        "breakdown": {
            "Transportation": transportation_cost,
            "Accommodation": accommodation_cost,
            "Food": food_cost,
            "Activities": activities_cost,
            "Other": other_cost,
        },
        "estimated_total_pkr": total_estimated,
        "per_person_pkr": per_person,
        "budget_remaining_pkr": remaining,
        "budget_exceeded": exceeded,
        "exceeded_by_pkr": abs(remaining) if exceeded else 0.0,
        "cost_saving_suggestions": suggestions,
        "price_disclaimer": (
            "Estimated sample expenses in PKR based on representative travel tiers and sample "
            "graph distances; not live hotel, fuel, or ticket quotes."
        ),
    }
