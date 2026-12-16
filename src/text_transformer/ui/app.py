"""Composition root: wire adapters, use cases, and the window together."""

from __future__ import annotations

import tkinter as tk

from .. import __author__, __email__, __version__
from ..application.check_for_updates import CheckForUpdates
from ..application.transform_text import TransformText
from ..domain.release import UpdateInfo
from ..domain.version import Version
from ..infrastructure.browser import open_url
from ..infrastructure.github_release_feed import GitHubReleaseFeed
from ..infrastructure.platform_info import current_target, package_kind_for_target
from ..infrastructure.settings_store import Settings, SettingsStore
from .clipboard import TkClipboard
from .dialogs import show_update_available, show_update_error
from .icon import load_icon
from .main_window import MainWindow
from .updates import UpdateController


def main() -> None:
    """Start Text Transformer Pro."""
    settings_store = SettingsStore()
    settings = settings_store.load()

    root = tk.Tk()
    load_icon(root)

    current_version = Version.parse(__version__) or Version((0,))
    target = current_target()

    def handle_update(info: UpdateInfo) -> None:
        if not show_update_available(root, info):
            return
        try:
            opened = open_url(info.download_url)
        except ValueError as error:
            show_update_error(root, str(error))
            return
        if not opened:
            show_update_error(
                root, f"Could not open the download page: {info.download_url}"
            )

    updates = UpdateController(
        root=root,
        check=CheckForUpdates(GitHubReleaseFeed(), current_version),
        target=target,
        package_kind=package_kind_for_target(target),
        on_update=handle_update,
        on_error=lambda message: show_update_error(root, message),
    )

    def save_automatic_updates(enabled: bool) -> None:
        try:
            settings_store.save(Settings(check_updates=enabled))
        except OSError:
            pass

    window = MainWindow(
        root,
        TransformText(),
        TkClipboard(root),
        version=__version__,
        author=__author__,
        email=__email__,
        automatic_updates=settings.check_updates,
        on_check_updates=lambda: updates.check(manual=True),
        on_automatic_updates_changed=save_automatic_updates,
    )
    window.build()

    if settings.check_updates:
        updates.schedule_automatic()

    root.mainloop()


if __name__ == "__main__":
    main()
