# Proposal

## Why

The workspace root, where the Hull checkouts sit side by side, is not a Git
repository. Two kinds of knowledge live only there or in one agent's private
memory:

- **Unversioned history.** The root `openspec/changes/archive/` holds eleven
  archived family changes (2026-12-06 to 2026-12-11). Ten of them exist in no
  repository: `publish-hull-v1-1-0`, `release-and-align-hull-wrappers` and the
  Node base updates, among others. `consolidate-family-release-specs`
  (2026-12-13) left them in place as unversioned history. The cleanup of
  2026-12-16 showed that one wrong `rm` would lose them.
- **Workspace rules that one agent keeps to itself.** No `AGENTS.md` says any
  of these rules:
  - family-wide changes and specs belong to `hull-core/openspec/`;
  - session scratch must stay out of the repositories and be removed;
  - the operator chats in Italian and does every push.

  These rules exist only in one Claude memory. Other agents, and Claude
  sessions without that memory, do not see them. The ten toolchain kits have
  no `AGENTS.md` at all. `hull-opal` has a short "Change workflow" section of
  its own instead of the shared one.

## What Changes

- **Workspace history in hull-core.** The eleven archived changes move,
  unchanged, to the new directory `openspec/workspace-history/`, with a
  README. The directory then holds any artifact that has historical or shared
  value for the family but cannot be a spec or change of `hull-core`. It lies
  outside `openspec/changes/`, so `tools/propagate.py` does not list its files
  as reference changes. Release archives already exclude all of `openspec/`.
- **Legacy-name check.** `tools/legacy-names.py` skips
  `openspec/workspace-history/` as history, with a case in
  `tests/test_legacy_names.py`. The `rename-to-hull` files there name the old
  products on purpose.
- **Workspace root.** The root `openspec/` keeps only `config.yaml` and a
  README that points to the new directory. Both stay unversioned. This reverses
  the non-goal of `consolidate-family-release-specs` that kept the root archive
  where it was.
- **Shared "Family workspace" block.** Every repository's `AGENTS.md` gets the
  same block, between `<!-- family-workspace:start -->` and
  `<!-- family-workspace:end -->`. The block states:
  - the sibling layout, and that the root is unversioned;
  - where family changes, specs and history live;
  - that session scratch goes under `.scratch/<topic>/` at the root;
  - how subagents run checks;
  - English documentation, and chat in Italian;
  - local commits and merges, with pushes only on request.

  This covers `hull-core`, the six wrappers and the ten kits. Each kit gets a
  new `AGENTS.md` and a `CLAUDE.md` that holds only `@AGENTS.md`. The
  unversioned root gets an `AGENTS.md` with the same block and a `CLAUDE.md`
  that imports it.
- **Guideline alignment.** `hull-opal` replaces its short "Change workflow"
  section with the shared "Change workflow and validation environments"
  section. `hull-cobalt` drops its "Language conventions" section, which the
  block now covers.

A check or sync tool for the block is out of scope. The later `tools/parity.py`
change adds it, together with the parity table.

## Capabilities

### New Capabilities

- `family-workspace`: the workspace the Hull family is developed in. It covers
  where family-wide history is versioned, and the guidance block every
  repository gives every agent.

### Modified Capabilities

- `change-validation`: "Guidelines reach every agent" covers seven repositories
  instead of six, adding `hull-opal`.
- `product-naming`: "Legacy-name check" lists the workspace history among the
  history that stays out of the check.

## Impact

- **hull-core:**
  - `openspec/workspace-history/`, with the eleven moved changes (60 files)
    and a README;
  - `tools/legacy-names.py` and `tests/test_legacy_names.py`;
  - `AGENTS.md`;
  - the change's record in `docs/validation.md`.

  `tools/legacy-names.py` and its test are reference-only (not in
  `SHARED_TESTS`), so no tag and no adoption are needed.
- **Wrappers:** `AGENTS.md` only, on a branch per wrapper.
- **Kits:** a new `AGENTS.md` and `CLAUDE.md`, on a branch per kit.
- **Workspace root, unversioned:**
  - `openspec/changes/archive/` is removed after the move is verified;
  - `openspec/README.md` is rewritten;
  - `AGENTS.md` and `CLAUDE.md` are new.
- **Release payloads:** unchanged. They are allowlists that include neither
  `AGENTS.md`, `CLAUDE.md` nor `openspec/`.
- **Agent memory:** once this merges, the Claude memories that duplicate the
  block can be deleted. That is outside the repositories.
