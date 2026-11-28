"""
Tool 4: Itinerary Planner Tool.
Generates structured, realistic day-by-day itineraries within Pakistan
considering route distance, duration, user interests, budget, and nearby attraction grouping.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from algorithms.heuristic import haversine_km
from services.places_service import PlacesService
from services.routing_service import RoutingService

_places_service = PlacesService()
_routing_service = RoutingService()


def _cluster_attractions_for_days(
    attractions: List[Dict[str, Any]], middle_days: int
) -> List[List[Dict[str, Any]]]:
    """
    Group attractions across sightseeing days by nearest geographic proximity
    so each day visits nearby spots without unrealistic criss-crossing.
    """
    if middle_days <= 0 or not attractions:
        return [[] for _ in range(max(0, middle_days))]

    remaining = list(attractions)
    buckets: List[List[Dict[str, Any]]] = [[] for _ in range(middle_days)]
    per_day_cap = max(1, min(3, (len(remaining) + middle_days - 1) // middle_days))

    for day_idx in range(middle_days):
        if not remaining:
            break
        anchor = remaining.pop(0)
        buckets[day_idx].append(anchor)
        a_lat = float(anchor.get("lat", 0.0))
        a_lon = float(anchor.get("lon", 0.0))

        # Sort remaining by distance to anchor so nearby places are grouped on same day
        remaining.sort(
            key=lambda item: haversine_km(
                a_lat, a_lon, float(item.get("lat", a_lat)), float(item.get("lon", a_lon))
            )
        )
        while remaining and len(buckets[day_idx]) < per_day_cap:
            buckets[day_idx].append(remaining.pop(0))

    return buckets


def build_day_by_day_itinerary(
    origin: str,
    destination: str,
    num_days: int,
    num_travelers: int = 2,
    budget_pkr: float = 50000.0,
    travel_style: str = "Nature",
    interests: Optional[List[str]] = None,
    budget_summary: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Create a balanced day-by-day Pakistan itinerary respecting travel time and budget.
    """
    days = max(1, int(num_days))
    dest_res = _places_service.search_attractions(destination, interests=interests, limit=10)
    if not dest_res.get("found"):
        return {
            "success": False,
            "message": dest_res.get("message", f"Unsupported destination: {destination}"),
            "itinerary_days": [],
        }

    route_res = _routing_service.calculate_graph_route(origin, destination, algorithm="astar")
    route_km = route_res.get("total_distance_km") or 0.0
    route_path = route_res.get("path") or [origin, destination]

    attractions = list(dest_res.get("attractions", []))
    # If budget is tight, prioritize low/zero-entry-fee attractions first
    if budget_summary and budget_summary.get("budget_exceeded"):
        attractions.sort(key=lambda a: float(a.get("est_entry_pkr", 0)))

    est_day_cost = (
        round(float(budget_summary["estimated_total_pkr"]) / days, -1)
        if budget_summary and budget_summary.get("estimated_total_pkr")
        else round(float(budget_pkr) / days, -1)
    )

    itinerary_days: List[Dict[str, Any]] = []
    dest_name = dest_res["destination"]
    dest_lat = dest_res["latitude"]
    dest_lon = dest_res["longitude"]

    if days == 1:
        top_spots = attractions[:2]
        locs = [
            {
                "place_name": spot["name"],
                "category": spot.get("category", "Sightseeing"),
                "latitude": spot.get("lat", dest_lat),
                "longitude": spot.get("lon", dest_lon),
                "time_slot": "Midday" if i == 0 else "Afternoon",
                "notes": f"Approx. {spot.get('duration_hrs', 2.0)} hrs | Est. entry: PKR {spot.get('est_entry_pkr', 0)}",
            }
            for i, spot in enumerate(top_spots)
        ]
        itinerary_days.append(
            {
                "day_number": 1,
                "title": f"Day 1: Express Excursion to {dest_name}",
                "summary": (
                    f"Depart {origin} early via {' -> '.join(route_path)} (~{route_km} km sample distance). "
                    f"Explore key highlights in {dest_name} tailored to {travel_style} travel, then return."
                ),
                "estimated_day_cost_pkr": est_day_cost,
                "locations": locs,
            }
        )
    else:
        # Day 1: Transit + light local evening exploration
        arrival_spot = attractions[0] if attractions else None
        remaining_attractions = attractions[1:] if len(attractions) > 1 else []
        day1_locs = [
            {
                "place_name": f"{origin} -> {dest_name} Transit",
                "category": "Travel",
                "latitude": dest_lat,
                "longitude": dest_lon,
                "time_slot": "Morning - Afternoon",
                "notes": f"Route: {' -> '.join(route_path)} (~{route_km} km sample graph road distance).",
            }
        ]
        if arrival_spot:
            day1_locs.append(
                {
                    "place_name": arrival_spot["name"],
                    "category": arrival_spot.get("category", "Sightseeing"),
                    "latitude": arrival_spot.get("lat", dest_lat),
                    "longitude": arrival_spot.get("lon", dest_lon),
                    "time_slot": "Late Afternoon / Sunset",
                    "notes": f"Relaxed arrival visit (~{arrival_spot.get('duration_hrs', 1.5)} hrs).",
                }
            )
        itinerary_days.append(
            {
                "day_number": 1,
                "title": f"Day 1: Journey from {origin} to {dest_name} & Check-in",
                "summary": (
                    f"Travel from {origin} to {dest_name} along {' -> '.join(route_path)}. "
                    "Check in, rest after the drive, and enjoy a light evening landmark visit."
                ),
                "estimated_day_cost_pkr": est_day_cost,
                "locations": day1_locs,
            }
        )

        # Middle days: clustered sightseeing
        middle_count = max(0, days - 2)
        day_clusters = _cluster_attractions_for_days(remaining_attractions, middle_count)
        slots = ["Morning", "Midday", "Late Afternoon"]

        for m_idx in range(middle_count):
            day_num = m_idx + 2
            cluster = day_clusters[m_idx] if m_idx < len(day_clusters) else []
            locs = []
            for s_idx, spot in enumerate(cluster):
                locs.append(
                    {
                        "place_name": spot["name"],
                        "category": spot.get("category", "Sightseeing"),
                        "latitude": spot.get("lat", dest_lat),
                        "longitude": spot.get("lon", dest_lon),
                        "time_slot": slots[min(s_idx, len(slots) - 1)],
                        "notes": (
                            f"~{spot.get('duration_hrs', 2.0)} hrs | "
                            f"Est. entry PKR {spot.get('est_entry_pkr', 0)}"
                        ),
                    }
                )
            if not locs:
                locs.append(
                    {
                        "place_name": f"{dest_name} Local Bazaar & Leisure Walk",
                        "category": "Culture & Food",
                        "latitude": dest_lat,
                        "longitude": dest_lon,
                        "time_slot": "Morning - Afternoon",
                        "notes": "Flexible pace day for local cuisine, rest, and photography.",
                    }
                )

            spot_names = ", ".join(l["place_name"] for l in locs)
            itinerary_days.append(
                {
                    "day_number": day_num,
                    "title": f"Day {day_num}: Exploring {dest_name} Highlights",
                    "summary": (
                        f"Paced {travel_style.lower()} exploration covering {spot_names} "
                        "grouped by proximity to minimize intra-day transit."
                    ),
                    "estimated_day_cost_pkr": est_day_cost,
                    "locations": locs,
                }
            )

        # Final day: breakfast, souvenir/local food stop, and return to origin
        itinerary_days.append(
            {
                "day_number": days,
                "title": f"Day {days}: Morning Leisure & Return to {origin}",
                "summary": (
                    f"Enjoy breakfast in {dest_name}, pick up local crafts or regional specialties, "
                    f"and depart for {origin} (~{route_km} km return route)."
                ),
                "estimated_day_cost_pkr": est_day_cost,
                "locations": [
                    {
                        "place_name": f"{dest_name} Local Market & Departure",
                        "category": "Culture & Return",
                        "latitude": dest_lat,
                        "longitude": dest_lon,
                        "time_slot": "Morning - Evening",
                        "notes": f"Return journey to {origin} for {num_travelers} traveler(s).",
                    }
                ],
            }
        )

    return {
        "success": True,
        "origin": route_res.get("origin") or origin,
        "destination": dest_name,
        "region": dest_res["region"],
        "num_days": days,
        "travel_style": travel_style,
        "route": route_res,
        "itinerary_days": itinerary_days,
        "message": f"Generated a practical {days}-day itinerary for {dest_name} from {origin}.",
    }
