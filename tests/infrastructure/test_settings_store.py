"""Tests for settings persistence."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from text_transformer.infrastructure.settings_store import (
    APP_DIR_NAME,
    Settings,
    SettingsStore,
    default_settings_path,
)


class TestSettingsDefaults:
    def test_defaults(self) -> None:
        assert Settings() == Settings(check_updates=True)


class TestSettingsStore:
    def test_missing_file_returns_defaults(self, tmp_path: Path) -> None:
        store = SettingsStore(tmp_path / "settings.json")
        assert store.load() == Settings()

    def test_round_trip(self, tmp_path: Path) -> None:
        store = SettingsStore(tmp_path / "nested" / "settings.json")
        store.save(Settings(check_updates=False))
        assert store.load() == Settings(check_updates=False)

    def test_written_file_is_json(self, tmp_path: Path) -> None:
        path = tmp_path / "settings.json"
        SettingsStore(path).save(Settings(check_updates=False))
        assert json.loads(path.read_text(encoding="utf-8")) == {
            "check_updates": False
        }

    def test_corrupt_file_returns_defaults(self, tmp_path: Path) -> None:
        path = tmp_path / "settings.json"
        path.write_text("{not json", encoding="utf-8")
        assert SettingsStore(path).load() == Settings()

    def test_non_object_file_returns_defaults(self, tmp_path: Path) -> None:
        path = tmp_path / "settings.json"
        path.write_text("[1, 2, 3]", encoding="utf-8")
        assert SettingsStore(path).load() == Settings()

    @pytest.mark.parametrize("value", ["yes", 1, None, [], {}])
    def test_invalid_field_falls_back(self, tmp_path: Path, value: object) -> None:
        path = tmp_path / "settings.json"
        path.write_text(json.dumps({"check_updates": value}), encoding="utf-8")
        assert SettingsStore(path).load() == Settings()

    def test_unknown_fields_are_ignored(self, tmp_path: Path) -> None:
        path = tmp_path / "settings.json"
        path.write_text(
            json.dumps({"check_updates": False, "future": "value"}),
            encoding="utf-8",
        )
        assert SettingsStore(path).load() == Settings(check_updates=False)

    def test_no_temporary_files_remain(self, tmp_path: Path) -> None:
        store = SettingsStore(tmp_path / "settings.json")
        store.save(Settings())
        assert list(tmp_path.glob(".settings-*.tmp")) == []

    def test_path_property(self, tmp_path: Path) -> None:
        path = tmp_path / "settings.json"
        assert SettingsStore(path).path == path


class TestDefaultPath:
    def test_linux_xdg(self, monkeypatch, tmp_path: Path) -> None:
        monkeypatch.setattr(sys, "platform", "linux")
        monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
        assert default_settings_path() == tmp_path / APP_DIR_NAME / "settings.json"

    def test_linux_without_xdg(self, monkeypatch, tmp_path: Path) -> None:
        monkeypatch.setattr(sys, "platform", "linux")
        monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
        monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
        assert default_settings_path() == (
            tmp_path / ".config" / APP_DIR_NAME / "settings.json"
        )

    def test_macos(self, monkeypatch, tmp_path: Path) -> None:
        monkeypatch.setattr(sys, "platform", "darwin")
        monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
        assert default_settings_path() == (
            tmp_path / "Library" / "Application Support" / APP_DIR_NAME / "settings.json"
        )

    def test_windows(self, monkeypatch, tmp_path: Path) -> None:
        monkeypatch.setattr(sys, "platform", "win32")
        monkeypatch.setenv("APPDATA", str(tmp_path))
        assert default_settings_path() == tmp_path / APP_DIR_NAME / "settings.json"
