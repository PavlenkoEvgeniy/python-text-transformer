"""Modal dialogs: About, update offer, and plain messages.

The dialogs are Tkinter toplevels rather than ``messagebox`` popups so the
application can show its own icon, typography, and button labels, matching the
sibling Image Manipulator project.
"""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from .. import __version__
from ..domain.release import UpdateInfo
from .icon import resource_path
from .positioning import center_over_parent

APP_NAME = "Text Transformer Pro"
LICENSE_NAME = "Freeware"
COPYRIGHT_NOTICE = "Copyright © 2026"
DESCRIPTION = (
    "Text Transformer Pro converts text between uppercase, lowercase, "
    "capitalize, and title case.\nIt runs offline and needs no account."
)

ABOUT_ICON = "icon-96.png"


class AboutDialog:
    """The About window: icon, name, version, license, author, and close."""

    def __init__(
        self,
        parent: tk.Wm,
        *,
        version: str,
        author: str,
        email: str,
    ) -> None:
        self.window = tk.Toplevel(parent)
        self.window.title(f"About {APP_NAME}")
        self.window.resizable(False, False)
        self.window.transient(parent)

        # Build content first, then size the dialog from its real dimensions
        # and center it over the parent before it settles.
        self.window.withdraw()
        self._create_content(version=version, author=author, email=email)
        self.window.deiconify()
        center_over_parent(window=self.window, parent=parent)
        self.window.bind("<Escape>", lambda event: self.window.destroy())
        _grab_and_focus(self.window, self.close_button)

    def _create_content(self, *, version: str, author: str, email: str) -> None:
        frame = ttk.Frame(self.window, padding="24")
        frame.pack(fill=tk.BOTH, expand=True)

        self._add_icon(frame)

        tk.Label(
            frame,
            text=APP_NAME,
            font=("Arial", 16, "bold"),
        ).pack(pady=(0, 8))

        ttk.Label(frame, text=f"Version {version}").pack(pady=(0, 14))

        ttk.Separator(frame, orient="horizontal").pack(fill=tk.X, pady=(0, 14))

        ttk.Label(frame, text=f"License: {LICENSE_NAME}").pack(anchor=tk.W, pady=2)
        ttk.Label(frame, text=COPYRIGHT_NOTICE).pack(anchor=tk.W, pady=2)
        ttk.Label(frame, text=f"Author: {author}").pack(anchor=tk.W, pady=2)
        ttk.Label(frame, text=f"Email: {email}").pack(anchor=tk.W, pady=2)

        ttk.Separator(frame, orient="horizontal").pack(fill=tk.X, pady=14)

        tk.Label(
            frame,
            text=DESCRIPTION,
            font=("Arial", 9),
            wraplength=380,
            justify=tk.CENTER,
        ).pack(pady=(0, 14))

        self.close_button = ttk.Button(
            frame, text="Close", command=self.window.destroy
        )
        self.close_button.pack()

    def _add_icon(self, frame: ttk.Frame) -> None:
        path = resource_path(ABOUT_ICON)
        if not path.is_file():
            return
        try:
            photo = tk.PhotoImage(master=self.window, file=str(path))
        except (tk.TclError, OSError):
            return

        logo = tk.Label(frame, image=photo, borderwidth=0)
        # The label, not the dialog, must own the image: a PhotoImage
        # referenced only by a short-lived dialog is destroyed by the garbage
        # collector while the label keeps its size, leaving blank space.
        logo.image = photo
        logo.pack(pady=(0, 4))


class UpdateDialog:
    """Offer a direct download link for a newer release."""

    def __init__(
        self,
        parent: tk.Wm,
        info: UpdateInfo,
        *,
        on_download: Callable[[str], bool],
        current_version: str = __version__,
    ) -> None:
        self.info = info
        self._on_download = on_download
        self.download_requested = False

        self.window = tk.Toplevel(parent)
        self.window.title("Update Available")
        self.window.resizable(False, False)
        self.window.transient(parent)

        self.window.withdraw()
        frame = ttk.Frame(self.window, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            frame,
            text=(
                f"Version {info.version} is available. "
                f"You are using {current_version}."
            ),
            wraplength=420,
            justify=tk.LEFT,
        ).pack(anchor=tk.W)

        ttk.Label(
            frame,
            text=info.download_url,
            foreground="#1b6ec2",
            wraplength=420,
            justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(10, 16))

        buttons = ttk.Frame(frame)
        buttons.pack(fill=tk.X)
        self.download_button = ttk.Button(
            buttons, text="Download", command=self._download
        )
        self.download_button.pack(side=tk.LEFT)
        ttk.Button(
            buttons, text="Later", command=self.window.destroy
        ).pack(side=tk.RIGHT)

        self.window.deiconify()
        center_over_parent(window=self.window, parent=parent)
        self.window.bind("<Escape>", lambda event: self.window.destroy())
        _grab_and_focus(self.window, self.download_button)

    def _download(self) -> None:
        """Open the download in the browser and close the dialog."""
        url = self.info.download_url
        if not url.startswith("https://"):
            url = self.info.release_url
        try:
            opened = self._on_download(url)
        except ValueError as error:
            MessageDialog(self.window, "error", "Download Failed", str(error))
            return
        if not opened:
            MessageDialog(
                self.window,
                "error",
                "Download Failed",
                f"Could not open the download page: {url}",
            )
            return
        self.download_requested = True
        self.window.destroy()


class MessageDialog:
    """Modal message dialog centered over its parent window."""

    _STYLES = {
        "error": ("✖", "#b3261e"),
        "warning": ("⚠", "#b36b00"),
        "info": ("ℹ", "#1b6ec2"),
    }

    def __init__(self, parent: tk.Wm, level: str, title: str, message: str) -> None:
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.resizable(False, False)
        self.window.transient(parent)

        icon_text, color = self._STYLES[level]
        frame = ttk.Frame(self.window, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        body = ttk.Frame(frame)
        body.pack()
        tk.Label(body, text=icon_text, fg=color, font=("Arial", 24)).pack(
            side=tk.LEFT, padx=(0, 12)
        )
        ttk.Label(body, text=message, wraplength=360, justify=tk.LEFT).pack(
            side=tk.LEFT
        )

        self.ok_button = ttk.Button(
            frame, text="OK", command=self.window.destroy, width=10
        )
        self.ok_button.pack(pady=(16, 0))

        center_over_parent(window=self.window, parent=parent)
        self.window.bind("<Return>", lambda event: self.window.destroy())
        self.window.bind("<Escape>", lambda event: self.window.destroy())
        _grab_and_focus(self.window, self.ok_button)


def _grab_and_focus(window: tk.Toplevel, widget: tk.Widget) -> None:
    """Make a dialog modal, tolerating a window that is not viewable yet."""
    try:
        if not window.winfo_ismapped():
            window.wait_visibility()
        window.grab_set()
        widget.focus_set()
    except tk.TclError:
        pass


def show_about(
    parent: tk.Wm,
    *,
    version: str,
    author: str,
    email: str,
) -> None:
    """Show the About dialog."""
    AboutDialog(parent, version=version, author=author, email=email)


def show_update_available(
    parent: tk.Wm,
    info: UpdateInfo,
    *,
    on_download: Callable[[str], bool],
) -> None:
    """Show the update offer with a Download button."""
    UpdateDialog(parent, info, on_download=on_download)


def show_no_update(parent: tk.Wm, version: str = __version__) -> None:
    """Tell the user a manual check found no newer release."""
    MessageDialog(
        parent,
        "info",
        "No Updates",
        f"You are using the latest version ({version}).",
    )


def show_update_error(parent: tk.Wm, message: str) -> None:
    """Report a failed update check."""
    MessageDialog(
        parent,
        "error",
        "Update Check Failed",
        f"Could not check for updates: {message}",
    )


def show_info(parent: tk.Wm, title: str, message: str) -> None:
    """Show a plain information dialog."""
    MessageDialog(parent, "info", title, message)
