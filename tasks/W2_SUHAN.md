# tasks/W2_SUHAN.md — W2 · Algorithms (DSA)

**Owner:** Suhan · **Branch:** `feat/w2-algorithms` · **Merge order:** 1st

## Prerequisites (run first)

Clone the repo, run `pip install -r requirements.txt`, confirm
`python run.py` starts the app at http://127.0.0.1:5000 (login page),
then Ctrl+C. Also run `pip install pytest`. Requires Python 3.10+ on
PATH and Git installed. **If any prerequisite fails, stop and tell me
what to fix before writing code.**

## Git workflow (all work on your branch — `main` accepts no direct commits)

```
main  ← no direct commits, ever
 ├── feat/w1-core        (Mayank)
 ├── feat/w2-algorithms  (Suhan — you)
 ├── feat/w3-portals     (Mayur)
 └── feat/w4-admin       (Deon)
```

Create your branch from main first: `git checkout -b feat/w2-algorithms`.
Commit small and often: `git add -A && git commit -m "w2: ..." && git push -u origin feat/w2-algorithms`.
Never commit to `main`, never force-push, never edit files outside
your zone. Before starting each new chunk after someone's merge, run
`git pull origin main`. Merge order: **you are first** (Suhan → Mayank → Mayur → Deon).

## Your zone (exclusive write access)

`algorithms/**`, `tests/**`

Read `WORKSTREAMS.md` and `SIGNATURES.md` first. You are Suhan's AI
agent. Need a change outside your zone? Append to `HANDOFF.md` — never
edit others' files.

## Scope — implement all 7 modules as **pure Python (no Flask, no SQLite)**

`SIGNATURES.md` is your exact interface contract. Match it signature
for signature. Each module needs comments explaining **why this
structure fits this operation** (graded requirement):

1. `hash_store.py` — hash map, O(1) request lookup by id/locality
2. `intake_queue.py` — FIFO queue for new requests, O(1) enqueue/dequeue
3. `priority_heap.py` — max heap; `priority_score = 0.5*severity +
   0.3*wait_hours + 0.2*population/1000`; tie-break = longer wait wins
4. `allocation.py` — greedy first-fit decreasing; tankers sorted
   10,000 → 6,000 → 3,000 L, largest to top request first; **explicit
   partial fulfilment** (`fulfilled`, `pending_l`)
5. `road_graph.py` — undirected weighted graph + Dijkstra; edge
   weights = road km; tie-break = lexicographically smallest path
6. `audit_list.py` — linked list, O(1) append, chronological records
7. `history_bst.py` — BST keyed by ISO timestamp; `search_range`
   inclusive, sorted ascending

**Worked examples that MUST pass tests** (from the presentation):
- Priority scores: B(7, 50h, 800) = **18.7**, A(9, 30h, 1200) =
  **13.7**, C(8, 20h, 2000) = **10.4** → extract order B, A, C
- Greedy: B needs 9,000 / A needs 5,000 / C needs 3,000 →
  10k→B(9,000), 6k→A(5,000), 3k→C(3,000), **unused = 2,000 L**
- Dijkstra: a small hand-built graph with a known shortest path

## Testing

- One `tests/test_<module>.py` per module
- `pytest tests/ -v` must be **all green** before you report done
- Include edge cases: empty queue, extract from empty heap, unreachable
  node, partial allocation, duplicate timestamps in BST

## Integration — you are FIRST, so nobody merges for you

**Relay protocol:** post `PR feat/w2-algorithms ready to merge` in the
team group chat — **Mayank** then pastes `merge w2` into his own agent
chat, and his agent merges your branch. Your job meanwhile: keep
`feat/w2-algorithms` green and ready — all tests passing, pushed, no
conflicts with `main`. If `main` changes before your merge, run
`git pull origin main` and resolve quickly (you own `algorithms/**`
and `tests/**` only).

## Done when

All tests green, stubs replaced with real implementations, docstrings
explain each structure's justification. Report:
`PR feat/w2-algorithms ready to merge` — and stay available until I
confirm the merge landed.
