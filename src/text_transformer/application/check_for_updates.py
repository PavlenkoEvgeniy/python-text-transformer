"""Use case: ask whether a newer release exists and where to get it."""

from __future__ import annotations

from dataclasses import dataclass

from ..domain.release import (
    PlatformTarget,
    Release,
    UpdateInfo,
    select_download_url,
)
from ..domain.version import Version
from .ports import ReleaseFeed


@dataclass(frozen=True, slots=True)
class CheckForUpdates:
    """Compare the latest release with the running version."""

    feed: ReleaseFeed
    current_version: Version

    def execute(
        self,
        target: PlatformTarget,
        linux_package_kind: str | None = None,
    ) -> UpdateInfo | None:
        """Return update information, or ``None`` when the running version is current.

        Raises:
            OSError: when the release feed cannot be read.
            ValueError: when the feed returns unusable metadata.
        """
        return self.evaluate(self.feed.latest_release(), target, linux_package_kind)

    def evaluate(
        self,
        release: Release,
        target: PlatformTarget,
        linux_package_kind: str | None = None,
    ) -> UpdateInfo | None:
        """Decide whether ``release`` is an update for the running version."""
        version = release.version
        if version is None or not version.is_newer_than(self.current_version):
            return None
        return UpdateInfo(
            version=version,
            download_url=select_download_url(
                release.assets,
                target,
                release_url=release.page_url,
                package_kind=linux_package_kind,
            ),
            release_url=release.page_url,
        )
