"""Keep the package and project metadata versions in sync."""

from __future__ import annotations

import tomllib
from pathlib import Path

from text_transformer import __version__


def test_pyproject_version_matches_package() -> None:
    root = Path(__file__).resolve().parent.parent
    data = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    assert data["project"]["version"] == __version__


def test_readme_mentions_running_version() -> None:
    root = Path(__file__).resolve().parent.parent
    readme = (root / "README.md").read_text(encoding="utf-8")
    assert f"**Version:** {__version__}" in readme
