# AquaPriority — Smart Emergency Water Distribution & Shortage Management System

> **Status:** Phase 0 (skeleton + contracts). Final README is owned by
> Deon (W4) — see `tasks/W4_DEON.md`.

A Flask + SQLite prototype that prioritises emergency water-shortage
requests, allocates tankers greedily, and routes deliveries over a
**simulated** Mangaluru road network. Built for course-level PBL,
Dept. of ICBS, St Joseph Engineering College, Mangaluru.

## Quick start (Phase 0)

```bash
pip install -r requirements.txt   # Flask only
python run.py                     # → http://127.0.0.1:5000
```

Requires Python 3.10+.

## Team & workstreams

See **[WORKSTREAMS.md](WORKSTREAMS.md)** — ownership map, git workflow,
UI standard — and your task brief in `tasks/`.

| Track | Owner | Branch |
|-------|-------|--------|
| W1 Core & Auth | Mayank | `feat/w1-core` |
| W2 Algorithms (DSA) | Suhan | `feat/w2-algorithms` |
| W3 Resident + Operator | Mayur | `feat/w3-portals` |
| W4 Admin + Docs | Deon | `feat/w4-admin` |

Contracts: [API.md](API.md) (HTTP interface) ·
[SIGNATURES.md](SIGNATURES.md) (algorithm interfaces) ·
[schema.sql](schema.sql) (database)

## Simulated data notice

All localities, road distances, requests, and deliveries are **simulated
test data** — not live municipal records, GPS, or field measurements.
