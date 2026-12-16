# text-transformation Specification

## Purpose

Defines how the desktop application transforms text case and how users move text through
its input, result, and clipboard areas.

## Requirements

### Requirement: Four text transformations are offered

The application SHALL offer exactly four transformations: uppercase, lowercase,
capitalize, and title case. Each transformation SHALL be identified by a stable
lowercase identifier and SHALL be presented to the user with a legible English label.

#### Scenario: Transformation list is complete
- **WHEN** the application window is shown
- **THEN** the transformation selector offers Uppercase, Lowercase, Capitalize, and Title

#### Scenario: Identifiers are stable
- **WHEN** a transformation is looked up by identifier
- **THEN** `uppercase`, `lowercase`, `capitalize`, and `title` each resolve to their transformation

### Requirement: Transformations apply Unicode-aware casing

Uppercase SHALL convert every cased character to uppercase. Lowercase SHALL convert every
cased character to lowercase. Capitalize SHALL uppercase the first character and
lowercase the remainder. Title SHALL uppercase the first letter of each word. All four
SHALL preserve characters that have no case.

#### Scenario: Uppercase
- **WHEN** "héllo wörld" is transformed to uppercase
- **THEN** the result is "HÉLLO WÖRLD"

#### Scenario: Lowercase
- **WHEN** "HeLLo WoRLD" is transformed to lowercase
- **THEN** the result is "hello world"

#### Scenario: Capitalize
- **WHEN** "HELLO WORLD" is transformed to capitalize
- **THEN** the result is "Hello world"

#### Scenario: Title
- **WHEN** "hello WORLD" is transformed to title case
- **THEN** the result is "Hello World"

#### Scenario: Unchanged characters survive
- **WHEN** "!@#$ 123" is transformed by any transformation
- **THEN** the result still contains "!@#$ 123"

### Requirement: Empty text yields empty text

Transforming an empty string SHALL return an empty string, and no error SHALL be raised.

#### Scenario: Empty input
- **WHEN** an empty input is transformed by any transformation
- **THEN** the result is empty

### Requirement: Unknown transformations are rejected

A request naming a transformation the application does not provide SHALL be rejected with
an error and SHALL NOT return unchanged text or an empty result.

#### Scenario: Unknown identifier
- **WHEN** a transformation request uses the identifier "reverse"
- **THEN** the request fails with an unknown-transformation error

### Requirement: Transform action produces a visible result

Pressing Transform SHALL read the full contents of the input area, apply the selected
transformation, and display the result in the read-only result area, replacing any
previous result. The result area SHALL remain read-only to direct typing.

#### Scenario: Result replaces previous result
- **WHEN** the user transforms "hello" to uppercase twice with different input
- **THEN** the result area shows only the newest transformed text

#### Scenario: Result area is read-only
- **WHEN** the result area contains text
- **THEN** the user cannot type into it

### Requirement: Clear resets both areas

The Clear action SHALL remove the contents of both the input area and the result area.

#### Scenario: Clear after transform
- **WHEN** the user transforms text and then presses Clear
- **THEN** both the input area and the result area are empty

### Requirement: Clipboard actions are available from context menus

Right-clicking the input area SHALL offer Paste, and right-clicking the result area SHALL
offer Copy. Copy SHALL copy the current selection, or the whole result when nothing is
selected. Paste SHALL insert clipboard text at the cursor, replacing any selection, and
SHALL do nothing when the clipboard holds no text.

#### Scenario: Copy whole result
- **WHEN** the user chooses Copy in the result area with no selection
- **THEN** the entire result is placed on the clipboard

#### Scenario: Paste over a selection
- **WHEN** the user chooses Paste in the input area with text selected
- **THEN** the selection is replaced by the clipboard text

#### Scenario: Empty clipboard
- **WHEN** the clipboard contains no text and the user chooses Paste
- **THEN** the input area is unchanged and no error is shown

### Requirement: About dialog identifies the build

Help → About SHALL show the application name, version, license, copyright year, author,
and contact email.

#### Scenario: About shows the running version
- **WHEN** the user opens Help → About
- **THEN** the dialog shows the version the application reports at runtime

### Requirement: The main window has a fixed size that fits its content

The main window SHALL open at a size large enough to show the input area, the
transformation selector, the action buttons, and the result area completely. The user
SHALL NOT be able to resize the window. When the platform's fonts require more room than
the default size, the window SHALL open large enough to fit the content instead of
clipping it.

#### Scenario: Resize attempt

- **WHEN** the user tries to drag the window border
- **THEN** the window keeps its current size

#### Scenario: All controls are visible

- **WHEN** the main window opens
- **THEN** the input area, selector, Transform and Clear buttons, and the result area are fully visible

#### Scenario: Larger system fonts

- **WHEN** the window's requested content size is larger than the default window size
- **THEN** the window opens at the larger size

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
