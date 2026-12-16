# Glossary

- **Text sample** — the text the user puts into the input area. It may be empty, contain
  Unicode, and span multiple lines. _Avoid_: content, input value.
- **Transformation** — a named rule that maps a text sample to another text sample
  without changing anything else. The application offers exactly four.
- **Transformation identifier** — the stable, lowercase, machine-readable name of a
  transformation (`uppercase`, `lowercase`, `capitalize`, `title`). It is what stored
  data and messages carry. _Avoid_: operation name, action.
- **Transformation label** — the English text shown in the selector (`Uppercase`, …).
  It may change without changing the identifier.
- **Transformation catalog** — the ordered set of transformations the application
  offers. It is the only place that knows which transformations exist.
- **Result** — the text sample produced by applying one transformation. The result area
  is read-only; the result is not the input.
- **Clipboard action** — copying the current result, or pasting clipboard text into the
  input area.
- **Update check** — an optional query of the project's public release metadata to learn
  whether a newer version exists. It sends no user data.
- **Release** — a published version of the application, identified by a tag such as
  `v1.1.0`.
- **Release asset** — a downloadable file attached to a release. The download offered by
  an update check points at the asset for the running platform, falling back to the
  release page when that asset is absent.
- **Platform target** — the operating-system family a download is intended for:
  Windows, macOS, or Linux.
- **Package kind** — on Linux, the installer family of the running distribution:
  `deb` or `rpm`. It is not defined for Windows or macOS.
- **Automatic update check** — the check performed shortly after startup when the
  preference allows it. Its failures are silent.
- **Manual update check** — a check started from the Help menu, regardless of the
  preference. Its failures are reported.
- **Settings** — the preferences persisted between launches. The application currently
  stores whether automatic update checks are enabled.
- **Installer** — the operating-system package a release publishes: `.deb`, `.rpm`,
  Windows setup executable, or macOS disk image.
