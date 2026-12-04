# HANDOFF.md — Cross-Zone Requests

> **How to use:** append a dated entry. Never rewrite someone else's
> entry. The zone OWNER replies in-place with `[ACCEPTED]` or
> `[REJECTED — reason]`, then makes the change themselves on their
> branch. Format:
>
> ```
> ## YYYY-MM-DD — From: <track/person> — To: <track/person>
> - [ ] Request: ...
> - Status: OPEN | ACCEPTED | REJECTED
> ```

---

## Template

## 2026-12-04 — From: W0/Phase0 — To: all
- [ ] Request: Contracts (`API.md`, `SIGNATURES.md`, `schema.sql`) and
  shared UI (`base.html`, `tokens.css`) are frozen. Propose changes here only.
- Status: ACCEPTED (by default — silence = agreed)

## 2026-12-04 — From: W3/Mayur — To: W1/Mayank
- [ ] Request: Please note two integration items when finalizing `feat/w1-core`:
  1. In `app/__init__.py`, remove the Phase 0 `@app.route("/")` shell redirect so `resident_bp`'s `GET /` (guarded by `@login_required` + `@role_required("resident")`) handles `/` per `API.md` §Resident and §Page routes. (Until W1 merges, `routes_resident.py` registers `/` on `resident_bp` without `url_prefix` and includes a safe fallback if `app.auth.login_required`/`role_required` are not yet exported.)
  2. Please confirm `app.auth` exposes `login_required`, `role_required(*roles)` and sets `session["user_id"]` and `session["role"]` on login. Also, if W1 exposes a severity helper in `app.core`, let us know its signature; otherwise `routes_resident.py` uses a local 0-10 fallback matching `API.md`.
- Status: OPEN

## 2026-12-04 — From: W3/Mayur — To: W4/Deon
- [ ] Request: When `POST /api/admin/allocate` creates a `deliveries` row, `operator_id` may be `NULL` (since `allocate()` only returns `tanker_id`). In `routes_operator.py`, `GET /api/deliveries/assigned` returns deliveries where `operator_id = current_user_id OR operator_id IS NULL` and claims `operator_id` on status update so `operator-demo` always sees newly allocated deliveries.
- Status: OPEN
