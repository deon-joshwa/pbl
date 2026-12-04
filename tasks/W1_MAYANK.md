# tasks/W1_MAYANK.md — W1 · Core & Auth

**Owner:** Mayank · **Branch:** `feat/w1-core` · **Merge order:** 2nd (after Suhan)

## Prerequisites (run first)

Clone the repo, run `pip install -r requirements.txt`, confirm
`python run.py` starts the app at http://127.0.0.1:5000 (login page),
then Ctrl+C. Requires Python 3.10+ on PATH and Git installed.
**If any prerequisite fails, stop and tell me what to fix before
writing code.**

## Git workflow (all work on your branch — `main` accepts no direct commits)

```
main  ← no direct commits, ever
 ├── feat/w1-core        (Mayank — you)
 ├── feat/w2-algorithms  (Suhan)
 ├── feat/w3-portals     (Mayur)
 └── feat/w4-admin       (Deon)
```

Create your branch from main first: `git checkout -b feat/w1-core`.
Commit small and often: `git add -A && git commit -m "w1: ..." && git push -u origin feat/w1-core`.
Never commit to `main`, never force-push, never edit files outside
your zone. Before starting each new chunk after someone's merge, run
`git pull origin main`. Merge order: Suhan → Mayank → Mayur → Deon.

## Your zone (exclusive write access)

`app/__init__.py`, `app/auth.py`, `app/core/**`, `app/main.py`,
`schema.sql`, `seed/**`

Read `WORKSTREAMS.md`, `API.md` (§Auth), `schema.sql`, and
`SIGNATURES.md` first. You are Mayank's AI agent. Need a change
outside your zone? Append to `HANDOFF.md` — never edit others' files.

## Scope

1. **App factory** (`app/__init__.py`): SQLite connection via `flask.g`,
   `init_db()` from `schema.sql`, blueprint registration, flash/error
   handling, `SECRET_KEY` config. Data must persist across restarts
   (file `aqua.db` — add to `.gitignore`).
2. **Auth** (`app/auth.py`): `/login`, `/register`, `/logout`,
   `GET /api/auth/me` per `API.md` §Auth. Passwords hashed with
   `werkzeug.security.generate_password_hash`. Session-based roles.
   Validation with inline field errors (`{error, field}`).
3. **Role decorators**: `@login_required`, `@role_required(*roles)` —
   exported for W3/W4 to import from `app.auth`.
4. **Seed data** (`app/core/seed.py`, idempotent, runs on first start):
   - 10 localities: Kadri, Pandeshwar, Bejai, Bendur, Mangaladevi,
     Falnir, Hampankatta, Kodialgud, Urwa, Boloor (ward, population,
     baseline severity)
   - 3 tankers: 3,000 / 6,000 / 10,000 L (reg numbers, drivers)
   - 25-node / 40-edge road graph (edge weights = road km) — store as
     Python data structures importable as `app.core.seed.ROAD_GRAPH`
   - Demo accounts (password for all: `demo1234`):
     `resident-demo` (locality Kadri), `operator-demo`, `admin-demo`
5. **Severity derivation** for new requests: 0–10 scale from days
   without supply, low remaining storage, and vulnerability flag —
   document the formula in a comment.
6. **Error handlers**: JSON 400/401/403/404/409 with `{error, field?}`,
   HTML fallback page.

## Integration — you merge Suhan's branch (2nd in line)

**Relay protocol (you cannot type into anyone else's chat):** when
Suhan posts `PR feat/w2-algorithms ready to merge` in the team group
chat, **you paste `merge w2` into your own agent chat.** Your agent
then runs exactly:

```bash
git fetch origin
git checkout main && git pull origin main
git merge feat/w2-algorithms --no-edit
python run.py   # smoke test: login page loads, then Ctrl+C
git push origin main
git checkout feat/w1-core && git merge main --no-edit && git push
```

If the merge conflicts: someone crossed zones — inspect both sides,
keep the contract (API.md/SIGNATURES.md) intact, and tell me what you
fixed. Continue your own work on `feat/w1-core` afterward.

## Done when

`python run.py` → all three demo logins work → register a new resident
works → restart server → data still there. Report:
`PR feat/w1-core ready to merge` — then post it in the team group
chat. **Mayur** will paste `merge w1` into his own agent chat to
merge your branch. Keep `feat/w1-core` green until you confirm it
landed.
