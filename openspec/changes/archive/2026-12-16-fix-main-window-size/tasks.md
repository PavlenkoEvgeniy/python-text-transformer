# Tasks

## 1. Fixed window size

- [x] 1.1 Add `_fit_window()` to `MainWindow` that sizes the window to
  `max(default, requested content)` and calls `resizable(False, False)`, and invoke it at
  the end of `build()`; verify with a unit test asserting `resizable(False, False)` and
  the larger computed geometry when the requested size exceeds the default.
- [x] 1.2 Keep the default-size path covered by updating the existing build test and
  verify the full suite passes with `python -m pytest`.

## 2. Release

- [x] 2.1 Bump the version to 1.1.2 in the package and `pyproject.toml`, update the
  README version and changelog, and verify `tests/test_version.py` passes.
- [x] 2.2 Run `openspec validate fix-main-window-size --strict`, commit, push, merge, and
  tag `v1.1.2`; verify the release workflow publishes the four installers.

## Workflow follow-up

- Close issue #1 with a comment pointing at the v1.1.2 release after CI succeeds.
