"""Pytest suite for A* Search, Haversine heuristic, and algorithm comparison."""

from algorithms.astar import astar_shortest_path
from algorithms.comparison import compare_algorithms
from algorithms.dijkstra import dijkstra_shortest_path
from algorithms.graph import RoadGraph
from algorithms.heuristic import haversine_km


def _build_admissible_geo_graph() -> RoadGraph:
    """
    Build a geographic test graph where edge weights >= Haversine distance
    so Haversine h(n) is strictly admissible and A* matches Dijkstra optimality.
    """
    g = RoadGraph()
    pts = {
        "Islamabad": (33.6844, 73.0479),
        "Murree": (33.9070, 73.3943),
        "Abbottabad": (34.1688, 73.2215),
        "Mansehra": (34.3313, 73.1980),
        "Muzaffarabad": (34.3700, 73.4711),
        "Naran": (34.9093, 73.6507),
        "Isolated": (25.0000, 62.0000),
    }
    for name, (lat, lon) in pts.items():
        g.add_node(name, lat=lat, lon=lon)

    g.add_edge("Islamabad", "Murree", 62)
    g.add_edge("Murree", "Muzaffarabad", 78)
    g.add_edge("Muzaffarabad", "Abbottabad", 72)
    g.add_edge("Islamabad", "Abbottabad", 125)
    g.add_edge("Abbottabad", "Mansehra", 26)
    g.add_edge("Mansehra", "Naran", 150)
    return g


def test_haversine_sanity():
    assert haversine_km(33.6844, 73.0479, 33.6844, 73.0479) == 0.0
    dist = haversine_km(31.5204, 74.3587, 33.6844, 73.0479)  # Lahore to Islamabad straight-line
    assert 250.0 < dist < 300.0


def test_astar_matches_dijkstra_on_admissible_graph():
    g = _build_admissible_geo_graph()
    d_res = dijkstra_shortest_path(g, "Islamabad", "Naran")
    a_res = astar_shortest_path(g, "Islamabad", "Naran")

    assert d_res.found is True and a_res.found is True
    assert a_res.total_distance_km == d_res.total_distance_km == 301.0
    assert a_res.path == ["Islamabad", "Abbottabad", "Mansehra", "Naran"]


def test_astar_on_pakistan_sample_graph():
    graph = RoadGraph.from_json()
    comp = compare_algorithms(graph, "Lahore", "Hunza")

    assert comp["dijkstra"].found is True
    assert comp["astar"].found is True
    # Both must find identical optimal distance on admissible sample graph
    assert comp["dijkstra"].total_distance_km == comp["astar"].total_distance_km
    assert len(comp["metrics"]) == 2
    assert "observation" in comp


def test_astar_unreachable_and_invalid():
    g = _build_admissible_geo_graph()
    unreach = astar_shortest_path(g, "Islamabad", "Isolated")
    invalid = astar_shortest_path(g, "Islamabad", "Paris")
    assert unreach.found is False
    assert invalid.found is False
