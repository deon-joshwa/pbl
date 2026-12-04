# WORKSTREAMS.md — Who Does What (read this FIRST)

**Project:** AquaPriority — Smart Emergency Water Distribution &
Shortage Management System
**Repo:** https://github.com/deon-joshwa/pbl · **Stack:** Python Flask +
SQLite + vanilla HTML/CSS/JS · **No MySQL, no Node, no map APIs.**

Every AI agent MUST read this file plus its own `tasks/WN_NAME.md`
before writing any code.

---

## 0. Prerequisites (each human installs once)

| Tool | Version | Check | Install |
|------|---------|-------|---------|
| Python | 3.10+ (tick "Add to PATH") | `python --version` | python.org/downloads |
| Git | 2.x | `git --version` | git-scm.com |
| Editor + AI agent | — | — | your existing setup |
| Browser | Chrome/Edge/Firefox | — | for `http://127.0.0.1:5000` |

**Do NOT install:** MySQL, Node.js, npm, Docker, map API keys.

```bash
git clone https://github.com/deon-joshwa/pbl.git
cd pbl
pip install -r requirements.txt     # Flask only
python run.py                       # → http://127.0.0.1:5000 (login page)
```
Optional for tests: `pip install pytest`

**If any prerequisite fails, STOP and tell the human — don't code into
a broken environment.**

---

## 1. Ownership map — ONE FILE, ONE OWNER

| Track | Person | Owns (exclusive write access) | Scope |
|-------|--------|-------------------------------|-------|
| **W1 — Core & Auth** | **Mayank** | `app/__init__.py`, `app/auth.py`, `app/core/**`, `app/main.py`, `schema.sql`, `seed/**` | Flask app factory, SQLite helpers, login/register/logout, role decorators, error handlers, seed data (10 localities, 3 tankers, 25-node/40-edge graph, demo accounts) |
| **W2 — Algorithms (DSA)** | **Suhan** | `algorithms/**`, `tests/**` | The 7 structures: hash store, FIFO queue, max heap, greedy allocator, Dijkstra graph, linked-list audit log, BST history — pure Python + pytest tests |
| **W3 — Resident + Operator** | **Mayur** | `app/routes_resident.py`, `app/routes_operator.py`, `templates/resident/**`, `templates/operator/**`, `static/js/resident.js`, `static/js/operator.js` | Both portals per `API.md`: request form, status tracker, history; delivery list, routes, status transitions, confirmation |
| **W4 — Admin + Docs** | **Deon** | `app/routes_admin.py`, `templates/admin/**`, `templates/algorithms.html`, `static/js/admin.js`, `README.md` | Ranked board, fleet management, auto/manual allocation, delivery monitor, CSV export, Algorithms page, final README |

**Shared files (read-only for everyone except noted):**
- `templates/base.html`, `static/css/tokens.css` — **frozen**; created in Phase 0, change only via `HANDOFF.md` consensus
- `SIGNATURES.md`, `API.md`, `schema.sql` — contracts; **never edited** without a `HANDOFF.md` note agreed by track owner
- `HANDOFF.md` — anyone may **append** to it (never rewrite others' entries)

**Golden rules**
1. Only edit files in your zone. Cross-zone need → append to `HANDOFF.md`.
2. Never commit to `main`. Never force-push. Never revert others' work.
3. Code against `API.md` + `SIGNATURES.md` only — don't invent interfaces.
4. Small, atomic commits with `wN:` prefix (`w2: heap tie-break`).
5. After each merge to main: `git pull origin main` before your next chunk.

---

## 2. Git workflow — separate branches, no collisions

```
main  ← no direct commits, ever
 ├── feat/w1-core        (Mayank)
 ├── feat/w2-algorithms  (Suhan)
 ├── feat/w3-portals     (Mayur)
 └── feat/w4-admin       (Deon)
```

```bash
git checkout -b feat/wN-<track>        # create YOUR branch from main
git add -A && git commit -m "wN: ..."  # small commits
git push -u origin feat/wN-<track>     # push often
```

**Integration — merge order is fixed: Suhan → Mayank → Mayur → Deon**
**and each merge is run by the NEXT person's AI agent — nobody merges
by hand and nobody types into anyone else's chat.** Signals travel
through the team group chat (WhatsApp/Telegram): the finishing person
posts `PR <branch> ready to merge` → the next person pastes their
trigger command **into their own agent chat**:

1. Suhan posts ready → **Mayank** pastes `merge w2` → Mayank's agent runs the merge block in `tasks/W1_MAYANK.md`
2. Mayank posts ready → **Mayur** pastes `merge w1` → Mayur's agent runs the block in `tasks/W3_MAYUR.md`
3. Mayur posts ready → **Deon** pastes `merge w3` → Deon's agent runs the block in `tasks/W4_DEON.md`
4. Deon's work done → **Deon** pastes `merge w4 — final` → agent merges + full end-to-end verification

Each merge block: fetch → checkout main → merge `feat/wN-*` → smoke
test (`python run.py` + 3 logins) → push → sync own branch.

- One merge at a time; others run `git pull origin main` via their integration block before continuing
- If a merge conflicts: someone crossed zones — fix the boundary, keep
  `API.md`/`SIGNATURES.md` intact, and report what was fixed

---

## 3. UI standard (all portals — one product)

- **Bright blue header & accents** · **white / pale gray backgrounds**
  · **dark blue text** · **yellow primary action buttons**
- Card-based layouts, subtle borders/shadows, crisp sans-serif
- Fully responsive desktop + mobile — **no horizontal scrolling**
  (tables scroll only inside their card wrapper)
- Shared components from `static/css/tokens.css`:
  buttons, tables, badges, form inputs, and status pills
  **Requested → Prioritized → Dispatched → En route → Fulfilled**
- **Loading, empty, and error states on every screen**, inline validation
- All pages extend `templates/base.html`
- Never present routes/GPS/deliveries as live municipal data —
  footer already labels everything as simulated; keep that framing

---

## 4. Simultaneity — you are never blocked

- Phase 0 shipped **stubs with exact signatures**, so all 4 agents can
  start the same day with zero waiting.
- W3/W4 call W2's functions per `SIGNATURES.md` — if a stub raises
  `NotImplementedError`, that's expected until Suhan's merge; keep
  building your own code around the contract.
- Need W1's auth before it's merged? Guard your routes with the role
  decorators per `API.md` — they exist as documented.

---

## 5. Definition of done (final product)

- [ ] `pip install -r requirements.txt && python run.py` works from a clean clone
- [ ] Submit request → see rank → allocate tanker → dispatched → en route → delivered → record in history
- [ ] Data persists across restarts
- [ ] All 3 roles usable, demo logins in README
- [ ] All 7 algorithms wired to real behavior, in-app Algorithms page
- [ ] CSV report exports
- [ ] README: setup, credentials, architecture, limitations
- [ ] `pytest tests/ -v` green
