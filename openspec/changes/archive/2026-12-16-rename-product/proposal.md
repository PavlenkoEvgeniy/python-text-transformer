# Proposal

## Why

Issue #2 asks to remove "Pro" from the product name everywhere, including the shortcuts
and entries created by the installers. The repository is already called
`python-text-transformer` and the Linux package is `text-transformer`; the "Pro" suffix
only creates inconsistent naming.

## What Changes

- Rename the product to **Text Transformer** in the window title, About dialog, README,
  desktop entry, Windows installer, macOS bundle, and package descriptions.
- Rename the Python distribution from `text-transformer-pro` to `text-transformer`.
- Keep the AppId of the Windows installer so existing installations upgrade in place.
- Refresh the screenshot so the title bar shows the new name.
- Bump the version to 1.1.3.

## Capabilities

### New Capabilities

<!-- None. -->

### Modified Capabilities

- `text-transformation`: adds a product-name requirement for the window and installed
  application.

## Impact

- Code: window title, About dialog constants, package docstrings.
- Packaging: Inno Setup names and shortcuts, macOS bundle name, Linux desktop entry and
  package descriptions.
- Documentation and tests: README, changelog, title assertions.
- Version: 1.1.2 → 1.1.3.
