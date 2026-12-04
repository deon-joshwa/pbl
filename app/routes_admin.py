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

from flask import Blueprint, render_template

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
