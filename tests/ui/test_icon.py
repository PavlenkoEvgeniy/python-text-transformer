"""Tests for icon resolution."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path

from text_transformer.ui import icon


class FakeImage:
    def __init__(self, **kwargs) -> None:
        self.kwargs = kwargs


class FakeRoot:
    def __init__(self, fail: bool = False) -> None:
        self.fail = fail
        self.applied = None

    def iconphoto(self, default, image) -> None:
        if self.fail:
            raise tk.TclError("no display")
        self.applied = (default, image)


class TestResourcePath:
    def test_source_layout(self) -> None:
        path = icon.resource_path()
        assert path.name == "icon.png"
        assert path.parent.name == "text_transformer"
        assert path.parent.parent.name == "src"

    def test_frozen_layout(self, monkeypatch, tmp_path: Path) -> None:
        monkeypatch.setattr(icon.sys, "_MEIPASS", str(tmp_path), raising=False)
        assert icon.resource_path() == tmp_path / "text_transformer" / "icon.png"

    def test_named_resource(self) -> None:
        assert icon.resource_path("other.png").name == "other.png"


class TestLoadIcon:
    def test_missing_file_returns_none(self, monkeypatch, tmp_path: Path) -> None:
        monkeypatch.setattr(icon, "resource_path", lambda name=icon.ICON_FILENAME: tmp_path / "missing.png")
        assert icon.load_icon(FakeRoot()) is None

    def test_icon_is_applied_and_kept_alive(self, monkeypatch, tmp_path: Path) -> None:
        path = tmp_path / "icon.png"
        path.write_bytes(b"not a real png")
        monkeypatch.setattr(icon, "resource_path", lambda name=icon.ICON_FILENAME: path)
        monkeypatch.setattr(icon.tk, "PhotoImage", FakeImage)

        root = FakeRoot()
        image = icon.load_icon(root)

        assert isinstance(image, FakeImage)
        assert root.applied == (True, image)
        assert getattr(root, "_text_transformer_icon") is image

    def test_photo_image_error_returns_none(self, monkeypatch, tmp_path: Path) -> None:
        path = tmp_path / "icon.png"
        path.write_bytes(b"x")
        monkeypatch.setattr(icon, "resource_path", lambda name=icon.ICON_FILENAME: path)

        def failing(**kwargs):
            raise tk.TclError("bad image")

        monkeypatch.setattr(icon.tk, "PhotoImage", failing)
        assert icon.load_icon(FakeRoot()) is None

    def test_iconphoto_error_still_returns_image(self, monkeypatch, tmp_path: Path) -> None:
        path = tmp_path / "icon.png"
        path.write_bytes(b"x")
        monkeypatch.setattr(icon, "resource_path", lambda name=icon.ICON_FILENAME: path)
        monkeypatch.setattr(icon.tk, "PhotoImage", FakeImage)

        image = icon.load_icon(FakeRoot(fail=True))
        assert isinstance(image, FakeImage)
