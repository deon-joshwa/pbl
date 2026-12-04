"""Authentication routes — PLACEHOLDER (owned by Mayank / W1).

Phase 0 ships only a login page render so `python run.py` works.
W1 implements register/login/logout, password hashing and role guards
exactly as specified in API.md and WORKSTREAMS.md.
"""
from flask import Blueprint, render_template

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login")
def login():
    """Render the demo login page (credentials listed in README)."""
    return render_template("login.html")
