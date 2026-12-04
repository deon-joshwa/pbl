"""Binary search tree for historical record search by timestamp.

Average O(log K) for K records; range queries return records whose
timestamp falls within [start, end].

Owned by: Suhan (W2). Implement per SIGNATURES.md §7.
"""


class HistoryBST:
    """BST keyed by ISO timestamp string (lexicographic = chronological)."""

    def __init__(self):
        raise NotImplementedError("W2: implement per SIGNATURES.md §7")

    def insert(self, timestamp: str, record: dict) -> None: ...

    def search(self, timestamp: str): ...

    def search_range(self, start: str, end: str) -> list: ...
