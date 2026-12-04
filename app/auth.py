"""Authentication, session roles and role guards — Mayank (W1).

Implements API.md §Auth exactly:

| Method | Path           | Notes                                  |
|--------|----------------|----------------------------------------|
| GET    | /login         | HTML login page -> 200                 |
| POST   | /login         | username, password (form OR JSON)      |
|        |                | -> 302 role home \\| 401 + {error, field} |
| GET    | /register      | HTML register page -> 200              |
| POST   | /register      | -> 201 JSON \\| 400 validation \\| 409 conflict |
| POST   | /logout        | -> 302 /login                          |
| GET    | /api/auth/me   | -> {id, username, role, full_name, locality} \\| 401 |

Passwords are hashed with werkzeug.security.generate_password_hash and
verified with check_password_hash (never stored in plain text).

Role guards exported for W3/W4:
    from app.auth import login_required, role_required
    @login_required                    # any signed-in user
    @role_required("admin")            # one role
    @role_required("resident", "admin")  # several roles
"""
import re
import sqlite3
from functools import wraps

from flask import (Blueprint, flash, g, jsonify, redirect,
                   render_template, request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from app import get_db

auth_bp = Blueprint("auth", __name__)

# ---- Validation rules (API.md §Auth) ----
USERNAME_RE = re.compile(r"^[a-z0-9_-]{3,32}$")
PASSWORD_MIN = 6
VALID_ROLES = ("resident", "operator", "admin")
# Role home after login (API.md §Auth) — plain paths so this module
# never depends on which blueprints are registered.
ROLE_HOME_PATHS = {"resident": "/", "operator": "/operator", "admin": "/admin"}


# ---------------------------------------------------------------------------
# Session handling
# ---------------------------------------------------------------------------
@auth_bp.before_app_request
def load_logged_in_user():
    """Put the session user on flask.g as `g.user` (None when anonymous).

    Runs before every request; clears stale sessions whose user row is
    gone so a deleted account cannot keep acting logged in.
    """
    g.user = None
    user_id = session.get("user_id")
    if user_id is None:
        return
    row = get_db().execute(
        "SELECT id, username, role, full_name, locality_id "
        "FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    if row is None:
        session.clear()  # stale cookie — user no longer exists
        return
    # dict (not sqlite3.Row) so templates can use g.user.username —
    # Jinja falls back to item access when the attribute is missing.
    g.user = dict(row)


def _body():
    """Request body as a dict — JSON *or* HTML form (API.md: "form or JSON")."""
    if request.is_json:
        return request.get_json(silent=True) or {}
    return request.form.to_dict()


def wants_json():
    """True for JSON/AJAX clients; False for normal browser navigation.

    Used to decide between a JSON `{error, field}` body and an HTML
    page (login re-render / error template). API paths (/api/...) are
    always JSON.
    """
    if request.path.startswith("/api/") or request.is_json:
        return True
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return True
    best = request.accept_mimetypes.best_match(("application/json", "text/html"))
    return (best == "application/json"
            and request.accept_mimetypes[best] >= request.accept_mimetypes["text/html"])


def _home_for(role):
    return ROLE_HOME_PATHS.get(role, "/")


# ---------------------------------------------------------------------------
# Routes — API.md §Auth
# ---------------------------------------------------------------------------
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Sign in: GET renders the page, POST verifies credentials."""
    if g.user is not None:
        return redirect(_home_for(g.user["role"]))

    if request.method == "GET":
        return render_template("login.html")

    data = _body()
    username = str(data.get("username") or "").strip()
    password = str(data.get("password") or "")

    def fail(error, field, status):
        if wants_json():
            return jsonify({"error": error, "field": field}), status
        # HTML form post: re-render with the inline field error.
        return render_template("login.html", error=error, field=field), status

    if not username:
        return fail("Username is required.", "username", 400)
    if not password:
        return fail("Password is required.", "password", 400)

    row = get_db().execute(
        "SELECT id, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    # Same message for "no such user" and "wrong password" (no user probing).
    if row is None or not check_password_hash(row["password_hash"], password):
        return fail("Invalid username or password.", "password", 401)

    session.clear()  # rotate on privilege change (session fixation guard)
    session["user_id"] = row["id"]
    session["role"] = row["role"]
    return redirect(_home_for(row["role"]))  # 302 -> role home


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Self-registration. POST always answers JSON: 201 / 400 / 409."""
    if g.user is not None:
        return redirect(_home_for(g.user["role"]))

    db = get_db()
    if request.method == "GET":
        localities = [r["name"] for r in db.execute(
            "SELECT name FROM localities ORDER BY name")]
        return render_template("register.html", localities=localities)

    data = _body()
    username = str(data.get("username") or "").strip()
    password = str(data.get("password") or "")
    full_name = str(data.get("full_name") or "").strip()
    role = str(data.get("role") or "resident").strip().lower()
    locality = str(data.get("locality") or "").strip()

    def error(msg, field, status):
        return jsonify({"error": msg, "field": field}), status

    # ---- validation (inline field errors: {error, field}) ----
    if not USERNAME_RE.match(username):
        return error("Username must be 3-32 characters: a-z, 0-9, _ or -.",
                     "username", 400)
    if len(password) < PASSWORD_MIN:
        return error(f"Password must be at least {PASSWORD_MIN} characters.",
                     "password", 400)
    if not full_name or len(full_name) > 80:
        return error("Full name is required (max 80 characters).",
                     "full_name", 400)
    if role not in VALID_ROLES:
        return error("Role must be resident, operator or admin.", "role", 400)
    if role != "resident":
        # API.md demo note: admin/operator roles come from seed data only.
        return error("Only resident accounts can self-register — operator "
                     "and admin roles are provisioned from seed data.",
                     "role", 400)

    locality_id = None
    if locality:
        loc = db.execute("SELECT id FROM localities WHERE name = ?",
                         (locality,)).fetchone()
        if loc is None:
            return error("Unknown locality.", "locality", 400)
        locality_id = loc["id"]

    if db.execute("SELECT 1 FROM users WHERE username = ?",
                  (username,)).fetchone():
        return error("Username already taken.", "username", 409)

    try:
        cur = db.execute(
            "INSERT INTO users (username, password_hash, role, full_name, "
            "locality_id) VALUES (?, ?, ?, ?, ?)",
            (username, generate_password_hash(password, method="pbkdf2:sha256"),
             role, full_name, locality_id),
        )
        db.commit()
    except sqlite3.IntegrityError:  # lost the race — unique username
        return error("Username already taken.", "username", 409)

    # Flash shows on the next request (the register page redirects to /login).
    flash(f"Account created — welcome, {full_name.split()[0]}! "
          "Sign in to continue.", "success")
    return jsonify({
        "message": "Account created.",
        "user": {
            "id": cur.lastrowid,
            "username": username,
            "role": role,
            "full_name": full_name,
            "locality": locality or None,
        },
    }), 201


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """Sign out: clear the whole session, then 302 -> /login."""
    session.clear()
    return redirect(url_for("auth.login"))


@auth_bp.route("/api/auth/me")
def me():
    """Current session as JSON, or 401 when not signed in."""
    if g.user is None:
        return jsonify({"error": "Authentication required."}), 401
    locality = None
    if g.user["locality_id"] is not None:
        row = get_db().execute("SELECT name FROM localities WHERE id = ?",
                               (g.user["locality_id"],)).fetchone()
        locality = row["name"] if row else None
    return jsonify({
        "id": g.user["id"],
        "username": g.user["username"],
        "role": g.user["role"],
        "full_name": g.user["full_name"],
        "locality": locality,
    }), 200


# ---------------------------------------------------------------------------
# Role guards — exported for W3 (Mayur) and W4 (Deon)
# ---------------------------------------------------------------------------
def _unauthenticated():
    if wants_json():
        return jsonify({"error": "Authentication required."}), 401
    return redirect(url_for("auth.login"))


def login_required(view):
    """Allow only signed-in users.

    Anonymous: 401 `{error}` for JSON clients, 302 -> /login for pages.
    """
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.get("user") is None:
            return _unauthenticated()
        return view(*args, **kwargs)
    return wrapped


def role_required(*roles):
    """Allow only the given session roles.

        @role_required("admin")
        @role_required("resident", "admin")

    Anonymous: 401/302 as above. Signed in with the wrong role:
    403 `{error}` for JSON clients, 403 HTML error page otherwise.
    """
    if not roles:
        raise TypeError("role_required() needs at least one role")

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.get("user") is None:
                return _unauthenticated()
            if g.user["role"] not in roles:
                message = ("You do not have permission to access this "
                           "resource.")
                if wants_json():
                    return jsonify({"error": message}), 403
                return render_template("error.html", code=403,
                                       message=message), 403
            return view(*args, **kwargs)
        return wrapped
    return decorator
