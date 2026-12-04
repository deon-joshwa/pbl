"""Hash map for fast request lookup — O(1) average.

Owned by: Suhan (W2). Implement per SIGNATURES.md §1.
"""


class RequestStore:
    """Hash map wrapper: request_id -> request dict, plus locality index."""

    def __init__(self):
        raise NotImplementedError("W2: implement per SIGNATURES.md §1")

    def put(self, request: dict) -> None: ...

    def get(self, request_id: int): ...

    def by_locality(self, locality: str) -> list: ...

    def remove(self, request_id: int) -> None: ...
