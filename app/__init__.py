"""AquaPriority Flask application factory.

Owned by: Mayank (W1). Phase 0 ships a runnable skeleton; W1 completes it.
"""
import sqlite3
from pathlib import Path

from flask import Flask, g

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "aqua.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def get_db():
    """Return the per-request SQLite connection (stored on flask.g)."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create tables from schema.sql if they do not exist."""
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    conn.commit()
    conn.close()


def create_app():
    # Templates/static live at the REPO ROOT (shared by all portals),
    # not inside the app/ package — point Flask at them explicitly.
    app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "templates"),
        static_folder=str(BASE_DIR / "static"),
    )
    app.config["SECRET_KEY"] = "dev-only-change-me"  # W1: replace in production
    app.config["DATABASE"] = str(DB_PATH)

    app.teardown_appcontext(close_db)

    # Blueprints (stubs in Phase 0 — completed by each workstream)
    from app.routes_resident import resident_bp
    from app.routes_operator import operator_bp
    from app.routes_admin import admin_bp

    app.register_blueprint(resident_bp)
    app.register_blueprint(operator_bp)
    app.register_blueprint(admin_bp)

    # Ensure schema exists on startup
    with app.app_context():
        init_db()

    # ---- Minimal index / login shell (W1 replaces with full auth) ----
    from app.auth import auth_bp

    app.register_blueprint(auth_bp)

    @app.route("/")
    def index():
        from flask import redirect, url_for

        return redirect(url_for("auth.login"))

    return app
