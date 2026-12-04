"""Unit tests for algorithms/audit_list.py (DeliveryLog)."""

from algorithms.audit_list import DeliveryLog


def test_empty_log():
    log = DeliveryLog()
    assert log.size() == 0
    assert len(log) == 0
    assert log.latest() is None
    assert log.to_list() == []


def test_append_chronological_and_latest():
    log = DeliveryLog()
    e1 = {"event": "submitted", "request_id": 1}
    e2 = {"event": "prioritized", "request_id": 1}
    e3 = {"event": "allocated", "request_id": 1, "tanker_id": 2}
    e4 = {"event": "fulfilled", "request_id": 1, "tanker_id": 2}

    log.append(e1)
    assert log.latest() == e1
    assert log.size() == 1

    log.append(e2)
    log.append(e3)
    log.append(e4)

    assert log.size() == 4
    assert len(log) == 4
    assert log.latest() == e4
    assert log.to_list() == [e1, e2, e3, e4]
