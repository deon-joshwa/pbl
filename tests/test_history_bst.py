"""Unit tests for algorithms/history_bst.py (HistoryBST)."""

from algorithms.history_bst import HistoryBST


def test_empty_bst():
    bst = HistoryBST()
    assert len(bst) == 0
    assert bst.search("2026-12-04 09:00:00") is None
    assert bst.search_range("2026-12-04 00:00:00", "2026-12-04 23:59:59") == []


def test_insert_search_and_inclusive_range_ascending():
    bst = HistoryBST()
    records = [
        ("2026-12-04 12:00:00", {"id": 3, "locality": "Bejai"}),
        ("2026-12-04 08:30:00", {"id": 1, "locality": "Kadri"}),
        ("2026-12-04 15:45:00", {"id": 4, "locality": "Surathkal"}),
        ("2026-12-04 09:30:00", {"id": 2, "locality": "Kankanady"}),
    ]
    for ts, rec in records:
        bst.insert(ts, rec)

    assert len(bst) == 4
    assert bst.search("2026-12-04 09:30:00") == {"id": 2, "locality": "Kankanady"}
    assert bst.search("2026-12-04 10:00:00") is None

    # Inclusive bounds on both endpoints, returned ascending by timestamp
    window = bst.search_range("2026-12-04 08:30:00", "2026-12-04 12:00:00")
    assert [r["id"] for r in window] == [1, 2, 3]

    # Inverted range returns []
    assert bst.search_range("2026-12-04 12:00:00", "2026-12-04 08:30:00") == []


def test_duplicate_timestamps_preserved():
    bst = HistoryBST()
    ts = "2026-12-04 09:30:00"
    r1 = {"id": 10, "locality": "Kadri"}
    r2 = {"id": 11, "locality": "Bejai"}
    r3 = {"id": 12, "locality": "Urwa"}

    bst.insert(ts, r1)
    bst.insert("2026-12-04 08:00:00", {"id": 9, "locality": "Depot"})
    bst.insert(ts, r2)
    bst.insert(ts, r3)

    assert len(bst) == 4
    assert bst.search(ts) == r1
    exact = bst.search_range(ts, ts)
    assert exact == [r1, r2, r3]


def test_sorted_inserts_do_not_hit_recursion_limit():
    bst = HistoryBST()
    for i in range(1500):
        ts = f"2026-12-04 {i // 3600:02d}:{(i % 3600) // 60:02d}:{i % 60:02d}"
        bst.insert(ts, {"id": i})

    assert len(bst) == 1500
    found = bst.search_range("2026-12-04 00:10:00", "2026-12-04 00:10:05")
    assert len(found) == 6
