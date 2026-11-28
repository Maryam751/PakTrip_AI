"""
A* (A-Star) Heuristic Search Algorithm implementation for PakTrip AI.
Uses evaluation function f(n) = g(n) + h(n), where:
- g(n): actual accumulated road cost from start to node n
- h(n): Haversine straight-line distance from node n to goal (admissible heuristic)
- f(n): estimated total path cost through node n
"""

from __future__ import annotations

import heapq
import time
from typing import Dict, List, Optional, Tuple

from algorithms.dijkstra import RouteResult
from algorithms.graph import RoadGraph
from algorithms.heuristic import haversine_km


def _heuristic(graph: RoadGraph, node_id: str, goal_id: str) -> float:
    """Compute admissible geographic Haversine heuristic h(n) in km."""
    n = graph.nodes[node_id]
    g = graph.nodes[goal_id]
    return haversine_km(n.lat, n.lon, g.lat, g.lon)


def astar_shortest_path(
    graph: RoadGraph, start: str, goal: str
) -> RouteResult:
    """
    Compute the optimal route between `start` and `goal` using A* Search.

    Steps:
    1. Validate start and goal nodes in the graph.
    2. Initialize g_score[start] = 0 and f_score[start] = h(start, goal).
    3. Pop node `u` with lowest f(u) = g(u) + h(u) from the open min-heap.
    4. If `u == goal`, reconstruct and return the optimal path.
    5. Otherwise expand neighbors: update g(v) if a shorter path via `u` is found,
       set f(v) = g(v) + h(v), and push onto the open priority queue.
    """
    t0 = time.perf_counter()

    if not start or not goal:
        return RouteResult(
            algorithm="A*",
            start=start or "",
            goal=goal or "",
            found=False,
            message="Start and destination cannot be empty.",
        )

    resolved_start = graph.resolve_node_name(start)
    resolved_goal = graph.resolve_node_name(goal)

    if not resolved_start:
        return RouteResult(
            algorithm="A*",
            start=start,
            goal=goal,
            found=False,
            message=f"Starting location '{start}' was not found in the Pakistan road graph.",
        )
    if not resolved_goal:
        return RouteResult(
            algorithm="A*",
            start=start,
            goal=goal,
            found=False,
            message=f"Destination '{goal}' was not found in the Pakistan road graph.",
        )

    if resolved_start == resolved_goal:
        elapsed = (time.perf_counter() - t0) * 1000.0
        return RouteResult(
            algorithm="A*",
            start=resolved_start,
            goal=resolved_goal,
            found=True,
            path=[resolved_start],
            total_distance_km=0.0,
            nodes_visited=1,
            nodes_expanded=0,
            execution_time_ms=round(elapsed, 4),
            visited_order=[resolved_start],
            message="Origin and destination are the same location.",
        )

    # Open set heap entries: (f_score, g_score, node_id)
    h_start = _heuristic(graph, resolved_start, resolved_goal)
    open_heap: List[Tuple[float, float, str]] = [(h_start, 0.0, resolved_start)]

    g_score: Dict[str, float] = {resolved_start: 0.0}
    predecessors: Dict[str, Optional[str]] = {resolved_start: None}
    closed_set: set[str] = set()
    visited_order: List[str] = []
    nodes_expanded = 0

    while open_heap:
        _, current_g, current_node = heapq.heappop(open_heap)

        if current_node in closed_set:
            continue

        closed_set.add(current_node)
        visited_order.append(current_node)

        if current_node == resolved_goal:
            break

        nodes_expanded += 1
        for edge in graph.neighbors(current_node):
            if edge.target in closed_set:
                continue

            tentative_g = current_g + edge.weight
            if tentative_g < g_score.get(edge.target, float("inf")):
                g_score[edge.target] = tentative_g
                predecessors[edge.target] = current_node
                f_val = tentative_g + _heuristic(graph, edge.target, resolved_goal)
                heapq.heappush(open_heap, (f_val, tentative_g, edge.target))

    elapsed = (time.perf_counter() - t0) * 1000.0

    if resolved_goal not in closed_set:
        return RouteResult(
            algorithm="A*",
            start=resolved_start,
            goal=resolved_goal,
            found=False,
            nodes_visited=len(visited_order),
            nodes_expanded=nodes_expanded,
            execution_time_ms=round(elapsed, 4),
            visited_order=visited_order,
            message=f"Destination '{resolved_goal}' is unreachable from '{resolved_start}' in the current graph.",
        )

    path: List[str] = []
    cursor: Optional[str] = resolved_goal
    while cursor is not None:
        path.append(cursor)
        cursor = predecessors.get(cursor)
    path.reverse()

    segments: List[Dict[str, object]] = []
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        edge_info = graph.get_edge_info(u, v)
        segments.append(
            {
                "from": u,
                "to": v,
                "distance_km": edge_info.weight if edge_info else 0.0,
                "highway": edge_info.highway if edge_info else "Road Link",
            }
        )

    return RouteResult(
        algorithm="A*",
        start=resolved_start,
        goal=resolved_goal,
        found=True,
        path=path,
        total_distance_km=round(g_score[resolved_goal], 2),
        nodes_visited=len(visited_order),
        nodes_expanded=nodes_expanded,
        execution_time_ms=round(elapsed, 4),
        visited_order=visited_order,
        segment_details=segments,
        message=(
            f"Optimal route found via A* Search: {' -> '.join(path)} "
            f"({g_score[resolved_goal]:.1f} km sample graph distance)."
        ),
    )
