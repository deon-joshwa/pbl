"""Greedy tanker allocation (first-fit decreasing) — O(M log M + N*M).

Tankers sorted 10,000 -> 6,000 -> 3,000 L; largest assigned to the
top-priority request first. Partial fulfillment is explicit: an
allocation record shows covered volume and pending remainder.

Owned by: Suhan (W2). Implement per SIGNATURES.md §4.
"""


def allocate(requests: list, tankers: list) -> list:
    """Greedy-match ranked requests against available tankers.

    Returns a list of allocation dicts:
      {request_id, tanker_id, allocated_l, planned_l,
       fulfilled: bool, pending_l: int}
    Partial fulfilment: allocated_l < planned_l => fulfilled=False,
    pending_l = planned_l - allocated_l (request stays queued/requeued).
    """
    raise NotImplementedError("W2: implement per SIGNATURES.md §4")
