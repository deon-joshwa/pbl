"""Hash map for fast request lookup — O(1) average.

Why this structure fits this operation:
    A hash map (Python ``dict``) hashes each integer ``request_id`` directly
    to a bucket, giving O(1) average-time insert, lookup, replacement, and
    deletion without scanning the entire request collection. Maintaining a
    secondary hash-map index from ``locality`` name to matching request IDs
    also avoids O(N) full-table scans when filtering requests by locality,
    returning matches in O(1 + k) time where k is the number of requests in
    that locality.

Owned by: Suhan (W2). Implements SIGNATURES.md §1.
Pure Python — no Flask, no SQLite imports.
"""

from __future__ import annotations


class RequestStore:
    """Hash map wrapper: request_id -> request dict, plus locality index."""

    def __init__(self) -> None:
        """Initialize primary ID hash map and secondary locality index."""
        # O(1) average lookup by primary key (request_id -> request dict).
        self._by_id: dict[int, dict] = {}
        # Secondary hash index: locality -> insertion-ordered set of request IDs.
        # Using dict[int, None] preserves insertion order with O(1) add/remove.
        self._by_locality: dict[str, dict[int, None]] = {}

    def put(self, request: dict) -> None:
        """Insert or replace a request by its ``id`` in O(1) average time.

        Why hash map: direct key hashing overwrites existing entries and
        updates the locality index without linear scanning.
        """
        if "id" not in request or request["id"] is None:
            raise ValueError("request must contain a non-None 'id'")

        request_id: int = request["id"]

        # If replacing an existing request whose locality changed, unlink old index.
        existing = self._by_id.get(request_id)
        if existing is not None:
            old_locality = existing.get("locality")
            if old_locality is not None and old_locality in self._by_locality:
                self._by_locality[old_locality].pop(request_id, None)
                if not self._by_locality[old_locality]:
                    del self._by_locality[old_locality]

        self._by_id[request_id] = request

        locality = request.get("locality")
        if locality is not None:
            bucket = self._by_locality.setdefault(locality, {})
            bucket[request_id] = None

    def get(self, request_id: int) -> dict | None:
        """Return the request dict for ``request_id``, or None if absent (O(1) avg).

        Why hash map: avoids O(N) linear search across stored requests when
        fetching status or details for a single request ID.
        """
        return self._by_id.get(request_id)

    def by_locality(self, locality: str) -> list[dict]:
        """Return all requests matching ``locality`` (empty list if none).

        Why secondary hash index: maps the locality string directly to its
        bucket of IDs in O(1) average time instead of scanning all N requests.
        """
        ids = self._by_locality.get(locality)
        if not ids:
            return []
        return [self._by_id[rid] for rid in ids]

    def remove(self, request_id: int) -> None:
        """Remove ``request_id`` from the store and locality index (O(1) avg).

        No-op when ``request_id`` is not present.
        Why hash map: O(1) average deletion from both the primary map and the
        locality bucket without shifting elements.
        """
        existing = self._by_id.pop(request_id, None)
        if existing is None:
            return
        locality = existing.get("locality")
        if locality is not None and locality in self._by_locality:
            self._by_locality[locality].pop(request_id, None)
            if not self._by_locality[locality]:
                del self._by_locality[locality]

    def __len__(self) -> int:
        """Return number of requests currently stored (O(1))."""
        return len(self._by_id)
