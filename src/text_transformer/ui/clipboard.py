"""Clipboard port and its Tkinter adapter."""

from __future__ import annotations

import tkinter as tk
from typing import Protocol


class Clipboard(Protocol):
    """Read and write plain text on the system clipboard."""

    def read_text(self) -> str | None:
        """Return clipboard text, or ``None`` when it holds no text."""
        ...

    def write_text(self, text: str) -> None:
        """Put ``text`` on the clipboard."""
        ...


class TkClipboard:
    """Clipboard adapter backed by a Tk root or widget."""

    def __init__(self, root: tk.Misc) -> None:
        self._root = root

    def read_text(self) -> str | None:
        try:
            value = self._root.clipboard_get()
        except tk.TclError:
            return None
        return value if isinstance(value, str) else None

    def write_text(self, text: str) -> None:
        if not text:
            return
        self._root.clipboard_clear()
        self._root.clipboard_append(text)
