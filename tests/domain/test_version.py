"""Tests for the version value object."""

from __future__ import annotations

import pytest

from text_transformer.domain.version import Version


class TestParsing:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("1.2.3", "1.2.3"),
            ("v1.2.3", "1.2.3"),
            ("release-1.2", "1.2"),
            ("1.2.3-beta.1", "1.2.3"),
            ("V2", "2"),
            ("0.0.0", "0.0.0"),
        ],
    )
    def test_parse_extracts_numeric_run(self, text: str, expected: str) -> None:
        version = Version.parse(text)
        assert version is not None
        assert str(version) == expected

    @pytest.mark.parametrize("text", ["", "nightly", "v", None, 123, object()])
    def test_parse_returns_none_without_numbers(self, text: object) -> None:
        assert Version.parse(text) is None

    def test_requires_at_least_one_component(self) -> None:
        with pytest.raises(ValueError):
            Version(())

    def test_rejects_negative_components(self) -> None:
        with pytest.raises(ValueError):
            Version((1, -1))


class TestComparison:
    def test_newer_major(self) -> None:
        assert Version.parse("2.0.0").is_newer_than(Version.parse("1.9.9"))  # type: ignore[union-attr]

    def test_newer_minor(self) -> None:
        assert Version.parse("1.2.0").is_newer_than(Version.parse("1.1.9"))  # type: ignore[union-attr]

    def test_newer_patch(self) -> None:
        assert Version.parse("1.1.1").is_newer_than(Version.parse("1.1.0"))  # type: ignore[union-attr]

    def test_equal_is_not_newer(self) -> None:
        assert not Version.parse("1.1.0").is_newer_than(Version.parse("1.1.0"))  # type: ignore[union-attr]

    def test_trailing_zero_is_not_newer(self) -> None:
        assert not Version.parse("1.1").is_newer_than(Version.parse("1.1.0"))  # type: ignore[union-attr]
        assert not Version.parse("1.1.0").is_newer_than(Version.parse("1.1"))  # type: ignore[union-attr]

    def test_older_is_not_newer(self) -> None:
        assert not Version.parse("1.0.9").is_newer_than(Version.parse("1.1.0"))  # type: ignore[union-attr]

    def test_leading_zeros_compare_by_value(self) -> None:
        assert Version.parse("1.01") == Version.parse("1.1")  # type: ignore[arg-type]

    def test_equality_ignores_trailing_zeros(self) -> None:
        assert Version.parse("1.2") == Version.parse("1.2.0")  # type: ignore[arg-type]
        assert hash(Version.parse("1.2")) == hash(Version.parse("1.2.0"))  # type: ignore[arg-type]

    def test_equality_with_other_type(self) -> None:
        assert Version((1,)) != "1"
