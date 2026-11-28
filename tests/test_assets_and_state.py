"""Pytest suite verifying all local SVG assets are valid XML and Route Explorer state persists across modes."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

from config import settings
from services.places_service import PlacesService
from services.routing_service import RoutingService
from ui.components import svg_data_uri
from ui.pages import POPULAR_HOME_DESTINATIONS, compute_route_explorer_state


def test_all_svg_assets_are_present_and_valid_xml():
    svg_files = sorted(settings.ASSETS_DIR.glob("*.svg"))
    assert len(svg_files) == 24

    for svg_path in svg_files:
        content = svg_path.read_text(encoding="utf-8")
        root = ET.fromstring(content)
        assert root.tag.endswith("svg")
        uri = svg_data_uri(svg_path.name)
        assert uri.startswith("data:image/svg+xml;base64,")

    destinations = json.loads(settings.DESTINATIONS_FILE.read_text(encoding="utf-8"))["destinations"]
    for dest in destinations:
        img_name = dest["image"]
        assert (Path(settings.ASSETS_DIR) / img_name).exists(), f"Missing SVG for {dest['name']}"


def test_route_explorer_state_all_modes():
    routing = RoutingService()

    for mode in ("Compare Both", "Dijkstra's Algorithm", "A* Search"):
        state = compute_route_explorer_state(
            routing_service=routing,
            origin="Lahore",
            destination="Hunza",
            mode=mode,
            use_osrm=False,
        )
        assert state["origin"] == "Lahore"
        assert state["destination"] == "Hunza"
        assert state["mode"] == mode
        if mode == "Compare Both":
            assert state["comparison"]["dijkstra"].found is True
            assert state["comparison"]["astar"].found is True
        else:
            assert state["single_result"]["found"] is True
            assert len(state["single_result"]["path"]) >= 2


def test_route_explorer_state_handles_invalid_route():
    routing = RoutingService()
    state = compute_route_explorer_state(
        routing_service=routing,
        origin="Lahore",
        destination="NonExistentPlace",
        mode="A* Search",
        use_osrm=False,
    )
    assert state["single_result"]["found"] is False
    assert "not found" in state["single_result"]["message"].lower()


def test_gujranwala_fully_integrated():
    places = PlacesService()
    dest = places.get_destination("Gujranwala")
    assert dest is not None
    assert dest["region"] == "Punjab"
    assert dest["image"] == "gujranwala.svg"
    assert len(dest["attractions"]) >= 3
    assert "Gujranwala" in POPULAR_HOME_DESTINATIONS

    routing = RoutingService()
    assert routing.graph.has_node("Gujranwala")
    comp = routing.compare_route_algorithms("Gujranwala", "Hunza")
    assert comp["dijkstra"].found is True
    assert comp["astar"].found is True
    assert comp["dijkstra"].total_distance_km == comp["astar"].total_distance_km
