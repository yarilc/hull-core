# Proposal

## Why

`hull-core` `main` at `42711ef` is pushed and its CI is green. It holds two archived changes since `hull-ref-16` (`86ad198`):

- `isolate-wrapper-setup-images`: setup labels every built session engine, egress proxy, and guard toolchain image with `io.hull.product=<profile.name>` and requires a matching product label before reusing an image, giving different wrappers on the same Podman engine distinct immutable image IDs while keeping shared filesystem layers on disk;
- `document-upgrade-shared-store-reset`: the setup, toolchain, and mirror/ACL guides state that shared host stores (`hull-toolchains` and host-saved recipe snapshots, `hull-mirrors`, and `hull-acl`) are not guaranteed backward-compatible across Hull upgrades, and instruct operators to remove entries before upgrading and reload them afterward.

All six wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, and `hull-slate`) are clean on `main` and still pin `hull-ref-16`. Without adopting `hull-ref-17`, their setups keep reusing unlabeled shared image IDs across wrappers and their user guides lack the per-wrapper image identity and shared-store upgrade reset instructions.

## What Changes

- **Reference release (`hull-ref-17`):**
  - Run the checks selected by `python3 -I tools/select-tests.py --tag hull-ref-16` plus the CI-equivalent release packaging dry-run on the preparation branch `release-hull-ref-17`.
  - Record `## Release \`hull-ref-17\` (2026-12-14)` in `docs/validation.md` and update the `hull-core` parity cell in `docs/network-contract.md` to `hull-ref-17`.
  - Merge `release-hull-ref-17` into `main` with `--no-ff`, verify all six propagation dry runs against the merge commit, and create the annotated tag `hull-ref-17` on the merge commit.
  - No pre-tag change to `tools/propagate.py` is required: `migration_notes()` already detects the pre-migration `Wrappers share images.` wording across all six wrappers, including `hull-opal`.
- **Adoption in six wrappers (`adopt-hull-ref-17`):**
  - In `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, and `hull-slate`, run `tools/propagate.py ../<wrapper> hull-ref-16 hull-ref-17` (dry run, then `--apply`) to copy `setup/setup.py` and `tests/test_setup.py`, update `tests/test_reference_copy.py` and current-state references, and re-render `README.md`, `docs/mirrors.md`, and `docs/toolchains.md`.
  - **Five wrappers with full setup guides (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`):** update `docs/setup.md` with both the `"Each wrapper owns its setup image IDs."` section (replacing `"Wrappers share images."`) and the shared-store upgrade reset checklist under `## Managed installation and launch` (keeping each wrapper's command name). Create, strictly validate, and archive with spec sync an `adopt-hull-ref-17` OpenSpec change syncing the `container-setup` delta (1 MODIFIED + 2 ADDED requirements).
  - **`hull-opal`:** replace its short `"Wrappers share images."` section in `docs/setup.md` with the short `"Each wrapper owns its setup image IDs."` note and add a concise shared-store upgrade reset reminder linking to the reference's `"Managed installation and launch"` section at the `hull-ref-17` commit. `hull-opal` has no `container-setup` spec (only `rovo-dev-wrapper`), so it gets no wrapper OpenSpec change and documents its guide edits in `docs/validation.md`.
  - **In every wrapper:** run the printed session checklist, tagged `render_docs.py --check`, `git diff --check`, and the CI-equivalent release packaging dry-run (required because shipped guides change), record results in `docs/validation.md`, commit, and merge `adopt-hull-ref-17` into local `main`.
- **Family parity synchronization:** Update each wrapper's `"Real enforcement"` cell with its `hull-ref-17` result and synchronize the identical seven-row parity table across `hull-core` and all six wrappers (`Synchronize family parity for hull-ref-17`).
- **Local only (no push):** The operator pushes `hull-core` `main`, the annotated tag `hull-ref-17`, and the six wrapper `main` branches, and runs host follow-up after closure.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None in `hull-core`. All `container-setup` requirement updates are already synced in `hull-core/openspec/specs/container-setup/spec.md`, so `.openspec.yaml` sets `skip_specs: true`. This rollout executes existing family contracts:

- `reference-release-adoption`: one annotated `hull-ref-17` tag, six byte-identical wrapper adoptions, release archive dry-runs for changed shipped documentation, and identical seven-repository parity tables.
- `reference-propagation`: dry-run planning, `--apply` copy/rendering, and `migration:` verification.
- `change-validation` and `test-selection`: working-session checks, baseline comparison, and honest validation records.

The five wrappers that carry `openspec/specs/container-setup/spec.md` each archive their own `adopt-hull-ref-17` change carrying the `container-setup` delta from `isolate-wrapper-setup-images` and `document-upgrade-shared-store-reset`.

## Impact

- **`hull-core`:**
  - `docs/validation.md` (`Release hull-ref-17` section) and `docs/network-contract.md` (reference cell and final synchronized parity table);
  - local annotated tag `hull-ref-17` on the merge commit of `release-hull-ref-17`.
- **Shared files copied byte-for-byte to all six wrappers:** `setup/setup.py` and `tests/test_setup.py` (no files added or removed; no `review:` lines).
- **Updated in every wrapper:**
  - `tests/test_reference_copy.py` pinned to `hull-ref-17` and its peeled commit;
  - rendered `README.md`, `docs/mirrors.md`, and `docs/toolchains.md`;
  - current-state tag/commit references in `AGENTS.md`, `CONTRIBUTING.md` (where present), `docs/setup.md`, and `docs/network-contract.md`;
  - `docs/validation.md` (`Adoption of hull-ref-17`).
- **Wrapper-owned edits:**
  - `docs/setup.md` in all six wrappers (both the `Each wrapper owns its setup image IDs.` migration and the shared-store upgrade reset checklist/note);
  - `openspec/specs/container-setup/spec.md` and archived `openspec/changes/archive/2026-12-14-adopt-hull-ref-17/` in five wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`).
- No product `VERSION`, wrapper `CHANGELOG.md`, `release-smoke.json`, or `vX.Y.Z` tag changes; those belong to the next product release.
