import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from router import route


def P(**kw):
    base = {
        "name": "p",
        "local": False,
        "vision": False,
        "enabled": True,
        "cost": 1,
        "quality": 5,
        "free_left": 10,
    }
    base.update(kw)
    return base


def test_basic_cheapest():
    providers = [P(name="a", cost=5), P(name="b", cost=2)]
    assert route({}, providers) == "b"


def test_disabled_excluded():
    providers = [P(name="a", enabled=False), P(name="b")]
    assert route({}, providers) == "b"


def test_private_requires_local():
    providers = [P(name="a", local=False), P(name="b", local=True)]
    assert route({"private": True}, providers) == "b"


def test_vision_requires_vision():
    providers = [P(name="a", vision=False), P(name="b", vision=True)]
    assert route({"vision": True}, providers) == "b"


def test_max_cost():
    providers = [P(name="a", cost=10), P(name="b", cost=3)]
    assert route({"max_cost": 5}, providers) == "b"


def test_min_quality():
    providers = [P(name="a", quality=2), P(name="b", quality=5)]
    assert route({"min_quality": 4}, providers) == "b"


def test_free_nonlocal_exhausted():
    providers = [P(name="a", local=False, cost=0, free_left=0), P(name="b", cost=1)]
    assert route({}, providers) == "b"


def test_free_nonlocal_with_quota():
    providers = [P(name="a", local=False, cost=0, free_left=3)]
    assert route({}, providers) == "a"


def test_tie_quality_then_name():
    providers = [
        P(name="b", cost=2, quality=3),
        P(name="a", cost=2, quality=5),
        P(name="c", cost=2, quality=5),
    ]
    # cost tie -> higher quality (a,c) -> name asc (a)
    assert route({}, providers) == "a"


def test_none_when_empty():
    assert route({}, []) is None


def test_no_mutation():
    task = {"private": True}
    providers = [P(name="a", local=True)]
    orig_task = dict(task)
    orig_prov = [dict(p) for p in providers]
    route(task, providers)
    assert task == orig_task
    assert providers == orig_prov


def test_local_free_exhausted_still_ok():
    # local provider with free_left 0 and cost 0 should still be eligible
    providers = [P(name="a", local=True, cost=0, free_left=0)]
    assert route({}, providers) == "a"
