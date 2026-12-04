"""Unit tests for algorithms/hash_store.py (RequestStore)."""

import pytest

from algorithms.hash_store import RequestStore


def test_put_get_and_len():
    store = RequestStore()
    assert len(store) == 0
    assert store.get(1) is None

    req1 = {"id": 1, "locality": "Kadri", "required_volume_l": 4000}
    req2 = {"id": 2, "locality": "Bejai", "required_volume_l": 6000}
    store.put(req1)
    store.put(req2)

    assert len(store) == 2
    assert store.get(1) == req1
    assert store.get(2) == req2
    assert store.get(999) is None


def test_by_locality_and_empty_match():
    store = RequestStore()
    r1 = {"id": 1, "locality": "Kadri"}
    r2 = {"id": 2, "locality": "Bejai"}
    r3 = {"id": 3, "locality": "Kadri"}
    for r in (r1, r2, r3):
        store.put(r)

    assert store.by_locality("Kadri") == [r1, r3]
    assert store.by_locality("Bejai") == [r2]
    assert store.by_locality("Surathkal") == []


def test_put_replaces_existing_and_updates_locality_index():
    store = RequestStore()
    store.put({"id": 10, "locality": "Kadri", "severity": 5.0})
    store.put({"id": 10, "locality": "Kankanady", "severity": 9.0})

    assert len(store) == 1
    assert store.get(10)["severity"] == 9.0
    assert store.by_locality("Kadri") == []
    assert store.by_locality("Kankanady") == [{"id": 10, "locality": "Kankanady", "severity": 9.0}]


def test_remove_existing_and_missing():
    store = RequestStore()
    store.put({"id": 1, "locality": "Kadri"})
    store.put({"id": 2, "locality": "Kadri"})

    store.remove(1)
    assert len(store) == 1
    assert store.get(1) is None
    assert store.by_locality("Kadri") == [{"id": 2, "locality": "Kadri"}]

    # Removing missing ID should be a safe no-op.
    store.remove(999)
    assert len(store) == 1

    store.remove(2)
    assert len(store) == 0
    assert store.by_locality("Kadri") == []


def test_put_without_id_raises():
    store = RequestStore()
    with pytest.raises(ValueError):
        store.put({"locality": "Kadri"})
