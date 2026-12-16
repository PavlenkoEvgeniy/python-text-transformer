"""Tests for the About, update, and message dialogs."""

from __future__ import annotations

import tkinter as tk
from unittest.mock import Mock

from text_transformer.domain.release import UpdateInfo
from text_transformer.domain.version import Version
from text_transformer.ui import dialogs


def widget_texts(widget: tk.Misc) -> list[str]:
    """Collect the ``text`` option of a widget and all its descendants."""
    texts: list[str] = []
    try:
        value = widget.cget("text")
    except tk.TclError:
        value = ""
    if value:
        texts.append(str(value))
    for child in widget.winfo_children():
        texts.extend(widget_texts(child))
    return texts


def info(download_url: str = "https://example.test/download") -> UpdateInfo:
    return UpdateInfo(
        version=Version((1, 2, 0)),
        download_url=download_url,
        release_url="https://example.test/release",
    )


def find_button(widget: tk.Misc, label: str) -> tk.Misc | None:
    for child in widget.winfo_children():
        try:
            if child.cget("text") == label:
                return child
        except tk.TclError:
            pass
        found = find_button(child, label)
        if found is not None:
            return found
    return None


class TestAboutDialog:
    def test_content(self, tk_root, monkeypatch) -> None:
        monkeypatch.setattr(dialogs, "_grab_and_focus", lambda window, widget: None)
        dialog = dialogs.AboutDialog(
            tk_root, version="1.1.1", author="Author", email="mail@example.test"
        )
        try:
            texts = widget_texts(dialog.window)
            assert "Text Transformer" in texts
            assert "Version 1.1.1" in texts
            assert "License: Freeware" in texts
            assert "Copyright © 2026" in texts
            assert "Author: Author" in texts
            assert "Email: mail@example.test" in texts
            assert any("uppercase" in text for text in texts)
            assert not any("Pro" in text for text in texts)
            assert find_button(dialog.window, "Close") is not None
        finally:
            dialog.window.destroy()

    def test_show_about_delegates(self, monkeypatch) -> None:
        created = Mock()
        monkeypatch.setattr(dialogs, "AboutDialog", created)
        parent = Mock()
        dialogs.show_about(parent, version="1.1.1", author="A", email="e@x")
        created.assert_called_once_with(
            parent, version="1.1.1", author="A", email="e@x"
        )


class TestUpdateDialog:
    def test_download_success(self, tk_root, monkeypatch) -> None:
        monkeypatch.setattr(dialogs, "_grab_and_focus", lambda window, widget: None)
        opened: list[str] = []

        def on_download(url: str) -> bool:
            opened.append(url)
            return True

        dialog = dialogs.UpdateDialog(
            tk_root, info(), on_download=on_download, current_version="1.1.1"
        )
        try:
            texts = widget_texts(dialog.window)
            assert any("1.2.0" in text for text in texts)
            assert any("1.1.1" in text for text in texts)
            assert any("https://example.test/download" in text for text in texts)

            button = find_button(dialog.window, "Download")
            assert button is not None
            button.invoke()
            assert opened == ["https://example.test/download"]
            assert dialog.download_requested is True
            assert not dialog.window.winfo_exists()
        finally:
            if dialog.window.winfo_exists():
                dialog.window.destroy()

    def test_download_falls_back_to_release_url(self, tk_root, monkeypatch) -> None:
        monkeypatch.setattr(dialogs, "_grab_and_focus", lambda window, widget: None)
        opened: list[str] = []
        dialog = dialogs.UpdateDialog(
            tk_root,
            info("http://example.test/insecure"),
            on_download=lambda url: opened.append(url) or True,
        )
        try:
            find_button(dialog.window, "Download").invoke()  # type: ignore[union-attr]
            assert opened == ["https://example.test/release"]
        finally:
            if dialog.window.winfo_exists():
                dialog.window.destroy()

    def test_failed_open_keeps_dialog(self, tk_root, monkeypatch) -> None:
        monkeypatch.setattr(dialogs, "_grab_and_focus", lambda window, widget: None)
        messages = Mock()
        monkeypatch.setattr(dialogs, "MessageDialog", messages)

        dialog = dialogs.UpdateDialog(
            tk_root, info(), on_download=lambda url: False
        )
        try:
            find_button(dialog.window, "Download").invoke()  # type: ignore[union-attr]
            messages.assert_called_once()
            assert dialog.download_requested is False
            assert dialog.window.winfo_exists()
        finally:
            dialog.window.destroy()

    def test_show_update_available_delegates(self, monkeypatch) -> None:
        created = Mock()
        monkeypatch.setattr(dialogs, "UpdateDialog", created)
        callback = Mock()
        dialogs.show_update_available(Mock(), info(), on_download=callback)
        created.assert_called_once()
        assert created.call_args.kwargs["on_download"] is callback


class TestMessageDialog:
    def test_error_content(self, tk_root, monkeypatch) -> None:
        monkeypatch.setattr(dialogs, "_grab_and_focus", lambda window, widget: None)
        dialog = dialogs.MessageDialog(
            tk_root, "error", "Update Check Failed", "offline"
        )
        try:
            texts = widget_texts(dialog.window)
            assert "✖" in texts
            assert "offline" in texts
            assert find_button(dialog.window, "OK") is not None
        finally:
            dialog.window.destroy()

    def test_style_map(self) -> None:
        assert set(dialogs.MessageDialog._STYLES) == {"error", "warning", "info"}

    def test_show_update_error_delegates(self, monkeypatch) -> None:
        created = Mock()
        monkeypatch.setattr(dialogs, "MessageDialog", created)
        parent = Mock()
        dialogs.show_update_error(parent, "offline")
        created.assert_called_once_with(
            parent,
            "error",
            "Update Check Failed",
            "Could not check for updates: offline",
        )

    def test_show_no_update_delegates(self, monkeypatch) -> None:
        created = Mock()
        monkeypatch.setattr(dialogs, "MessageDialog", created)
        parent = Mock()
        dialogs.show_no_update(parent, "1.1.1")
        created.assert_called_once_with(
            parent,
            "info",
            "No Updates",
            "You are using the latest version (1.1.1).",
        )

    def test_show_info_delegates(self, monkeypatch) -> None:
        created = Mock()
        monkeypatch.setattr(dialogs, "MessageDialog", created)
        parent = Mock()
        dialogs.show_info(parent, "Title", "Body")
        created.assert_called_once_with(parent, "info", "Title", "Body")
