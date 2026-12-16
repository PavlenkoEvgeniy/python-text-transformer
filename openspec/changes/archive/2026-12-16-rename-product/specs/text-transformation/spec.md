# Spec Delta

## ADDED Requirements

### Requirement: The product is named Text Transformer

The application SHALL present itself as "Text Transformer" without a product suffix in
the window title, the About dialog, installed shortcuts, the macOS application bundle,
and package descriptions.

#### Scenario: Window title

- **WHEN** the main window opens
- **THEN** its title is "Text Transformer"

#### Scenario: About dialog

- **WHEN** the user opens Help → About
- **THEN** the dialog shows "Text Transformer" and no "Pro" suffix

#### Scenario: Installed shortcuts

- **WHEN** the application is installed on Windows, Linux, or macOS
- **THEN** the shortcut, desktop entry, or application bundle is named "Text Transformer"

#### Scenario: Package descriptions

- **WHEN** the Linux or Windows package metadata is inspected
- **THEN** its description names "Text Transformer" without a product suffix
