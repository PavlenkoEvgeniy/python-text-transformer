# Design

## Context

The name is duplicated across the window, dialogs, packaging scripts, installer scripts,
README, and tests. The Windows installer's `AppId` controls upgrade identity; the
display name does not.

## Goals / Non-Goals

**Goals:**

- One product name in every user-visible place.
- Existing Windows installations upgrade rather than installing a second copy.

**Non-Goals:**

- Renaming the Python package `text_transformer` or the GitHub repository.
- Changing release asset filenames (`TextTransformer-*` already omit the suffix).

## Decisions

- Use "Text Transformer" as the canonical name; the README title, window title, and
  installer names all read exactly that.
- Keep the Inno Setup `AppId` and `OutputBaseFilename` unchanged. Changing `AppId` would
  orphan the old installation, and the asset name is consumed by the update checker.
- Rename the distribution to `text-transformer` because it is already the Linux package
  and desktop command name.

## Risks / Trade-offs

- macOS users who installed an older build get a new bundle name ("Text Transformer.app")
  and must remove the old "Text Transformer Pro.app" once. The README's uninstall section
  covers removal by name.
- The archived OpenSpec design from 2026-12-15 mentions the old bundle name; it is
  updated to keep repository searches consistent.
