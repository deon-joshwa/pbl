"""Severity derivation for shortage requests — Mayank (W1).

Formula (0-10 scale, clamped, rounded to 1 decimal) — documented as a
graded requirement:

    days_comp    = min(days_without_supply / 7, 1) * 10        # 0..10, max at 7+ days
    storage_comp = (1 - min(storage_remaining_l / 5000, 1)) * 10  # 0..10, max when empty
    vuln_weight  = {none: 0, children: 5, elderly: 6,
                    institution: 7, medical: 10}

    severity = 0.45 * days_comp + 0.35 * storage_comp + 0.20 * vuln_weight

Why these weights: time without water is the dominant emergency signal
(0.45), how little storage remains close behind (0.35), and the
vulnerability flag adds a human-risk boost (0.20) that can lift a
low-days request above a routine one (medical + 0 days + empty tank
= 5.5 vs none + 0 days + empty tank = 3.5).

Range: 0.0 (submitted today, full storage, no vulnerability) to 10.0
(7+ days dry, empty tank, medical). Unknown vulnerability values are
treated as "none" so a bad flag can never crash a submission.
"""
VULNERABILITY_WEIGHTS = {
    "none": 0.0,
    "children": 5.0,
    "elderly": 6.0,
    "institution": 7.0,
    "medical": 10.0,
}


def derive_severity(days_without_supply, storage_remaining_l,
                    vulnerability) -> float:
    """Compute the 0-10 severity for a new request.

    W3 calls this on submit (API.md §Resident); see the module docstring
    for the exact formula and rationale.
    """
    try:
        days = max(float(days_without_supply or 0), 0.0)
    except (TypeError, ValueError):
        days = 0.0
    try:
        storage = max(float(storage_remaining_l or 0), 0.0)
    except (TypeError, ValueError):
        storage = 0.0
    vuln = VULNERABILITY_WEIGHTS.get(str(vulnerability or "none").lower(), 0.0)

    days_comp = min(days / 7.0, 1.0) * 10.0
    storage_comp = (1.0 - min(storage / 5000.0, 1.0)) * 10.0
    severity = 0.45 * days_comp + 0.35 * storage_comp + 0.20 * vuln
    return round(max(0.0, min(severity, 10.0)), 1)
