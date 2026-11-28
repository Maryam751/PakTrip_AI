"""
Routing Service for PakTrip AI.
Combines local Pakistan RoadGraph algorithms (Dijkstra & A*) with optional
external routing APIs (OSRM public router or Google Maps Routes API).
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import requests

from algorithms.astar import astar_shortest_path
from algorithms.comparison import compare_algorithms
from algorithms.dijkstra import dijkstra_shortest_path
from algorithms.graph import RoadGraph
from config import settings


class RoutingService:
    """Handles shortest-path computation and optional real-road polyline lookup."""

    def __init__(self, graph: Optional[RoadGraph] = None):
        self.graph = graph or RoadGraph.from_json()

    def list_locations(self) -> List[str]:
        """Return all available city/destination nodes in the road graph."""
        return self.graph.list_nodes()

    def calculate_graph_route(
        self, origin: str, destination: str, algorithm: str = "astar"
    ) -> Dict[str, Any]:
        """
        Calculate route on the Pakistan RoadGraph using Dijkstra or A*.
        Clearly labels distances as sample graph distances.
        """
        algo = (algorithm or "astar").strip().lower()
        if algo in ("dijkstra", "d"):
            result = dijkstra_shortest_path(self.graph, origin, destination)
        else:
            result = astar_shortest_path(self.graph, origin, destination)

        coords = []
        for node_name in result.path:
            node = self.graph.nodes.get(node_name)
            if node:
                coords.append({"name": node.node_id, "lat": node.lat, "lon": node.lon})

        return {
            "found": result.found,
            "algorithm": result.algorithm,
            "origin": result.start,
            "destination": result.goal,
            "path": result.path,
            "coordinates": coords,
            "total_distance_km": result.total_distance_km,
            "nodes_visited": result.nodes_visited,
            "nodes_expanded": result.nodes_expanded,
            "execution_time_ms": result.execution_time_ms,
            "visited_order": result.visited_order,
            "segment_details": result.segment_details,
            "distance_source": "Sample Pakistan Road-Network Graph (Approximate km)",
            "message": result.message,
        }

    def compare_route_algorithms(self, origin: str, destination: str) -> Dict[str, Any]:
        """Run Dijkstra and A* on the exact same graph and return comparison metrics."""
        return compare_algorithms(self.graph, origin, destination)

    def fetch_external_driving_route(
        self, origin: str, destination: str, provider: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Optional live driving distance/duration lookup using OSRM or Google Routes API.
        Falls back gracefully with an informative status if unavailable.
        """
        orig_id = self.graph.resolve_node_name(origin)
        dest_id = self.graph.resolve_node_name(destination)
        if not orig_id or not dest_id:
            return {
                "available": False,
                "source": "None",
                "message": "Origin or destination not found in Pakistan graph nodes.",
            }

        u = self.graph.nodes[orig_id]
        v = self.graph.nodes[dest_id]
        chosen = (provider or settings.ROUTING_PROVIDER).lower()

        if chosen == "google_routes" and settings.has_google_maps_key():
            return self._fetch_google_routes(u.lat, u.lon, v.lat, v.lon)

        # Default external lookup: OSRM public driving service
        return self._fetch_osrm(u.lat, u.lon, v.lat, v.lon)

    def _fetch_osrm(
        self, lat1: float, lon1: float, lat2: float, lon2: float
    ) -> Dict[str, Any]:
        try:
            url = f"https://router.project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}"
            params = {"overview": "simplified", "geometries": "geojson"}
            resp = requests.get(url, params=params, timeout=6)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") != "Ok" or not data.get("routes"):
                return {
                    "available": False,
                    "source": "OSRM API",
                    "message": data.get("message", "No route returned by OSRM."),
                }
            route = data["routes"][0]
            dist_km = round(route["distance"] / 1000.0, 1)
            dur_hrs = round(route["duration"] / 3600.0, 1)
            # GeoJSON coordinates are [lon, lat]; convert to [lat, lon] for Folium
            polyline = [[c[1], c[0]] for c in route["geometry"]["coordinates"]]
            return {
                "available": True,
                "source": "OSRM OpenStreetMap Routing API",
                "distance_km": dist_km,
                "duration_hours": dur_hrs,
                "polyline": polyline,
                "message": f"OSRM driving estimate: {dist_km} km (~{dur_hrs} hrs).",
            }
        except Exception as exc:
            return {
                "available": False,
                "source": "OSRM API (Unavailable)",
                "message": f"OSRM lookup failed: {exc}",
            }

    def _fetch_google_routes(
        self, lat1: float, lon1: float, lat2: float, lon2: float
    ) -> Dict[str, Any]:
        try:
            url = "https://routes.googleapis.com/directions/v2:computeRoutes"
            headers = {
                "Content-Type": "application/json",
                "X-Goog-Api-Key": settings.GOOGLE_MAPS_API_KEY,
                "X-Goog-FieldMask": "routes.duration,routes.distanceMeters",
            }
            body = {
                "origin": {"location": {"latLng": {"latitude": lat1, "longitude": lon1}}},
                "destination": {"location": {"latLng": {"latitude": lat2, "longitude": lon2}}},
                "travelMode": "DRIVE",
            }
            resp = requests.post(url, json=body, headers=headers, timeout=6)
            resp.raise_for_status()
            routes = resp.json().get("routes", [])
            if not routes:
                return {"available": False, "source": "Google Routes API", "message": "No route returned."}
            r = routes[0]
            dist_km = round(r.get("distanceMeters", 0) / 1000.0, 1)
            dur_sec = int(str(r.get("duration", "0s")).rstrip("s"))
            dur_hrs = round(dur_sec / 3600.0, 1)
            return {
                "available": True,
                "source": "Google Maps Routes API",
                "distance_km": dist_km,
                "duration_hours": dur_hrs,
                "polyline": [],
                "message": f"Google Routes estimate: {dist_km} km (~{dur_hrs} hrs).",
            }
        except Exception as exc:
            return {
                "available": False,
                "source": "Google Routes API (Unavailable)",
                "message": f"Google Routes lookup failed: {exc}",
            }
