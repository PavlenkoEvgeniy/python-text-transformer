"""Text-case transformations: the heart of the domain.

The domain knows nothing about Tkinter, files, or the network. A
:class:`Transformation` is a value object; :class:`TransformationCatalog` is the
domain service that owns the set of transformations the application offers.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field
from enum import Enum

from .errors import UnknownTransformationError


class TransformationId(str, Enum):
    """Stable, machine-readable identifiers for the supported transformations.

    The identifier is what settings and messages carry; the human-readable
    label lives on :class:`Transformation` and may change without breaking
    stored data or callers.
    """

    UPPERCASE = "uppercase"
    LOWERCASE = "lowercase"
    CAPITALIZE = "capitalize"
    TITLE = "title"

    @classmethod
    def parse(cls, value: TransformationId | str) -> TransformationId:
        """Return the identifier for ``value`` or raise :class:`UnknownTransformationError`."""
        if isinstance(value, cls):
            return value
        try:
            return cls(str(value).strip().lower())
        except ValueError as error:
            raise UnknownTransformationError(value) from error


@dataclass(frozen=True, slots=True)
class Transformation:
    """One named case conversion.

    ``apply`` is the only behavior: text in, transformed text out. The object is
    immutable so it can be shared freely between the UI and tests.
    """

    id: TransformationId
    label: str
    _apply: Callable[[str], str] = field(repr=False, compare=False)

    def apply(self, text: str) -> str:
        """Return ``text`` converted according to this transformation."""
        return self._apply(text)


class TransformationCatalog:
    """The ordered set of transformations the application offers."""

    def __init__(self, transformations: Iterable[Transformation]) -> None:
        ordered = tuple(transformations)
        if not ordered:
            raise ValueError("a transformation catalog needs at least one entry")
        by_id: dict[TransformationId, Transformation] = {}
        for transformation in ordered:
            if transformation.id in by_id:
                raise ValueError(f"duplicate transformation id: {transformation.id.value}")
            by_id[transformation.id] = transformation
        self._ordered = ordered
        self._by_id = by_id

    @classmethod
    def standard(cls) -> TransformationCatalog:
        """Return the catalog shipped with the application."""
        return cls(
            (
                Transformation(TransformationId.UPPERCASE, "Uppercase", str.upper),
                Transformation(TransformationId.LOWERCASE, "Lowercase", str.lower),
                Transformation(TransformationId.CAPITALIZE, "Capitalize", str.capitalize),
                Transformation(TransformationId.TITLE, "Title", str.title),
            )
        )

    def all(self) -> tuple[Transformation, ...]:
        """Return every transformation in presentation order."""
        return self._ordered

    def labels(self) -> list[str]:
        """Return the labels in presentation order."""
        return [transformation.label for transformation in self._ordered]

    def get(self, transformation_id: TransformationId | str) -> Transformation:
        """Resolve an identifier to its transformation.

        Raises:
            UnknownTransformationError: when the identifier is not in the catalog.
        """
        key = TransformationId.parse(transformation_id)
        try:
            return self._by_id[key]
        except KeyError as error:
            raise UnknownTransformationError(transformation_id) from error

    def find_by_label(self, label: str) -> Transformation | None:
        """Resolve a display label to its transformation, case-insensitively."""
        normalized = label.strip().casefold()
        for transformation in self._ordered:
            if transformation.label.casefold() == normalized:
                return transformation
        return None

    def __iter__(self) -> Iterator[Transformation]:
        return iter(self._ordered)

    def __len__(self) -> int:
        return len(self._ordered)

    def __contains__(self, transformation_id: object) -> bool:
        try:
            key = TransformationId.parse(transformation_id)  # type: ignore[arg-type]
        except UnknownTransformationError:
            return False
        return key in self._by_id
