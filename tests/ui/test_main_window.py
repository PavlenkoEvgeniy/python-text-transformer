"""Tests for the main window adapter (no real Tk root is created)."""

from __future__ import annotations

import tkinter as tk
from unittest.mock import MagicMock, Mock

import pytest

from text_transformer.application.transform_text import TransformText
from text_transformer.ui import main_window
from text_transformer.ui.clipboard import TkClipboard
from text_transformer.ui.main_window import MainWindow


def make_window(**kwargs) -> tuple[MainWindow, MagicMock, MagicMock]:
    root = MagicMock()
    clipboard = MagicMock()
    options = {
        "version": "1.1.0",
        "author": "Author",
        "email": "mail@example.test",
    }
    options.update(kwargs)
    window = MainWindow(root, TransformText(), clipboard, **options)
    window._input_area = MagicMock()
    window._result_area = MagicMock()
    window._combo_box = MagicMock()
    window._combo_box.current.return_value = 0
    return window, root, clipboard


class TestConstruction:
    def test_constants(self) -> None:
        assert MainWindow.TITLE == "Text Transformer Pro"
        assert MainWindow.WINDOW_WIDTH > 0
        assert MainWindow.WINDOW_HEIGHT > 0

    def test_build_calls_each_section(self, monkeypatch) -> None:
        window, root, _ = make_window()
        sections = [
            "_create_menu_bar",
            "_create_context_menus",
            "_create_input_section",
            "_create_transformation_section",
            "_create_buttons_section",
            "_create_result_section",
            "_bind_events",
            "_fit_window",
        ]
        mocks = {}
        for name in sections:
            mock = Mock()
            monkeypatch.setattr(window, name, mock)
            mocks[name] = mock

        window.build()

        root.title.assert_called_once_with("Text Transformer Pro")
        for name in sections:
            mocks[name].assert_called_once_with()


class TestFixedWindow:
    def test_fit_window_uses_content_when_larger(self) -> None:
        window, root, _ = make_window()
        root.winfo_reqwidth.return_value = 700
        root.winfo_reqheight.return_value = 800

        window._fit_window()

        root.update_idletasks.assert_called_once_with()
        root.geometry.assert_called_once_with("700x800")
        root.resizable.assert_called_once_with(False, False)

    def test_fit_window_keeps_default_floor(self) -> None:
        window, root, _ = make_window()
        root.winfo_reqwidth.return_value = 100
        root.winfo_reqheight.return_value = 100

        window._fit_window()

        root.geometry.assert_called_once_with(
            f"{MainWindow.WINDOW_WIDTH}x{MainWindow.WINDOW_HEIGHT}"
        )

    def test_build_disables_resizing(self, tk_root) -> None:
        window = MainWindow(
            tk_root,
            TransformText(),
            TkClipboard(tk_root),
            version="1.1.2",
            author="Author",
            email="mail@example.test",
        )

        window.build()

        assert tk_root.resizable() == (False, False)


class TestTransform:
    def test_transform_selected_by_index(self) -> None:
        window, _, _ = make_window()
        window._input_area.get.return_value = "hello world"

        window._transform_text()

        window._input_area.get.assert_called_once_with("1.0", "end-1c")
        window._result_area.insert.assert_called_once_with(tk.END, "HELLO WORLD")
        window._result_area.config.assert_any_call(state="normal")
        window._result_area.config.assert_any_call(state="disabled")

    def test_falls_back_to_label_when_index_is_unavailable(self) -> None:
        window, _, _ = make_window()
        window._input_area.get.return_value = "HELLO WORLD"
        window._combo_box.current.return_value = MagicMock()
        window._combo_box.get.return_value = "Title"

        window._transform_text()

        window._result_area.insert.assert_called_once_with(tk.END, "Hello World")

    def test_unknown_label_does_nothing(self) -> None:
        window, _, _ = make_window()
        window._input_area.get.return_value = "hello"
        window._combo_box.current.return_value = MagicMock()
        window._combo_box.get.return_value = "Reverse"

        window._transform_text()

        window._result_area.insert.assert_not_called()

    def test_missing_widgets_do_nothing(self) -> None:
        window, _, _ = make_window()
        window._input_area = None
        window._transform_text()

    def test_unknown_identifier_from_use_case_is_ignored(self, monkeypatch) -> None:
        window, _, _ = make_window()
        window._input_area.get.return_value = "hello"
        monkeypatch.setattr(
            TransformText,
            "execute",
            Mock(side_effect=main_window.UnknownTransformationError("x")),
        )

        window._transform_text()

        window._result_area.insert.assert_not_called()


class TestClear:
    def test_clear_removes_both_areas(self) -> None:
        window, _, _ = make_window()
        window._clear_fields()

        window._input_area.delete.assert_called_once_with("1.0", tk.END)
        window._result_area.delete.assert_called_once_with("1.0", tk.END)
        window._result_area.config.assert_any_call(state="normal")
        window._result_area.config.assert_any_call(state="disabled")


class TestClipboardActions:
    def test_copy_selection(self) -> None:
        window, _, clipboard = make_window()
        window._result_area.get.return_value = "selected"

        window._copy_text()

        clipboard.write_text.assert_called_once_with("selected")

    def test_copy_whole_result_when_no_selection(self) -> None:
        window, _, clipboard = make_window()

        def get(*args):
            if args == (tk.SEL_FIRST, tk.SEL_LAST):
                raise tk.TclError("no selection")
            return "whole result"

        window._result_area.get.side_effect = get
        window._copy_text()
        clipboard.write_text.assert_called_once_with("whole result")

    def test_empty_result_is_not_copied(self) -> None:
        window, _, clipboard = make_window()
        window._result_area.get.return_value = ""
        window._copy_text()
        clipboard.write_text.assert_not_called()

    def test_paste_inserts_at_cursor(self) -> None:
        window, _, clipboard = make_window()
        clipboard.read_text.return_value = "pasted"
        window._input_area.delete.side_effect = tk.TclError("no selection")

        window._paste_text()

        window._input_area.insert.assert_called_once_with(tk.INSERT, "pasted")

    def test_paste_replaces_selection(self) -> None:
        window, _, clipboard = make_window()
        clipboard.read_text.return_value = "pasted"

        window._paste_text()

        window._input_area.delete.assert_called_once_with(tk.SEL_FIRST, tk.SEL_LAST)
        window._input_area.insert.assert_called_once_with(tk.INSERT, "pasted")

    def test_paste_without_text_does_nothing(self) -> None:
        window, _, clipboard = make_window()
        clipboard.read_text.return_value = None

        window._paste_text()

        window._input_area.insert.assert_not_called()


class TestCallbacks:
    def test_about_uses_dialog_with_version(self, monkeypatch) -> None:
        window, root, _ = make_window()
        shown = Mock()
        monkeypatch.setattr(main_window.dialogs, "show_about", shown)

        window._show_about()

        shown.assert_called_once_with(
            root, version="1.1.0", author="Author", email="mail@example.test"
        )

    def test_manual_update_check_delegates(self) -> None:
        callback = Mock()
        window, _, _ = make_window(on_check_updates=callback)
        window._request_update_check()
        callback.assert_called_once_with()

    def test_manual_update_check_without_callback(self) -> None:
        window, _, _ = make_window()
        window._request_update_check()

    def test_toggle_automatic_updates_reports_change(self) -> None:
        callback = Mock()
        window, _, _ = make_window(
            on_automatic_updates_changed=callback, automatic_updates=True
        )
        window._automatic_updates_var = Mock()
        window._automatic_updates_var.get.return_value = False

        window._toggle_automatic_updates()

        assert window.automatic_updates is False
        callback.assert_called_once_with(False)

    def test_toggle_without_variable_flips_value(self) -> None:
        window, _, _ = make_window(automatic_updates=True)
        window._automatic_updates_var = None
        window._toggle_automatic_updates()
        assert window.automatic_updates is False


class TestContextMenus:
    def test_result_menu_is_popped_up(self) -> None:
        window, _, _ = make_window()
        window._result_menu = Mock()
        event = MagicMock()
        event.x_root = 10
        event.y_root = 20

        window._show_result_menu(event)

        window._result_menu.tk_popup.assert_called_once_with(10, 20)

    def test_input_menu_is_popped_up(self) -> None:
        window, _, _ = make_window()
        window._input_menu = Mock()
        event = MagicMock()
        event.x_root = 30
        event.y_root = 40

        window._show_input_menu(event)

        window._input_menu.tk_popup.assert_called_once_with(30, 40)
