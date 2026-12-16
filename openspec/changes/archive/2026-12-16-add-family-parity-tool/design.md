# Design

## Context

See proposal.md, "Why". The current state that shapes the tool:

- `tools/propagate.py` already parses the parity table. It finds the header by
  its first two cells (`PARITY_HEADER`), splits rows with `row_cells`, finds a
  wrapper's row by the `display_name` of `agent/profile.json`, and finds the
  reference row by the label suffix ` (reference)`. `hull-core`'s own
  `display_name` is `Hull core`, so its row reads `Hull core (reference)`.
- `setup/family-paths.json` lists the seven Hull repositories as `products`.
  No file lists the ten toolchain kits as data. `docs/propagation.md`,
  "Toolchain kits", names them in prose.
- The "Change workflow and validation environments" heading is `##` in six
  repositories and `#` in `hull-cobalt`. The block sits right after the title
  everywhere, under a "Family workspace" heading of the same level.
- `tools/` and `tests/test_parity.py` are reference-only: release archives
  exclude `tools/` and `tests/`, and neither is in `SHARED_DIRECTORIES` or
  `SHARED_TESTS`.
- CI checks out one repository, so the sibling checkouts exist only in a
  workspace. The test selector's checks run in that workspace.
- The lab host runs Python 3.9, so the reference tools must stay
  3.9-compatible, as `tools/legacy-names.py` is.

## Goals / Non-Goals

**Goals:**

- One command that tells whether the family's shared texts are aligned, and
  one that aligns them, replacing the hand copy and the per-release scripts.
- Refuse on anything it cannot parse, before writing any file.

**Non-Goals:**

- Git operations. The tool never stages, commits, switches branches or
  pushes. Commits stay with the maintainer, per repository.
- A CI job. CI has no sibling checkouts.
- Writing `CLAUDE.md`, or inserting a missing block or section. These are
  reported and refused, never created.
- Changing the parity cells that `tools/propagate.py --apply` moves at
  adoption. That stays in `propagate.py`.
- Changing the block's text.

## Decisions

### D1. Repositories and workspace

The workspace is the parent of the `hull-core` checkout the tool runs from.
`--workspace DIR` overrides it, for the unit tests.

- The Hull repositories are the keys of `products` in the running checkout's
  `setup/family-paths.json`, so a new product joins without a tool change.
- The kits are a constant `KITS` in the tool. A unit test checks that `KITS`
  matches the list in `docs/propagation.md`, "Toolchain kits", so the two
  cannot drift.
- The root is the workspace directory itself, for the block and `CLAUDE.md`
  only.

Alternative considered: finding kits as `*-toolchain` directories. It was
rejected because a stray directory would join the check and a missing kit
would go unnoticed.

### D2. Reuse the table parser of `propagate.py`

The tool loads `tools/propagate.py` with `importlib` and uses `row_cells`,
`PARITY_HEADER`, `REFERENCE_ROW`, `CONTRACT`, `PROFILE_FILE` and
`display_name`, because `-I` keeps the tool's directory off `sys.path`. One
parser means one table format. The selector's import closure does not see a
load by `importlib`, so the `propagation` area lists `test_parity` too, and a
change to `propagate.py` runs it.

A table runs from its header line to the first line that does not start with
`|`. That is the extent `propagate.parity_table` already uses.

Alternative considered: a private copy of the parser. It was rejected as a
second format definition.

### D3. Sources

- **Block.** The block is the text from the start marker to the end marker,
  both included. The source is `hull-core/AGENTS.md`.
- **Section.** The section is the lines after the heading whose text is
  exactly "Change workflow and validation environments", at any level, up to
  the next heading of the same or a higher level, or the end of the file.
  Only that body is compared and written, so each repository keeps its own
  heading level. The source is `hull-core`.
- **Table.** The header and separator come from `hull-core`. Each row comes
  from its owner: the reference row from `hull-core`, and every other row
  from the repository whose `display_name` is its label. The tool builds the
  expected table once and compares every copy, including each owner's own
  file, with it.
- **`--from REPO`.** It replaces the expected table with REPO's table as it
  is. It is accepted only by `sync`, and only for the table.

Alternatives considered:

- Copying hull-core's whole table every time. It was rejected because §4
  edits a wrapper's row in the wrapper, and a whole-table copy from hull-core
  would undo that edit.
- Row selection by flag (`--row Codex`). It was rejected because owner rows
  already cover it with no flag.

### D4. All or nothing

`check` and `sync` first read and parse every file they cover. Any refusal
from the spec exits 2 at that point, naming the repository and the file.

`sync` then computes every new file content in memory, and only then writes
the files whose content changed. A refusal therefore never leaves a
half-synced family. Rows are compared by their exact text.

### D5. Output and exit codes

Paths are relative to the workspace, for example `go-toolchain/AGENTS.md` and
`AGENTS.md` for the root. `check` prints lines like these:

```text
block: go-toolchain/AGENTS.md differs from hull-core
section: hull-opal/AGENTS.md differs from hull-core
table: hull-slate/docs/network-contract.md: row 'Codex' differs from hull-jade
claude: hull-cobalt/CLAUDE.md does not hold only @AGENTS.md
```

It then prints one summary line per item checked, either `<item>: aligned`
or `<item>: N copies differ`. `sync` prints `wrote <path> (<items>)` for
each file and ends with `nothing to write` or `wrote N files`.

| Exit | Meaning |
| --- | --- |
| 0 | aligned, or synced |
| 1 | `check` found a difference |
| 2 | refusal or usage error, with nothing written |

These codes match `tools/legacy-names.py`.

### D6. Test selection

`tools/test-areas.json` gains:

- the check `"guidelines": "python3 -I tools/parity.py check block section"`;
- the area `family-alignment`, with paths `["tools/parity.py"]` and unit
  `["test_parity"]`;
- the area `family-guidelines`, with paths `["AGENTS.md", "CLAUDE.md"]` and
  checks `["guidelines"]`;
- `test_parity` in the unit list of the existing `propagation` area (D2).

A path can match several areas, so `AGENTS.md` keeps the `docs` area's render
and legacy checks. The table is never selected. Between a tag and the last
adoption, the reference row and the wrapper rows legitimately differ across
repositories (`reference-release-adoption`: identical "at adoption
completion"). `docs/propagation.md` runs `check table` at that point instead.

### D7. Procedure text

`docs/propagation.md` §4 replaces "copy the reference row from `hull-core`"
and "copy the wrapper's row into `hull-core` and the other wrappers". The new
steps are:

1. Add the results to the wrapper's own row.
2. Run `python3 -I tools/parity.py sync` from `hull-core`.
3. Run `check table`.
4. Commit each repository that changed.

A new section, "Family alignment", describes the three texts, their sources,
`--from` and the exit codes, and says to edit the block or the section only
in `hull-core` and then sync. The note in the unversioned root `AGENTS.md`
says the same. The block is not edited.

## Risks / Trade-offs

- **Overwritten edits.** `sync` overwrites an uncommitted edit made to a row
  in a repository that does not own it.
  → `sync` prints every file it writes, and §4 runs it after the owner's edit.
  The edit is visible in `git diff` before any commit.
- **A third label style.** A row could someday be labeled in a way that is
  neither a `display_name` nor the reference suffix.
  → It is refused as "a row of no repository", never guessed.
- **Constant kit list.** `KITS` goes stale when a kit is added.
  → The unit test ties it to `docs/propagation.md`, and a missing checkout
  refuses the run.
- **Python 3.9.** → The record includes a compile under the Rocky 9 image's
  Python 3.9, as for `tools/legacy-names.py`.
