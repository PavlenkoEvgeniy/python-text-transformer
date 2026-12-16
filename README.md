<p align="center">
  <img src="assets/icon.png" alt="Text Transformer icon" width="128">
</p>

# 🔤 Text Transformer

A small desktop application that converts text between **uppercase**, **lowercase**,
**capitalize**, and **title case**. Paste or type text, pick a transformation, copy the
result — no browser tab, no account, no network needed.

## ✨ Features

- 🔠 **Four transformations** — Uppercase, Lowercase, Capitalize, Title
- 🖱️ **Clipboard actions** — right-click to paste into the input or copy the result
- 👁️ **Read-only result** — the output cannot be edited by accident
- 🧹 **Clear** — resets the input and the result in one click
- 📐 **Fixed window size** — the window always shows every control and cannot be resized
- 🌍 **Unicode-aware** — accented characters, Cyrillic, Greek, and other cased scripts are converted correctly
- 🎨 **Product icon** — the window, the executable, and every installer share one icon
- 🔄 **Update check** — optional check for a newer release with a direct download for your OS
- 💽 **Installers** — `.deb`, `.rpm`, Windows `setup.exe`, and macOS `.dmg`
- 🧱 **Layered code** — domain, application, infrastructure, and UI are independent
- 🧪 **Tested** — domain, application, adapters, and window behavior, all headless

## 🖼️ Screenshot

<p align="center">
  <img src="assets/screenshot.png" alt="Text Transformer" width="480">
</p>

## 📖 Usage

1. Type or paste text into the upper area. Right-click → **Paste** also works.
2. Choose a transformation from the drop-down.
3. Press **Transform**. The result appears in the lower area.
4. Right-click the result → **Copy**, or select part of it first.
5. **Clear** empties both areas for the next piece of text.

### 🔄 Transformations

| Transformation | Example input | Example output |
|----------------|---------------|----------------|
| Uppercase | `Hello World` | `HELLO WORLD` |
| Lowercase | `Hello World` | `hello world` |
| Capitalize | `HELLO WORLD` | `Hello world` |
| Title | `hello WORLD` | `Hello World` |

Capitalize changes only the first character of the text; Title uppercases the first
letter of every word. Characters without case (digits, punctuation) are left unchanged,
and newlines and tabs are preserved.

## 📦 Download

Installers are attached to every GitHub release:

| Platform | Installer | Install |
|----------|-----------|---------|
| Debian / Ubuntu | `TextTransformer-<version>-linux-amd64.deb` | `sudo apt install ./<file>.deb` |
| Fedora / RHEL / openSUSE | `TextTransformer-<version>-linux-<arch>.rpm` | `sudo dnf install ./<file>.rpm` or `sudo zypper install ./<file>.rpm` |
| Windows 10/11 | `TextTransformer-<version>-windows-setup.exe` | Run the wizard |
| macOS | `TextTransformer-<version>-macos.dmg` | Open and drag to Applications |

| Platform | Uninstall |
|----------|-----------|
| Debian / Ubuntu | `sudo apt remove text-transformer` |
| Fedora / RHEL / openSUSE | `sudo dnf remove text-transformer` or `sudo zypper remove text-transformer` |
| Windows | Settings → Apps → Text Transformer → Uninstall |
| macOS | Move Text Transformer from Applications to the Trash |

The installers are **unsigned**. Windows SmartScreen and macOS Gatekeeper may warn; on
macOS, right-click the application and choose **Open** the first time. The application
itself needs no administrator rights after installation.

## 📥 Installation from Source

Requirements: Python 3.10+ with Tkinter (bundled with the official Python installers;
on Debian/Ubuntu install `python3-tk`).

```bash
git clone https://github.com/PavlenkoEvgeniy/python-text-transformer.git
cd python-text-transformer
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows
pip install -e ".[dev]"
```

## 🚀 Running

```bash
python main.py
```

After installing the package, either entry point also works:

```bash
python -m text_transformer
text-transformer
```

## 🔄 Update Check

When enabled (the default), the application asks the GitHub Releases API shortly after
startup whether a newer version exists. Only public release metadata is read; no
personal data or usage information is sent, and the request happens only while a check
is running. The check runs in a background thread, so the window stays usable.

When a newer version is found, a dialog shows the version and the direct download for
the running system:

- Linux — the `.deb` or `.rpm` matching the distribution;
- Windows — the `setup.exe`;
- macOS — the `.dmg`.

If the release has no asset for the platform, the release page is opened instead. Only
HTTPS links are opened in the browser. Automatic failures are silent; a manual check
reports them.

- **Help → Check for Updates…** runs a check on demand.
- **Help → Check for Updates Automatically** turns the startup check on or off. The
  preference is saved and restored on the next launch.

## ⚙️ Settings File

| OS | Path |
|----|------|
| Linux | `$XDG_CONFIG_HOME/text-transformer/settings.json` (defaults to `~/.config/...`) |
| macOS | `~/Library/Application Support/text-transformer/settings.json` |
| Windows | `%APPDATA%\text-transformer\settings.json` |

A corrupt file is ignored and defaults are used. Writes are atomic. The only setting is
`check_updates`.

## 🏗️ Project Structure

```
src/text_transformer/
├── domain/            # pure model: transformations, versions, releases, download policy
│   ├── transformation.py
│   ├── version.py
│   ├── release.py
│   └── errors.py
├── application/       # use cases and ports
│   ├── transform_text.py
│   ├── check_for_updates.py
│   └── ports.py
├── infrastructure/    # adapters: GitHub, platform detection, settings, browser
│   ├── github_release_feed.py
│   ├── platform_info.py
│   ├── settings_store.py
│   └── browser.py
└── ui/                # Tkinter adapter and composition root
    ├── app.py
    ├── main_window.py
    ├── updates.py
    ├── dialogs.py
    ├── clipboard.py
    └── icon.py
```

Dependencies point inward: `ui → application → domain` and
`infrastructure → domain`. The domain imports nothing from the project, and only
`infrastructure/github_release_feed.py` opens a network connection.

## 🧪 Tests

```bash
make test
# or
python -m pytest -v
```

Most of the suite needs no display. The dialog-construction tests skip when Tk cannot
start, and CI runs the Linux suite under `xvfb` so they always execute. Coverage is
reported for the package on every run.

## 🔨 Building

A portable executable for the current platform:

```bash
make pyinstaller
```

The icon is selected by platform: `assets/icon.ico` on Windows, `assets/icon.icns` on
macOS, and `assets/icon.png` on Linux. The result is `dist/TextTransformer`
(`.exe` on Windows). `dist/` is build output and is not tracked.

Installers are built by CI (`.github/workflows/build.yml`):

| Platform | Packaging |
|----------|-----------|
| Linux | `packaging/linux/build_packages.sh` builds `.deb` and `.rpm` |
| Windows | `packaging/windows/text-transformer.iss` (Inno Setup) builds `setup.exe` |
| macOS | `hdiutil` wraps `Text Transformer.app` into a `.dmg` |

Regenerate every icon variant (PNG 1024, ICO with sizes 16–256, ICNS, a 256 px icon for
the window, and the Linux package icon):

```bash
make icon
```

The generator uses Liberation Sans Bold, then DejaVu Sans Bold, then Arial, then
Pillow's bundled font, so it works on any maintainer machine.

## 🖥️ System Requirements

- Windows 10/11, macOS, or a modern Linux distribution
- 60 MB disk space for an installed build
- Python 3.10+ only when running from source
- No network access required for normal use

## ℹ️ About

- **Version:** 1.1.3
- **License:** Freeware
- **Author:** Pavlenko Evgeniy
- **Email:** [pavlenkoevgeniy85@gmail.com](mailto:pavlenkoevgeniy85@gmail.com)

Copyright © 2026

## 📝 Changelog

### Version 1.1.3

- Removed the "Pro" suffix from the product name, window title, About dialog, installers,
  shortcuts, and package descriptions (issue #2)
- Renamed the Python distribution to `text-transformer`

### Version 1.1.2

- Fixed the main window to a size that always shows every control and disabled
  user resizing (issue #1)

### Version 1.1.1

- The About window now matches the Image Manipulator dialog: product icon, centered
  modal layout, and a Close button
- The update prompt now uses the same in-app dialog with Download and Later buttons,
  and a manual check reports when the running version is already the latest
- Refreshed the screenshot

### Version 1.1.0

- Restructured the code into domain, application, infrastructure, and UI layers
- Added `.deb`, `.rpm`, Windows `setup.exe`, and macOS `.dmg` installers
- Added an application icon in PNG, ICO, and ICNS formats
- Added an optional update check with per-platform download selection
- Rewrote the README
- Stopped tracking `dist/` and coverage output

### Version 1.0.4

- Fixed the GitHub Actions workflow and bumped the version

### Version 1.0.2

- Simplified artifact uploads in the cross-platform build

### Version 1.0.1

- Packaged the project properly and added tests and CI

### Version 1.0.0

- Initial release with four transformations and clipboard actions

## 📄 License

This software is freeware. You may use it for personal or commercial purposes without
charge. Distribution and modification require explicit permission from the author.
