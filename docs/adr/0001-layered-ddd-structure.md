# 1. Layered domain structure instead of a flat package

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

The application began as three modules: an enum-plus-class that held both casing rules
and English labels, a Tkinter window that created its own root, and a version constant.
The update check and settings had no obvious home. Adding either to `gui.py` would have
put policy, HTTP, filesystem paths, and widgets in one file, and testing any of them
would have meant constructing the others.

The application is small: one window, four transformations, one boolean setting, and one
network call. A container or a plugin registry would be more machinery than there is
behavior to wire.

## Decision

Split the package into four layers with dependencies pointing inward:

- `domain/` — value objects and policies (`Transformation`, `TransformationCatalog`,
  `Version`, `Release`, download selection). It imports nothing from the project.
- `application/` — use cases (`TransformText`, `CheckForUpdates`) and the `ReleaseFeed`
  port. It may import the domain.
- `infrastructure/` — adapters for GitHub, platform detection, settings, and the
  browser. It implements application ports.
- `ui/` — the Tkinter window, dialogs, clipboard adapter, update controller, and the
  composition root in `ui/app.py`.

The UI never applies casing rules; it calls the `TransformText` use case. The worker
thread that checks for updates touches no widget and communicates through a queue drained
by `root.after`.

## Consequences

- Casing rules, version comparison, release selection, and settings parsing are tested
  without Tkinter or a network.
- Adding a transformation means adding one entry to the catalog and nothing in the UI;
  adding a settings field means extending the settings value object and its adapter.
- The UI and the tests now depend on the use-case interfaces rather than private window
  attributes.
- There is more indirection than in a three-module program: finding the code for a
  behavior requires knowing which layer owns it. `README.md` and `GLOSSARY.md` map the
  vocabulary to the layers.
- The public source API breaks: the old `text_transformer.gui` and
  `text_transformer.transformer` modules are gone. The console script, `python -m
  text_transformer`, and `main.py` remain as supported entry points.
