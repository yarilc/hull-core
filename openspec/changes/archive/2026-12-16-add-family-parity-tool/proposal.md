# Proposal

## Why

Three texts must be identical across the Hull family. No tool checks any of
them, and each is kept aligned by hand:

- **The parity table** in `docs/network-contract.md` of the seven Hull
  repositories. Specs `reference-propagation`, `reference-release-adoption` and
  `github-releases` require it to be identical. `docs/propagation.md` §4 asks
  the maintainer to copy rows between seven files by hand after every
  adoption. Each release so far has used a throwaway script to do it
  (`sync-parity.py` for `hull-ref-13`, `sync_parity.py` for `hull-ref-18`),
  and those scripts sit unversioned in the workspace root.
- **The "Family workspace" block** in the `AGENTS.md` of seventeen
  repositories and of the workspace root. Spec `family-workspace` requires one
  SHA-256 for it. `version-workspace-openspec-history` left its check to this
  change. The only check so far is a scratch script.
- **The "Change workflow and validation environments" section** of the seven
  Hull `AGENTS.md`. Spec `change-validation` requires one SHA-256 for it.

The rule that every `CLAUDE.md` holds only `@AGENTS.md` has no check either.

## What Changes

- **New reference tool `tools/parity.py`** (reference-only, like
  `tools/legacy-names.py`). It works on the sibling checkouts beside
  `hull-core`:
  - `check [table|block|section ...]` compares each shared text with its
    source, prints one line per difference and exits 1 if there are any. It
    also reports every `CLAUDE.md` that holds more than `@AGENTS.md`. Without
    arguments it checks all three texts.
  - `sync [--from REPO]` writes the source text into every copy that differs,
    in the working tree only. It never commits. It refuses before writing
    anything if a checkout, a marker, a section or a parity row is missing or
    unreadable.
- **Sources of each text:**
  - the block and the section come from `hull-core`, and the block is also
    copied to the unversioned root `AGENTS.md`;
  - each parity row comes from the repository that owns it: the reference row
    from `hull-core`, and each wrapper's row from that wrapper, matched by its
    profile's `display_name` as `tools/propagate.py` does;
  - `--from REPO` takes every row from one repository instead, for release-time
    edits such as the `hull-ref-18` table.
- **Test selection.** A change to `AGENTS.md` or `CLAUDE.md` selects the check
  `python3 -I tools/parity.py check block section`. The parity table is left
  out of automatic selection: between a tag and the last adoption the tables
  legitimately differ. A change to `tools/parity.py` selects its new unit test,
  `tests/test_parity.py`.
- **Procedure.** `docs/propagation.md` §4 replaces the manual row copy with
  `tools/parity.py sync` followed by `check`, and gains a section on the tool.
  The root `AGENTS.md` note, which is unversioned, names the tool for changes
  to the block.

The block's own text does not change, so the wrappers and kits need no
commit. Release payloads are unchanged, because they exclude `tools/` and
`tests/`.

## Capabilities

### New Capabilities

- `family-alignment`: the reference tool that checks and copies the texts that
  must be identical across the Hull family. These are the parity table, the
  "Family workspace" block and the shared guideline section. The capability
  covers their sources, the repositories each text belongs to, the refusals
  and the exit codes.

### Modified Capabilities

None. The requirements that make these texts identical are unchanged:
`reference-propagation` "Parity table names the reference", `family-workspace`
"Every repository carries the family workspace block" and `change-validation`
"Guidelines reach every agent". This change adds the tool that verifies them.

## Impact

- **hull-core:**
  - new `tools/parity.py` and `tests/test_parity.py`;
  - `tools/test-areas.json`: a `family-alignment` area for the tool and a
    `family-guidelines` area with the new check;
  - `docs/propagation.md`;
  - the change's record in `docs/validation.md`.

  None of these files is in `SHARED_DIRECTORIES` or `SHARED_TESTS`, so no tag
  and no adoption are needed.
- **Wrappers and kits:** none. The tool reads them and writes them only when
  a maintainer runs `sync`.
- **Workspace root:** the note in the unversioned `AGENTS.md`.
- **Source material:** once this change merges,
  `.ref18-scripts/parity.py`, `.ref18-scripts/sync_parity.py`,
  `.release-ref13-logs/sync-parity.py` and the scratch `family_check.py` are
  no longer needed. Their removal is left to the workspace cleanup, outside
  this change.
