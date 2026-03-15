import warnings

import pytest

from pg_tree.exceptions import CyclicPGGraphError
from pg_tree.models import PGForest, PGRecord


def make_record(id, pp=None, pn=None, vn=None, cl=None):
    return PGRecord(id=id, name=pn, version=vn, command=cl, parent_id=pp)


def test_linear_chain():
    records = [make_record("a"), make_record("b", pp="a"), make_record("c", pp="b")]
    forest = PGForest(records)
    assert [r.id for r in forest.roots()] == ["a"]
    assert [r.id for r in forest.children_of(records[0])] == ["b"]
    assert [r.id for r in forest.children_of(records[1])] == ["c"]
    assert forest.children_of(records[2]) == []


def test_branching():
    records = [
        make_record("a"),
        make_record("b", pp="a"),
        make_record("c", pp="a"),
    ]
    forest = PGForest(records)
    assert [r.id for r in forest.roots()] == ["a"]
    children = [r.id for r in forest.children_of(records[0])]
    assert children == ["b", "c"]  # sorted


def test_disconnected_chains():
    records = [
        make_record("a"),
        make_record("b", pp="a"),
        make_record("x"),
        make_record("y", pp="x"),
    ]
    forest = PGForest(records)
    root_ids = {r.id for r in forest.roots()}
    assert root_ids == {"a", "x"}


def test_orphaned_pp_becomes_root():
    records = [make_record("b", pp="nonexistent")]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        forest = PGForest(records)
    assert len(w) == 1
    assert "unknown" in str(w[0].message).lower()
    assert [r.id for r in forest.roots()] == ["b"]


def test_cyclic_graph_raises():
    records = [make_record("a", pp="b"), make_record("b", pp="a")]
    with pytest.raises(CyclicPGGraphError):
        PGForest(records)


def test_display_name_uses_pn():
    r = PGRecord(id="myid", name="myname")
    assert r.display_name == "myname"


def test_display_name_falls_back_to_id():
    r = PGRecord(id="myid")
    assert r.display_name == "myid"


def test_len():
    records = [make_record("a"), make_record("b", pp="a")]
    assert len(PGForest(records)) == 2
