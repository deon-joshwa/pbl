# HANDOFF.md â€” Cross-Zone Requests

> **How to use:** append a dated entry. Never rewrite someone else's
> entry. The zone OWNER replies in-place with `[ACCEPTED]` or
> `[REJECTED â€” reason]`, then makes the change themselves on their
> branch. Format:
>
> ```
> ## YYYY-MM-DD â€” From: <track/person> â€” To: <track/person>
> - [ ] Request: ...
> - Status: OPEN | ACCEPTED | REJECTED
> ```

---

## Template

## 2026-12-04 â€” From: W0/Phase0 â€” To: all
- [ ] Request: Contracts (`API.md`, `SIGNATURES.md`, `schema.sql`) and
  shared UI (`base.html`, `tokens.css`) are frozen. Propose changes here only.
- Status: ACCEPTED (by default â€” silence = agreed)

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
