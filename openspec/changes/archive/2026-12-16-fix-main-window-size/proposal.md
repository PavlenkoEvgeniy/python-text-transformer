# Proposal

## Why

Issue #1 reports that the main window can be resized to any size, which can hide the
result area and the action buttons. The window should keep a size that always shows every
control.

## What Changes

- The main window opens at a fixed size and cannot be resized by the user.
- The fixed size is computed from the window's requested content size, so larger system
  fonts still get a window that fits every control.
- A regression test verifies both the fixed-size call and the fit-to-content sizing.

## Capabilities

### New Capabilities

<!-- None. -->

### Modified Capabilities

- `text-transformation`: the main window gains a fixed-size presentation requirement.

## Impact

- Code: `src/text_transformer/ui/main_window.py`.
- Tests: `tests/ui/test_main_window.py`.
- Documentation: README changelog; no installation or data changes.
- Version: 1.1.1 → 1.1.2.
