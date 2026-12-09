# Proposal

## Why

The working tree at `8a07874` has grown past `hull-ref-12`, but a propagation dry run fails before planning because `tests/test_alignment.py` lists the rendered help fixtures with a starred comprehension that `tools/propagate.py::shared_set` cannot read with `ast.literal_eval`. The six-wrapper family also omits `hull-opal` from its reserved-path table and parity checklist, so a schema 3 recipe from another wrapper cannot detect a conflict with Rovo Dev's paths. Amber's `.config/openspec` exception needs to stop applying as soon as Amber adopts the toolchain release.

## What Changes

- Enumerate all twelve help fixture paths literally in `SHARED_TESTS` and add a regression check that reads both the old tag and the real working inventory with the same reader.
- Add `hull-opal` to `setup/family-paths.json` with its configuration, ACLI shared directories and optional skill mount; teach the reference alignment test to report a present unlisted sibling and to scope Amber's exception to its legacy pin.
- Extend the reference propagation procedure, family inventory and seven-row parity table to all six wrappers.

## Capabilities

### New Capabilities

### Modified Capabilities

- `reference-propagation` — six-wrapper procedure, family inventory and parity table, and pin-scoped adoption exceptions.
- `toolchain-state` — the reserved-path table includes Rovo Dev and detects an unlisted sibling.

## Impact

`tests/test_alignment.py` and `setup/family-paths.json` are shared files; their changes are published in the next annotated tag. `tools/propagate.py`, the reference docs and the OpenSpec deltas stay in `hull-core`.
