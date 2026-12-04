"""Linked list for append-only chronological delivery records — O(1) append.

Owned by: Suhan (W2). Implement per SIGNATURES.md §6.
"""


class DeliveryLog:
    """Singly linked list: append events at tail, traverse chronologically."""

    def __init__(self):
        raise NotImplementedError("W2: implement per SIGNATURES.md §6")

    def append(self, record: dict) -> None: ...

    def to_list(self) -> list: ...

    def latest(self): ...

    def size(self) -> int: ...
