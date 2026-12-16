"""Modal dialogs used by the main window."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

from ..domain.release import UpdateInfo

APP_NAME = "Text Transformer Pro"
LICENSE_NAME = "Freeware"
COPYRIGHT_YEAR = 2026


def about_text(version: str, author: str, email: str) -> str:
    """Build the About dialog body."""
    return (
        f"{APP_NAME}\n"
        f"Version {version}\n"
        f"License: {LICENSE_NAME}\n\n"
        f"Copyright {COPYRIGHT_YEAR}\n"
        f"Author: {author}\n"
        f"Email: {email}"
    )


def show_about(
    parent: tk.Misc,
    *,
    version: str,
    author: str,
    email: str,
) -> None:
    """Show the About dialog."""
    messagebox.showinfo(
        "About", about_text(version, author, email), parent=parent
    )


def show_update_available(parent: tk.Misc, info: UpdateInfo) -> bool:
    """Ask whether to open the download for a newer release."""
    message = (
        f"Version {info.version} is available.\n\n"
        f"Download: {info.download_url}\n\n"
        "Open the download page now?"
    )
    return bool(
        messagebox.askyesno("Update available", message, parent=parent)
    )


def show_update_error(parent: tk.Misc, message: str) -> None:
    """Report a failed manual update check."""
    messagebox.showerror("Update check failed", message, parent=parent)


def show_info(parent: tk.Misc, title: str, message: str) -> None:
    """Show a plain information dialog."""
    messagebox.showinfo(title, message, parent=parent)
