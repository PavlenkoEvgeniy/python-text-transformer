# Design

## Context

See `proposal.md` for motivation. The current package has three modules: `transformer.py`
(an enum plus a class that also owns labels and lookup), `gui.py` (a 326-line window that
creates its own Tk root), and `__init__.py` (version metadata). There is no settings file,
no icon, no packaging tree, and CI uploads raw PyInstaller binaries. Tests reach into
private GUI attributes and patch `tkinter.Tk` globally.

Constraints:

- Python 3.10+ and Tkinter only at runtime; no third-party runtime dependency.
- One-file PyInstaller builds must work on all three runners.
- Tests must run headless: no real Tk root, no display.
- The application is a local desktop tool: no server, no database, no user accounts.

## Goals / Non-Goals

**Goals:**

- A domain model for text casing that can gain transformations without touching widgets.
- An application layer that expresses use cases and declares the ports it needs.
- Tkinter confined to a UI adapter; GitHub and the filesystem in infrastructure adapters.
- Installers and an update check that a non-technical user can follow.
- Tests organized by layer and runnable without a display.

**Non-Goals:**

- A dependency-injection framework or service container.
- Event sourcing, CQRS, aggregates, or repositories for entities. The only persisted
  state is one boolean preference.
- Internationalization, themes, or new transformation operations.
- Code signing or notarization (credentials are out of scope).
- Changing the four transformations' semantics.

## Decisions

### 1. Four layers with an inward dependency rule

```
ui  ──────────────┐
infrastructure ───┼──► application ──► domain
```

`domain/` holds value objects and policies and imports nothing from the project.
`application/` holds use cases and port protocols; it may import `domain/`.
`infrastructure/` implements ports (GitHub, platform detection, settings, browser).
`ui/` is the Tkinter adapter and the composition root in `ui/app.py`.

*Alternative considered:* keep the flat package and only extract the pure logic
(rejected — the user asked for a DDD structure, and the update check and settings need a
home too). *Alternative:* a full hexagonal "ports and adapters" package with a container
(rejected — the app has four dependencies; a container would be more code than it wires).

### 2. Transformation is a value object; the catalog is a domain service

`TransformationId` is a `str` enum with canonical ids (`uppercase`, …) so ids can be
stored and compared without labels. `Transformation` is a frozen value object holding the
id, its English label, and a casing function; it exposes `apply(text)`. `TransformationCatalog`
owns the ordered set and is the only place that knows the four transformations.

Text stays a plain `str`. A `Text` value object was considered and rejected: it would
guard no invariant, and `str` already has the casing behavior the domain needs.

The UI maps its combobox index to `catalog.all()` entries instead of parsing labels, so a
label change cannot desynchronize selection.

### 3. Version and release policy are domain concepts

`Version` parses the first dotted numeric run, pads trailing zeros for comparison, and
answers `is_newer_than`. `Release` and `ReleaseAsset` describe release metadata.
`select_download_url` is a domain policy implementing the platform preference order
(deb/rpm by distribution, setup on Windows, dmg/pkg on macOS, release page as fallback).

*Alternative considered:* reuse the reference project's `update_checker.py` functions
(they combine HTTP, JSON parsing, and policy in one module). Splitting them makes version
comparison and asset selection unit-testable without any network or payload fixtures.

### 4. Update check runs through a port and never touches Tk off-thread

`ReleaseFeed` is an application port with a single `latest_release()` method.
`CheckForUpdates` compares the fetched release with the running version and returns
`UpdateInfo | None`. `GitHubReleaseFeed` is the only network code, using `urllib` with a
short timeout, a size cap, HTTPS, and a generic user agent.

`UpdateController` in the UI owns a worker thread and a `queue.Queue`. The worker never
touches widgets; a `root.after` poll drains results and shows dialogs. Automatic checks
are silent on failure; manual checks report. `webbrowser.open` is wrapped in an
infrastructure `open_url` that rejects non-HTTPS URLs.

### 5. One boolean setting, stored atomically

`SettingsStore` reads and writes `settings.json` under the platform config directory
(`~/.config/text-transformer/`, `%APPDATA%\text-transformer\`, or
`~/Library/Application Support/text-transformer/`). Unknown or invalid fields fall back
to defaults; a corrupt file is ignored. Writes go to a temporary file and are atomically
replaced. The only field is `check_updates` (bool, default `true`).

### 6. Packaging mirrors the sibling project's proven pipeline

- Linux: one-file PyInstaller binary → `dpkg-deb` and `rpmbuild` via
  `packaging/linux/build_packages.sh`; installs `/usr/bin/text-transformer`, a desktop
  entry, and a 256 px icon. The RPM spec disables `__os_install_post` so the one-file
  payload is not stripped.
- Windows: Inno Setup `packaging/windows/text-transformer.iss` with a new AppId, Start
  Menu entry, optional desktop icon, and uninstaller.
- macOS: `hdiutil` wraps `Text Transformer Pro.app` plus an `/Applications` symlink into
  a `.dmg`.

*Alternatives considered:* plain ZIP archives (no uninstaller or menu integration),
MSI (needs WiX and a second toolchain), AppImage (one more Linux format the update
checker would have to rank). The chosen formats match what the sibling project already
ships and what the update checker selects.

### 7. Icon generated by a reproducible script

`tools/generate_icon.py` draws a rounded gradient tile, a soft highlight, a bold "Aa"
wordmark, and a small accent bar, then writes `assets/icon.png` (1024), `icon.ico`
(16–256), `icon.icns`, and a 256 px `src/text_transformer/icon.png`. The lettering uses
DejaVu Sans Bold, then Liberation Sans Bold, then Pillow's default font, so the script
runs on any maintainer machine. Generated assets are committed; CI does not regenerate
them.

### 8. Version is read from the package

`src/text_transformer/__init__.py` is the runtime source of truth; the build reads it for
installer and asset names. `pyproject.toml` carries the same version, and a test fails if
the two disagree. The README's version line is updated by the release process.

## Risks / Trade-offs

- **Installers are unsigned** → README states the SmartScreen/Gatekeeper warnings and the
  first-open step; no claim of signing.
- **`rpmbuild` is absent from many dev machines** → Linux packaging is exercised in CI,
  which installs `rpm`; the script fails loudly when the tool is missing.
- **Tests importing Tkinter on headless Linux** → tests never create a root; CI runs
  `xvfb-run` on Linux as a safety net, matching the sibling project.
- **Icon font availability** → the generator has a three-step font fallback and does not
  run in CI.
- **glibc compatibility of one-file builds** → each installer is built on the oldest
  supported runner image for its platform; documented as "built by CI".
- **BREAKING source API** → `text_transformer.gui` / `.transformer` disappear; the console
  script, `python -m text_transformer`, and `main.py` remain. Version bumps to 1.1.0 and
  the README's project-structure section shows the new layout.
- **Update check adds a network call** → opt-out preference, 6 s timeout, silent
  automatic failures, and no data beyond a generic user agent.

## Migration Plan

1. Land the layered package and tests; old modules are deleted in the same commit.
2. Add icon assets and packaging tree.
3. Update CI; first tag (`v1.1.0`) publishes installers.
4. Rollback is a revert of the release commit plus re-tagging the previous version; no
   user data or settings format migration is involved (there was no settings file before).
