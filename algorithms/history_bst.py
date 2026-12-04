"""Binary search tree for historical delivery record search by timestamp.

Why this structure fits this operation:
    Historical delivery records are keyed by ISO-8601 timestamp strings
    (e.g. ``"2026-12-04 09:30:00"``), whose lexicographical order matches
    chronological order. A Binary Search Tree (BST) provides O(log K) average
    exact-timestamp lookup and efficient pruned in-order range queries
    (``search_range(start, end)``) that return records sorted ascending by
    timestamp without scanning records outside ``[start, end]``.
    (Note: an unbalanced tree degrades to a list — O(K) worst case on sorted
    inserts — an acknowledged limitation of a standard unbalanced BST.)

Owned by: Suhan (W2). Implements SIGNATURES.md §7.
Pure Python — no Flask, no SQLite imports.
"""

from __future__ import annotations


class _BSTNode:
    """Internal BST node keyed by ISO timestamp; stores a list for duplicates."""

    __slots__ = ("timestamp", "records", "left", "right")

    def __init__(self, timestamp: str, record: dict) -> None:
        self.timestamp: str = timestamp
        # Storing a list on the node preserves all records sharing the same timestamp.
        self.records: list[dict] = [record]
        self.left: _BSTNode | None = None
        self.right: _BSTNode | None = None


class HistoryBST:
    """Unbalanced BST keyed by ISO timestamp string (lexicographic == chronological).

    Note: an unbalanced tree degrades to a list (O(K) height on strictly
    sorted inserts) — acknowledged limitation. Iterative traversal is used
    so deep skewed trees do not hit Python's recursion limit.
    """

    def __init__(self) -> None:
        """Initialize an empty BST."""
        self._root: _BSTNode | None = None
        self._count: int = 0

    def insert(self, timestamp: str, record: dict) -> None:
        """Insert ``(timestamp, record)`` into the BST in O(log K) average time.

        Duplicate timestamps are appended to the matching node's record list so
        no historical record is overwritten.
        Why BST: maintains chronological ordering dynamically for range scans.
        """
        if self._root is None:
            self._root = _BSTNode(timestamp, record)
            self._count += 1
            return

        current = self._root
        while True:
            if timestamp < current.timestamp:
                if current.left is None:
                    current.left = _BSTNode(timestamp, record)
                    break
                current = current.left
            elif timestamp > current.timestamp:
                if current.right is None:
                    current.right = _BSTNode(timestamp, record)
                    break
                current = current.right
            else:
                # Duplicate timestamp: retain all records in insertion order.
                current.records.append(record)
                break

        self._count += 1

    def search(self, timestamp: str) -> dict | None:
        """Return the record at ``timestamp``, or None if not found (O(log K) avg).

        When multiple records share ``timestamp``, returns the first inserted.
        Why BST: halves the search space per comparison on average without
        scanning unrelated timestamps.
        """
        current = self._root
        while current is not None:
            if timestamp < current.timestamp:
                current = current.left
            elif timestamp > current.timestamp:
                current = current.right
            else:
                return current.records[0]
        return None

    def search_range(self, start: str, end: str) -> list[dict]:
        """Return all records with ``start <= timestamp <= end``, sorted ascending.

        Bounds are inclusive. Returns ``[]`` if ``start > end`` or tree is empty.
        Why BST: pruned in-order traversal skips subtrees outside ``[start, end]``
        and naturally emits matching records in ascending timestamp order.
        """
        if self._root is None or start > end:
            return []

        results: list[dict] = []
        # Iterative bounded in-order traversal avoids RecursionError on skewed trees.
        stack: list[_BSTNode] = []
        current: _BSTNode | None = self._root

        while stack or current is not None:
            while current is not None:
                stack.append(current)
                # Only descend left if values < current.timestamp can still be >= start.
                if current.timestamp > start:
                    current = current.left
                else:
                    current = None

            node = stack.pop()
            if start <= node.timestamp <= end:
                results.extend(node.records)

            # Only descend right if values > node.timestamp can still be <= end.
            if node.timestamp < end:
                current = node.right

        return results

    def __len__(self) -> int:
        """Return total number of inserted historical records (O(1))."""
        return self._count
