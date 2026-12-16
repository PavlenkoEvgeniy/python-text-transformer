"""Use case: transform a piece of text with a catalog transformation."""

from __future__ import annotations

from dataclasses import dataclass, field

from ..domain.transformation import (
    Transformation,
    TransformationCatalog,
    TransformationId,
)


@dataclass(frozen=True, slots=True)
class TransformText:
    """Apply one of the application's transformations to a text sample."""

    catalog: TransformationCatalog = field(default_factory=TransformationCatalog.standard)

    def execute(
        self, text: str, transformation_id: TransformationId | str
    ) -> str:
        """Return ``text`` transformed by the requested transformation.

        Raises:
            UnknownTransformationError: when the identifier is not in the catalog.
        """
        transformation = self.catalog.get(transformation_id)
        return transformation.apply(text or "")

    def available_transformations(self) -> tuple[Transformation, ...]:
        """Return the transformations in presentation order."""
        return self.catalog.all()

    def find_by_label(self, label: str) -> Transformation | None:
        """Resolve a display label to its transformation."""
        return self.catalog.find_by_label(label)
