"""FIFO queue for newly submitted requests — O(1) enqueue/dequeue.

Owned by: Suhan (W2). Implement per SIGNATURES.md §2.
"""


class IntakeQueue:
    """First-in-first-out intake buffer for new shortage requests."""

    def __init__(self):
        raise NotImplementedError("W2: implement per SIGNATURES.md §2")

    def enqueue(self, request: dict) -> None: ...

    def dequeue(self): ...

    def peek(self): ...

    def is_empty(self) -> bool: ...

    def size(self) -> int: ...
