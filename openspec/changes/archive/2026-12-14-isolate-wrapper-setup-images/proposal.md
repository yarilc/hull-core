# Proposal

## Why

Because `launcher/engine/Containerfile`, `network/Containerfile`, and `network/guard-build.Containerfile` are byte-identical shared files across the Hull family, Podman deduplicates builds from different wrappers onto a single image ID that accumulates every wrapper's `setup-<release>` tags. When a session starts from that immutable image ID, `podman ps` displays whichever wrapper tagged the image last (for example, showing `localhost/hull-slate-engine:setup-...` for a `hull-cobalt` session), which misleads operators during inspection and couples manual image removal across unrelated wrappers.

## What Changes

- Tag/build isolation via a product label: `build_image()` in `setup/setup.py` passes `--label io.hull.product=<profile.name>` when building the session container engine, egress proxy, and guard toolchain images. Each wrapper therefore obtains a distinct immutable image ID while Podman continues to share all underlying filesystem layers on disk (only the small OCI config JSON differs per wrapper).
- Reuse validation for migration: before reusing a previous engine, proxy, or guard toolchain image in `setup/setup.py`, setup verifies that its `io.hull.product` label matches the current wrapper's `PROFILE.name`. Installations previously sharing an unlabeled image migrate cleanly on the next setup run even when `--hull-advanced-setup` declines refresh.
- Update `docs/setup.md` to explain that each wrapper builds its own image ID (sharing filesystem layers on disk and potentially sharing image IDs across multiple releases of the same wrapper) while keeping the ID-safe `setup-*` manual tag removal commands across all installation roots on the same Podman engine (which also protects any pre-migration shared images).
- Update `tools/propagate.py` (`migration_notes()`) and `docs/propagation.md` so wrapper adoption checks match the updated `docs/setup.md` guidance instead of requiring the previous cross-wrapper shared-image note.
- Add unit tests in `tests/test_setup.py` and `tests/test_propagate.py`, and record the change in `CHANGELOG.md` (`## [Unreleased]`).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `container-setup`:
  - Add a requirement (`Per-wrapper setup image identity`) specifying that setup-built engine, egress proxy, and guard toolchain images carry `io.hull.product=<profile.name>` and that artifact reuse requires a matching product label.
  - Modify `Release tags on reused images` so reuse tagging reflects per-wrapper image IDs across a wrapper's own releases (while still preserving any earlier tags on the reused image).
  - Modify `Manual tag removal keeps in-use images` so the setup guide keeps the family-wide ID-safe tag removal rule (protecting multiple releases per wrapper and pre-migration installations) and explains per-wrapper image IDs with shared filesystem layers instead of cross-wrapper `podman ps` tag overlap.

## Impact

- `setup/setup.py`: shared file propagated to all six agent wrappers on the next `hull-ref-N` tag.
- `docs/setup.md` and `docs/propagation.md` in `hull-core`; each wrapper updates its own `docs/setup.md` at next adoption.
- `tools/propagate.py`: updates the `docs/setup.md` migration check.
- `tests/test_setup.py`, `tests/test_propagate.py`, and `CHANGELOG.md`.
- No changes to `product-naming` image repository names, `setup.json` schema, launch-time image selection, qualification logic, container names, or runtime isolation boundaries.
