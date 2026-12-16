"""Tests for the Tk clipboard adapter."""

from __future__ import annotations

import tkinter as tk
from unittest.mock import MagicMock

from text_transformer.ui.clipboard import TkClipboard


class TestTkClipboard:
    def test_read_text(self) -> None:
        root = MagicMock()
        root.clipboard_get.return_value = "copied"
        assert TkClipboard(root).read_text() == "copied"

    def test_read_text_empty_clipboard(self) -> None:
        root = MagicMock()
        root.clipboard_get.side_effect = tk.TclError("no text")
        assert TkClipboard(root).read_text() is None

    def test_write_text(self) -> None:
        root = MagicMock()
        TkClipboard(root).write_text("hello")
        root.clipboard_clear.assert_called_once_with()
        root.clipboard_append.assert_called_once_with("hello")

    def test_write_empty_text_is_ignored(self) -> None:
        root = MagicMock()
        TkClipboard(root).write_text("")
        root.clipboard_clear.assert_not_called()
        root.clipboard_append.assert_not_called()
