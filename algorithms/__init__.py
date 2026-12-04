"""AquaPriority algorithm package (owned by Suhan / W2).

All 7 modules are pure Python (no Flask, no SQLite) implementing the
interface contract in SIGNATURES.md:
  hash_store.py    — hash map for O(1) request lookup
  intake_queue.py  — FIFO queue for newly submitted requests
  priority_heap.py — max heap for emergency priority ranking
  allocation.py    — greedy tanker allocation (first-fit decreasing)
  road_graph.py    — graph + Dijkstra shortest delivery route
  audit_list.py    — linked list append-only delivery records
  history_bst.py   — BST for historical search by timestamp
"""

from algorithms.allocation import allocate
from algorithms.audit_list import DeliveryLog
from algorithms.hash_store import RequestStore
from algorithms.history_bst import HistoryBST
from algorithms.intake_queue import IntakeQueue
from algorithms.priority_heap import PriorityHeap, priority_score
from algorithms.road_graph import RoadGraph, shortest_path

__all__ = [
    "RequestStore",
    "IntakeQueue",
    "PriorityHeap",
    "priority_score",
    "allocate",
    "RoadGraph",
    "shortest_path",
    "DeliveryLog",
    "HistoryBST",
]
