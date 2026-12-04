"""FIFO queue for newly submitted requests — O(1) enqueue/dequeue.

Why this structure fits this operation:
    A FIFO (First-In, First-Out) queue guarantees intake fairness: newly
    submitted shortage requests enter at the tail and are processed strictly
    in arrival order, so no resident's submission is skipped or starved before
    triage. Using ``collections.deque`` (a doubly-linked list of fixed blocks)
    gives true O(1) ``append`` at the tail and O(1) ``popleft`` at the head,
    unlike a Python ``list`` whose ``pop(0)`` is O(N) due to element shifting.

Owned by: Suhan (W2). Implements SIGNATURES.md §2.
Pure Python — no Flask, no SQLite imports.
"""

from __future__ import annotations

from collections import deque


class IntakeQueue:
    """First-in-first-out intake buffer for new shortage requests."""

    def __init__(self) -> None:
        """Initialize an empty FIFO deque buffer."""
        self._queue: deque[dict] = deque()

    def enqueue(self, request: dict) -> None:
        """Append ``request`` to the tail of the queue in O(1) time.

        Why FIFO queue: preserves exact submission arrival order for fair
        downstream prioritization.
        """
        self._queue.append(request)

    def dequeue(self) -> dict | None:
        """Remove and return the oldest request at the head, or None if empty (O(1)).

        Why deque: ``popleft()`` removes from the front in O(1) without
        shifting the remaining queued elements.
        """
        if not self._queue:
            return None
        return self._queue.popleft()

    def peek(self) -> dict | None:
        """Return the oldest request at the head without removing it (O(1)).

        Returns None when the queue is empty.
        """
        if not self._queue:
            return None
        return self._queue[0]

    def is_empty(self) -> bool:
        """Return True iff the queue contains no requests (O(1))."""
        return len(self._queue) == 0

    def size(self) -> int:
        """Return the number of requests currently waiting in the queue (O(1))."""
        return len(self._queue)

    def to_list(self) -> list[dict]:
        """Return a snapshot list of queued requests ordered head -> tail (O(N)).

        Why snapshot copy: allows dashboards/callers to inspect arrival order
        safely without mutating internal queue state.
        """
        return list(self._queue)

    def __len__(self) -> int:
        """Return the number of queued requests (O(1))."""
        return len(self._queue)
