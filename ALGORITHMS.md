# Algorithms Documentation — PakTrip AI

## 1. Graph Representation (`algorithms/graph.py`)

PakTrip AI models Pakistan's intercity and tourist-corridor highway network as a **weighted undirected graph** $G = (V, E)$ stored in an **adjacency-list** structure (`RoadGraph`):

- **Vertices ($V$):** 30 Pakistani cities, highway junctions, and tourist hubs loaded from `data/sample_graph.json` (each storing `node_id`, `region`, `lat`, `lon`, and `is_destination`).
- **Edges ($E$):** 41 bidirectional road links storing `weight` (approximate sample road distance in km) and `highway` label (e.g., `M-2 Motorway`, `N-35 Karakoram Highway`, `N-15 Kaghan Road`).
- **Constraint:** All edge weights are strictly non-negative (`weight >= 0`) and calibrated $\ge$ Haversine straight-line distance so the geographic heuristic remains admissible.

---

## 2. Dijkstra's Algorithm (`algorithms/dijkstra.py`)

Dijkstra's Algorithm is an **uninformed uniform-cost shortest-path algorithm**. It expands nodes strictly in increasing order of known accumulated distance $g(n)$ from the start node.

### Algorithm Steps
1. Initialize `distances[start] = 0` and push `(0.0, start)` onto a min-heap priority queue (`heapq`).
2. Pop the unsettled vertex $u$ with the smallest tentative distance.
3. If $u == \text{goal}$, terminate early (shortest path to `goal` is guaranteed final for non-negative edge weights).
4. For each neighbor $v$ of $u$, relax edge $(u, v)$: if $g(u) + w(u, v) < \text{distances}[v]$, update `distances[v]`, record `predecessors[v] = u`, and push `(new_dist, v)`.
5. Reconstruct the optimal path backward from `goal` to `start`.

---

## 3. A* Search (`algorithms/astar.py`)

A* Search is an **informed best-first graph search algorithm** that combines actual path cost with a goal-directed heuristic estimate:

$$f(n) = g(n) + h(n)$$

Where:
- $g(n)$: Exact accumulated road distance from `start` to node $n$.
- $h(n)$: Estimated remaining distance from node $n$ to `goal`.
- $f(n)$: Estimated total cost of the cheapest path passing through $n$.

---

## 4. Haversine Heuristic Function (`algorithms/heuristic.py`)

Because every node carries latitude and longitude coordinates $(\phi, \lambda)$, A* uses the **Haversine great-circle distance** (in km) as $h(n)$:

$$a = \sin^2\left(\frac{\Delta\phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta\lambda}{2}\right)$$
$$h(n) = 2 R \cdot \operatorname{atan2}\left(\sqrt{a}, \sqrt{1 - a}\right), \quad R = 6371\text{ km}$$

### Admissibility
Because straight-line spherical surface distance between any two coordinates cannot exceed a winding road path whose edge weights are $\ge$ straight-line km, $h(n) \le h^*(n)$ holds everywhere. Therefore, $h(n)$ is **admissible**, ensuring A* returns an optimal path matching Dijkstra's cost.

---

## 5. Complexity Analysis

Let $|V|$ be the number of nodes and $|E|$ the number of edges using a binary min-heap (`heapq`):

| Metric | Dijkstra's Algorithm | A* Search |
|---|---|---|
| Time Complexity (Worst Case) | $O((|V| + |E|) \log |V|)$ | $O((|V| + |E|) \log |V|)$ |
| Space Complexity | $O(|V| + |E|)$ | $O(|V| + |E|)$ |
| Heuristic Used | None ($h(n) = 0$) | Haversine $h(n)$ |
| Optimality (non-negative weights) | Guaranteed | Guaranteed when $h(n)$ is admissible |

---

## 6. Algorithm Comparison & Honest Behavior (`algorithms/comparison.py`)

In **Route Explorer**, both algorithms run on the exact same `RoadGraph`, `start`, and `goal`, measuring:
- Calculated route and total sample cost (km)
- Hop count
- Nodes visited (settled) and nodes expanded
- Unvisited ratio (%)
- Execution time (ms)

**Important Technical Note:** A* does **not** always visit fewer nodes or run faster than Dijkstra on every query:
- On long multi-branch routes (e.g., `Karachi -> Hunza`), A*'s Haversine heuristic typically steers search northward away from southern/western dead-ends, visiting fewer nodes.
- On short 1-to-2 hop queries or sparse corridors, both algorithms may visit the same number of nodes, and A*'s per-edge trigonometric Haversine calculations can introduce slight runtime overhead compared to Dijkstra's simple addition.

---

## 7. Limitations

- Edge weights in `data/sample_graph.json` are **approximate sample road-network distances** for educational demonstration, not real-time GPS telemetry.
- Mountain passes such as Babusar Top and Shandur Pass are seasonal in reality, whereas the static graph treats edges as uniformly traversable.
