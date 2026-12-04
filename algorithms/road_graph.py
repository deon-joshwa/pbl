"""Road graph + Dijkstra shortest delivery route — O((V + E) log V).

Simulated Mangaluru network: 25 nodes, 40 edges, edge weights = road
distance in km. Simulated data only — never presented as live GPS.

Why this structure fits this operation:
    An adjacency-list weighted undirected graph stores sparse road networks
    (40 edges across 25 junctions/localities) in O(V + E) memory rather than
    an O(V^2) matrix. Since all road distances are strictly positive (km > 0),
    Dijkstra's algorithm with a binary min-heap finds the shortest route from
    the depot to any locality in O((V + E) log V) time, and storing the full
    path in the heap key resolves equal-distance ties deterministically to
    the lexicographically smallest path.

Owned by: Suhan (W2). Implements SIGNATURES.md §5.
Pure Python — no Flask, no SQLite imports.
"""

from __future__ import annotations

import heapq


class RoadGraph:
    """Undirected weighted graph of locality and junction nodes."""

    def __init__(self) -> None:
        """Initialize an empty adjacency-list graph."""
        # Adjacency map: node -> {neighbor: distance_km}
        self._adj: dict[str, dict[str, float]] = {}

    def add_node(self, node: str) -> None:
        """Register ``node`` in the graph if not already present (O(1) avg)."""
        self._adj.setdefault(node, {})

    def add_edge(self, u: str, v: str, km: float) -> None:
        """Add an undirected road segment between ``u`` and ``v`` of length ``km``.

        Raises ValueError if ``km <= 0`` (Dijkstra requires positive edge weights).
        Why adjacency dict: O(1) edge insertion and O(deg(u)) neighbor iteration.
        """
        dist = float(km)
        if dist <= 0:
            raise ValueError(f"edge distance km must be > 0, got {km!r}")

        self.add_node(u)
        self.add_node(v)
        self._adj[u][v] = dist
        self._adj[v][u] = dist

    def neighbors(self, u: str) -> list[tuple[str, float]]:
        """Return ``[(neighbor, km), ...]`` for node ``u`` (empty if unknown)."""
        adj_u = self._adj.get(u)
        if not adj_u:
            return []
        return list(adj_u.items())

    @property
    def nodes(self) -> list[str]:
        """Return all registered node names in deterministic sorted order."""
        return sorted(self._adj.keys())


def shortest_path(graph: RoadGraph, src: str, dst: str) -> tuple[list[str], float]:
    """Compute shortest route from ``src`` to ``dst`` using Dijkstra's algorithm.

    Returns ``(path, distance_km)`` where ``path = [src, ..., dst]``.
    If ``src`` or ``dst`` is missing or unreachable, returns ``([], float('inf'))``.
    Equal-distance ties break to the lexicographically smallest path.

    Why Dijkstra with min-heap: positive edge weights guarantee the first
    settled pop of ``dst`` has minimum distance, and comparing ``(dist, path)``
    tuples guarantees the lexicographically smallest tie-break.
    """
    node_set = set(graph.nodes)
    if src not in node_set or dst not in node_set:
        return ([], float("inf"))

    if src == dst:
        return ([src], 0.0)

    # Priority queue items: (cumulative_km, path_list)
    # Comparing (dist, path) breaks equal-distance ties lexicographically by path.
    pq: list[tuple[float, list[str]]] = [(0.0, [src])]
    best: dict[str, tuple[float, list[str]]] = {src: (0.0, [src])}

    while pq:
        dist, path = heapq.heappop(pq)
        u = path[-1]

        # Skip stale queue entries that were superseded by a better (dist, path).
        if (dist, path) > best[u]:
            continue

        if u == dst:
            return (path, dist)

        for v, weight in graph.neighbors(u):
            # Round to 9 decimals to avoid IEEE-754 float drift on equal sums (e.g. 0.1+0.2).
            new_dist = round(dist + weight, 9)
            new_path = path + [v]
            candidate = (new_dist, new_path)

            if v not in best or candidate < best[v]:
                best[v] = candidate
                heapq.heappush(pq, candidate)

    return ([], float("inf"))
