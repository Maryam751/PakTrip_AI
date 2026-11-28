"""
Tool 5: Route Tool.
Executes Dijkstra's Algorithm or A* Search on the Pakistan RoadGraph,
with optional algorithm comparison and external OSRM lookup.
"""

from __future__ import annotations

from typing import Any, Dict

from services.routing_service import RoutingService

_routing_service = RoutingService()


def find_pakistan_route(
    origin: str,
    destination: str,
    algorithm: str = "astar",
    compare_both: bool = False,
    include_external_osrm: bool = False,
) -> Dict[str, Any]:
    """
    Find a route between two Pakistani locations using Dijkstra or A*.
    Optionally compares both algorithms on the same graph.
    """
    if compare_both:
        comp = _routing_service.compare_route_algorithms(origin, destination)
        primary = _routing_service.calculate_graph_route(origin, destination, algorithm=algorithm)
        primary["comparison"] = {
            "metrics": comp["metrics"],
            "observation": comp["observation"],
            "technical_note": comp["technical_note"],
        }
        result = primary
    else:
        result = _routing_service.calculate_graph_route(origin, destination, algorithm=algorithm)

    if include_external_osrm and result.get("found"):
        result["external_route"] = _routing_service.fetch_external_driving_route(origin, destination)

    return result
