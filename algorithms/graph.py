"""
Graph representation for Pakistani cities and tourist destinations.
Models locations as nodes and road connections as weighted undirected edges.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from config import settings


@dataclass(frozen=True)
class GraphNode:
    """Represents a city or tourist destination vertex in the road graph."""

    node_id: str
    region: str
    lat: float
    lon: float
    is_destination: bool = True


@dataclass(frozen=True)
class GraphEdge:
    """Represents a weighted road connection between two nodes."""

    target: str
    weight: float
    highway: str = "Road Link"


@dataclass
class RoadGraph:
    """
    Weighted undirected graph using an adjacency-list representation.
    Each node stores geographic coordinates (used by A* heuristic and Folium map).
    """

    nodes: Dict[str, GraphNode] = field(default_factory=dict)
    adjacency: Dict[str, List[GraphEdge]] = field(default_factory=dict)
    metadata: Dict[str, str] = field(default_factory=dict)

    def add_node(
        self,
        node_id: str,
        lat: float = 0.0,
        lon: float = 0.0,
        region: str = "Pakistan",
        is_destination: bool = True,
    ) -> None:
        """Add a node to the graph if it does not already exist."""
        clean_id = node_id.strip()
        if not clean_id:
            raise ValueError("Node ID cannot be empty.")
        if clean_id not in self.nodes:
            self.nodes[clean_id] = GraphNode(
                node_id=clean_id,
                region=region,
                lat=float(lat),
                lon=float(lon),
                is_destination=is_destination,
            )
            self.adjacency[clean_id] = []

    def add_edge(
        self,
        source: str,
        target: str,
        weight: float,
        highway: str = "Road Link",
        bidirectional: bool = True,
    ) -> None:
        """Add a weighted road edge between two existing nodes."""
        if source not in self.nodes:
            raise KeyError(f"Source node '{source}' not found in graph.")
        if target not in self.nodes:
            raise KeyError(f"Target node '{target}' not found in graph.")
        if weight < 0:
            raise ValueError("Edge weight cannot be negative for Dijkstra / A*.")

        self.adjacency[source].append(
            GraphEdge(target=target, weight=float(weight), highway=highway)
        )
        if bidirectional and source != target:
            self.adjacency[target].append(
                GraphEdge(target=source, weight=float(weight), highway=highway)
            )

    def neighbors(self, node_id: str) -> List[GraphEdge]:
        """Return outgoing edges for a given node."""
        return self.adjacency.get(node_id, [])

    def has_node(self, node_id: str) -> bool:
        """Check whether a node exists (case-sensitive exact match)."""
        return node_id in self.nodes

    def resolve_node_name(self, query: str) -> Optional[str]:
        """Find matching node ID case-insensitively."""
        if not query:
            return None
        q = query.strip().lower()
        for node_id in self.nodes:
            if node_id.lower() == q:
                return node_id
        return None

    def get_edge_info(self, source: str, target: str) -> Optional[GraphEdge]:
        """Retrieve direct edge details between two adjacent nodes."""
        for edge in self.adjacency.get(source, []):
            if edge.target == target:
                return edge
        return None

    def list_nodes(self) -> List[str]:
        """Return sorted list of all node names."""
        return sorted(self.nodes.keys())

    @classmethod
    def from_json(cls, file_path: Optional[Path] = None) -> "RoadGraph":
        """Load the Pakistan sample road graph from a JSON file."""
        path = Path(file_path) if file_path else settings.SAMPLE_GRAPH_FILE
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)

        graph = cls(metadata=payload.get("metadata", {}))
        for n in payload.get("nodes", []):
            graph.add_node(
                node_id=n["id"],
                lat=n["lat"],
                lon=n["lon"],
                region=n.get("region", "Pakistan"),
                is_destination=n.get("is_destination", True),
            )
        for e in payload.get("edges", []):
            graph.add_edge(
                source=e["from"],
                target=e["to"],
                weight=e["distance_km"],
                highway=e.get("highway", "Road Link"),
                bidirectional=True,
            )
        return graph
