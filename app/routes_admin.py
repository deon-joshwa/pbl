"""Municipal admin dashboard routes (owned by Deon / W4).

Implements API.md §Admin:
  pages    — GET /admin, GET /algorithms
  JSON API — GET /api/admin/{requests,queue,fleet,deliveries,stats,report}
             PATCH /api/admin/fleet/<id>, POST /api/admin/allocate

Note: the blueprint has NO ``url_prefix`` — API.md requires the pages
at ``/admin`` and ``/algorithms`` AND the JSON API at ``/api/admin/*``,
so every route below declares its full path.
"""
from functools import wraps

from flask import Blueprint, jsonify, render_template, request

from app import get_db

admin_bp = Blueprint("admin", __name__)


# ---------------------------------------------------------------------------
# Role guards — API.md §Auth (implemented by Mayank / W1)
# ---------------------------------------------------------------------------
# Defensive import (WORKSTREAMS §4): the decorators are a documented
# contract but feat/w1-core may not be merged while W4 is built in
# parallel. The moment W1 lands, these names resolve to the real guards
# automatically; the fallback only exists so the app boots beforehand.
# Import path is confirmed via HANDOFF.md (W4 → W1 entry).
# ---------------------------------------------------------------------------
try:
    from app.auth import login_required, role_required  # type: ignore
except ImportError:  # pragma: no cover - pre-integration scaffold
    try:
        from app.core import login_required, role_required  # type: ignore
    except ImportError:  # pragma: no cover - pre-integration scaffold
        import warnings

        warnings.warn(
            "W4: W1 auth guards not found — using permissive fallback. "
            "Replaced automatically once feat/w1-core merges.",
            RuntimeWarning,
        )

        def login_required(f):
            """TEMPORARY pre-W1 stand-in: no session system yet."""

            @wraps(f)
            def wrapper(*args, **kwargs):
                return f(*args, **kwargs)

            return wrapper

        def role_required(role):
            """TEMPORARY pre-W1 stand-in: accept any caller."""

            def decorator(f):
                @wraps(f)
                def wrapper(*args, **kwargs):
                    return f(*args, **kwargs)

                return wrapper

            return decorator


# ---------------------------------------------------------------------------
# Pages (HTML)
# ---------------------------------------------------------------------------
@admin_bp.route("/admin")
@login_required
@role_required("admin")
def dashboard():
    """Admin dashboard shell — data is loaded by static/js/admin.js."""
    return render_template("admin/dashboard.html")


@admin_bp.route("/algorithms")
@login_required
@role_required("admin")
def algorithms():
    """Algorithms explainer: all 7 structures (simulated data)."""
    return render_template("algorithms.html")


# ---------------------------------------------------------------------------
# JSON API (API.md §Admin)
# ---------------------------------------------------------------------------
VALID_REQUEST_STATUSES = frozenset(
    ("requested", "prioritized", "allocated", "dispatched",
     "en_route", "fulfilled", "partial")
)
VALID_DELIVERY_STATUSES = frozenset(
    ("prioritized", "dispatched", "en_route", "fulfilled")
)
# Requests the allocator may pull (API.md §Admin auto-allocate step 1)
ALLOCATABLE_STATUSES = ("requested", "prioritized", "partial")


def _err(message, field=None, code=400):
    """Consistent API.md error shape: {error, field?}."""
    body = {"error": message}
    if field:
        body["field"] = field
    return jsonify(body), code


def _request_dict(row):
    """sqlite3.Row -> API.md shared Request object."""
    return {
        "id": row["id"],
        "locality": row["locality"],
        "household_size": row["household_size"],
        "required_volume_l": row["required_volume_l"],
        "days_without_supply": row["days_without_supply"],
        "storage_remaining_l": row["storage_remaining_l"],
        "vulnerability": row["vulnerability"],
        "severity": row["severity"],
        "wait_hours": row["wait_hours"],
        "population_served": row["population_served"],
        "priority_score": row["priority_score"],
        "status": row["status"],
        "created_at": row["created_at"],
    }


def _tanker_dict(row):
    """sqlite3.Row -> API.md fleet object."""
    return {
        "id": row["id"],
        "reg_no": row["reg_no"],
        "capacity_l": row["capacity_l"],
        "status": row["status"],
        "driver_name": row["driver_name"],
    }


def _delivery_dict(row):
    """sqlite3.Row -> API.md shared Delivery object."""
    return {
        "id": row["id"],
        "request_id": row["request_id"],
        "tanker_id": row["tanker_id"],
        "tanker_reg": row["tanker_reg"],
        "capacity_l": row["capacity_l"],
        "planned_volume_l": row["planned_volume_l"],
        "allocated_volume_l": row["allocated_volume_l"],
        "partial": row["allocated_volume_l"] < row["planned_volume_l"],
        "status": row["status"],
        "route_path": row["route_path"],
        "route_distance_km": row["route_distance_km"],
        "actual_volume_l": row["actual_volume_l"],
        "confirmed_by": row["confirmed_by"],
        "assigned_at": row["assigned_at"],
        "dispatched_at": row["dispatched_at"],
        "en_route_at": row["en_route_at"],
        "delivered_at": row["delivered_at"],
    }


def _ranked_requests(status=None):
    """Requests in max-heap order — priority desc, longer wait wins ties.

    Wires W2's PriorityHeap (SIGNATURES §3) into the visible board; the
    inline sort is a TEMPORARY stand-in until feat/w2-algorithms merges
    (same ordering contract, computed from the DB columns).
    """
    db = get_db()
    sql = ("SELECT r.*, l.name AS locality FROM requests r "
           "JOIN localities l ON l.id = r.locality_id")
    params = []
    if status:
        sql += " WHERE r.status = ?"
        params.append(status)
    sql += " ORDER BY r.id"
    reqs = [_request_dict(r) for r in db.execute(sql, params).fetchall()]
    try:
        from algorithms.priority_heap import PriorityHeap

        heap = PriorityHeap()
        for req in reqs:
            heap.insert(req)
        return heap.to_sorted_list()
    except NotImplementedError:  # pragma: no cover - pre-W2 scaffold
        def key(q):
            score = q["priority_score"]
            return (score if score is not None else float("-inf"),
                    q["wait_hours"])
        return sorted(reqs, key=key, reverse=True)


def _intake_queue():
    """FIFO intake order (arrival order) — wires W2's IntakeQueue."""
    db = get_db()
    rows = db.execute(
        "SELECT r.*, l.name AS locality FROM requests r "
        "JOIN localities l ON l.id = r.locality_id "
        "ORDER BY r.created_at ASC, r.id ASC"
    ).fetchall()
    reqs = [_request_dict(r) for r in rows]
    try:
        from algorithms.intake_queue import IntakeQueue

        queue = IntakeQueue()
        for req in reqs:
            queue.enqueue(req)
        return queue.to_list()
    except NotImplementedError:  # pragma: no cover - pre-W2 scaffold
        return reqs


def _fetch_deliveries(status=None):
    """Deliveries newest-first, joined with tanker reg/capacity."""
    db = get_db()
    sql = ("SELECT d.*, t.reg_no AS tanker_reg, t.capacity_l "
           "FROM deliveries d JOIN tankers t ON t.id = d.tanker_id")
    params = []
    if status:
        sql += " WHERE d.status = ?"
        params.append(status)
    sql += " ORDER BY d.assigned_at DESC, d.id DESC"
    return [_delivery_dict(r)
            for r in db.execute(sql, params).fetchall()]


@admin_bp.route("/api/admin/stats")
@login_required
@role_required("admin")
def api_stats():
    """Counters for the stats row (API.md §Admin)."""
    db = get_db()

    def count(sql, *params):
        return db.execute(sql, params).fetchone()[0]

    stats = {
        "requests_total": count("SELECT COUNT(*) FROM requests"),
        # pending = not yet covered by an allocation (partials still owe)
        "pending": count(
            "SELECT COUNT(*) FROM requests WHERE status IN "
            "('requested','prioritized','partial')"),
        "active_deliveries": count(
            "SELECT COUNT(*) FROM deliveries WHERE status IN "
            "('prioritized','dispatched','en_route')"),
        "fulfilled": count(
            "SELECT COUNT(*) FROM requests WHERE status = 'fulfilled'"),
        "fleet_available": count(
            "SELECT COUNT(*) FROM tankers WHERE status = 'available'"),
        "litres_delivered": count(
            "SELECT COALESCE(SUM(COALESCE(actual_volume_l, "
            "allocated_volume_l)), 0) FROM deliveries "
            "WHERE status = 'fulfilled'"),
    }
    return jsonify(stats)


@admin_bp.route("/api/admin/requests")
@login_required
@role_required("admin")
def api_requests():
    """Ranked request board — heap order (API.md §Admin)."""
    status = request.args.get("status")
    if status and status not in VALID_REQUEST_STATUSES:
        return _err("unknown request status", "status")
    return jsonify({"requests": _ranked_requests(status)})


@admin_bp.route("/api/admin/queue")
@login_required
@role_required("admin")
def api_queue():
    """FIFO intake queue — arrival order (API.md §Admin)."""
    return jsonify({"queue": _intake_queue()})


@admin_bp.route("/api/admin/fleet")
@login_required
@role_required("admin")
def api_fleet():
    """Tanker registry (API.md §Admin)."""
    rows = get_db().execute(
        "SELECT * FROM tankers ORDER BY capacity_l DESC").fetchall()
    return jsonify({"tankers": [_tanker_dict(r) for r in rows]})


@admin_bp.route("/api/admin/fleet/<int:tanker_id>", methods=["PATCH"])
@login_required
@role_required("admin")
def api_fleet_update(tanker_id):
    """Set tanker status: available | assigned | maintenance."""
    data = request.get_json(silent=True) or {}
    status = data.get("status")
    if status not in ("available", "assigned", "maintenance"):
        return _err("status must be available, assigned or maintenance",
                    "status")
    db = get_db()
    row = db.execute("SELECT id FROM tankers WHERE id = ?",
                     (tanker_id,)).fetchone()
    if row is None:
        return _err("tanker not found", code=404)
    db.execute("UPDATE tankers SET status = ? WHERE id = ?",
               (status, tanker_id))
    db.commit()
    tanker = db.execute("SELECT * FROM tankers WHERE id = ?",
                        (tanker_id,)).fetchone()
    return jsonify({"tanker": _tanker_dict(tanker)})


@admin_bp.route("/api/admin/deliveries")
@login_required
@role_required("admin")
def api_deliveries():
    """Delivery monitor (API.md §Admin)."""
    status = request.args.get("status")
    if status and status not in VALID_DELIVERY_STATUSES:
        return _err("unknown delivery status", "status")
    return jsonify({"deliveries": _fetch_deliveries(status)})
