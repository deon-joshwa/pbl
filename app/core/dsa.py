"""Shared in-memory DSA instances (owned by Deon / W4).

Initialised once on app startup from the seeded DB, then kept in sync
by the route handlers so the 7 algorithms are live in production.
"""
from algorithms.hash_store import RequestStore
from algorithms.history_bst import HistoryBST
from app import get_db

# Singleton instances (populated by init_dsa())
request_store: RequestStore | None = None
history_bst: HistoryBST | None = None


def init_dsa() -> None:
    """Load all existing requests & fulfilled deliveries into the DSA structures.

    Called once from create_app() after seed_db(). Safe to call multiple times
    (rebuilds from current DB state).
    """
    global request_store, history_bst
    db = get_db()

    request_store = RequestStore()
    rows = db.execute(
        "SELECT r.*, l.name AS locality FROM requests r "
        "JOIN localities l ON l.id = r.locality_id ORDER BY r.id"
    ).fetchall()
    for row in rows:
        request_store.put(dict(row))

    history_bst = HistoryBST()
    # Insert fulfilled deliveries keyed by delivered_at timestamp
    del_rows = db.execute(
        "SELECT d.*, t.reg_no AS tanker_reg, t.capacity_l "
        "FROM deliveries d JOIN tankers t ON t.id = d.tanker_id "
        "WHERE d.status = 'fulfilled' AND d.delivered_at IS NOT NULL "
        "ORDER BY d.delivered_at"
    ).fetchall()
    for row in del_rows:
        record = dict(row)
        # Use delivered_at as BST key
        history_bst.insert(record["delivered_at"], record)


def get_request_store() -> RequestStore:
    if request_store is None:
        raise RuntimeError("DSA not initialised -- call init_dsa() first")
    return request_store


def get_history_bst() -> HistoryBST:
    if history_bst is None:
        raise RuntimeError("DSA not initialised -- call init_dsa() first")
    return history_bst