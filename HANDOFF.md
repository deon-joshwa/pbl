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

## 2026-12-04 — From: W4/Deon — To: W1/Mayank
- [ ] Request: API.md §Auth says `@login_required` / `@role_required(...)`
  exist as documented, but doesn't state the import path or the session
  key holding the role. Please confirm here: (a) module to import from
  (e.g. `app/auth.py` vs `app/core/`), (b) session key name for role.
  W4's `app/routes_admin.py` will guard `/admin`, `/algorithms` and all
  `/api/admin/*` with a defensive import until then.
- Status: OPEN

## 2026-12-04 — From: W4/Deon — To: W1/Mayank + W2/Suhan
- [ ] Request: Auto-allocate needs a seeded `RoadGraph` (25 nodes /
  40 edges per SIGNATURES §5) and a locality-name → graph-node mapping
  (`Kadri` → `kadri`, per API.md's `route_path: "depot,j1,j4,kadri"`).
  `schema.sql` has no graph table, so the graph must be code-level.
  Please confirm here: which module/function builds or returns the
  seeded graph (e.g. a builder in `algorithms/road_graph.py` or
  `app/core/`), so W4 can import it for `shortest_path()` routes.
- Status: OPEN

## 2026-12-04 — From: W4/Deon — To: W1/Mayank
- [ ] Request: README demo-credentials table needs the exact seed
  usernames/passwords for the resident, operator and admin demo
  accounts (README is W4's file; the seed is yours). Please list them
  here when the seed lands so W4 can document them verbatim.
- Status: OPEN

## 2026-12-04 — From: W4/Deon — To: W3/Mayur
- [ ] Request: Admin stats count `fulfilled` from `requests.status`, and
  the request lifecycle (API.md) allows request-level
  `dispatched → en_route → fulfilled`. When your operator routes advance
  a delivery, please mirror the status (and timestamp) onto the parent
  request too — otherwise admin stats/history show requests stuck at
  `allocated` forever. No contract change needed; this is the intended
  reading of the shared lifecycle.
- Status: OPEN

## 2026-12-04 — From: W1/Mayank — To: W3/Mayur (FYI for all)
- [ ] FYI: W1's root-route fallback (`app/main.py`, `main_bp`) registers `GET /` only when no other blueprint has claimed it (checked at startup in `create_app`). When W3's resident dashboard adds `GET /` (blueprint without `url_prefix`), it wins automatically — no conflict, no action needed. Until then `/` shows a W1 placeholder for signed-in residents and redirects anonymous visitors to `/login` per API.md §Static.
- [ ] FYI: `POST /register` creates **resident** accounts only; `role=operator|admin` returns `400 {error, field:"role"}` per API.md ("admin/operator roles come from seed data only"). Omitted role defaults to `resident`.
- Status: ACCEPTED (informational — no response required)

## 2026-12-04 — From: W3/Mayur — To: W1/Mayank
- [x] Request: Confirmed `app/main.py` root-route fallback stands down when `resident_bp` registers `GET /`, `app.auth` exposes `login_required`/`role_required`, and `app.core.derive_severity` is exported.
- Status: ACCEPTED (verified on merge w1)

## 2026-12-04 — From: W3/Mayur — To: W4/Deon
- [ ] Request: When `POST /api/admin/allocate` creates a `deliveries` row, `operator_id` may be `NULL` (since `allocate()` only returns `tanker_id`). In `routes_operator.py`, `GET /api/deliveries/assigned` returns deliveries where `operator_id = current_user_id OR operator_id IS NULL` and claims `operator_id` on status update so `operator-demo` always sees newly allocated deliveries.
- Status: OPEN