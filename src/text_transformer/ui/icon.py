"""Resolve and apply the bundled application icon."""

from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path

PACKAGE_NAME = "text_transformer"
ICON_FILENAME = "icon.png"
_ICON_ATTRIBUTE = "_text_transformer_icon"


def resource_path(filename: str = ICON_FILENAME) -> Path:
    """Return the path of a bundled resource in source and frozen builds."""
    bundle_dir = getattr(sys, "_MEIPASS", None)
    if bundle_dir:
        return Path(bundle_dir) / PACKAGE_NAME / filename
    return Path(__file__).resolve().parent.parent / filename


def load_icon(root: tk.Misc) -> tk.PhotoImage | None:
    """Set the window icon, returning ``None`` when the resource is unavailable."""
    path = resource_path()
    if not path.is_file():
        return None

    try:
        image = tk.PhotoImage(master=root, file=str(path))
    except (tk.TclError, OSError):
        return None

    try:
        root.iconphoto(True, image)
    except tk.TclError:
        pass

    # Tk deletes a PhotoImage once its last Python reference is collected; the
    # root must keep the image alive for as long as the window exists.
    setattr(root, _ICON_ATTRIBUTE, image)
    return image
