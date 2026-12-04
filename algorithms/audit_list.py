"""Linked list for append-only chronological delivery records — O(1) append.

Why this structure fits this operation:
    An audit trail is strictly append-only: delivery lifecycle events
    (submitted, prioritized, allocated, dispatched, en_route, fulfilled) are
    recorded in chronological order and are never modified or deleted. A
    singly-linked list with head and tail pointers guarantees O(1) worst-case
    append at the tail (with no dynamic array resizing spikes) and O(1) access
    to the latest event, while preserving exact oldest-to-newest traversal.

Owned by: Suhan (W2). Implements SIGNATURES.md §6.
Pure Python — no Flask, no SQLite imports.
"""

from __future__ import annotations


class _Node:
    """Internal singly-linked node holding one audit record."""

    __slots__ = ("record", "next")

    def __init__(self, record: dict) -> None:
        self.record: dict = record
        self.next: _Node | None = None


class DeliveryLog:
    """Singly linked list: append events at tail in O(1), traverse chronologically."""

    def __init__(self) -> None:
        """Initialize an empty linked list with head/tail pointers and size counter."""
        self._head: _Node | None = None
        self._tail: _Node | None = None
        self._size: int = 0

    def append(self, record: dict) -> None:
        """Append ``record`` at the tail of the log in O(1) worst-case time.

        Why linked list with tail pointer: linking a new node directly onto
        ``_tail`` never shifts existing entries or reallocates a backing buffer.
        """
        node = _Node(record)
        if self._tail is None:
            self._head = node
            self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def latest(self) -> dict | None:
        """Return the most recently appended record, or None if empty (O(1)).

        Why tail pointer: provides immediate O(1) access to the newest audit
        entry without walking from the head.
        """
        if self._tail is None:
            return None
        return self._tail.record

    def to_list(self) -> list[dict]:
        """Return all records in chronological order (oldest -> newest) in O(N)."""
        result: list[dict] = []
        current = self._head
        while current is not None:
            result.append(current.record)
            current = current.next
        return result

    def size(self) -> int:
        """Return total number of audit records in the log (O(1))."""
        return self._size

    def __len__(self) -> int:
        """Return total number of audit records in the log (O(1))."""
        return self._size
