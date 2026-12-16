"""Release metadata and the policy that picks a download for a platform."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .version import Version


class PlatformTarget(str, Enum):
    """The operating-system family a download is intended for."""

    WINDOWS = "windows"
    MACOS = "macos"
    LINUX = "linux"


@dataclass(frozen=True, slots=True)
class ReleaseAsset:
    """One downloadable file attached to a release."""

    name: str
    url: str


@dataclass(frozen=True, slots=True)
class Release:
    """The public metadata of the latest release."""

    tag: str
    page_url: str
    assets: tuple[ReleaseAsset, ...] = ()

    @property
    def version(self) -> Version | None:
        """The numeric version carried by the tag, or ``None`` when malformed."""
        return Version.parse(self.tag)


@dataclass(frozen=True, slots=True)
class UpdateInfo:
    """A newer release and where the user can get it."""

    version: Version
    download_url: str
    release_url: str


_LINUX_SUFFIX_ORDER = (".deb", ".rpm", ".appimage")


def _is_https(asset: ReleaseAsset) -> bool:
    return asset.url.startswith("https://")


def _linux_suffixes(package_kind: str | None) -> tuple[str, ...]:
    if package_kind in ("deb", "rpm"):
        preferred = f".{package_kind}"
        return (preferred,) + tuple(
            suffix for suffix in _LINUX_SUFFIX_ORDER if suffix != preferred
        )
    return _LINUX_SUFFIX_ORDER


def select_download_url(
    assets: tuple[ReleaseAsset, ...],
    target: PlatformTarget,
    release_url: str,
    package_kind: str | None = None,
) -> str:
    """Pick the best HTTPS download for ``target``.

    Linux prefers the package type of the running distribution, then any other
    package format. Windows prefers a setup executable; macOS prefers a disk
    image or package. The release page is the fallback when no asset matches.
    """
    secure_assets = [asset for asset in assets if _is_https(asset)]
    if not secure_assets:
        return release_url

    matches = [
        asset for asset in secure_assets if target.value in asset.name.casefold()
    ]
    if not matches:
        return release_url

    if target is PlatformTarget.LINUX:
        for suffix in _linux_suffixes(package_kind):
            for asset in matches:
                if asset.name.casefold().endswith(suffix):
                    return asset.url
    elif target is PlatformTarget.WINDOWS:
        for asset in matches:
            name = asset.name.casefold()
            if "setup" in name or name.endswith(".msi"):
                return asset.url
    elif target is PlatformTarget.MACOS:
        for asset in matches:
            if asset.name.casefold().endswith((".dmg", ".pkg")):
                return asset.url

    return matches[0].url
