"""Detect the running platform and, on Linux, its package family."""

from __future__ import annotations

import shutil
import sys
from collections.abc import Callable

from ..domain.release import PlatformTarget

_DEB_DISTROS = {
    "debian",
    "ubuntu",
    "linuxmint",
    "pop",
    "elementary",
    "zorin",
}
_RPM_DISTROS = {
    "fedora",
    "rhel",
    "centos",
    "rocky",
    "almalinux",
    "opensuse",
    "opensuse-leap",
    "opensuse-tumbleweed",
    "suse",
    "amzn",
}


def current_target(platform: str | None = None) -> PlatformTarget:
    """Map a ``sys.platform`` value to the release target."""
    value = sys.platform if platform is None else platform
    if value.startswith("win"):
        return PlatformTarget.WINDOWS
    if value == "darwin":
        return PlatformTarget.MACOS
    return PlatformTarget.LINUX


def linux_package_kind(
    os_release: str = "/etc/os-release",
    which: Callable[[str], str | None] = shutil.which,
) -> str | None:
    """Return ``deb`` or ``rpm`` for the running Linux distribution.

    Returns ``None`` when neither family can be identified.
    """
    identifiers = _read_distribution_ids(os_release)
    if identifiers & _DEB_DISTROS:
        return "deb"
    if identifiers & _RPM_DISTROS:
        return "rpm"
    if which("apt-get") or which("dpkg"):
        return "deb"
    if which("dnf") or which("yum") or which("zypper") or which("rpm"):
        return "rpm"
    return None


def package_kind_for_target(target: PlatformTarget) -> str | None:
    """Return the package family only when the target is Linux."""
    if target is PlatformTarget.LINUX:
        return linux_package_kind()
    return None


def _read_distribution_ids(os_release: str) -> set[str]:
    identifiers: set[str] = set()
    try:
        with open(os_release, encoding="utf-8") as handle:
            for line in handle:
                key, _, value = line.partition("=")
                if key in ("ID", "ID_LIKE"):
                    identifiers.update(
                        value.strip().strip('"').lower().split()
                    )
    except OSError:
        pass
    return identifiers
