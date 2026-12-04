"""Unit tests for algorithms/road_graph.py (RoadGraph & shortest_path)."""

import math
import pytest

from algorithms.road_graph import RoadGraph, shortest_path


def _sample_graph() -> RoadGraph:
    g = RoadGraph()
    g.add_edge("depot", "j1", 2.0)
    g.add_edge("j1", "j2", 1.5)
    g.add_edge("j2", "kadri", 1.0)
    g.add_edge("depot", "j3", 3.5)
    g.add_edge("j3", "kadri", 2.5)
    g.add_edge("kadri", "bejai", 2.2)
    return g


def test_hand_built_graph_shortest_path():
    g = _sample_graph()
    # depot -> j1 -> j2 -> kadri = 4.5 km beats depot -> j3 -> kadri = 6.0 km
    path, dist = shortest_path(g, "depot", "kadri")
    assert path == ["depot", "j1", "j2", "kadri"]
    assert dist == 4.5

    # Undirected symmetry: reverse query yields reverse path
    rev_path, rev_dist = shortest_path(g, "kadri", "depot")
    assert rev_path == ["kadri", "j2", "j1", "depot"]
    assert rev_dist == 4.5


def test_unreachable_and_missing_and_same_node():
    g = _sample_graph()
    g.add_node("island")

    path, dist = shortest_path(g, "depot", "island")
    assert path == []
    assert math.isinf(dist)

    assert shortest_path(g, "unknown", "kadri") == ([], float("inf"))
    assert shortest_path(g, "depot", "unknown") == ([], float("inf"))
    assert shortest_path(g, "depot", "depot") == (["depot"], 0.0)


def test_tie_break_lexicographically_smallest_path():
    g = RoadGraph()
    # Two equal 4.0 km routes: depot -> b -> dst vs depot -> a -> dst
    g.add_edge("depot", "b", 2.0)
    g.add_edge("b", "dst", 2.0)
    g.add_edge("depot", "a", 2.0)
    g.add_edge("a", "dst", 2.0)

    path, dist = shortest_path(g, "depot", "dst")
    assert dist == 4.0
    assert path == ["depot", "a", "dst"]


def test_tie_break_multi_hop_vs_direct():
    g = RoadGraph()
    # Equal distance 0.3: depot->a->b->dst (0.1+0.1+0.1) vs depot->c->dst (0.15+0.15)
    g.add_edge("depot", "c", 0.15)
    g.add_edge("c", "dst", 0.15)
    g.add_edge("depot", "a", 0.1)
    g.add_edge("a", "b", 0.1)
    g.add_edge("b", "dst", 0.1)

    path, dist = shortest_path(g, "depot", "dst")
    assert dist == 0.3
    assert path == ["depot", "a", "b", "dst"]


def test_non_positive_edge_weight_raises():
    g = RoadGraph()
    with pytest.raises(ValueError):
        g.add_edge("a", "b", 0)
    with pytest.raises(ValueError):
        g.add_edge("a", "b", -2.5)
