# AquaPriority — Smart Emergency Water Distribution & Shortage Management System

> **Status:** Course-level PBL prototype · Dept. of ICBS, St Joseph Engineering College, Mangaluru  
> **Stack:** Python Flask + SQLite + vanilla HTML/CSS/JS — **no MySQL, no Node, no map APIs**  
> **Simulated data only** — not live municipal records

---

## What is this?

AquaPriority is a Flask web application that helps a municipal water authority prioritise emergency water-shortage requests, allocate tankers greedily, and route deliveries over a simulated Mangaluru road network.

| Resident portal | Operator portal | Admin dashboard |
|---|---|---|
| Submit shortage requests with vulnerability details | View assigned deliveries with routes | Ranked board (max-heap priority) |
| Track request status & history | Update delivery status (dispatched → en route → fulfilled) | FIFO intake queue |
| | Confirm delivery with actual volume | Fleet management (3 tankers) |
| | | Auto & manual allocation with explicit partial fulfilment |
| | | Active delivery monitor |
| | | CSV report export |

<details>
<summary>📸 Screenshot placeholder</summary>
<p><em>Insert dashboard screenshot here (admin ranked board + allocation panel).</em></p>
</details>

---

## Quick start (exact commands)

```bash
# 0. Prerequisites
#   - Python 3.10+ (tick "Add to PATH" on Windows)
#   - Git 2.x

# 1. Clone
git clone https://github.com/deon-joshwa/pbl.git
cd pbl

# 2. Install (Flask only)
pip install -r requirements.txt

# 3. Run
python run.py          # → http://127.0.0.1:5000

# 4. Open the login page and sign in with a demo account (see below)
```

**Requirements:** `requirements.txt` contains only `flask` — no heavy deps.  
**Database:** SQLite file `aqua.db` is created & seeded on first run (idempotent).  
**Data persists** across restarts — the `.gitignore` excludes `aqua.db` so your local data stays local.

---

## Demo credentials (seeded accounts)

> ⚠️ **These are demo accounts for grading / local testing only.**  
> Passwords are intentionally weak; do **not** use in production.

| Role | Username | Password | Portal |
|---|---|---|---|
| **Resident** | `resident_demo` | `demo123` | `/` (dashboard) |
| **Operator** | `operator_demo` | `demo123` | `/operator` |
| **Admin** | `admin_demo` | `demo123` | `/admin`, `/algorithms` |

*Exact usernames/passwords come from the seed script (W1 — Mayank). If they differ, the seed data is the source of truth.*

---

## Features per portal

### Resident (`/`)
- **Submit request** — locality, household size, required volume, days without supply, storage remaining, vulnerability tier.
- **Status tracker** — real-time progress: `Requested → Prioritized → Dispatched → En route → Fulfilled`.
- **History** — all past submissions with delivery details.

### Operator (`/operator`)
- **Assigned deliveries** — list with route, distance, planned/actual volume.
- **Status transitions** — `Prioritized → Dispatched → En route → Fulfilled` (invalid transitions rejected 400).
- **Delivery confirmation** — record actual volume ≤ allocated volume + recipient name.

### Admin (`/admin` + `/algorithms`)
- **Stats row** — total / pending / active / fulfilled / fleet available / litres delivered.
- **Ranked request board** — max-heap order with priority scores, status pills, locality, volume, wait.
- **Intake queue** — FIFO arrival order (fairness visibility).
- **Fleet management** — 3 tankers (3k/6k/10k L); PATCH status: `available | assigned | maintenance`.
- **Allocation**
  - **Auto** — greedy first-fit decreasing via W2's `allocate()` + Dijkstra route.
  - **Manual** — pick request + tanker; explicit partial fulfilment (covered vs pending litres, request marked `partial`).
- **Delivery monitor** — active + recent deliveries with route, timestamps, progress pills.
- **CSV export** — `aquapriority-report.csv` with API.md columns; optional `?from=&to=` date filter.
- **Algorithms page** (`/algorithms`) — all 7 structures, complexities, worked examples, labelled simulated.

---

## DSA table (structure → purpose → complexity)

| # | Structure | Module | Purpose in AquaPriority | Key Complexity |
|---|---|---|---|---|
| 1 | **Hash Map** | `algorithms/hash_store.py` | O(1) request lookup by ID & locality | put/get/remove O(1) avg |
| 2 | **FIFO Queue** | `algorithms/intake_queue.py` | Fair arrival-order intake | enqueue/dequeue/peek O(1) |
| 3 | **Max Heap** | `algorithms/priority_heap.py` | Dynamic emergency triage ranking | insert/extract/update O(log N) |
| 4 | **Greedy Allocator** | `algorithms/allocation.py` | First-fit decreasing tanker assignment | O(M log M + N·M) |
| 5 | **Road Graph + Dijkstra** | `algorithms/road_graph.py` | Shortest depot→locality route (25 nodes, 40 edges) | O((V+E) log V) |
| 6 | **Linked List** | `algorithms/audit_list.py` | Append-only audit trail | append O(1) |
| 7 | **BST** | `algorithms/history_bst.py` | Timestamp-indexed history search | insert/search/range O(log K) avg |

Run `pytest tests/ -v` to verify the two worked examples from the presentation:
- Priority scores: **B=18.7 → A=13.7 → C=10.4** (extract order B→A→C)
- Greedy allocation: **10k→B(9,000), 6k→A(5,000), 3k→C(3,000)** → **2,000 L unused**

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Flask App (app/__init__.py)             │
│  Blueprints: auth • resident • operator • admin                 │
└─────────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│   Resident    │    │   Operator    │    │    Admin      │
│   Portal      │    │   Portal      │    │   Dashboard   │
└───────┬───────┘    └───────┬───────┘    └───────┬───────┘
        │                    │                    │
        └────────────────────┼────────────────────┘
                             ▼
              ┌──────────────────────────────┐
              │     SQLite (aqua.db)         │
              │  users • localities •        │
              │  tankers • requests •        │
              │  deliveries • audit_log      │
              └──────────────┬───────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        ▼                    ▼                    ▼
┌───────────────┐  ┌─────────────────┐  ┌─────────────────┐
│  W2 Algorithms│  │   W1 Auth/DB    │  │   W3 Portals    │
│  (pure Python)│  │   Helpers       │  │   (templates)   │
└───────┬───────┘  └─────────────────┘  └─────────────────┘
        │
        ├── hash_store.RequestStore      (O(1) lookup)
        ├── intake_queue.IntakeQueue     (FIFO fairness)
        ├── priority_heap.PriorityHeap   (max-heap triage)
        ├── allocation.allocate()        (greedy + partial)
        ├── road_graph + Dijkstra        (shortest route)
        ├── audit_list.DeliveryLog       (append-only log)
        └── history_bst.HistoryBST       (time-indexed history)
```

### Request lifecycle (single source of truth)

```
requested → prioritized → allocated → dispatched → en_route → fulfilled
                    ↑              (request-level statuses)
                    └─ partial (when pending_l > 0)
```

### Data flow

```
Submit request
     │
     ▼
FIFO Intake Queue (arrival order)
     │
     ▼
Max Heap (priority score = 0.5*severity + 0.3*wait_hours + 0.2*population/1000)
     │
     ▼
Auto-allocate (greedy first-fit decreasing)
     │
     ├── Request: status → allocated / partial
     ├── Tanker: status → assigned
     ├── Delivery row: planned_l, allocated_l, route_path, route_km
     └── Audit log: "allocated" event
     │
     ▼
Operator advances: dispatched → en_route → fulfilled
     │
     ├── Delivery: status + timestamps + actual_volume_l
     ├── Request: status → fulfilled (mirrored)
     └── Audit log: each transition
     │
     ▼
History BST (timestamp search) → CSV report export
```

---

## Limitations (honest & explicit)

| Limitation | Details |
|---|---|
| **Synthetic demand** | All requests, localities, populations, and severity scores are seeded or manually entered for the prototype. No live SCADA / IoT integration. |
| **No live GPS** | Tanker positions, routes, and ETA are computed via Dijkstra on a **simulated 25-node / 40-edge graph**. Not real navigation. |
| **Greedy ≠ optimal** | The allocator is first-fit decreasing — fast and transparent, but not globally optimal (bin-packing is NP-hard). |
| **No payments / SMS** | No billing, no payment gateway, no SMS/WhatsApp notifications. |
| **Simulated road graph** | The 25-node network covers a subset of Mangaluru wards; distances are approximate. |
| **Unbalanced BST** | `HistoryBST` is a plain BST — acknowledged degradation to O(K) worst-case (docstring). |
| **Single-threaded dev server** | `run.py` uses Flask's built-in server — not for production. |

---

## Team & credits

| Track | Owner | Branch |
|---|---|---|
| **W1 — Core & Auth** | **Mayank R Chavhan** | `feat/w1-core` |
| **W2 — Algorithms (DSA)** | **Suhan Roy Lewis** | `feat/w2-algorithms` |
| **W3 — Resident + Operator** | **Mayur D R** | `feat/w3-portals` |
| **W4 — Admin + Docs** | **Deon Joshua Fernandes** | `feat/w4-admin` |

**Concept & coordination:** **Asher Pinto**  
**Faculty guide:** **Dr. Anisha Prima Rodrigues**  
**Department of ICBS, St Joseph Engineering College, Mangaluru**

---

## License

Course project — no licence granted for external use.

---

*Built for learning. Data is simulated. Not for municipal deployment.*