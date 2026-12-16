# Spec Delta

## ADDED Requirements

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
