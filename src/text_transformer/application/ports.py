"""Ports the application layer needs from the outside world."""

from __future__ import annotations

from typing import Protocol

from ..domain.release import Release


class ReleaseFeed(Protocol):
    """Source of the latest published release metadata."""

    def latest_release(self) -> Release:
        """Return the latest release.

        Raises:
            OSError: when the network or the HTTP response fails.
            ValueError: when the response is not usable release metadata.
        """
        ...
