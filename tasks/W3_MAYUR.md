# tasks/W3_MAYUR.md — W3 · Resident + Operator Portals

**Owner:** Mayur · **Branch:** `feat/w3-portals` · **Merge order:** 3rd

## Prerequisites (run first)

Clone the repo, run `pip install -r requirements.txt`, confirm
`python run.py` starts the app at http://127.0.0.1:5000 (login page),
then Ctrl+C. Requires Python 3.10+ on PATH and Git installed.
**If any prerequisite fails, stop and tell me what to fix before
writing code.**

## Git workflow (all work on your branch — `main` accepts no direct commits)

```
main  ← no direct commits, ever
 ├── feat/w1-core        (Mayank)
 ├── feat/w2-algorithms  (Suhan)
 ├── feat/w3-portals     (Mayur — you)
 └── feat/w4-admin       (Deon)
```

Create your branch from main first: `git checkout -b feat/w3-portals`.
Commit small and often: `git add -A && git commit -m "w3: ..." && git push -u origin feat/w3-portals`.
Never commit to `main`, never force-push, never edit files outside
your zone. Before starting each new chunk after someone's merge, run
`git pull origin main`. Merge order: Suhan → Mayank → Mayur → Deon.

## Your zone (exclusive write access)

`app/routes_resident.py`, `app/routes_operator.py`,
`templates/resident/**`, `templates/operator/**`,
`static/js/resident.js`, `static/js/operator.js`

Read `WORKSTREAMS.md`, `API.md` (§Resident, §Operator), and
`SIGNATURES.md` first. You are Mayur's AI agent. Need a change outside
your zone? Append to `HANDOFF.md` — never edit others' files.

## Scope

**Resident portal** (`templates/resident/`, `/` + `/api/requests*`):
- Dashboard: my requests list with status pills, priority rank, and a
  5-step tracker (Requested → Prioritized → Dispatched → En route → Fulfilled)
- Shortage request form: locality (dropdown of 10 seed localities),
  household size, required volume (L), days without supply, storage
  remaining (L), vulnerability — **inline validation** per `API.md` rules
- Request detail: rank position, delivery info, route (when allocated)
- Request history table (empty state when none)
- Loading, empty, and error states on every screen

**Operator portal** (`templates/operator/`, `/operator` + `/api/deliveries*`):
- Assigned deliveries: quantity, request locality, status pill
- Suggested route displayed step-by-step (route_path nodes + distance)
- Status buttons: Dispatched → En route → Delivered (correct
  transitions only; disable invalid ones with a hint)
- On delivery: record actual volume + recipient confirmation (inline
  validation; `actual_volume_l ≤ allocated_volume_l`)
- Loading, empty, and error states on every screen

**Consume auth from W1** (`app.auth` role decorators) and follow
`API.md` exactly — W1/W2/W4 code against the same contract.

## UI standard (shared — one product with the admin dashboard)

- Bright blue header & accents · white/pale gray backgrounds · dark
  blue text · **yellow primary action buttons**
- Cards with subtle borders/shadows, crisp sans-serif; responsive on
  desktop and mobile with **no horizontal scrolling** (tables scroll
  only inside their card wrapper)
- Use shared tokens from `static/css/tokens.css` for buttons, tables,
  badges, form inputs, and status pills — do not fork the CSS
- All pages extend `templates/base.html`
- Simulated-data framing only — never imply live GPS/municipal data

## Integration — you merge Mayank's branch (3rd in line)

**Relay protocol (you cannot type into anyone else's chat):** when
Mayank posts `PR feat/w1-core ready to merge` in the team group chat,
**you paste `merge w1` into your own agent chat.** Your agent then
runs exactly:

```bash
git fetch origin
git checkout main && git pull origin main
git merge feat/w1-core --no-edit
python run.py   # smoke test: all 3 demo logins work, then Ctrl+C
git push origin main
git checkout feat/w3-portals && git merge main --no-edit && git push
```

If the merge conflicts: someone crossed zones — inspect both sides,
keep the contract (API.md/SIGNATURES.md) intact, and tell me what you
fixed. Continue your own work on `feat/w3-portals` afterward.

## Done when

Login as `resident-demo` → submit a request → see it ranked with
tracker → login as `operator-demo` → see assignment + route → advance
status to fulfilled with volume + confirmation. Report:
`PR feat/w3-portals ready to merge` — then post it in the team group
chat. **Deon** will paste `merge w3` into his own agent chat to merge
your branch. Keep `feat/w3-portals` green until you confirm it landed.
