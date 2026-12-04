# tasks/W4_DEON.md — W4 · Admin Dashboard + Docs

**Owner:** Deon · **Branch:** `feat/w4-admin` · **Merge order:** 4th (last)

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
 ├── feat/w3-portals     (Mayur)
 └── feat/w4-admin       (Deon — you)
```

Create your branch from main first: `git checkout -b feat/w4-admin`.
Commit small and often: `git add -A && git commit -m "w4: ..." && git push -u origin feat/w4-admin`.
Never commit to `main`, never force-push, never edit files outside
your zone. Before starting each new chunk after someone's merge, run
`git pull origin main`. Merge order: Suhan → Mayank → Mayur → Deon — **you are last**, so all contracts will be implemented when you integrate.

## Your zone (exclusive write access)

`app/routes_admin.py`, `templates/admin/**`, `templates/algorithms.html`,
`static/js/admin.js`, `README.md`

Read `WORKSTREAMS.md`, `API.md` (§Admin), and `SIGNATURES.md` first.
You are Deon's AI agent. Need a change outside your zone? Append to
`HANDOFF.md` — never edit others' files.

## Scope

**Admin dashboard** (`/admin` + `/api/admin/*` per API.md §Admin):
- **Stats row:** total requests, pending, active deliveries, fulfilled,
  fleet available, litres delivered
- **Ranked request board:** heap order with priority scores, status
  pills, locality, volume, wait — the visible effect of the max heap
- **Intake queue view:** FIFO order (queue effect made visible)
- **Fleet management:** 3 tankers with capacity/status; PATCH
  availability (available / assigned / maintenance)
- **Allocation:** "Auto-allocate" button (greedy via W2's `allocate()` +
  Dijkstra route via `shortest_path()`) and **manual** allocate
  (pick request + tanker). Show **partial fulfilment explicitly**
  (covered vs pending litres, request marked `partial`)
- **Active delivery monitor:** deliveries with status, progress pills,
  route, timestamps
- **Report export:** CSV per API.md columns, `text/csv` attachment
- Loading, empty, and error states on every screen; inline validation

**Algorithms page** (`/algorithms`, `templates/algorithms.html`):
- Explain all 7 structures: what it is, where it's used here, why it
  fits, complexity (from SIGNATURES.md header comments)
- Include the worked examples: priority scores 18.7/13.7/10.4, greedy
  10k→B, 6k→A, 3k→C with 2,000 L unused, Dijkstra sample
- Label everything as **simulated data — not live municipal records**

**README.md** (final, for graders):
- What the project is + screenshot placeholder
- Exact setup: prerequisites, clone, `pip install -r requirements.txt`,
  `python run.py`, open http://127.0.0.1:5000
- **Demo credentials table** (clearly labeled demo accounts)
- Features per portal · DSA table (structure → purpose → complexity)
- Architecture (modules, flow: request → queue → heap → greedy →
  Dijkstra → audit → BST history)
- Limitations: synthetic demand, no live GPS, greedy ≠ optimal, no
  payments/SMS, simulated road graph
- Team credits (Asher Pinto, Mayank R Chavhan, Suhan Roy Lewis,
  Deon Joshua Fernandes, Mayur D R) + guide Dr. Anisha Prima Rodrigues

## UI standard (shared — one product with Mayur's portals)

- Bright blue header & accents · white/pale gray backgrounds · dark
  blue text · **yellow primary action buttons**
- Cards with subtle borders/shadows, crisp sans-serif; responsive on
  desktop and mobile with **no horizontal scrolling** (tables scroll
  only inside their card wrapper)
- Use shared tokens from `static/css/tokens.css` — do not fork the CSS
- All pages extend `templates/base.html`
- Status pills: Requested → Prioritized → Dispatched → En route → Fulfilled

## Integration — you merge Mayur's branch, then your own (you're last)

**Relay protocol (you cannot type into anyone else's chat):** when
Mayur posts `PR feat/w3-portals ready to merge` in the team group
chat, **you paste `merge w3` into your own agent chat.** Your agent
then runs exactly:

```bash
git fetch origin
git checkout main && git pull origin main
git merge feat/w3-portals --no-edit
python run.py   # smoke test: all 3 portals, then Ctrl+C
git push origin main
git checkout feat/w4-admin && git merge main --no-edit && git push
```

When your own work is done, paste **`merge w4 — final`** into your
own agent chat: same block with `feat/w4-admin`, then the
**full verification**:
submit request → rank → auto-allocate → operator delivers → record in
history → CSV export → restart server → data persists. Report the
final status. If any merge conflicts: keep contracts intact, tell me
what you fixed.

## Done when

Full workflow verified: submit (as resident) → see rank → auto-allocate
→ operator advances to fulfilled → record appears in admin history →
CSV exports. README complete. Report:
`PR feat/w4-admin ready to merge`.
