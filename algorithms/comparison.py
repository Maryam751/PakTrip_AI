"""
Side-by-side comparison utility for Dijkstra's Algorithm and A* Search
running on the exact same graph, start node, and destination node.
"""

from __future__ import annotations

from typing import Any, Dict

from algorithms.astar import astar_shortest_path
from algorithms.dijkstra import RouteResult, dijkstra_shortest_path
from algorithms.graph import RoadGraph


def compare_algorithms(
    graph: RoadGraph, start: str, goal: str
) -> Dict[str, Any]:
    """
    Execute both Dijkstra's Algorithm and A* Search on the identical graph
    and endpoints, returning metrics and technical comparison notes.
    """
    dijkstra_res: RouteResult = dijkstra_shortest_path(graph, start, goal)
    astar_res: RouteResult = astar_shortest_path(graph, start, goal)

    total_graph_nodes = len(graph.nodes)
    d_efficiency = (
        round((1.0 - (dijkstra_res.nodes_visited / total_graph_nodes)) * 100.0, 1)
        if total_graph_nodes > 0 and dijkstra_res.found
        else 0.0
    )
    a_efficiency = (
        round((1.0 - (astar_res.nodes_visited / total_graph_nodes)) * 100.0, 1)
        if total_graph_nodes > 0 and astar_res.found
        else 0.0
    )

    node_diff = dijkstra_res.nodes_visited - astar_res.nodes_visited
    if not dijkstra_res.found and not astar_res.found:
        observation = "Neither algorithm found a path between the selected locations."
    elif node_diff > 0:
        observation = (
            f"On this query, A* visited {node_diff} fewer node(s) than Dijkstra "
            f"({astar_res.nodes_visited} vs {dijkstra_res.nodes_visited}) because the "
            "Haversine heuristic guided exploration toward the goal."
        )
    elif node_diff == 0:
        observation = (
            f"On this query, both algorithms visited the same number of nodes "
            f"({astar_res.nodes_visited}). For short or direct hops, heuristic pruning "
            "may not reduce visited nodes, and A*'s per-node Haversine computation can "
            "add slight runtime overhead."
        )
    else:
        observation = (
            f"On this query, Dijkstra visited fewer nodes ({dijkstra_res.nodes_visited} "
            f"vs {astar_res.nodes_visited}). Actual performance depends on graph "
            "structure, edge weights, tie-breaking, and heuristic informativeness."
        )

    return {
        "start": dijkstra_res.start or start,
        "goal": dijkstra_res.goal or goal,
        "total_graph_nodes": total_graph_nodes,
        "dijkstra": dijkstra_res,
        "astar": astar_res,
        "metrics": [
            {
                "Algorithm": "Dijkstra's Algorithm",
                "Route Found": dijkstra_res.found,
                "Path": " -> ".join(dijkstra_res.path) if dijkstra_res.path else "Unreachable",
                "Route Cost (km)": dijkstra_res.total_distance_km,
                "Hops (Edges)": max(0, len(dijkstra_res.path) - 1) if dijkstra_res.path else 0,
                "Nodes Visited": dijkstra_res.nodes_visited,
                "Nodes Expanded": dijkstra_res.nodes_expanded,
                "Unvisited Ratio (%)": d_efficiency,
                "Execution Time (ms)": dijkstra_res.execution_time_ms,
            },
            {
                "Algorithm": "A* Search (Haversine h)",
                "Route Found": astar_res.found,
                "Path": " -> ".join(astar_res.path) if astar_res.path else "Unreachable",
                "Route Cost (km)": astar_res.total_distance_km,
                "Hops (Edges)": max(0, len(astar_res.path) - 1) if astar_res.path else 0,
                "Nodes Visited": astar_res.nodes_visited,
                "Nodes Expanded": astar_res.nodes_expanded,
                "Unvisited Ratio (%)": a_efficiency,
                "Execution Time (ms)": astar_res.execution_time_ms,
            },
        ],
        "observation": observation,
        "technical_note": (
            "Both algorithms guarantee optimal shortest paths on non-negative weights "
            "when A* uses an admissible heuristic (Haversine straight-line distance <= road weight). "
            "A* does not always visit fewer nodes or run faster on every graph: performance "
            "depends on graph topology, branching factor, heuristic tightness, and implementation overhead."
        ),
    }
