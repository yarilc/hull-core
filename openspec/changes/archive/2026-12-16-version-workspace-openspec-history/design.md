# Design

## Context

See proposal.md for the motivation.

- The root `openspec/changes/archive/` holds 11 changes in 60 files (328 KB),
  plus a `.gitkeep` that is not moved. Only `rename-to-hull` also exists in
  hull-core, as
  `2026-12-05-rename-to-hull`. The root copy is dated 2026-12-06 and has
  different content. Four of its files name the old products on purpose.
- `tools/propagate.py` `range_changes()` lists every path under
  `openspec/changes` touched in the tag range as a reference change.
  `tools/legacy-names.py` skips only `openspec/changes/`, `docs/validation.md`
  and itself. `tools/test-areas.json` selects the legacy check for
  `openspec/`, and the render and legacy checks for `AGENTS.md`.
- Release payloads are allowlists (`setup/common.py --manifest`, metadata and
  user documents). `FORBIDDEN_PREFIXES` refuses `openspec/`, and
  `tests/test_release_packaging.py` already checks that none of it ships.
- `tests/test_legacy_names.py` and `tests/test_propagate.py` are not in
  `SHARED_TESTS`.
- A spike on a scratch copy of hull-core's `openspec/` with the eleven
  changes under `workspace-history/` gave `openspec list` with no changes and
  `openspec validate --specs` 35/35 passed. The CLI ignores the directory.
- The `AGENTS.md` heads differ:
  - five repositories start with `# Repository Guidelines` and a `##` section;
  - `hull-cobalt` uses `#` headings and starts with `# Language conventions`;
  - `hull-quartz` opens with two sentences on language.

  The shared "Change workflow and validation environments" body has one
  SHA-256 in six repositories (`1ab40d1d37…`, without its heading).
  `hull-opal` has a short `## Change workflow` instead.
- The kits have `openspec/`, `README.md` and a CI that rejects CRLF and
  whitespace errors in tracked files. They have no `AGENTS.md` and no
  `CLAUDE.md`.

## Goals / Non-Goals

**Goals:**
- Move the root history into hull-core byte for byte, and delete the root copy
  only after the committed tree matches it.
- Give every repository, and the root, the same block, which a later tool can
  extract between its markers.

**Non-Goals:**
- Rewriting links or text in the moved changes. They stay as they were
  archived.
- A tool that checks or syncs the block. The `tools/parity.py` change adds
  it.
- Kit-specific guidelines beyond the block. A kit's `README.md` stays its
  build guide.
- Editing guidance outside the block other than the two lines it replaces
  (D5).

## Decisions

**D1. Layout `openspec/workspace-history/changes/<date>-<name>/`, with a
README at `openspec/workspace-history/README.md`.** The README:
- says what belongs in the directory: artifacts with historical or shared
  value for the family that are not specs or changes of `hull-core`;
- says that each kind of artifact gets its own subdirectory, starting with
  `changes/`, which holds the changes archived at the workspace root before
  2026-12-13;
- says that their links may point to workspace paths that no longer exist,
  and that `rename-to-hull` exists twice with different content and dates.

Alternatives:
- `openspec/changes/archive/`: `range_changes()` would list eleven changes in
  the next adoption's dry run, and the root `rename-to-hull` would shadow
  hull-core's in its glob lookup.
- `docs/history/`: it falls under the documentation checks and sits beside
  the user guides that releases pick from `README.md` links.
- An archive file outside the workspace: not versioned, which is the problem.

**D2. Move first, delete last.**
1. Copy the root changes into the new directory with `cp -a`.
2. Commit them on the branch.
3. Compare the committed tree with the root copy using `diff -r` on a fresh
   `git worktree` of the commit.
4. Only then remove the root `openspec/changes/` and rewrite the root
   `openspec/README.md`.

The root `openspec/config.yaml` stays, because the workspace skills resolve
their OpenSpec root through it.

**D3. `tools/legacy-names.py` adds `openspec/workspace-history/` to
`SKIPPED_PREFIXES`, and its docstring names the workspace history.**
`test_history_is_not_scanned` gets a file with an old tag under the new
prefix. `test_reference_changes_of_the_range` in `tests/test_propagate.py`
gets a file under `openspec/workspace-history/changes/` in its range, and its
expected output stays the same. The packaging scenario relies on the existing
`test_release_packaging` assertion.

**D4. The block.**
- **Placement:** the block goes into a section named "Family workspace",
  which is the first section after each file's title. Its heading stays
  outside the markers, so `hull-cobalt` can keep `#` headings. The text
  between the markers is the same everywhere.
- **Kits:** each kit gets a new `AGENTS.md`, made of:
  - `# Repository Guidelines`;
  - one sentence saying that the repository is a Hull toolchain kit and that
    its `README.md` describes building and releasing it;
  - the section.

  Each kit's `CLAUDE.md` is `@AGENTS.md`.
- **Root:** the unversioned root gets an `AGENTS.md` made of:
  - `# Workspace guidelines`;
  - a note that the file is unversioned, that the block is a copy of
    `hull-core/AGENTS.md`'s, and that edits go there first;
  - the block.

  The root's `CLAUDE.md` is `@AGENTS.md`. A copy rather than a bare link
  means an agent started at the root sees the rules without opening another
  file. The `tools/parity.py` change can sync the copy.

The block body, which `AGENTS.md` files outside this change must not
reword:

```markdown
<!-- family-workspace:start -->
The Hull repositories are developed as sibling checkouts in one workspace:
`hull-core` (the reference), the six wrappers and the ten toolchain kits. The
workspace root is not a Git repository: nothing kept there is versioned or
safe from cleanup.

- Family-wide OpenSpec changes and specs live in `hull-core/openspec/`, even
  when a change touches every wrapper or kit. The root `openspec/` only points
  there.
- Artifacts with historical or shared value that cannot be a spec or change of
  `hull-core` go to `hull-core/openspec/workspace-history/`, through a
  `hull-core` commit.
- Session scratch (logs, check scripts, test temporary directories, disposable
  clones) goes under `.scratch/<topic>/` in the workspace root, never in a
  repository or in a new directory at the root, and is removed once its
  results are recorded.
- An agent that delegates checks to subagents gives each one a prepared script
  with its own scratch directory and log, and checks every report against its
  log.
- Write documentation in English, and talk with the user in Italian.
- Commit and merge locally; push only when the user asks.
<!-- family-workspace:end -->
```

**D5. Guidance that the block replaces is removed.**
- `hull-cobalt` drops its `# Language conventions` section. Its two bullets
  are covered by the block.
- `hull-quartz` drops the sentence "Communicate with the user in the language
  and style the user asks for." It keeps its English-writing sentence.
- `hull-opal` replaces `## Change workflow` with
  `## Change workflow and validation environments` and the shared body,
  copied byte for byte from hull-core.

No other line changes.

**D6. One branch per repository.** Each of the 16 sibling repositories gets a
branch `version-workspace-openspec-history` from a clean `main`, with only
its `AGENTS.md`, plus `CLAUDE.md` in the kits. As in
`validate-releases-in-batches`, the branches merge with `--no-ff` when the
change is archived. Only hull-core's `docs/validation.md` records the
change. No tag is needed.

## Risks / Trade-offs

- [The block drifts before `tools/parity.py` exists] → This change's
  verification script compares the block bodies of the 17 repositories and
  the root, and the spec requires one SHA-256. The next change automates the
  check.
- [The root copy is lost] → It is unversioned on purpose and can be recreated
  from hull-core's block. The note at its top says so.
- [History is deleted before it is safe] → D2 removes the root archive only
  after the committed tree matches it byte for byte.
- [The counts in the block go stale when the family grows] → Adding a
  repository changes the block in every repository in the same change, as
  the spec's "Same block everywhere" scenario requires.
- [A sibling branch stays unmerged] → The workflow follow-up lists the merges
  of all 17 repositories, and each branch holds only guideline files.

## Migration Plan

Rollback:
1. Revert the hull-core commits.
2. Delete the sibling branches.
3. Restore the root archive from the reverted commit with `git show` or
   `git archive`, and restore the root README.
4. Delete the root `AGENTS.md` and `CLAUDE.md`.
