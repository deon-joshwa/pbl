"""Max heap for dynamic emergency priority ranking — O(log N) extract.

Priority = 0.5*severity + 0.3*wait_hours + 0.2*population/1000
Tie-break: longer wait wins.

Owned by: Suhan (W2). Implement per SIGNATURES.md §3.
"""


def priority_score(severity: float, wait_hours: float, population: int) -> float:
    """Composite emergency priority score (higher = more urgent)."""
    raise NotImplementedError("W2: implement per SIGNATURES.md §3")


class PriorityHeap:
    """Max heap over priority scores with insert / extract_max / update."""

    def __init__(self):
        raise NotImplementedError("W2: implement per SIGNATURES.md §3")

    def insert(self, request: dict) -> None: ...

    def extract_max(self): ...

    def peek(self): ...

    def update(self, request: dict) -> None: ...

    def to_sorted_list(self) -> list: ...
