import sys
from typing import IO, Literal

import pysam

from pg_tree.models import PGRecord


def detect_input_type(path: str) -> Literal["pysam", "text"]:
    """ Return 'pysam' or 'text' depending on magic bits of input file handle """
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
    """ Split tab-separated lines of SAM/BAM/CRAM header text and
     parse tags """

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
                name=tags.get("PN"),
                version=tags.get("VN"),
                command=tags.get("CL"),
                parent_id=tags.get("PP"),
            )
        )
    return records


def parse_pysam(path: str) -> list[PGRecord]:
    """ Use pysam to read SAM/BAM/CRAM file headers and parse """
    with pysam.AlignmentFile(path, "rb") as af:
        pg_list = af.header.to_dict().get("PG", [])

    return [
        PGRecord(
            id=entry["ID"],
            name=entry.get("PN"),
            version=entry.get("VN"),
            command=entry.get("CL"),
            parent_id=entry.get("PP"),
        )
        for entry in pg_list
    ]


def load_records(path: str | None) -> list[PGRecord]:
    """ Read a list of `PGRecord` objects from a file handle or stdin"""
    # Attempt to parse stdin
    if path == "-" or path is None:
        return parse_text(sys.stdin)

    input_type = detect_input_type(path)

    if input_type == "pysam":
        return parse_pysam(path)
    elif input_type == "text":
        with open(path) as fh:
            return parse_text(fh)
    else:
        raise ValueError(f"pg-tree: error parsing {path} - invalid input type {input_type}")
