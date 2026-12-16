"""Tests for the transformation domain model."""

from __future__ import annotations

import pytest

from text_transformer.domain.errors import UnknownTransformationError
from text_transformer.domain.transformation import (
    Transformation,
    TransformationCatalog,
    TransformationId,
)


class TestTransformationCatalog:
    def test_standard_catalog_order_and_labels(self, catalog: TransformationCatalog) -> None:
        assert [transformation.id for transformation in catalog] == [
            TransformationId.UPPERCASE,
            TransformationId.LOWERCASE,
            TransformationId.CAPITALIZE,
            TransformationId.TITLE,
        ]
        assert catalog.labels() == ["Uppercase", "Lowercase", "Capitalize", "Title"]
        assert len(catalog) == 4

    @pytest.mark.parametrize(
        ("transformation_id", "text", "expected"),
        [
            (TransformationId.UPPERCASE, "héllo wörld", "HÉLLO WÖRLD"),
            (TransformationId.LOWERCASE, "HeLLo WoRLD", "hello world"),
            (TransformationId.CAPITALIZE, "HELLO WORLD", "Hello world"),
            (TransformationId.TITLE, "hello WORLD", "Hello World"),
            (TransformationId.UPPERCASE, "!@#$ 123", "!@#$ 123"),
            (TransformationId.UPPERCASE, "", ""),
            (TransformationId.TITLE, "hello\nworld\ttab", "Hello\nWorld\tTab"),
        ],
    )
    def test_transformations_apply(
        self,
        catalog: TransformationCatalog,
        transformation_id: TransformationId,
        text: str,
        expected: str,
    ) -> None:
        assert catalog.get(transformation_id).apply(text) == expected

    def test_get_accepts_string_id(self, catalog: TransformationCatalog) -> None:
        assert catalog.get("uppercase").id is TransformationId.UPPERCASE
        assert catalog.get("  TITLE ").id is TransformationId.TITLE

    def test_unknown_id_raises(self, catalog: TransformationCatalog) -> None:
        with pytest.raises(UnknownTransformationError) as error:
            catalog.get("reverse")
        assert error.value.transformation_id == "reverse"

    def test_unknown_object_id_raises(self, catalog: TransformationCatalog) -> None:
        with pytest.raises(UnknownTransformationError):
            catalog.get(42)  # type: ignore[arg-type]

    def test_find_by_label_is_case_insensitive(self, catalog: TransformationCatalog) -> None:
        found = catalog.find_by_label("  uppercase ")
        assert found is not None
        assert found.id is TransformationId.UPPERCASE
        assert catalog.find_by_label("nope") is None

    def test_contains(self, catalog: TransformationCatalog) -> None:
        assert TransformationId.TITLE in catalog
        assert "lowercase" in catalog
        assert "reverse" not in catalog
        assert 42 not in catalog

    def test_empty_catalog_is_rejected(self) -> None:
        with pytest.raises(ValueError):
            TransformationCatalog(())

    def test_duplicate_ids_are_rejected(self) -> None:
        duplicate = Transformation(
            TransformationId.UPPERCASE, "Upper", str.upper
        )
        with pytest.raises(ValueError):
            TransformationCatalog((duplicate, duplicate))

    def test_transformation_is_frozen(self, catalog: TransformationCatalog) -> None:
        transformation = catalog.get(TransformationId.UPPERCASE)
        with pytest.raises(AttributeError):
            transformation.label = "Changed"  # type: ignore[misc]


class TestTransformationId:
    def test_values(self) -> None:
        assert TransformationId.UPPERCASE.value == "uppercase"
        assert TransformationId.LOWERCASE.value == "lowercase"
        assert TransformationId.CAPITALIZE.value == "capitalize"
        assert TransformationId.TITLE.value == "title"

    def test_parse_returns_existing_member(self) -> None:
        assert (
            TransformationId.parse(TransformationId.TITLE)
            is TransformationId.TITLE
        )

    def test_parse_normalizes_case_and_whitespace(self) -> None:
        assert TransformationId.parse(" Uppercase ") is TransformationId.UPPERCASE

    def test_parse_rejects_unknown(self) -> None:
        with pytest.raises(UnknownTransformationError):
            TransformationId.parse("shout")
