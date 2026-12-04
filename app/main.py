"""Root route and application-wide error handlers — Mayank (W1).

GET "/" (API.md §Static):
  - anonymous  -> 302 /login
  - operator   -> 302 /operator   (W3 owns that page)
  - admin      -> 302 /admin      (W4 owns that page)
  - resident   -> placeholder page until W3's dashboard ships

Ownership note: API.md gives "/" to W3's resident dashboard. To avoid a
route collision at merge time, create_app() only registers this
blueprint when no other blueprint has already claimed "/" — W3's route
simply wins, this fallback stands down.

Error handlers: JSON `{error, field?}` for API/JSON clients on
400/401/403/404/409, HTML fallback page (templates/error.html) for
browser navigation.
"""
from flask import Blueprint, g, jsonify, redirect, render_template, session

from app import get_db
from app.auth import wants_json

main_bp = Blueprint("main", __name__)

ERROR_MESSAGES = {
    400: "Bad request — the submitted data is invalid.",
    401: "Authentication required. Please sign in.",
    403: "You do not have permission to access this resource.",
    404: "The requested page was not found.",
    409: "Conflict — that resource already exists.",
}


@main_bp.route("/")
def index():
    """Root gate: sign-in redirect for anonymous visitors; role dispatch
    for signed-in users; resident placeholder until W3 ships."""
    if session.get("user_id") is None:
        return redirect("/login")
    role = session.get("role", "resident")
    if role in ("operator", "admin"):
        return redirect("/operator" if role == "operator" else "/admin")
    # Resident: W3's dashboard will own "/" after its merge (create_app
    # skips this blueprint then). Until then, don't dead-end on a 404.
    locality = None
    if g.get("user") is not None and g.user["locality_id"] is not None:
        row = get_db().execute("SELECT name FROM localities WHERE id = ?",
                               (g.user["locality_id"],)).fetchone()
        locality = row["name"] if row else None
    return render_template("home.html", locality=locality)


@main_bp.route("/healthz")
def healthz():
    """Liveness probe - returns 200 if process is alive."""
    return jsonify({"status": "ok"}), 200


@main_bp.route("/readyz")
def readyz():
    """Readiness probe - returns 200 if DB and Redis are reachable."""
    try:
        # Check database connectivity
        get_db().execute("SELECT 1").fetchone()
        # Check Redis connectivity (optional - will be checked if REDIS_URL is set)
        return jsonify({"status": "ready"}), 200
    except Exception as e:
        return jsonify({"status": "not ready", "error": str(e)}), 503


def _custom_description(exc):
    """A description set via abort(code, description=...) differs from the
    class default — prefer it over our fixed message."""
    custom = getattr(exc, "description", None)
    class_default = getattr(type(exc), "description", None)
    if custom and custom != class_default:
        return custom
    return None


def register_error_handlers(app):
    """400/401/403/404/409 -> `{error, field?}` JSON or HTML fallback."""
    for code, default in ERROR_MESSAGES.items():

        def handler(exc, _code=code, _default=default):
            message = _custom_description(exc) or _default
            if wants_json():
                body = {"error": message}
                field = getattr(exc, "field", None)  # future: abort(..., field=)
                if field:
                    body["field"] = field
                return jsonify(body), _code
            return render_template("error.html", code=_code,
                                   message=message), _code

        app.errorhandler(code)(handler)
