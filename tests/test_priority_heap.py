"""Unit tests for algorithms/priority_heap.py (priority_score & PriorityHeap)."""

from algorithms.priority_heap import PriorityHeap, priority_score


def test_worked_example_scores_and_extract_order():
    """Worked example from SIGNATURES.md §3 / presentation: B -> A -> C."""
    score_b = priority_score(severity=7, wait_hours=50, population=800)
    score_a = priority_score(severity=9, wait_hours=30, population=1200)
    score_c = priority_score(severity=8, wait_hours=20, population=2000)

    # Exact 2-decimal contract values and 1-decimal presentation equivalents
    assert score_b == 18.66
    assert round(score_b, 1) == 18.7
    assert score_a == 13.74
    assert round(score_a, 1) == 13.7
    assert score_c == 10.4
    assert round(score_c, 1) == 10.4

    req_b = {"id": "B", "severity": 7, "wait_hours": 50, "population_served": 800}
    req_a = {"id": "A", "severity": 9, "wait_hours": 30, "population_served": 1200}
    req_c = {"id": "C", "severity": 8, "wait_hours": 20, "population_served": 2000}

    heap = PriorityHeap()
    # Insert out of priority order to verify heapification
    heap.insert(req_c)
    heap.insert(req_a)
    heap.insert(req_b)

    assert len(heap) == 3
    assert heap.peek()["id"] == "B"
    assert [r["id"] for r in heap.to_sorted_list()] == ["B", "A", "C"]

    order = [heap.extract_max()["id"], heap.extract_max()["id"], heap.extract_max()["id"]]
    assert order == ["B", "A", "C"]
    assert len(heap) == 0


def test_tie_break_longer_wait_wins():
    """Equal priority_score must break ties in favor of longer wait_hours."""
    # Construct two requests with identical score = 10.00:
    # R1: 0.5*14 + 0.3*10 + 0.2*0/1000 = 10.00 (wait=10)
    # R2: 0.5*8  + 0.3*20 + 0.2*0/1000 = 10.00 (wait=20)
    r_short = {"id": 1, "severity": 14, "wait_hours": 10, "population": 0}
    r_long = {"id": 2, "severity": 8, "wait_hours": 20, "population": 0}

    heap = PriorityHeap()
    heap.insert(r_short)
    heap.insert(r_long)

    assert r_short["priority_score"] == r_long["priority_score"] == 10.0
    assert heap.extract_max()["id"] == 2
    assert heap.extract_max()["id"] == 1


def test_empty_heap_edge_cases():
    heap = PriorityHeap()
    assert len(heap) == 0
    assert heap.peek() is None
    assert heap.extract_max() is None
    assert heap.to_sorted_list() == []


def test_update_reheapifies_up_and_down():
    r1 = {"id": 1, "severity": 5, "wait_hours": 10, "population_served": 1000}
    r2 = {"id": 2, "severity": 8, "wait_hours": 20, "population_served": 1000}
    r3 = {"id": 3, "severity": 6, "wait_hours": 15, "population_served": 1000}

    heap = PriorityHeap()
    heap.insert(r1)
    heap.insert(r2)
    heap.insert(r3)
    assert heap.peek()["id"] == 2

    # Boost r1 so it becomes top priority (sift up)
    r1["wait_hours"] = 60
    heap.update(r1)
    assert heap.peek()["id"] == 1
    assert [r["id"] for r in heap.to_sorted_list()] == [1, 2, 3]

    # Drop r1 so it falls to the bottom (sift down)
    r1["wait_hours"] = 0
    r1["severity"] = 1
    heap.update(r1)
    assert [r["id"] for r in heap.to_sorted_list()] == [2, 3, 1]
