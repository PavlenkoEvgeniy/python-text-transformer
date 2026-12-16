# Design

## Context

`MainWindow.build()` sets a default geometry and leaves the window resizable. The layout
uses packed labels, two text areas, a combobox, and two buttons; Tk can compute the
requested content size after the widgets exist.

## Goals / Non-Goals

**Goals:**

- The window cannot be resized away from a usable layout.
- The window still fits when a platform renders larger fonts.

**Non-Goals:**

- Remembering a user-chosen size (the window is fixed by design).
- Responsive reflow or scrolling of the whole window.

## Decisions

- Compute the final size as `max(default, requested content size)` after
  `update_idletasks()`, then call `geometry()` and `resizable(False, False)`. This keeps
  the curated default layout while protecting against larger fonts. Hard-coding only the
  default was rejected because it clips controls on high-DPI or large-font systems.
- Keep the existing default `WINDOW_WIDTH`/`WINDOW_HEIGHT` as the floor.

## Risks / Trade-offs

- On very small screens a window can still exceed the screen; the default size is
  modest (460×520), and preventing resize is the explicit request.
- `update_idletasks()` during build is safe: no user interaction has happened yet.
