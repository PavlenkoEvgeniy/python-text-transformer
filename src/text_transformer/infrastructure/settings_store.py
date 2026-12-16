"""Versioned JSON settings stored in the platform configuration directory."""

from __future__ import annotations

import json
import os
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

APP_DIR_NAME = "text-transformer"
SETTINGS_FILENAME = "settings.json"


@dataclass(frozen=True, slots=True)
class Settings:
    """User preferences. Every field has a safe default."""

    check_updates: bool = True


def default_settings_path() -> Path:
    """Return the settings path for the running platform."""
    if sys.platform.startswith("win"):
        base = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / APP_DIR_NAME / SETTINGS_FILENAME


class SettingsStore:
    """Read and atomically write :class:`Settings` as JSON."""

    def __init__(self, path: Path | None = None) -> None:
        self._path = path if path is not None else default_settings_path()

    @property
    def path(self) -> Path:
        return self._path

    def load(self) -> Settings:
        """Return stored settings, falling back to defaults per field."""
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return Settings()
        if not isinstance(raw, dict):
            return Settings()
        return Settings(check_updates=_as_bool(raw.get("check_updates"), True))

    def save(self, settings: Settings) -> None:
        """Write ``settings`` atomically, creating the directory when needed."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(
            {"check_updates": settings.check_updates}, indent=2
        ) + "\n"
        descriptor, temporary = tempfile.mkstemp(
            dir=self._path.parent, prefix=".settings-", suffix=".tmp", text=True
        )
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                handle.write(payload)
            os.replace(temporary, self._path)
        except BaseException:
            try:
                os.unlink(temporary)
            except OSError:
                pass
            raise


def _as_bool(value: Any, default: bool) -> bool:
    return value if isinstance(value, bool) else default
