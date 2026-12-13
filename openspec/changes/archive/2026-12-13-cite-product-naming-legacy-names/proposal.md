# Proposal

## Why

The `verify` job of hull-core fails on its first push since `consolidate-family-release-specs` (`b7b6148`). That change moved the `product-naming` spec into `openspec/specs/`. The spec defines the rename, so on nine lines it names the old names on purpose, for example "`CLAUDE_YOLO` has no effect". `tools/legacy-names.py` reports all ten names on those lines and exits 1.

The selector did not catch this before closure. `tools/select-tests.py` always adds the `diff` check and adds `legacy` only for the `legacy-names` area, and the `openspec` and `docs` areas select no check. A change to specs or docs therefore never runs the scan that CI runs on every push.

## What Changes

- `tools/legacy-names.py` cites the nine lines of `openspec/specs/product-naming/spec.md`. Each citation names the old name and text that only that line contains, like the existing citations in the `container-launcher`, `reference-propagation` and `container-session` specs. Any other line of the spec that names an old name is still reported.
- `tools/test-areas.json` adds the `legacy` check to the `openspec` and `docs` areas. A change to a main spec, a planning artifact, `docs/`, `README.md` or `AGENTS.md` then prints `python3 -I tools/legacy-names.py`. The map digest changes accordingly.
- `tests/test_legacy_names.py` covers a cited spec line and the same name on another line of that spec.
- `tests/test_areas.py` checks that the real map selects the legacy check for a spec change and a docs change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `product-naming`: the legacy-name check accepts deliberate citations of old names in the naming spec, line by line, and still fails on the same names elsewhere.
- `test-selection`: the selector prints the legacy-name check for changes to specs and documentation.

## Impact

- Reference-only files: `tools/legacy-names.py`, `tools/test-areas.json`, `tests/test_legacy_names.py` and `tests/test_areas.py`. None of them is copied to the wrappers or the kits.
- CI: the `verify` job's "Static checks and release metadata validation" step passes again. No workflow changes.
- Records: `docs/validation.md` gets an entry. The map digest that later records cite changes.
