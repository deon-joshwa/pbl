"""Road graph + Dijkstra shortest delivery route — O((V+E) log V).

Simulated Mangaluru network: 25 nodes, 40 edges, edge weights = road
distance in km. NOT live GPS data.

Owned by: Suhan (W2). Implement per SIGNATURES.md §5.
"""


class RoadGraph:
    """Undirected weighted graph of locality/junction nodes."""

    def __init__(self):
        raise NotImplementedError("W2: implement per SIGNATURES.md §5")

    def add_edge(self, u: str, v: str, km: float) -> None: ...

    def neighbors(self, u: str) -> list: ...


def shortest_path(graph: RoadGraph, src: str, dst: str):
    """Dijkstra. Returns (path: list[str], distance_km: float).

    path includes src and dst. If unreachable, returns ([], inf).
    """
    raise NotImplementedError("W2: implement per SIGNATURES.md §5")
