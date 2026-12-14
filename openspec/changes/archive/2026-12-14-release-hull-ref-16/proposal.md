# Proposal

## Why

`hull-core` `main` at `313616e` is pushed and its CI is green. It holds the changes since `hull-ref-15`:

- setup tags reused proxy and toolchain images for the new release;
- the setup guide keeps in-use images when old `setup-*` tags are removed by hand;
- the release packager verifies extracted archives and requires the operator smoke record;
- the PSScriptAnalyzer pin follows the `powershell` toolchain kit.

All six wrappers still pin `hull-ref-15`. Their setup guides keep the old manual tag removal, which can untag proxy and engine images that installations record by ID. The current `migration:` line skips `hull-opal`, whose short guide says nothing about shared setup images.

## What Changes

- **Opal migration note.**
  - `tools/propagate.py` also prints a `migration:` line for a wrapper guide that lacks the reference's "Wrappers share images." note. For a guide without removal steps, such as `hull-opal`'s, the line asks for a short note that links to the reference's tag removal.
  - Update `tests/test_propagate.py` and the "First adoption after `protect-shared-setup-images`" section of `docs/propagation.md` to match.
  - This happens before the tag.
- **Reference release.** Record the `hull-ref-16` release in `docs/validation.md`, with the checks that `python3 -I tools/select-tests.py --tag hull-ref-15` selects and the reference packaging dry-run. Move the reference cell of the parity table to `hull-ref-16`. Merge into `main` and create the annotated tag `hull-ref-16` on the merge commit.
- **Adoption in six wrappers.** In `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz` and `hull-slate`, adopt `hull-ref-16` from `hull-ref-15` with `tools/propagate.py` (dry run, then `--apply`), on the branch `adopt-hull-ref-16`.
  - **Five wrappers with removal steps:** `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate` replace the manual tag removal in `docs/setup.md` with the reference text. Each also archives a wrapper adoption change, which syncs into its own `container-setup` and `shared-launcher` specs the requirements added by `protect-shared-setup-images` and `align-toolchain-docs-and-pssa-pin`.
  - **`hull-opal`:** its `docs/setup.md` gains the short shared-images note. It has neither spec, so it gets no wrapper adoption change.
  - **In every wrapper:** run the printed checklist and the release packaging dry-run, record them in `docs/validation.md`, commit and merge into the wrapper's local `main`.
- **Family alignment.** Synchronize the reference row and the six wrapper rows of the parity table across all seven repositories.
- No push. The user publishes `main` and the tag, and the host runs follow after closure.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None in `hull-core`. The rollout applies existing requirements:

- `reference-release-adoption`: one annotated tag and identical parity tables. Wrapper migrations come with release archive dry-runs, because the release changes the packager and shipped documentation.
- `reference-propagation`: tool behavior.
- `change-validation` and `test-selection`: session checks and records.

The new migration line is checklist output and is not in any requirement.

The wrapper adoption changes carry their own delta specs: `container-setup` and `shared-launcher`, in the five wrappers that have them.

## Impact

- **`hull-core`:**
  - `tools/propagate.py`, `tests/test_propagate.py` and `docs/propagation.md`;
  - the release section in `docs/validation.md` and the reference cell in `docs/network-contract.md`;
  - a local annotated tag `hull-ref-16`.
- **Shared files copied to every wrapper:** `.github/scripts/package_release.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `setup/setup.py`, `tests/test_release_packaging.py` and `tests/test_setup.py`. No files are added or removed.
- **Updated in every wrapper:**
  - the manifest `tests/test_reference_copy.py`;
  - the rendered `README.md` and `docs/toolchains.md`;
  - reference mentions in `AGENTS.md`, `CONTRIBUTING.md` and `docs/setup.md`;
  - `docs/network-contract.md` and `docs/validation.md`.
- **Wrapper-owned edits:**
  - `docs/setup.md` in all six wrappers;
  - in five wrappers, the main specs `container-setup` and `shared-launcher`, plus an archived `adopt-hull-ref-16` change.
- No product version, `VERSION`, `CHANGELOG.md` or `release-smoke.json` change in the wrappers. Those come with the next product release.
- Existing installations keep working until setup runs again from an adopted checkout. Their old `setup-*` tags are left alone.
