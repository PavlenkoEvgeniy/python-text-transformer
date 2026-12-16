# desktop-distribution Specification

## Purpose

Defines the installable artifacts the project publishes for Linux, Windows, and macOS,
what each package installs, and how users remove it.

## Requirements

### Requirement: A tagged release publishes installers for three platforms

Pushing a tag matching `v*` SHALL produce and attach these release assets:
`TextTransformer-<version>-linux-<arch>.deb`, `TextTransformer-<version>-linux-<arch>.rpm`,
`TextTransformer-<version>-windows-setup.exe`, and
`TextTransformer-<version>-macos.dmg`. Raw PyInstaller binaries and bundle internals
SHALL NOT be published as release assets.

#### Scenario: Tag build
- **WHEN** a `v1.1.0` tag is pushed
- **THEN** the release contains exactly the four installer families

#### Scenario: Asset names carry the platform
- **WHEN** the update checker inspects a release
- **THEN** each asset name contains `windows`, `macos`, or `linux`

### Requirement: Linux packages install a launcher, entry, and icon

The `.deb` and `.rpm` packages SHALL install an executable named `text-transformer`, a
desktop entry named `text-transformer.desktop`, and a 256 px icon in the hicolor theme.
Both SHALL be removable with the distribution's package manager.

#### Scenario: Debian install
- **WHEN** the `.deb` is installed
- **THEN** `text-transformer` starts the application from a desktop menu

#### Scenario: RPM install
- **WHEN** the `.rpm` is installed
- **THEN** the desktop entry and icon are present

#### Scenario: Package version
- **WHEN** the package metadata is inspected
- **THEN** its version equals the application version

### Requirement: The Windows setup wizard installs and uninstalls the application

The Windows installer SHALL install the application, create a Start Menu shortcut, offer
an optional desktop shortcut, and register an uninstaller in Apps & Features.

#### Scenario: Default installation
- **WHEN** the user completes the setup wizard
- **THEN** the application appears in the Start Menu and in Apps & Features

#### Scenario: Uninstallation
- **WHEN** the user uninstalls the application
- **THEN** installed files and shortcuts are removed

### Requirement: The macOS disk image carries the application bundle

The `.dmg` SHALL contain the application bundle and an Applications shortcut so the user
can install by dragging.

#### Scenario: Open the disk image
- **WHEN** the user opens the `.dmg`
- **THEN** the application bundle and the Applications shortcut are visible

### Requirement: One icon identity is used everywhere

The window, the About dialog, the executable or bundle, and the installers SHALL use the
same icon design. The project SHALL provide PNG, ICO, and ICNS variants generated from a
reproducible script.

#### Scenario: Window icon
- **WHEN** the application window opens
- **THEN** it shows the product icon rather than the default toolkit icon

#### Scenario: Installer icon
- **WHEN** the Windows installer is shown
- **THEN** it uses the product icon

### Requirement: Documentation states the installers are unsigned

The README SHALL state that installers are unsigned, that Windows SmartScreen and macOS
Gatekeeper may warn, and how to open the application on macOS the first time.

#### Scenario: Security warning guidance
- **WHEN** a user reads the download section
- **THEN** the unsigned-status warning and the macOS first-open step are present
