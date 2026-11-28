"""
Dijkstra's Shortest-Path Algorithm implementation for PakTrip AI.
Uses a min-heap priority queue (heapq) to guarantee optimal shortest paths
on graphs with non-negative edge weights.
"""

from __future__ import annotations

import heapq
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from algorithms.graph import RoadGraph


@dataclass
class RouteResult:
    """Structured result returned by graph shortest-path algorithms."""

    algorithm: str
    start: str
    goal: str
    found: bool
    path: List[str] = field(default_factory=list)
    total_distance_km: Optional[float] = None
    nodes_visited: int = 0
    nodes_expanded: int = 0
    execution_time_ms: float = 0.0
    visited_order: List[str] = field(default_factory=list)
    segment_details: List[Dict[str, object]] = field(default_factory=list)
    message: str = ""


def dijkstra_shortest_path(
    graph: RoadGraph, start: str, goal: str
) -> RouteResult:
    """
    Compute the shortest path between `start` and `goal` using Dijkstra's Algorithm.

    Steps:
    1. Validate that both `start` and `goal` exist in the graph.
    2. Initialize distance table `dist[v] = inf` except `dist[start] = 0`.
    3. Pop the unsettled node `u` with minimum tentative distance from min-heap.
    4. Stop early when `u == goal` (guaranteed optimal for non-negative weights).
    5. Relax each neighbor `v`: if `dist[u] + w(u, v) < dist[v]`, update and push.
    6. Reconstruct path from `predecessor` map.
    """
    t0 = time.perf_counter()

    if not start or not goal:
        return RouteResult(
            algorithm="Dijkstra",
            start=start or "",
            goal=goal or "",
            found=False,
            message="Start and destination cannot be empty.",
        )

    resolved_start = graph.resolve_node_name(start)
    resolved_goal = graph.resolve_node_name(goal)

    if not resolved_start:
        return RouteResult(
            algorithm="Dijkstra",
            start=start,
            goal=goal,
            found=False,
            message=f"Starting location '{start}' was not found in the Pakistan road graph.",
        )
    if not resolved_goal:
        return RouteResult(
            algorithm="Dijkstra",
            start=start,
            goal=goal,
            found=False,
            message=f"Destination '{goal}' was not found in the Pakistan road graph.",
        )

    if resolved_start == resolved_goal:
        elapsed = (time.perf_counter() - t0) * 1000.0
        return RouteResult(
            algorithm="Dijkstra",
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

    # Priority queue entries: (accumulated_cost, node_id)
    pq: List[Tuple[float, str]] = [(0.0, resolved_start)]
    distances: Dict[str, float] = {resolved_start: 0.0}
    predecessors: Dict[str, Optional[str]] = {resolved_start: None}
    settled: set[str] = set()
    visited_order: List[str] = []
    nodes_expanded = 0

    while pq:
        current_dist, current_node = heapq.heappop(pq)

        # Skip stale heap entries
        if current_node in settled:
            continue

        settled.add(current_node)
        visited_order.append(current_node)

        # Early exit: once goal is popped with minimum distance, shortest path is final
        if current_node == resolved_goal:
            break

        nodes_expanded += 1
        for edge in graph.neighbors(current_node):
            if edge.target in settled:
                continue
            new_dist = current_dist + edge.weight
            if new_dist < distances.get(edge.target, float("inf")):
                distances[edge.target] = new_dist
                predecessors[edge.target] = current_node
                heapq.heappush(pq, (new_dist, edge.target))

    elapsed = (time.perf_counter() - t0) * 1000.0

    if resolved_goal not in settled:
        return RouteResult(
            algorithm="Dijkstra",
            start=resolved_start,
            goal=resolved_goal,
            found=False,
            nodes_visited=len(visited_order),
            nodes_expanded=nodes_expanded,
            execution_time_ms=round(elapsed, 4),
            visited_order=visited_order,
            message=f"Destination '{resolved_goal}' is unreachable from '{resolved_start}' in the current graph.",
        )

    # Reconstruct path backward from goal to start
    path: List[str] = []
    cursor: Optional[str] = resolved_goal
    while cursor is not None:
        path.append(cursor)
        cursor = predecessors.get(cursor)
    path.reverse()

    # Build segment breakdown for UI & map popups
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
        algorithm="Dijkstra",
        start=resolved_start,
        goal=resolved_goal,
        found=True,
        path=path,
        total_distance_km=round(distances[resolved_goal], 2),
        nodes_visited=len(visited_order),
        nodes_expanded=nodes_expanded,
        execution_time_ms=round(elapsed, 4),
        visited_order=visited_order,
        segment_details=segments,
        message=(
            f"Shortest route found via Dijkstra: {' -> '.join(path)} "
            f"({distances[resolved_goal]:.1f} km sample graph distance)."
        ),
    )
