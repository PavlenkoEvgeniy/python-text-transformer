# update-check Specification

## Purpose

Defines how the application learns about newer releases without blocking the user or
sending personal data, and how it points each platform at the right download.

## Requirements

### Requirement: Automatic check follows a persisted preference

The application SHALL check for a newer release shortly after startup when the
"check automatically" preference is enabled. The preference SHALL be enabled by default,
SHALL be stored in the user's platform configuration directory, and SHALL survive a
restart.

#### Scenario: First launch
- **WHEN** the application starts with no saved preference
- **THEN** automatic update checking is enabled

#### Scenario: Disabled preference
- **WHEN** the user turns automatic checking off and restarts the application
- **THEN** no automatic check runs after startup

#### Scenario: Preference is saved
- **WHEN** the user toggles automatic checking
- **THEN** the new value is written to the settings file

### Requirement: Manual check is always available

Help → Check for Updates SHALL run a check on demand, even when automatic checking is
disabled.

#### Scenario: Manual check with automatic disabled
- **WHEN** automatic checking is off and the user chooses Check for Updates
- **THEN** a check is performed

### Requirement: Only public release metadata is read

The check SHALL send no personal data, usage data, or identifiers beyond a generic
application user agent. It SHALL request only the public latest-release metadata over
HTTPS. Network access SHALL happen only while a check is running.

#### Scenario: No check at import
- **WHEN** the application is imported or started without a check being due
- **THEN** no network connection is opened

#### Scenario: HTTPS only
- **WHEN** a download link is opened
- **THEN** only an HTTPS URL is passed to the browser

### Requirement: Only a strictly newer version is announced

The application SHALL compare dotted numeric versions and SHALL announce an update only
when the published version is strictly newer than the running version. Trailing zero
components SHALL not make a version newer.

#### Scenario: Newer release
- **WHEN** the running version is 1.1.0 and the release is v1.2.0
- **THEN** the update is announced

#### Scenario: Same version
- **WHEN** the running version is 1.1.0 and the release is v1.1.0
- **THEN** no update is announced

#### Scenario: Equal with trailing zero
- **WHEN** the running version is 1.1 and the release is v1.1.0
- **THEN** no update is announced

#### Scenario: Older release
- **WHEN** the running version is 1.1.0 and the release is v1.0.9
- **THEN** no update is announced

### Requirement: The update prompt links to the platform download

When a newer release exists, the application SHALL show the new version and offer to open
a download for the running platform: a Linux distribution package, a Windows setup
executable, or a macOS disk image. When no matching asset exists, it SHALL fall back to
the release page.

#### Scenario: Windows asset
- **WHEN** a newer release has a `windows-setup.exe` asset and the application runs on Windows
- **THEN** the download link points at the setup executable

#### Scenario: Linux package by distribution
- **WHEN** the application runs on a Debian-based system and the release has both `.deb` and `.rpm` assets
- **THEN** the download link points at the `.deb` asset

#### Scenario: Missing asset
- **WHEN** the release has no asset for the running platform
- **THEN** the download link points at the release page

### Requirement: Checks never block the interface

An update check SHALL run off the UI thread, and the window SHALL remain responsive while
the check is in progress.

#### Scenario: Window stays usable
- **WHEN** an update check is waiting on the network
- **THEN** the user can still type, transform, and copy text

### Requirement: Failure reporting depends on the trigger

Automatic check failures SHALL be silent. Manual check failures SHALL be reported to the
user.

#### Scenario: Automatic failure
- **WHEN** an automatic check cannot reach the network
- **THEN** no error dialog is shown

#### Scenario: Manual failure
- **WHEN** a manual check cannot reach the network
- **THEN** an error dialog is shown
