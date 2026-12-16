"""Version value object used by the update check."""

from __future__ import annotations

import re
from dataclasses import dataclass

_VERSION_PATTERN = re.compile(r"(\d+(?:\.\d+)*)")


@dataclass(frozen=True, slots=True)
class Version:
    """A dotted numeric version such as ``1.2.3``.

    Comparison ignores trailing zero components, so ``1.2`` equals ``1.2.0``.
    """

    parts: tuple[int, ...]

    def __post_init__(self) -> None:
        if not self.parts:
            raise ValueError("a version needs at least one numeric component")
        if any(part < 0 for part in self.parts):
            raise ValueError("version components cannot be negative")

    @classmethod
    def parse(cls, text: object) -> Version | None:
        """Extract the first dotted numeric run from ``text``.

        Returns ``None`` when no numeric version is present. A leading ``v`` and
        surrounding release-tag text are ignored.
        """
        if not isinstance(text, str):
            return None
        match = _VERSION_PATTERN.search(text)
        if match is None:
            return None
        return cls(tuple(int(part) for part in match.group(1).split(".")))

    def is_newer_than(self, other: Version) -> bool:
        """Return ``True`` when this version is strictly newer than ``other``."""
        width = max(len(self.parts), len(other.parts))
        return self._padded(width) > other._padded(width)

    def _padded(self, width: int) -> tuple[int, ...]:
        return self.parts + (0,) * (width - len(self.parts))

    def _normalized(self) -> tuple[int, ...]:
        parts = list(self.parts)
        while len(parts) > 1 and parts[-1] == 0:
            parts.pop()
        return tuple(parts)

    def __str__(self) -> str:
        return ".".join(str(part) for part in self.parts)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Version):
            return NotImplemented
        return self._normalized() == other._normalized()

    def __hash__(self) -> int:
        return hash(self._normalized())
