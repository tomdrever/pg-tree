import io
import struct
import zlib

import pytest

from pg_tree.parser import detect_input_type, load_records, parse_text


def test_parse_text_basic():
    text = (
        "@PG\tID:bwa\tPN:bwa\tVN:0.7.17\tCL:bwa mem ref.fa reads.fq\n"
        "@PG\tID:sort\tPN:samtools\tVN:1.19\tCL:samtools sort\tPP:bwa\n"
    )
    records = parse_text(io.StringIO(text))
    assert len(records) == 2
    assert records[0].id == "bwa"
    assert records[0].name == "bwa"
    assert records[0].version == "0.7.17"
    assert records[0].command == "bwa mem ref.fa reads.fq"
    assert records[0].parent_id is None
    assert records[1].parent_id == "bwa"


def test_parse_text_skips_non_pg():
    text = (
        "@HD\tVN:1.6\n"
        "@SQ\tSN:chr1\tLN:248956422\n"
        "@PG\tID:bwa\tPN:bwa\n"
    )
    records = parse_text(io.StringIO(text))
    assert len(records) == 1
    assert records[0].id == "bwa"


def test_parse_text_optional_fields_default_none():
    records = parse_text(io.StringIO("@PG\tID:minimal\n"))
    assert len(records) == 1
    r = records[0]
    assert r.id == "minimal"
    assert r.name is None
    assert r.version is None
    assert r.command is None
    assert r.parent_id is None


def test_detect_text(tmp_path):
    f = tmp_path / "header.sam"
    f.write_text("@HD\tVN:1.6\n@PG\tID:bwa\n")
    assert detect_input_type(str(f)) == "text"


def test_detect_bam_magic(tmp_path):
    # Write a gzip magic header
    f = tmp_path / "file.bam"
    f.write_bytes(b"\x1f\x8b\x00\x00" + b"\x00" * 100)
    assert detect_input_type(str(f)) == "pysam"


def test_detect_cram_magic(tmp_path):
    f = tmp_path / "file.cram"
    f.write_bytes(b"CRAM" + b"\x00" * 100)
    assert detect_input_type(str(f)) == "pysam"


def test_detect_stdin_always_text():
    assert detect_input_type("-") == "text"


def test_load_records_text_file(tmp_path):
    f = tmp_path / "test.sam"
    f.write_text("@PG\tID:bwa\tPN:bwa\n@PG\tID:sort\tPP:bwa\n")
    records = load_records(str(f))
    assert len(records) == 2


def test_load_records_stdin(monkeypatch):
    fake_stdin = io.StringIO("@PG\tID:bwa\tPN:bwa\n")
    monkeypatch.setattr("sys.stdin", fake_stdin)
    records = load_records("-")
    assert len(records) == 1
    assert records[0].id == "bwa"
