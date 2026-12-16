"""Fixtures for UI tests."""

from __future__ import annotations

import tkinter as tk

import pytest


@pytest.fixture
def tk_root():
    """A withdrawn Tk root, or skip when no display is available."""
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"Tk is not available: {error}")
    root.withdraw()
    try:
        yield root
    finally:
        root.destroy()
