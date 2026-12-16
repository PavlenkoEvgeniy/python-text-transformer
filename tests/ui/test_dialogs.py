"""Tests for the modal dialogs."""

from __future__ import annotations

from unittest.mock import MagicMock

from text_transformer.domain.release import UpdateInfo
from text_transformer.domain.version import Version
from text_transformer.ui import dialogs


def info() -> UpdateInfo:
    return UpdateInfo(
        version=Version((1, 2, 0)),
        download_url="https://example.test/download",
        release_url="https://example.test/release",
    )


class TestAboutText:
    def test_contains_identity(self) -> None:
        text = dialogs.about_text("1.1.0", "Author", "mail@example.test")
        assert "Text Transformer Pro" in text
        assert "Version 1.1.0" in text
        assert "Freeware" in text
        assert "Copyright 2026" in text
        assert "Author: Author" in text
        assert "mail@example.test" in text


class TestShowAbout:
    def test_calls_messagebox(self, monkeypatch) -> None:
        shown = {}
        monkeypatch.setattr(
            dialogs.messagebox,
            "showinfo",
            lambda title, message, parent=None: shown.update(title=title, message=message),
        )
        parent = MagicMock()
        dialogs.show_about(parent, version="1.1.0", author="A", email="e@x")

        assert shown["title"] == "About"
        assert "Version 1.1.0" in shown["message"]


class TestUpdateDialogs:
    def test_update_prompt_contains_version_and_url(self, monkeypatch) -> None:
        seen = {}

        def askyesno(title, message, parent=None):
            seen["title"] = title
            seen["message"] = message
            return True

        monkeypatch.setattr(dialogs.messagebox, "askyesno", askyesno)
        assert dialogs.show_update_available(MagicMock(), info()) is True
        assert seen["title"] == "Update available"
        assert "1.2.0" in seen["message"]
        assert "https://example.test/download" in seen["message"]

    def test_update_prompt_declined(self, monkeypatch) -> None:
        monkeypatch.setattr(dialogs.messagebox, "askyesno", lambda *args, **kwargs: False)
        assert dialogs.show_update_available(MagicMock(), info()) is False

    def test_update_error(self, monkeypatch) -> None:
        seen = {}
        monkeypatch.setattr(
            dialogs.messagebox,
            "showerror",
            lambda title, message, parent=None: seen.update(title=title, message=message),
        )
        dialogs.show_update_error(MagicMock(), "offline")
        assert seen == {"title": "Update check failed", "message": "offline"}

    def test_show_info(self, monkeypatch) -> None:
        seen = {}
        monkeypatch.setattr(
            dialogs.messagebox,
            "showinfo",
            lambda title, message, parent=None: seen.update(title=title, message=message),
        )
        dialogs.show_info(MagicMock(), "Title", "Body")
        assert seen == {"title": "Title", "message": "Body"}
