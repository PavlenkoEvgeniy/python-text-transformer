# Proposal

## Why

The application still mixes text-case rules, Tkinter widgets, packaging assumptions, and
version metadata in three flat modules, and its only release output is a raw PyInstaller
binary. Users on Windows, macOS, and Linux have no installer, no update notification, and
the README no longer matches the project. This change gives the code a domain model that
can absorb new transformations, and turns the project into a distributable desktop
product.

## What Changes

- Restructure the package into domain, application, infrastructure, and UI layers; text
  transformation rules become a domain model independent of Tkinter.
- Add a baseline OpenSpec spec set for the application's observable behavior: text
  transformation, update checking, and desktop distribution.
- Ship real installers: `.deb` and `.rpm` on Linux, an Inno Setup `setup.exe` on Windows,
  and a `.dmg` on macOS, published from GitHub Actions on every `v*` tag.
- Add an application icon (PNG, ICO, ICNS, bundled window icon) generated from a
  reproducible script.
- Add an optional update check against GitHub Releases, with a direct download link for
  the running platform and a persisted "check automatically" preference.
- Rewrite `README.md` around installation, usage, updates, architecture, and building.
- **BREAKING** for source users: `text_transformer.gui` and
  `text_transformer.transformer` are replaced by `text_transformer.ui` and
  `text_transformer.domain`. The `text-transformer` console script and `main.py` keep
  working.
- Stop tracking build output: `dist/` and coverage artifacts leave version control.

## Capabilities

### New Capabilities

- `text-transformation`: the four text-case transformations, the input/result workflow,
  clipboard actions, clearing, and the About dialog.
- `update-check`: optional automatic and manual checks of the latest GitHub release,
  version comparison, per-platform download selection, privacy of the check, and the
  persisted preference.
- `desktop-distribution`: installable packages for Linux, Windows, and macOS, their
  contents, the icon set, release assets, and uninstallation behavior.

### Modified Capabilities

<!-- None: the project had no OpenSpec specs before this change. -->

## Impact

- Code: `src/text_transformer/**` is restructured; `main.py`, `Makefile`,
  `pyproject.toml`, `requirements.txt`, and `TextTransformer.spec` are updated; new
  `packaging/`, `assets/`, and `tools/` trees.
- Tests: the suite is reorganized by layer and extended for version comparison, release
  parsing, asset selection, settings, and update-check orchestration.
- CI: `.github/workflows/build.yml` builds installers on three runners and publishes a
  GitHub Release on tags.
- Runtime: standard library plus Tkinter only; update checks use `urllib` and
  `webbrowser`; no new runtime dependency.
- Version: 1.0.4 → 1.1.0 (feature release).
