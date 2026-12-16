# Tasks

## 1. Domain layer

- [x] 1.1 Create `domain/transformation.py` with `TransformationId`, the frozen
  `Transformation` value object, `TransformationCatalog.standard()`, and
  `UnknownTransformationError`; verify with `tests/domain/test_transformation.py` covering
  all four transformations, Unicode, empty input, unknown ids, and label lookup.
- [x] 1.2 Create `domain/version.py` with `Version.parse` and `is_newer_than`; verify in
  `tests/domain/test_version.py` that `1.1` equals `1.1.0`, `v` prefixes parse, malformed
  text yields `None`, and only strictly newer versions compare newer.
- [x] 1.3 Create `domain/release.py` with `ReleaseAsset`, `Release`, `PlatformTarget`,
  `UpdateInfo`, and the `select_download_url` policy; verify in
  `tests/domain/test_release.py` the deb/rpm preference, Windows setup, macOS dmg/pkg,
  and release-page fallback.

## 2. Application layer

- [x] 2.1 Create `application/ports.py` (`ReleaseFeed`) and
  `application/transform_text.py` (`TransformText` use case); verify in
  `tests/application/test_transform_text.py` that ids and labels resolve and unknown ids
  raise.
- [x] 2.2 Create `application/check_for_updates.py` with `CheckForUpdates`; verify in
  `tests/application/test_check_for_updates.py` that equal/older releases return `None`,
  newer releases return `UpdateInfo`, and feed errors propagate.

## 3. Infrastructure layer

- [x] 3.1 Create `infrastructure/github_release_feed.py` (payload parsing plus
  `urllib` fetch with timeout, size cap, and user agent); verify in
  `tests/infrastructure/test_github_release_feed.py` with malformed and valid payloads and
  a mocked opener.
- [x] 3.2 Create `infrastructure/platform_info.py` (`current_target`,
  `linux_package_kind`); verify in `tests/infrastructure/test_platform_info.py` the
  Windows/macOS/Linux mapping and deb/rpm detection from `os-release` and `which`.
- [x] 3.3 Create `infrastructure/settings_store.py` and
  `infrastructure/browser.py`; verify in `tests/infrastructure/test_settings_store.py`
  defaults, round-trip, corrupt file, invalid field, and atomic write, and that
  `open_url` rejects non-HTTPS.

## 4. UI layer

- [x] 4.1 Create `ui/clipboard.py`, `ui/icon.py`, `ui/dialogs.py`; verify in
  `tests/ui/test_clipboard.py`, `tests/ui/test_dialogs.py`, and `tests/ui/test_icon.py`
  that clipboard adapters use Tk calls, dialogs show version/update text, and the icon
  resource resolves in frozen and source layouts.
- [x] 4.2 Create `ui/main_window.py` with the input/result areas, transformation selector,
  Transform/Clear, context menus, and About; verify in `tests/ui/test_main_window.py`
  using mocked widgets, with no real Tk root.
- [x] 4.3 Create `ui/updates.py` with the worker-thread queue controller and
  `ui/app.py` as composition root; verify in `tests/ui/test_updates.py` that results are
  delivered through the queue, automatic failures are silent, manual failures are
  reported, and the preference is saved.

## 5. Assets and packaging

- [x] 5.1 Add `tools/generate_icon.py` and generate `assets/icon.png`, `assets/icon.ico`,
  `assets/icon.icns`, and `src/text_transformer/icon.png`; verify the files exist and
  `tests/ui/test_icon.py` loads the package icon.
- [x] 5.2 Add `packaging/linux/{build_packages.sh,text-transformer.spec,text-transformer.desktop,text-transformer.png}`,
  `packaging/windows/text-transformer.iss`, and the macOS disk-image step; verify
  `bash -n packaging/linux/build_packages.sh` and a local `.deb` build on Linux.
- [x] 5.3 Update `pyproject.toml` (entry point, package discovery, package data, dev
  deps), `Makefile` (run/test/icon/installers), `main.py`, `TextTransformer.spec`,
  `requirements.txt`, and `.gitignore` (`dist/`, `.coverage`, caches); verify
  `pip install -e ".[dev]"` and `python -m pytest` from a clean venv.
- [x] 5.4 Remove tracked build output (`git rm --cached dist/* .coverage`) and the
  case-mismatched `Readme.md`; verify `git status` is clean after the restructure and
  `dist/` is ignored.

## 6. Documentation and CI

- [x] 6.1 Rewrite `README.md` with features, download/install/uninstall tables, update
  check, usage, settings path, DDD project structure, building, icon regeneration, and
  the unsigned-installer warning; verify every documented command exists in the
  `Makefile` or packaging scripts.
- [x] 6.2 Update `.github/workflows/build.yml` to test on three runners, build PyInstaller
  binaries, produce deb/rpm/setup.exe/dmg, and attach only those installers to a `v*`
  release; verify the workflow YAML parses and paths match the packaging tree.
- [x] 6.3 Bump the version to 1.1.0 in `src/text_transformer/__init__.py` and
  `pyproject.toml`, add `tests/test_version.py` enforcing equality, and verify the README
  version line matches.
- [x] 6.4 Run the full suite, `openspec validate --strict`, and a local PyInstaller smoke
  build; verify the application starts from source and the built binary exists.

## Workflow follow-up

- Commit the refactor, push, fast-forward `master`, and push the `v1.1.0` tag.
- Confirm the GitHub Actions run produces all four installer families.
- Archive this change with `openspec archive adopt-ddd-and-desktop-packaging` and verify
  `openspec/specs/` contains the three capabilities.
