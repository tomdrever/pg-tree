from __future__ import annotations

import sys
from typing import IO, Literal

from pg_tree.models import PGRecord


def detect_input_type(path: str) -> Literal["pysam", "text"]:
    if path == "-":
        return "text"
    with open(path, "rb") as fh:
        magic = fh.read(4)
    if magic[:2] == b"\x1f\x8b":  # gzip — BAM
        return "pysam"
    if magic[:4] == b"CRAM":
        return "pysam"
    if magic[:4] == b"BAM\x01":  # uncompressed BAM (rare)
        return "pysam"
    return "text"


def parse_text(source: IO[str]) -> list[PGRecord]:
    records: list[PGRecord] = []
    for line in source:
        line = line.rstrip("\n\r")
        if not line.startswith("@PG"):
            continue
        fields = line.split("\t")
        tags: dict[str, str] = {}
        for f in fields[1:]:
            tag, _, value = f.partition(":")
            tags[tag] = value
        if "ID" not in tags:
            continue
        records.append(
            PGRecord(
                id=tags["ID"],
                pn=tags.get("PN"),
                vn=tags.get("VN"),
                cl=tags.get("CL"),
                pp=tags.get("PP"),
            )
        )
    return records


def parse_pysam(path: str) -> list[PGRecord]:
    try:
        import pysam
    except ImportError as exc:
        raise ImportError(
            "pysam is required to read BAM/CRAM files. "
            "Install it with: pip install pysam"
        ) from exc

    with pysam.AlignmentFile(path, "rb") as af:
        pg_list = af.header.to_dict().get("PG", [])

    return [
        PGRecord(
            id=entry["ID"],
            pn=entry.get("PN"),
            vn=entry.get("VN"),
            cl=entry.get("CL"),
            pp=entry.get("PP"),
        )
        for entry in pg_list
    ]


def load_records(path: str) -> list[PGRecord]:
    input_type = detect_input_type(path)
    if input_type == "pysam":
        return parse_pysam(path)
    if path == "-":
        return parse_text(sys.stdin)
    with open(path) as fh:
        return parse_text(fh)
