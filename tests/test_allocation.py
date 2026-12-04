"""Unit tests for algorithms/allocation.py (allocate)."""

from algorithms.allocation import allocate


def test_worked_example_greedy_allocation():
    """Worked example from SIGNATURES.md §4: B=9k, A=5k, C=3k -> unused 2,000 L."""
    requests = [
        {"id": "B", "required_volume_l": 9000},
        {"id": "A", "required_volume_l": 5000},
        {"id": "C", "required_volume_l": 3000},
    ]
    tankers = [
        {"id": 3, "capacity_l": 3000, "status": "available"},
        {"id": 1, "capacity_l": 10000, "status": "available"},
        {"id": 2, "capacity_l": 6000, "status": "available"},
    ]

    result = allocate(requests, tankers)
    assert result == [
        {
            "request_id": "B",
            "tanker_id": 1,
            "planned_l": 9000,
            "allocated_l": 9000,
            "fulfilled": True,
            "pending_l": 0,
        },
        {
            "request_id": "A",
            "tanker_id": 2,
            "planned_l": 5000,
            "allocated_l": 5000,
            "fulfilled": True,
            "pending_l": 0,
        },
        {
            "request_id": "C",
            "tanker_id": 3,
            "planned_l": 3000,
            "allocated_l": 3000,
            "fulfilled": True,
            "pending_l": 0,
        },
    ]

    tanker_caps = {t["id"]: t["capacity_l"] for t in tankers}
    unused = sum(tanker_caps[a["tanker_id"]] - a["allocated_l"] for a in result)
    assert unused == 2000


def test_partial_allocation_and_reallocation():
    requests = [
        {"id": 101, "required_volume_l": 14000},
        {"id": 102, "required_volume_l": 4000},
    ]
    tankers = [
        {"id": 1, "capacity_l": 10000, "status": "available"},
        {"id": 2, "capacity_l": 6000, "status": "available"},
    ]

    first_pass = allocate(requests, tankers)
    assert first_pass[0] == {
        "request_id": 101,
        "tanker_id": 1,
        "planned_l": 14000,
        "allocated_l": 10000,
        "fulfilled": False,
        "pending_l": 4000,
    }
    assert first_pass[1]["fulfilled"] is True
    assert first_pass[1]["pending_l"] == 0

    # Re-allocate the partial remainder when a 6,000 L tanker becomes available
    requeued = [{"id": 101, "required_volume_l": 14000, "pending_l": 4000}]
    second_pass = allocate(requeued, [{"id": 2, "capacity_l": 6000, "status": "available"}])
    assert second_pass == [
        {
            "request_id": 101,
            "tanker_id": 2,
            "planned_l": 14000,
            "allocated_l": 4000,
            "fulfilled": True,
            "pending_l": 0,
        }
    ]


def test_skips_unavailable_tankers_and_handles_empty_inputs():
    requests = [{"id": 1, "required_volume_l": 3000}, {"id": 2, "required_volume_l": 3000}]
    tankers = [
        {"id": 1, "capacity_l": 10000, "status": "assigned"},
        {"id": 2, "capacity_l": 6000, "status": "maintenance"},
        {"id": 3, "capacity_l": 3000, "status": "available"},
    ]
    res = allocate(requests, tankers)
    assert len(res) == 1
    assert res[0]["tanker_id"] == 3
    assert res[0]["request_id"] == 1

    assert allocate([], tankers) == []
    assert allocate(requests, []) == []
