from __future__ import annotations

import argparse
import sys

from pg_tree.exceptions import CyclicPGGraphError
from pg_tree.models import PGForest
from pg_tree.parser import load_records
from pg_tree.renderers.ascii_tree import AsciiTreeRenderer

_RENDERERS = {
    "ascii": AsciiTreeRenderer,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pg-tree",
        description="Visualise @PG program chains from a SAM/BAM/CRAM file.",
    )
    parser.add_argument(
        "file",
        metavar="FILE",
        nargs="?",
        default="-",
        help="Input SAM/BAM/CRAM file, or plain-text SAM header. Use - for stdin (default: -).",
    )
    parser.add_argument(
        "--show-cmd",
        action="store_true",
        default=False,
        help="Show the CL (command line) for each program node.",
    )
    parser.add_argument(
        "--format",
        choices=list(_RENDERERS),
        default="ascii",
        help="Output format (default: ascii).",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    try:
        records = load_records(args.file)
    except FileNotFoundError:
        print(f"pg-tree: error: file not found: {args.file}", file=sys.stderr)
        sys.exit(1)
    except ImportError as exc:
        print(f"pg-tree: error: {exc}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"pg-tree: error reading input: {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        forest = PGForest(records)
    except CyclicPGGraphError as exc:
        print(f"pg-tree: error: {exc}", file=sys.stderr)
        sys.exit(1)

    if len(forest) == 0:
        print("pg-tree: no @PG records found in input.", file=sys.stderr)
        sys.exit(0)

    renderer = _RENDERERS[args.format]()
    print(renderer.render(forest, show_cmd=args.show_cmd))


if __name__ == "__main__":
    main()
