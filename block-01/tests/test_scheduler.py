import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scheduler import pick


def test_not_available():
    jobs = [{"id": "a", "priority": 1, "cost": 1, "state": "queued"}]
    assert pick(jobs, False, 10) is None


def test_basic_higher_priority():
    jobs = [
        {"id": "a", "priority": 1, "cost": 2, "state": "queued"},
        {"id": "b", "priority": 5, "cost": 2, "state": "queued"},
    ]
    assert pick(jobs, True, 10) == "b"


def test_tie_input_order():
    jobs = [
        {"id": "a", "priority": 5, "cost": 2, "state": "queued"},
        {"id": "b", "priority": 5, "cost": 2, "state": "queued"},
    ]
    assert pick(jobs, True, 10) == "a"


def test_queued_only():
    jobs = [
        {"id": "a", "priority": 10, "cost": 1, "state": "done"},
        {"id": "b", "priority": 1, "cost": 1, "state": "queued"},
    ]
    assert pick(jobs, True, 10) == "b"


def test_cost_fit_inclusive():
    jobs = [{"id": "a", "priority": 1, "cost": 5, "state": "queued"}]
    assert pick(jobs, True, 5) == "a"
    assert pick(jobs, True, 4) is None


def test_non_negative_cost():
    jobs = [
        {"id": "a", "priority": 1, "cost": -1, "state": "queued"},
        {"id": "b", "priority": 1, "cost": 0, "state": "queued"},
    ]
    assert pick(jobs, True, 10) == "b"


def test_integer_cost():
    jobs = [
        {"id": "a", "priority": 1, "cost": 2.0, "state": "queued"},
        {"id": "b", "priority": 1, "cost": 2, "state": "queued"},
    ]
    assert pick(jobs, True, 10) == "b"


def test_no_mutation():
    jobs = [{"id": "a", "priority": 1, "cost": 2, "state": "queued"}]
    original = [dict(j) for j in jobs]
    pick(jobs, True, 10)
    assert jobs == original


def test_empty():
    assert pick([], True, 10) is None


def test_remaining_zero_cost_zero():
    jobs = [{"id": "a", "priority": 1, "cost": 0, "state": "queued"}]
    assert pick(jobs, True, 0) == "a"
