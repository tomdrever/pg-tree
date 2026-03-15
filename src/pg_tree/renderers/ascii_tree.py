from pg_tree.models import PGForest, PGRecord
from pg_tree.renderers.base import Renderer

_CMD_MAX_LEN = 80


def _format_node_label(record: PGRecord) -> str:
    label = record.display_name
    if record.version:
        label += f"  (v{record.version})"
    return label


def _format_cmd_line(cl: str, indent: str) -> str:
    if len(cl) > _CMD_MAX_LEN:
        cl = cl[:_CMD_MAX_LEN - 3] + "..."
    return f"{indent}[cmd: {cl}]"


def _render_node(
    forest: PGForest,
    record: PGRecord,
    prefix: str,
    is_last: bool,
    show_cmd: bool,
    lines: list[str],
) -> None:
    """
    Append node details from a `PGRecord` object to `lines` and recursively do the same
    for it's children
    """
    connector = "└── " if is_last else "├── "
    extension = "    " if is_last else "│   "

    lines.append(prefix + connector + _format_node_label(record))

    if show_cmd and record.command:
        lines.append(_format_cmd_line(record.command, prefix + extension))

    children = forest.children_of(record)
    for i, child in enumerate(children):
        _render_node(forest, child, prefix + extension, i == len(children) - 1, show_cmd, lines)


class AsciiTreeRenderer(Renderer):
    def render(self, forest: PGForest, show_cmd: bool = False) -> str:
        sections: list[str] = []

        for root in forest.roots():
            lines: list[str] = [_format_node_label(root)]

            if show_cmd and root.command:
                lines.append(_format_cmd_line(root.command, ""))

            children = forest.children_of(root)
            for i, child in enumerate(children):
                _render_node(forest, child, "", i == len(children) - 1, show_cmd, lines)
            sections.append("\n".join(lines))

        return "\n\n".join(sections)
