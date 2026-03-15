from __future__ import annotations

import warnings
from dataclasses import dataclass, field

from pg_tree.exceptions import CyclicPGGraphError


@dataclass
class PGRecord:
    id: str
    pn: str | None = None
    vn: str | None = None
    cl: str | None = None
    pp: str | None = None

    @property
    def display_name(self) -> str:
        return self.pn if self.pn else self.id


class PGForest:
    def __init__(self, records: list[PGRecord]) -> None:
        self._records: dict[str, PGRecord] = {r.id: r for r in records}
        self._children: dict[str, list[str]] = {r.id: [] for r in records}
        self._roots: list[str] = []

        for record in records:
            if record.pp is None:
                self._roots.append(record.id)
            elif record.pp not in self._records:
                warnings.warn(
                    f"@PG record '{record.id}' references unknown PP '{record.pp}'; treating as root",
                    UserWarning,
                    stacklevel=2,
                )
                self._roots.append(record.id)
            else:
                self._children[record.pp].append(record.id)

        # Sort children for deterministic output
        for children in self._children.values():
            children.sort()

        self._detect_cycles()

    def _detect_cycles(self) -> None:
        visited: set[str] = set()
        path: set[str] = set()

        def dfs(node_id: str) -> None:
            if node_id in path:
                raise CyclicPGGraphError(
                    f"Cycle detected in @PG records involving ID '{node_id}'"
                )
            if node_id in visited:
                return
            path.add(node_id)
            for child_id in self._children.get(node_id, []):
                dfs(child_id)
            path.discard(node_id)
            visited.add(node_id)

        for root_id in self._roots:
            dfs(root_id)
        # catch floating cycles not reachable from any root
        for node_id in self._records:
            dfs(node_id)

    def roots(self) -> list[PGRecord]:
        return [self._records[rid] for rid in self._roots]

    def children_of(self, record: PGRecord) -> list[PGRecord]:
        return [self._records[cid] for cid in self._children.get(record.id, [])]

    def __len__(self) -> int:
        return len(self._records)
