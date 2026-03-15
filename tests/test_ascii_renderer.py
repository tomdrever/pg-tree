from pg_tree.models import PGForest, PGRecord
from pg_tree.renderers.ascii_tree import AsciiTreeRenderer, _CMD_MAX_LEN


def make_forest(*specs):
    """specs: (id, pp, pn, vn, cl)"""
    records = []
    for spec in specs:
        id_, pp = spec[0], spec[1] if len(spec) > 1 else None
        pn = spec[2] if len(spec) > 2 else None
        vn = spec[3] if len(spec) > 3 else None
        cl = spec[4] if len(spec) > 4 else None
        records.append(PGRecord(id=id_, parent_id=pp, name=pn, version=vn, command=cl))
    return PGForest(records)


renderer = AsciiTreeRenderer()


def test_single_node():
    forest = make_forest(("bwa", None, "bwa", "0.7.17"))
    out = renderer.render(forest)
    assert out == "bwa  (v0.7.17)"


def test_linear_three():
    forest = make_forest(
        ("bwa", None, "bwa"),
        ("sort", "bwa", "samtools"),
        ("markdup", "sort", "picard"),
    )
    lines = renderer.render(forest).splitlines()
    assert lines[0] == "bwa"
    assert lines[1] == "└── samtools"
    assert lines[2] == "    └── picard"


def test_branching_connectors():
    forest = make_forest(
        ("bwa", None, "bwa"),
        ("sort_c", "bwa", "sort_coord"),
        ("sort_n", "bwa", "sort_name"),
    )
    lines = renderer.render(forest).splitlines()
    assert lines[0] == "bwa"
    assert lines[1] == "├── sort_coord"
    assert lines[2] == "└── sort_name"


def test_last_child_uses_corner():
    forest = make_forest(("a",), ("b", "a"), ("c", "a"))
    lines = renderer.render(forest).splitlines()
    # b comes before c alphabetically; c is last
    assert "└── c" in lines[-1]


def test_show_cmd_appends_line():
    forest = make_forest(("bwa", None, "bwa", None, "bwa mem ref.fa reads.fq"))
    out = renderer.render(forest, show_cmd=True)
    assert "[cmd: bwa mem ref.fa reads.fq]" in out


def test_show_cmd_truncates_long_cl():
    long_cl = "x" * 200
    forest = make_forest(("bwa", None, "bwa", None, long_cl))
    out = renderer.render(forest, show_cmd=True)
    assert "..." in out
    cmd_line = [l for l in out.splitlines() if "[cmd:" in l][0]
    # the [cmd: prefix + content should not exceed a reasonable length
    assert len(cmd_line.strip()) <= _CMD_MAX_LEN + len("[cmd: ]")


def test_disconnected_trees_blank_line_separator():
    forest = make_forest(("a",), ("x",))
    out = renderer.render(forest)
    assert "\n\n" in out
    parts = out.split("\n\n")
    assert len(parts) == 2


def test_version_in_label():
    forest = make_forest(("bwa", None, "bwa", "0.7.17"))
    out = renderer.render(forest)
    assert "(v0.7.17)" in out


def test_no_version_when_none():
    forest = make_forest(("bwa", None, "bwa", None))
    out = renderer.render(forest)
    assert "(v" not in out


def test_pipe_prefix_for_middle_child():
    forest = make_forest(
        ("root",),
        ("a", "root"),
        ("b", "root"),
        ("c", "root"),
        ("a_child", "a"),
    )
    lines = renderer.render(forest).splitlines()
    # a_child should be under a which is not the last sibling — prefix should include │
    a_child_line = next(l for l in lines if "a_child" in l)
    assert "│" in a_child_line
