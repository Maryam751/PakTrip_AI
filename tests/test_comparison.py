"""Pytest suite verifying graph admissibility and Dijkstra vs A* comparison metrics."""

from algorithms.comparison import compare_algorithms
from algorithms.graph import RoadGraph
from algorithms.heuristic import haversine_km


def test_sample_graph_admissibility_for_haversine():
    """Verify every edge weight in sample_graph.json >= straight-line Haversine distance."""
    graph = RoadGraph.from_json()
    for u_id, edges in graph.adjacency.items():
        u = graph.nodes[u_id]
        for e in edges:
            v = graph.nodes[e.target]
            straight_km = haversine_km(u.lat, u.lon, v.lat, v.lon)
            assert e.weight >= straight_km, (
                f"Edge {u_id}->{e.target} weight {e.weight} < Haversine {straight_km:.2f}"
            )


def test_comparison_metrics_across_pakistan_corridors():
    graph = RoadGraph.from_json()
    pairs = [
        ("Karachi", "Hunza"),
        ("Lahore", "Skardu"),
        ("Islamabad", "Swat"),
        ("Quetta", "Gwadar"),
    ]
    for start, goal in pairs:
        comp = compare_algorithms(graph, start, goal)
        d = comp["dijkstra"]
        a = comp["astar"]
        assert d.found is True and a.found is True
        assert d.total_distance_km == a.total_distance_km
        assert d.nodes_visited >= len(d.path)
        assert a.nodes_visited >= len(a.path)
        assert comp["metrics"][0]["Execution Time (ms)"] >= 0.0
        assert comp["metrics"][1]["Execution Time (ms)"] >= 0.0
