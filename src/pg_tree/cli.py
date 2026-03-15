import sys
from typing import TextIO

import click

from pg_tree import __version__
from pg_tree.exceptions import CyclicPGGraphError
from pg_tree.models import PGForest
from pg_tree.parser import load_records
from pg_tree.renderers.ascii_tree import AsciiTreeRenderer

_RENDERERS = {
    "ascii": AsciiTreeRenderer,
}


@click.command()
@click.option("--show-cmd", is_flag=True, help="Show the CL (command line) for each program node")
@click.option("-f", "--format", type=click.Choice(list(_RENDERERS)), default="ascii", help="Output format")
@click.version_option(__version__)
@click.argument("file", type=str, required=False)
def main(show_cmd: bool, format: str, file: TextIO | None) -> None:
    """ Visualise @PG program chains from a SAM/BAM/CRAM file. """
    try:
        records = load_records(file)
    except FileNotFoundError:
        print(f"pg-tree: error: file not found: {file.name}", file=sys.stderr)
        sys.exit(1)
    except UnicodeDecodeError as e:
        print(f"pg-tree: error: unrecognised or invalid file type: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"pg-tree: error reading input: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        forest = PGForest(records)
    except CyclicPGGraphError as e:
        print(f"pg-tree: error: {e}", file=sys.stderr)
        sys.exit(1)

    if len(forest) == 0:
        print("pg-tree: no @PG records found in input.", file=sys.stderr)
        sys.exit(0)

    renderer = _RENDERERS[format]()

    print(renderer.render(forest, show_cmd=show_cmd))


if __name__ == "__main__":
    main()
