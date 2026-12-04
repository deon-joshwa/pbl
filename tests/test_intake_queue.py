"""Unit tests for algorithms/intake_queue.py (IntakeQueue)."""

from algorithms.intake_queue import IntakeQueue


def test_empty_queue_edge_cases():
    q = IntakeQueue()
    assert q.is_empty() is True
    assert q.size() == 0
    assert len(q) == 0
    assert q.peek() is None
    assert q.dequeue() is None
    assert q.to_list() == []


def test_fifo_order_peek_and_to_list():
    q = IntakeQueue()
    r1 = {"id": 1, "locality": "Kadri"}
    r2 = {"id": 2, "locality": "Bejai"}
    r3 = {"id": 3, "locality": "Surathkal"}

    q.enqueue(r1)
    q.enqueue(r2)
    q.enqueue(r3)

    assert q.is_empty() is False
    assert q.size() == 3
    assert q.peek() == r1
    assert q.size() == 3  # peek does not remove
    assert q.to_list() == [r1, r2, r3]

    assert q.dequeue() == r1
    assert q.dequeue() == r2
    assert q.to_list() == [r3]
    assert q.dequeue() == r3
    assert q.is_empty() is True
    assert q.dequeue() is None


def test_to_list_returns_snapshot_copy():
    q = IntakeQueue()
    q.enqueue({"id": 1})
    snapshot = q.to_list()
    snapshot.append({"id": 999})
    assert q.size() == 1
    assert q.to_list() == [{"id": 1}]
