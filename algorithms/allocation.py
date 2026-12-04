"""Greedy tanker allocation (first-fit decreasing) — O(M log M + N).

Why this structure fits this operation:
    Emergency water requests arrive already ranked by priority (from the max
    heap), and municipal tankers come in discrete capacities (10,000 L,
    6,000 L, 3,000 L). Sorting available tankers descending once (O(M log M))
    and greedily pairing the largest remaining tanker to the highest-priority
    request in a single pass maximizes immediate relief to the most critical
    ward while making partial coverage explicit (``fulfilled=False``,
    ``pending_l > 0``) so remaining demand can be re-queued for the next cycle.

Owned by: Suhan (W2). Implements SIGNATURES.md §4.
Pure Python — no Flask, no SQLite imports.
"""

from __future__ import annotations


def allocate(requests: list[dict], tankers: list[dict]) -> list[dict]:
    """Greedy-match ranked requests against available tankers.

    Steps:
        1. Filter tankers to ``status == 'available'`` and sort by
           ``capacity_l`` descending (10,000 -> 6,000 -> 3,000 L).
        2. Walk ``requests`` in their pre-ranked priority order (highest first).
        3. Assign the largest remaining available tanker to the top request
           (each tanker is used at most once per call).
        4. Record partial fulfilment explicitly whenever
           ``allocated_l < planned_l``.

    Returns a list of allocation dicts (request order preserved):
        {
            "request_id": int,
            "tanker_id": int,
            "planned_l": int,
            "allocated_l": int,
            "fulfilled": bool,
            "pending_l": int,
        }
    """
    # Filter to available tankers and sort descending by capacity (first-fit decreasing).
    available_tankers = sorted(
        (
            t
            for t in tankers
            if t.get("status", "available") == "available" and int(t["capacity_l"]) > 0
        ),
        key=lambda t: int(t["capacity_l"]),
        reverse=True,
    )

    allocations: list[dict] = []
    tanker_idx = 0

    for req in requests:
        if tanker_idx >= len(available_tankers):
            break

        planned_l = int(req["required_volume_l"])
        # Support re-allocation of partially covered requests that carry pending_l.
        remaining_demand = int(req.get("pending_l", planned_l))
        if remaining_demand <= 0:
            continue

        tanker = available_tankers[tanker_idx]
        tanker_idx += 1

        capacity_l = int(tanker["capacity_l"])
        allocated_l = min(remaining_demand, capacity_l)
        pending_l = remaining_demand - allocated_l
        fulfilled = pending_l == 0

        allocations.append(
            {
                "request_id": req["id"],
                "tanker_id": tanker["id"],
                "planned_l": planned_l,
                "allocated_l": allocated_l,
                "fulfilled": fulfilled,
                "pending_l": pending_l,
            }
        )

    return allocations
