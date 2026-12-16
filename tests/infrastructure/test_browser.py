"""Tests for the browser adapter."""

from __future__ import annotations

import pytest

from text_transformer.infrastructure import browser


class TestOpenUrl:
    def test_https_url_is_opened(self, monkeypatch) -> None:
        opened: list[str] = []
        monkeypatch.setattr(browser.webbrowser, "open", lambda url: opened.append(url) or True)
        assert browser.open_url("https://example.test/download") is True
        assert opened == ["https://example.test/download"]

    @pytest.mark.parametrize(
        "url", ["http://example.test", "ftp://example.test", "file:///tmp/x", ""]
    )
    def test_non_https_url_is_rejected(self, url: str) -> None:
        with pytest.raises(ValueError):
            browser.open_url(url)

    def test_non_string_is_rejected(self) -> None:
        with pytest.raises(ValueError):
            browser.open_url(None)  # type: ignore[arg-type]
