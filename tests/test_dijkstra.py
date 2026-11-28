"""Pytest suite for Dijkstra's Algorithm and RoadGraph creation."""

import pytest

from algorithms.dijkstra import dijkstra_shortest_path
from algorithms.graph import RoadGraph


def _build_known_graph() -> RoadGraph:
    """
    Known weighted test graph:
      A --4-- B --5-- D
      |       |       |
      2       1       3
      |       |       |
      C --8-- E --1-- F
    Shortest A -> D:
      A -> B -> D = 4 + 5 = 9
      A -> C -> E -> B -> D = 2 + 8 + 1 + 5 = 16
      So A -> B -> D (cost 9).
    Shortest A -> F:
      A -> B -> D -> F = 4 + 5 + 3 = 12
      A -> C -> E -> F = 2 + 8 + 1 = 11
      A -> B -> E -> F = 4 + 1 + 1 = 6  <-- shortest!
    """
    g = RoadGraph()
    coords = {
        "A": (33.0, 73.0),
        "B": (34.0, 73.5),
        "C": (33.2, 72.5),
        "D": (35.0, 74.0),
        "E": (34.2, 73.2),
        "F": (35.5, 74.5),
        "Island": (25.0, 62.0),  # Disconnected node
    }
    for name, (lat, lon) in coords.items():
        g.add_node(name, lat=lat, lon=lon)

    g.add_edge("A", "B", 4, "Hwy 1")
    g.add_edge("B", "D", 5, "Hwy 2")
    g.add_edge("A", "C", 2, "Hwy 3")
    g.add_edge("C", "E", 8, "Hwy 4")
    g.add_edge("B", "E", 1, "Link 1")
    g.add_edge("D", "F", 3, "Hwy 5")
    g.add_edge("E", "F", 1, "Hwy 6")
    return g


def test_graph_creation_from_json():
    graph = RoadGraph.from_json()
    assert len(graph.nodes) >= 25
    assert graph.has_node("Lahore")
    assert graph.has_node("Hunza")
    assert len(graph.neighbors("Islamabad")) >= 3


def test_dijkstra_known_shortest_paths():
    g = _build_known_graph()

    res_ad = dijkstra_shortest_path(g, "A", "D")
    assert res_ad.found is True
    assert res_ad.path == ["A", "B", "D"]
    assert res_ad.total_distance_km == 9.0

    res_af = dijkstra_shortest_path(g, "A", "F")
    assert res_af.found is True
    assert res_af.path == ["A", "B", "E", "F"]
    assert res_af.total_distance_km == 6.0


def test_dijkstra_same_start_and_goal():
    g = _build_known_graph()
    res = dijkstra_shortest_path(g, "A", "A")
    assert res.found is True
    assert res.path == ["A"]
    assert res.total_distance_km == 0.0


def test_dijkstra_unreachable_destination():
    g = _build_known_graph()
    res = dijkstra_shortest_path(g, "A", "Island")
    assert res.found is False
    assert "unreachable" in res.message.lower()


def test_dijkstra_invalid_nodes():
    g = _build_known_graph()
    res1 = dijkstra_shortest_path(g, "London", "A")
    res2 = dijkstra_shortest_path(g, "A", "Dubai")
    res3 = dijkstra_shortest_path(g, "", "A")
    assert res1.found is False
    assert res2.found is False
    assert res3.found is False


def test_dijkstra_negative_weight_rejected():
    g = RoadGraph()
    g.add_node("X", 30.0, 70.0)
    g.add_node("Y", 31.0, 71.0)
    with pytest.raises(ValueError):
        g.add_edge("X", "Y", -5)
