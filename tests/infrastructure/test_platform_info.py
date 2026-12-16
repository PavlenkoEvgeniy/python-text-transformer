"""Tests for platform detection."""

from __future__ import annotations

from pathlib import Path

from text_transformer.domain.release import PlatformTarget
from text_transformer.infrastructure.platform_info import (
    current_target,
    linux_package_kind,
    package_kind_for_target,
)


class TestCurrentTarget:
    def test_windows(self) -> None:
        assert current_target("win32") is PlatformTarget.WINDOWS

    def test_macos(self) -> None:
        assert current_target("darwin") is PlatformTarget.MACOS

    def test_linux(self) -> None:
        assert current_target("linux") is PlatformTarget.LINUX

    def test_other_unix_defaults_to_linux(self) -> None:
        assert current_target("freebsd13") is PlatformTarget.LINUX


class TestLinuxPackageKind:
    def write(self, path: Path, content: str) -> str:
        path.write_text(content, encoding="utf-8")
        return str(path)

    def test_debian_family(self, tmp_path: Path) -> None:
        release = self.write(tmp_path / "os-release", 'ID=ubuntu\nID_LIKE=debian\n')
        assert linux_package_kind(release, which=lambda name: None) == "deb"

    def test_rpm_family(self, tmp_path: Path) -> None:
        release = self.write(tmp_path / "os-release", 'ID=fedora\n')
        assert linux_package_kind(release, which=lambda name: None) == "rpm"

    def test_id_like_is_split(self, tmp_path: Path) -> None:
        release = self.write(tmp_path / "os-release", 'ID_LIKE="rhel centos"\n')
        assert linux_package_kind(release, which=lambda name: None) == "rpm"

    def test_tool_fallback_deb(self, tmp_path: Path) -> None:
        release = self.write(tmp_path / "os-release", "ID=unknown\n")
        which = lambda name: "/usr/bin/apt-get" if name == "apt-get" else None
        assert linux_package_kind(release, which=which) == "deb"

    def test_tool_fallback_rpm(self, tmp_path: Path) -> None:
        release = self.write(tmp_path / "os-release", "ID=unknown\n")
        which = lambda name: "/usr/bin/dnf" if name == "dnf" else None
        assert linux_package_kind(release, which=which) == "rpm"

    def test_nothing_detected(self, tmp_path: Path) -> None:
        release = self.write(tmp_path / "os-release", "ID=unknown\n")
        assert linux_package_kind(release, which=lambda name: None) is None

    def test_missing_file_uses_tools(self, tmp_path: Path) -> None:
        missing = str(tmp_path / "missing")
        which = lambda name: "/usr/bin/rpm" if name == "rpm" else None
        assert linux_package_kind(missing, which=which) == "rpm"


class TestPackageKindForTarget:
    def test_non_linux_is_none(self) -> None:
        assert package_kind_for_target(PlatformTarget.WINDOWS) is None
        assert package_kind_for_target(PlatformTarget.MACOS) is None

    def test_linux_detects(self, monkeypatch) -> None:
        monkeypatch.setattr(
            "text_transformer.infrastructure.platform_info.linux_package_kind",
            lambda: "deb",
        )
        assert package_kind_for_target(PlatformTarget.LINUX) == "deb"
