"""Tests for the TransformText use case."""

from __future__ import annotations

import pytest

from text_transformer.application.transform_text import TransformText
from text_transformer.domain.errors import UnknownTransformationError
from text_transformer.domain.transformation import (
    Transformation,
    TransformationCatalog,
    TransformationId,
)


class TestTransformText:
    def test_execute_by_identifier(self, transform: TransformText) -> None:
        assert (
            transform.execute("hello world", TransformationId.UPPERCASE)
            == "HELLO WORLD"
        )
        assert transform.execute("HELLO", "lowercase") == "hello"

    def test_execute_empty_text(self, transform: TransformText) -> None:
        assert transform.execute("", TransformationId.TITLE) == ""

    def test_unknown_identifier_raises(self, transform: TransformText) -> None:
        with pytest.raises(UnknownTransformationError):
            transform.execute("hello", "reverse")

    def test_available_transformations(self, transform: TransformText) -> None:
        available = transform.available_transformations()
        assert isinstance(available, tuple)
        assert [item.label for item in available] == [
            "Uppercase",
            "Lowercase",
            "Capitalize",
            "Title",
        ]

    def test_find_by_label(self, transform: TransformText) -> None:
        found = transform.find_by_label("Title")
        assert found is not None
        assert found.id is TransformationId.TITLE
        assert transform.find_by_label("Unknown") is None

    def test_custom_catalog(self) -> None:
        catalog = TransformationCatalog(
            (Transformation(TransformationId.UPPERCASE, "Upper", str.upper),)
        )
        use_case = TransformText(catalog)
        assert use_case.execute("a", "uppercase") == "A"
        with pytest.raises(UnknownTransformationError):
            use_case.execute("a", "lowercase")
        assert [item.label for item in use_case.available_transformations()] == ["Upper"]
