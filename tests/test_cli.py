import sys
import subprocess

from conftest import SIMPLE_SAM_HEADER, BRANCHING_SAM_HEADER


def run_pg_tree(*args, stdin_text=None):
    """ Test run pg-tree - builds command `python3 -m pg_tree.cli [args]` """
    result = subprocess.run(
        [sys.executable, "-m", "pg_tree.cli", *args],
        input=stdin_text,
        capture_output=True,
        text=True,
    )
    return result


def test_cli_text_file(tmp_sam_file):
    path = tmp_sam_file(SIMPLE_SAM_HEADER)
    result = run_pg_tree(path)
    assert result.returncode == 0
    assert "bwa" in result.stdout
    assert "samtools" in result.stdout
    assert "picard" in result.stdout


def test_cli_stdin():
    result = run_pg_tree("-", stdin_text=SIMPLE_SAM_HEADER)
    assert result.returncode == 0
    assert "bwa" in result.stdout


def test_cli_default_stdin():
    result = run_pg_tree(stdin_text=SIMPLE_SAM_HEADER)
    assert result.returncode == 0
    assert "bwa" in result.stdout


def test_cli_show_cmd_flag(tmp_sam_file):
    path = tmp_sam_file(SIMPLE_SAM_HEADER)
    result = run_pg_tree("--show-cmd", path)
    assert result.returncode == 0
    assert "[cmd:" in result.stdout


def test_cli_no_pg_lines(tmp_sam_file):
    path = tmp_sam_file("@HD\tVN:1.6\n@SQ\tSN:chr1\tLN:100\n")
    result = run_pg_tree(path)
    assert result.returncode == 0
    assert "no @PG records" in result.stderr


def test_cli_missing_file():
    result = run_pg_tree("/nonexistent/path/file.sam")
    assert result.returncode != 0
    assert "error" in result.stderr.lower()


def test_cli_help():
    result = run_pg_tree("--help")
    assert result.returncode == 0
    assert "--show-cmd" in result.stdout
    assert "SAM/BAM/CRAM" in result.stdout


def test_cli_branching_tree(tmp_sam_file):
    path = tmp_sam_file(BRANCHING_SAM_HEADER)
    result = run_pg_tree(path)
    assert result.returncode == 0
    lines = result.stdout.splitlines()
    # should have ├── for the non-last child
    assert any("├──" in l for l in lines)
    assert any("└──" in l for l in lines)
