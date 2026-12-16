"""The Tkinter main window: an adapter over the TransformText use case."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from ..application.transform_text import TransformText
from ..domain.errors import UnknownTransformationError
from ..domain.transformation import Transformation
from . import dialogs
from .clipboard import Clipboard


class MainWindow:
    """Text Transformer Pro's single window.

    The window never applies casing rules itself: every transformation goes
    through :class:`TransformText`, and clipboard access goes through the
    :class:`Clipboard` port.
    """

    TITLE = "Text Transformer Pro"
    WINDOW_WIDTH = 460
    WINDOW_HEIGHT = 520

    LABEL_FONT = ("Arial", 10, "bold")
    BUTTON_WIDTH = 12
    TEXT_WIDTH = 45
    TEXT_HEIGHT = 7

    TRANSFORM_BUTTON_COLOR = "#4CAF50"
    TRANSFORM_BUTTON_FG = "white"
    CLEAR_BUTTON_COLOR = "#f44336"
    CLEAR_BUTTON_FG = "white"
    RESULT_TEXT_FG = "blue"
    RESULT_TEXT_BG = "#f0f0f0"

    def __init__(
        self,
        root: tk.Misc,
        transform: TransformText,
        clipboard: Clipboard,
        *,
        version: str,
        author: str,
        email: str,
        automatic_updates: bool = True,
        on_check_updates: Callable[[], None] | None = None,
        on_automatic_updates_changed: Callable[[bool], None] | None = None,
    ) -> None:
        self._root = root
        self._transform = transform
        self._clipboard = clipboard
        self._version = version
        self._author = author
        self._email = email
        self._automatic_updates = automatic_updates
        self._on_check_updates = on_check_updates
        self._on_automatic_updates_changed = on_automatic_updates_changed

        self._transformations = transform.available_transformations()

        self._input_area: tk.Text | None = None
        self._result_area: tk.Text | None = None
        self._combo_box: ttk.Combobox | None = None
        self._result_menu: tk.Menu | None = None
        self._input_menu: tk.Menu | None = None
        self._automatic_updates_var: tk.BooleanVar | None = None

    @property
    def automatic_updates(self) -> bool:
        """Whether the automatic update check is enabled."""
        return self._automatic_updates

    def build(self) -> None:
        """Create the window's widgets and bindings."""
        self._root.title(self.TITLE)
        self._root.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}")
        self._create_menu_bar()
        self._create_context_menus()
        self._create_input_section()
        self._create_transformation_section()
        self._create_buttons_section()
        self._create_result_section()
        self._bind_events()
        self._fit_window()

    def _fit_window(self) -> None:
        """Size the window to its content and prevent user resizing."""
        self._root.update_idletasks()
        width = max(self.WINDOW_WIDTH, self._root.winfo_reqwidth())
        height = max(self.WINDOW_HEIGHT, self._root.winfo_reqheight())
        self._root.geometry(f"{width}x{height}")
        self._root.resizable(False, False)

    def run(self) -> None:
        """Build the window and enter the Tk event loop."""
        self.build()
        self._root.mainloop()  # type: ignore[attr-defined]

    # --- Widget construction ---

    def _create_menu_bar(self) -> None:
        menu_bar = tk.Menu(self._root)
        help_menu = tk.Menu(menu_bar, tearoff=0)
        help_menu.add_command(
            label="Check for Updates…", command=self._request_update_check
        )
        self._automatic_updates_var = tk.BooleanVar(
            master=self._root, value=self._automatic_updates
        )
        help_menu.add_checkbutton(
            label="Check for Updates Automatically",
            variable=self._automatic_updates_var,
            command=self._toggle_automatic_updates,
        )
        help_menu.add_separator()
        help_menu.add_command(label="About", command=self._show_about)
        menu_bar.add_cascade(label="Help", menu=help_menu)
        self._root.config(menu=menu_bar)  # type: ignore[attr-defined]

    def _create_context_menus(self) -> None:
        self._result_menu = tk.Menu(self._root, tearoff=0)
        self._result_menu.add_command(label="Copy", command=self._copy_text)

        self._input_menu = tk.Menu(self._root, tearoff=0)
        self._input_menu.add_command(label="Paste", command=self._paste_text)

    def _create_input_section(self) -> None:
        tk.Label(
            self._root,
            text="Enter your text (right-click to paste):",
            font=self.LABEL_FONT,
        ).pack(pady=(12, 0))

        frame = tk.Frame(self._root)
        frame.pack(pady=5)

        self._input_area = tk.Text(
            frame,
            width=self.TEXT_WIDTH,
            height=self.TEXT_HEIGHT,
            wrap=tk.WORD,
            undo=True,
        )
        scrollbar = ttk.Scrollbar(
            frame, orient="vertical", command=self._input_area.yview
        )
        self._input_area.configure(yscrollcommand=scrollbar.set)
        self._input_area.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _create_transformation_section(self) -> None:
        tk.Label(
            self._root, text="Transformation:", font=self.LABEL_FONT
        ).pack(pady=(10, 0))

        self._combo_box = ttk.Combobox(
            self._root,
            values=[transformation.label for transformation in self._transformations],
            state="readonly",
        )
        if self._transformations:
            self._combo_box.set(self._transformations[0].label)
        self._combo_box.pack(pady=5)

    def _create_buttons_section(self) -> None:
        frame = tk.Frame(self._root)
        frame.pack(pady=15)

        tk.Button(
            frame,
            text="Transform",
            command=self._transform_text,
            bg=self.TRANSFORM_BUTTON_COLOR,
            fg=self.TRANSFORM_BUTTON_FG,
            width=self.BUTTON_WIDTH,
        ).pack(side="left", padx=5)

        tk.Button(
            frame,
            text="Clear",
            command=self._clear_fields,
            bg=self.CLEAR_BUTTON_COLOR,
            fg=self.CLEAR_BUTTON_FG,
            width=self.BUTTON_WIDTH,
        ).pack(side="left", padx=5)

    def _create_result_section(self) -> None:
        tk.Label(
            self._root, text="Result (right-click to copy):", font=self.LABEL_FONT
        ).pack()

        frame = tk.Frame(self._root)
        frame.pack(pady=5)

        self._result_area = tk.Text(
            frame,
            width=self.TEXT_WIDTH,
            height=self.TEXT_HEIGHT,
            wrap=tk.WORD,
            fg=self.RESULT_TEXT_FG,
            bg=self.RESULT_TEXT_BG,
        )
        scrollbar = ttk.Scrollbar(
            frame, orient="vertical", command=self._result_area.yview
        )
        self._result_area.configure(
            yscrollcommand=scrollbar.set, state="disabled"
        )
        self._result_area.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _bind_events(self) -> None:
        if self._input_area is not None:
            self._input_area.bind("<Button-3>", self._show_input_menu)
            self._input_area.bind("<Button-2>", self._show_input_menu)
        if self._result_area is not None:
            self._result_area.bind("<Button-3>", self._show_result_menu)
            self._result_area.bind("<Button-2>", self._show_result_menu)

    # --- Actions ---

    def _transform_text(self) -> None:
        if self._input_area is None or self._result_area is None:
            return
        text = self._input_area.get("1.0", "end-1c")
        transformation = self._selected_transformation()
        if transformation is None:
            return
        try:
            result = self._transform.execute(text, transformation.id)
        except UnknownTransformationError:
            return
        self._show_result(result)

    def _selected_transformation(self) -> Transformation | None:
        if self._combo_box is None:
            return None
        index = self._combo_box.current()
        if isinstance(index, int) and 0 <= index < len(self._transformations):
            return self._transformations[index]
        label = self._combo_box.get()
        if not isinstance(label, str):
            return None
        return self._transform.find_by_label(label)

    def _show_result(self, text: str) -> None:
        if self._result_area is None:
            return
        self._result_area.config(state="normal")
        self._result_area.delete("1.0", tk.END)
        self._result_area.insert(tk.END, text)
        self._result_area.config(state="disabled")

    def _clear_fields(self) -> None:
        if self._input_area is not None:
            self._input_area.delete("1.0", tk.END)
        if self._result_area is not None:
            self._result_area.config(state="normal")
            self._result_area.delete("1.0", tk.END)
            self._result_area.config(state="disabled")

    def _copy_text(self) -> None:
        if self._result_area is None:
            return
        try:
            text = self._result_area.get(tk.SEL_FIRST, tk.SEL_LAST)
        except tk.TclError:
            text = self._result_area.get("1.0", "end-1c")
        if text:
            self._clipboard.write_text(text)

    def _paste_text(self) -> None:
        if self._input_area is None:
            return
        text = self._clipboard.read_text()
        if not text:
            return
        try:
            self._input_area.delete(tk.SEL_FIRST, tk.SEL_LAST)
        except tk.TclError:
            pass
        self._input_area.insert(tk.INSERT, text)

    def _show_about(self) -> None:
        dialogs.show_about(
            self._root,
            version=self._version,
            author=self._author,
            email=self._email,
        )

    def _request_update_check(self) -> None:
        if self._on_check_updates is not None:
            self._on_check_updates()

    def _toggle_automatic_updates(self) -> None:
        if self._automatic_updates_var is not None:
            self._automatic_updates = bool(self._automatic_updates_var.get())
        else:
            self._automatic_updates = not self._automatic_updates
        if self._on_automatic_updates_changed is not None:
            self._on_automatic_updates_changed(self._automatic_updates)

    def _show_result_menu(self, event: tk.Event) -> None:
        if self._result_menu is not None:
            self._result_menu.tk_popup(event.x_root, event.y_root)

    def _show_input_menu(self, event: tk.Event) -> None:
        if self._input_menu is not None:
            self._input_menu.tk_popup(event.x_root, event.y_root)
