"""Errors raised by the text-transformation domain."""


class DomainError(Exception):
    """Base class for errors that belong to the domain model."""


class UnknownTransformationError(DomainError):
    """Raised when a transformation identifier is not part of the catalog."""

    def __init__(self, transformation_id: object) -> None:
        self.transformation_id = transformation_id
        super().__init__(f"Unknown transformation: {transformation_id}")
