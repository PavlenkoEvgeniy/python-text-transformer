"""Shared fixtures for the test suite."""

from __future__ import annotations

import pytest

from text_transformer.application.transform_text import TransformText
from text_transformer.domain.release import Release, ReleaseAsset
from text_transformer.domain.transformation import TransformationCatalog


class FakeReleaseFeed:
    """A release feed that returns a prepared release or raises a prepared error."""

    def __init__(self, release: Release | None = None, error: Exception | None = None) -> None:
        self._release = release
        self._error = error
        self.calls = 0

    def latest_release(self) -> Release:
        self.calls += 1
        if self._error is not None:
            raise self._error
        assert self._release is not None
        return self._release


@pytest.fixture
def catalog() -> TransformationCatalog:
    return TransformationCatalog.standard()


@pytest.fixture
def transform() -> TransformText:
    return TransformText()


@pytest.fixture
def release() -> Release:
    return Release(
        tag="v1.2.0",
        page_url="https://github.com/example/releases/tag/v1.2.0",
        assets=(
            ReleaseAsset(
                "TextTransformer-1.2.0-linux-amd64.deb",
                "https://example.test/linux.deb",
            ),
            ReleaseAsset(
                "TextTransformer-1.2.0-linux-x86_64.rpm",
                "https://example.test/linux.rpm",
            ),
            ReleaseAsset(
                "TextTransformer-1.2.0-windows-setup.exe",
                "https://example.test/windows-setup.exe",
            ),
            ReleaseAsset(
                "TextTransformer-1.2.0-macos.dmg",
                "https://example.test/macos.dmg",
            ),
        ),
    )
