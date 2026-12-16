"""Tests for dialog positioning helpers."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from text_transformer.ui.positioning import centered_origin, center_over_parent


class TestCenteredOrigin:
    @pytest.mark.parametrize(
        ("container", "window", "expected"),
        [
            ((800, 600), (200, 100), (300, 250)),
            ((100, 100), (100, 100), (0, 0)),
            ((10, 10), (20, 20), (-5, -5)),
        ],
    )
    def test_centered_origin(self, container, window, expected) -> None:
        assert centered_origin(container, window) == expected


class TestCenterOverParent:
    def test_geometry_is_relative_to_parent(self) -> None:
        window = MagicMock()
        window.winfo_reqwidth.return_value = 200
        window.winfo_reqheight.return_value = 100
        window.winfo_ismapped.return_value = False

        parent = MagicMock()
        parent.winfo_width.return_value = 800
        parent.winfo_height.return_value = 600
        parent.winfo_rootx.return_value = 50
        parent.winfo_rooty.return_value = 30

        center_over_parent(window=window, parent=parent)

        window.geometry.assert_called_once_with("200x100+350+280")

    def test_explicit_size_wins(self) -> None:
        window = MagicMock()
        window.winfo_ismapped.return_value = False
        parent = MagicMock()
        for name in ("winfo_width", "winfo_height", "winfo_rootx", "winfo_rooty"):
            getattr(parent, name).return_value = 0

        center_over_parent(window=window, parent=parent, width=300, height=200)

        window.geometry.assert_called_once_with("300x200+-150+-100")
