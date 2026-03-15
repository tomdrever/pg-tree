from __future__ import annotations

from abc import ABC, abstractmethod

from pg_tree.models import PGForest


class Renderer(ABC):
    @abstractmethod
    def render(self, forest: PGForest, show_cmd: bool = False) -> str:
        """Return the full rendered string for the given forest."""
        ...
