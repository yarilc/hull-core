# Proposal

## Why

After the push of `hull-ref-20` on 2026-12-19, hosted CI failed in `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate`, at the step "Host unit tests". The same wrappers' CI passed at their commits before the adoption. `hull-core`, `hull-opal` and the ten kits passed.

The failing case is `ToolchainRecipeTests.test_toolchain_recipe_is_pinned_and_takes_ca_only_as_secret`, subtest `unpinned package`, in each wrapper's own `tests/test_image_pins.py`. It strips the gcc pin from the shared `network/guard-build.Containerfile` by replacing the literal `gcc=13.2.1_git20240309-r1`, the Alpine 3.20 version. Since `migrate-guard-compiler-alpine`, the recipe pins `gcc=15.2.0-r9`, so the replacement changes nothing and the test fails. `hull-core` updated its own copy in `0b49a31`. The wrappers' copies are their own files, so the adoption did not carry the update.

The adoption checklist did not catch the failure, because it runs only the three host unit modules that read the wrapper's profile. It does not run the wrapper's own modules that check the changed shared files.

## What Changes

- **Wrapper tests.** In the five wrappers, the `unpinned package` case takes the pinned gcc specification from the recipe instead of from a literal, so a compiler update in the shared recipe no longer breaks it. `hull-core`'s own `tests/test_image_pins.py` gets the same form. `hull-opal`'s test does not cover the recipe and is unchanged.
- **Adoption checklist.** `tools/propagate.py` adds to the host unit command the target's own unit modules that `tools/test-areas.json` names for the changed files, when the target has them and no checklist mode runs them: for example `tests.test_image_pins` for a changed shared `Containerfile`, and `tests.test_setup_wrapper` for a changed setup module. `tests/test_propagate.py` and the checklist section of `docs/propagation.md` follow.
- **Records.**
  - `hull-core` `docs/validation.md` records the CI failure, its reproduction, the fix in each wrapper and the published state verified on 2026-12-19.
  - Each wrapper's "Adoption of `hull-ref-20`" record replaces its stale push line with the actual push and the hosted CI result.
  - The shared memory records the same.
- **No new reference tag.** `tools/` and `hull-core`'s `tests/test_image_pins.py` are not in the shared inventory. The wrappers' fix is in their own files.
- **Local only.** Each repository commits and merges locally. The user pushes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `reference-propagation`:
  - a new requirement, "Checklist runs the target's own unit modules for changed shared files": the host unit command adds the target's own modules that the map names for the changed files and that no mode runs;
  - "Checklist commands for each changed component" keeps its text. Its scenario "Claude's adoption of hull-ref-36" adds `tests.test_image_pins` and `tests.test_setup_wrapper`, which `hull-amber` has and that range's files select.

## Impact

- **`hull-core`:**
  - `tools/propagate.py`, `tests/test_propagate.py`, `docs/propagation.md`;
  - `tests/test_image_pins.py`;
  - `docs/validation.md` and the shared memory;
  - `openspec/specs/reference-propagation/spec.md` at the archive.
- **`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`:** `tests/test_image_pins.py`, and `docs/validation.md`.
- **`hull-opal`:** `docs/validation.md` only.
- **Adoptions:** future checklists may name `tests.test_image_pins` or `tests.test_setup_wrapper`, which take seconds. `tools/adoption-run.sh` runs them with the rest of the host unit command.
- **Out of scope:**
  - the agent CLI literals in the wrappers' `tests/test_image_pins.py`, which the planned `upgrade-*` changes update with their pins;
  - recipe coverage in `hull-opal`;
  - the proxy base recheck.
