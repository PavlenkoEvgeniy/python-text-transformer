"""Tests for the CheckForUpdates use case."""

from __future__ import annotations

import pytest

from text_transformer.application.check_for_updates import CheckForUpdates
from text_transformer.domain.release import PlatformTarget, Release
from text_transformer.domain.version import Version
from tests.conftest import FakeReleaseFeed


def use_case(release: Release | None = None, error: Exception | None = None) -> CheckForUpdates:
    return CheckForUpdates(FakeReleaseFeed(release, error), Version((1, 1, 0)))


class TestCheckForUpdates:
    def test_newer_release_returns_update_info(self, release: Release) -> None:
        info = use_case(release).execute(PlatformTarget.LINUX, "deb")
        assert info is not None
        assert str(info.version) == "1.2.0"
        assert info.download_url == "https://example.test/linux.deb"
        assert info.release_url == release.page_url

    def test_windows_selects_setup(self, release: Release) -> None:
        info = use_case(release).execute(PlatformTarget.WINDOWS)
        assert info is not None
        assert info.download_url == "https://example.test/windows-setup.exe"

    def test_macos_selects_dmg(self, release: Release) -> None:
        info = use_case(release).execute(PlatformTarget.MACOS)
        assert info is not None
        assert info.download_url == "https://example.test/macos.dmg"

    def test_rpm_distribution_selects_rpm(self, release: Release) -> None:
        info = use_case(release).execute(PlatformTarget.LINUX, "rpm")
        assert info is not None
        assert info.download_url == "https://example.test/linux.rpm"

    def test_same_version_returns_none(self) -> None:
        release = Release(tag="v1.1.0", page_url="https://example.test")
        assert use_case(release).execute(PlatformTarget.LINUX) is None

    def test_older_version_returns_none(self) -> None:
        release = Release(tag="v1.0.9", page_url="https://example.test")
        assert use_case(release).execute(PlatformTarget.LINUX) is None

    def test_malformed_tag_returns_none(self) -> None:
        release = Release(tag="nightly", page_url="https://example.test")
        assert use_case(release).execute(PlatformTarget.LINUX) is None

    def test_feed_error_propagates(self) -> None:
        with pytest.raises(OSError):
            use_case(error=OSError("offline")).execute(PlatformTarget.LINUX)

    def test_feed_is_called_once(self, release: Release) -> None:
        feed = FakeReleaseFeed(release)
        CheckForUpdates(feed, Version((1, 0))).execute(PlatformTarget.LINUX)
        assert feed.calls == 1

    def test_evaluate_uses_prepared_release(self, release: Release) -> None:
        info = use_case().evaluate(release, PlatformTarget.LINUX, "deb")
        assert info is not None
        assert info.download_url == "https://example.test/linux.deb"
