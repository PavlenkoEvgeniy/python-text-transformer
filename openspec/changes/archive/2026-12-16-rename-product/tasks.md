# Tasks

## 1. Rename the product

- [x] 1.1 Replace the display name with "Text Transformer" in the window title, About
  dialog, package docstrings, and README; verify the title tests pass.
- [x] 1.2 Update the Linux desktop entry and package descriptions, the Inno Setup names
  and shortcuts, and the macOS bundle/DMG names; verify `bash -n` and that no tracked
  file still contains "Text Transformer Pro" outside the changelog and the historical
  planning artifacts.
- [x] 1.3 Rename the distribution to `text-transformer` in `pyproject.toml`; verify
  `pip install -e .` still exposes the `text-transformer` command.
- [x] 1.4 Refresh `assets/screenshot.png` from the renamed build; note the compositor does not expose the title bar to XGetImage, so the capture shows the client area.

## 2. Release

- [x] 2.1 Bump the version to 1.1.3 and add the README changelog entry; verify
  `tests/test_version.py` and the full suite pass.
- [x] 2.2 Validate and archive the OpenSpec change, commit, push, merge, tag `v1.1.3`;
  verify the release publishes the four installers.

## Workflow follow-up

- Close issue #2 with a comment pointing at the v1.1.3 release after CI succeeds.
