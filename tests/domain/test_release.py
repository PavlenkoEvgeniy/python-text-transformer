"""Tests for release metadata and download selection."""

from __future__ import annotations

import pytest

from text_transformer.domain.release import (
    PlatformTarget,
    Release,
    ReleaseAsset,
    select_download_url,
)
from text_transformer.domain.version import Version

PAGE = "https://github.com/example/releases/tag/v1.2.0"


def asset(name: str, url: str = "https://example.test/file") -> ReleaseAsset:
    return ReleaseAsset(name=name, url=url)


class TestRelease:
    def test_version_from_tag(self) -> None:
        release = Release(tag="v1.2.3", page_url=PAGE)
        assert release.version == Version((1, 2, 3))

    def test_version_none_for_non_numeric_tag(self) -> None:
        assert Release(tag="nightly", page_url=PAGE).version is None

    def test_assets_default_to_empty(self) -> None:
        assert Release(tag="v1", page_url=PAGE).assets == ()


class TestSelectDownloadUrl:
    def test_linux_prefers_deb(self) -> None:
        assets = (
            asset("app-linux-x86_64.rpm", "https://example.test/rpm"),
            asset("app-linux-amd64.deb", "https://example.test/deb"),
        )
        assert (
            select_download_url(assets, PlatformTarget.LINUX, PAGE, "deb")
            == "https://example.test/deb"
        )

    def test_linux_prefers_rpm_when_asked(self) -> None:
        assets = (
            asset("app-linux-amd64.deb", "https://example.test/deb"),
            asset("app-linux-x86_64.rpm", "https://example.test/rpm"),
        )
        assert (
            select_download_url(assets, PlatformTarget.LINUX, PAGE, "rpm")
            == "https://example.test/rpm"
        )

    def test_linux_defaults_to_deb_order(self) -> None:
        assets = (
            asset("app-linux-x86_64.rpm", "https://example.test/rpm"),
            asset("app-linux-amd64.deb", "https://example.test/deb"),
        )
        assert (
            select_download_url(assets, PlatformTarget.LINUX, PAGE)
            == "https://example.test/deb"
        )

    def test_linux_falls_back_to_other_package(self) -> None:
        assets = (asset("app-linux.AppImage", "https://example.test/appimage"),)
        assert (
            select_download_url(assets, PlatformTarget.LINUX, PAGE, "deb")
            == "https://example.test/appimage"
        )

    def test_windows_prefers_setup(self) -> None:
        assets = (
            asset("app-windows.zip", "https://example.test/zip"),
            asset("app-windows-setup.exe", "https://example.test/setup"),
        )
        assert (
            select_download_url(assets, PlatformTarget.WINDOWS, PAGE)
            == "https://example.test/setup"
        )

    def test_windows_accepts_msi(self) -> None:
        assets = (asset("app-windows.msi", "https://example.test/msi"),)
        assert (
            select_download_url(assets, PlatformTarget.WINDOWS, PAGE)
            == "https://example.test/msi"
        )

    def test_macos_prefers_dmg(self) -> None:
        assets = (
            asset("app-macos.zip", "https://example.test/zip"),
            asset("app-macos.dmg", "https://example.test/dmg"),
        )
        assert (
            select_download_url(assets, PlatformTarget.MACOS, PAGE)
            == "https://example.test/dmg"
        )

    def test_macos_accepts_pkg(self) -> None:
        assets = (asset("app-macos.pkg", "https://example.test/pkg"),)
        assert (
            select_download_url(assets, PlatformTarget.MACOS, PAGE)
            == "https://example.test/pkg"
        )

    def test_matching_asset_without_preferred_suffix(self) -> None:
        assets = (asset("app-linux.tar.gz", "https://example.test/tar"),)
        assert (
            select_download_url(assets, PlatformTarget.LINUX, PAGE)
            == "https://example.test/tar"
        )

    def test_no_platform_match_falls_back_to_page(self) -> None:
        assets = (asset("app-windows-setup.exe"),)
        assert select_download_url(assets, PlatformTarget.LINUX, PAGE) == PAGE

    def test_http_assets_are_ignored(self) -> None:
        assets = (asset("app-linux.deb", "http://example.test/deb"),)
        assert select_download_url(assets, PlatformTarget.LINUX, PAGE) == PAGE

    def test_asset_names_are_matched_case_insensitively(self) -> None:
        assets = (asset("TextTransformer-1.2.0-LINUX-amd64.DEB", "https://example.test/deb"),)
        assert (
            select_download_url(assets, PlatformTarget.LINUX, PAGE)
            == "https://example.test/deb"
        )

    def test_empty_assets_fall_back_to_page(self) -> None:
        assert select_download_url((), PlatformTarget.WINDOWS, PAGE) == PAGE
