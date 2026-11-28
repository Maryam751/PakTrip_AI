"""
Tool 6: Map Tool.
Builds interactive Folium maps centered on Pakistan displaying destinations,
itinerary stops, Dijkstra/A* routes, and optional OSRM road polylines.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import folium

from config import settings


def prepare_map_payload(
    destinations: Optional[List[Dict[str, Any]]] = None,
    route_coords: Optional[List[Dict[str, Any]]] = None,
    itinerary_days: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Prepare a serializable map summary payload for agent tool output."""
    markers = []
    if destinations:
        for d in destinations:
            markers.append(
                {
                    "name": d.get("name"),
                    "lat": d.get("latitude"),
                    "lon": d.get("longitude"),
                    "region": d.get("region"),
                }
            )
    if itinerary_days:
        for day in itinerary_days:
            for loc in day.get("locations", []):
                if loc.get("latitude") is not None and loc.get("longitude") is not None:
                    markers.append(
                        {
                            "name": loc.get("place_name"),
                            "lat": loc.get("latitude"),
                            "lon": loc.get("longitude"),
                            "day": day.get("day_number"),
                        }
                    )
    return {
        "center": settings.PAKISTAN_CENTER,
        "marker_count": len(markers),
        "route_waypoints": [c.get("name") for c in (route_coords or [])],
        "markers": markers[:25],
    }


def build_pakistan_map(
    destinations: List[Dict[str, Any]],
    selected_destination: Optional[str] = None,
    itinerary_days: Optional[List[Dict[str, Any]]] = None,
    route_coords: Optional[List[Dict[str, Any]]] = None,
    zoom_start: int = 5,
) -> folium.Map:
    """
    Create a Folium map centered on Pakistan showing destinations, itinerary attractions,
    and optionally a calculated route polyline.
    """
    center_lat, center_lon = settings.PAKISTAN_CENTER
    if selected_destination:
        for d in destinations:
            if d["name"].lower() == selected_destination.lower():
                center_lat, center_lon = d["latitude"], d["longitude"]
                zoom_start = max(zoom_start, 7)
                break

    fmap = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=zoom_start,
        tiles="OpenStreetMap",
        control_scale=True,
    )

    # Plot all destinations
    for d in destinations:
        is_selected = selected_destination and d["name"].lower() == selected_destination.lower()
        color = "green" if is_selected else "darkblue"
        icon_name = "star" if is_selected else "info-sign"

        popup_html = f"""
        <div style="font-family: Inter, Arial, sans-serif; min-width: 210px;">
            <h4 style="margin:0 0 4px 0; color:#0B1F3A;">{d['name']}</h4>
            <div style="font-size:12px; color:#059669; font-weight:600; margin-bottom:6px;">
                {d['region']} • {d['category']}
            </div>
            <p style="font-size:12px; color:#334155; margin:0 0 6px 0;">{d['description'][:140]}...</p>
            <div style="font-size:11px; color:#64748B;">
                <b>Best Season:</b> {d.get('best_season', 'Apr - Oct')}<br/>
                <b>Elevation:</b> {d.get('elevation_m', 'N/A')} m
            </div>
        </div>
        """
        folium.Marker(
            location=[d["latitude"], d["longitude"]],
            popup=folium.Popup(popup_html, max_width=270),
            tooltip=f"{d['name']} ({d['region']})",
            icon=folium.Icon(color=color, icon=icon_name),
        ).add_to(fmap)

    # Plot itinerary attraction markers if present
    if itinerary_days:
        for day in itinerary_days:
            day_num = day.get("day_number", 1)
            for loc in day.get("locations", []):
                lat = loc.get("latitude")
                lon = loc.get("longitude")
                if lat is None or lon is None:
                    continue
                folium.CircleMarker(
                    location=[lat, lon],
                    radius=7,
                    color="#10B981",
                    fill=True,
                    fill_color="#10B981",
                    fill_opacity=0.85,
                    tooltip=f"Day {day_num}: {loc.get('place_name')}",
                    popup=f"<b>Day {day_num} ({loc.get('time_slot', '')})</b><br/>{loc.get('place_name')}<br/>{loc.get('notes', '')}",
                ).add_to(fmap)

    # Plot route polyline if provided
    if route_coords and len(route_coords) >= 2:
        pts = [[c["lat"], c["lon"]] for c in route_coords]
        folium.PolyLine(
            locations=pts,
            color="#10B981",
            weight=4,
            opacity=0.88,
            tooltip="Planned Route",
        ).add_to(fmap)

    return fmap


def build_route_map(
    graph_nodes: Dict[str, Any],
    dijkstra_path: Optional[List[str]] = None,
    astar_path: Optional[List[str]] = None,
    external_polyline: Optional[List[List[float]]] = None,
    visited_nodes: Optional[List[str]] = None,
) -> folium.Map:
    """
    Build a dedicated Folium map for Route Explorer & Algorithm Comparison.
    Shows graph nodes, optional visited-node highlights, Dijkstra/A* paths,
    and optional OSRM road polyline.
    """
    fmap = folium.Map(
        location=list(settings.PAKISTAN_CENTER),
        zoom_start=6,
        tiles="OpenStreetMap",
        control_scale=True,
    )

    visited_set = set(visited_nodes or [])
    active_nodes = set((dijkstra_path or []) + (astar_path or []))

    # Draw graph nodes
    for node_id, node in graph_nodes.items():
        if node_id in active_nodes:
            color = "#0B1F3A"
            fill_color = "#10B981"
            radius = 7
        elif node_id in visited_set:
            color = "#D97706"
            fill_color = "#F59E0B"
            radius = 5
        else:
            color = "#64748B"
            fill_color = "#CBD5E1"
            radius = 4

        folium.CircleMarker(
            location=[node.lat, node.lon],
            radius=radius,
            color=color,
            fill=True,
            fill_color=fill_color,
            fill_opacity=0.9,
            tooltip=f"{node_id} ({node.region})",
        ).add_to(fmap)

    # Draw Dijkstra path (deep navy dashed)
    if dijkstra_path and len(dijkstra_path) >= 2:
        d_pts = [[graph_nodes[n].lat, graph_nodes[n].lon] for n in dijkstra_path if n in graph_nodes]
        folium.PolyLine(
            locations=d_pts,
            color="#0B1F3A",
            weight=6,
            opacity=0.75,
            dash_array="8 6",
            tooltip="Dijkstra Shortest Path",
        ).add_to(fmap)

    # Draw A* path (emerald solid)
    if astar_path and len(astar_path) >= 2:
        a_pts = [[graph_nodes[n].lat, graph_nodes[n].lon] for n in astar_path if n in graph_nodes]
        folium.PolyLine(
            locations=a_pts,
            color="#10B981",
            weight=4,
            opacity=0.95,
            tooltip="A* Optimal Path",
        ).add_to(fmap)

    # Draw optional OSRM road polyline
    if external_polyline and len(external_polyline) >= 2:
        folium.PolyLine(
            locations=external_polyline,
            color="#2563EB",
            weight=3,
            opacity=0.65,
            tooltip="OSRM Driving Road Geometry",
        ).add_to(fmap)

    # Highlight start and goal pins
    ref_path = astar_path or dijkstra_path or []
    if ref_path:
        start_n = graph_nodes.get(ref_path[0])
        goal_n = graph_nodes.get(ref_path[-1])
        if start_n:
            folium.Marker(
                [start_n.lat, start_n.lon],
                tooltip=f"Start: {start_n.node_id}",
                icon=folium.Icon(color="darkblue", icon="play"),
            ).add_to(fmap)
        if goal_n and goal_n.node_id != (start_n.node_id if start_n else ""):
            folium.Marker(
                [goal_n.lat, goal_n.lon],
                tooltip=f"Destination: {goal_n.node_id}",
                icon=folium.Icon(color="green", icon="flag"),
            ).add_to(fmap)
        if start_n and goal_n:
            fmap.fit_bounds([[start_n.lat, start_n.lon], [goal_n.lat, goal_n.lon]], padding=(40, 40))

    return fmap
