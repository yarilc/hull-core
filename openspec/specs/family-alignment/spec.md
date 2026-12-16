# family-alignment Specification

## Purpose

Keep the texts that must be identical across the Hull family aligned with one reference tool. The texts are the parity table, the "Family workspace" block and the shared guideline section. The tool checks every copy against its source and writes the source into the copies that differ.

## Requirements

### Requirement: Shared texts and where they live
`tools/parity.py` in `hull-core` SHALL work on the checkouts beside it. It SHALL cover three texts:
- the parity table of `docs/network-contract.md`, in the seven Hull repositories that `setup/family-paths.json` lists as products;
- the "Family workspace" block of `AGENTS.md`, between its markers, in those seven, in the ten toolchain kits and in the workspace root;
- the body of the "Change workflow and validation environments" section of `AGENTS.md`, in the seven Hull repositories.

#### Scenario: Workspace with every checkout
- **WHEN** a maintainer runs `python3 -I tools/parity.py check` in a workspace that holds `hull-core`, the six wrappers and the ten kits
- **THEN** the tool compares the parity table in seven repositories, the block in seventeen repositories and the root, and the section in seven repositories

#### Scenario: Section under another heading level
- **WHEN** `hull-cobalt` titles the section with `#` while `hull-core` uses `##`
- **THEN** the tool compares only the section bodies, and keeps each repository's heading when it writes

### Requirement: Each text has one source
The block and the section SHALL come from `hull-core`. Each parity row SHALL come from the repository that owns it: the reference row from `hull-core`, and a wrapper's row from that wrapper, matched by the `display_name` of its `agent/profile.json`. With `--from REPO`, `sync` SHALL take every row of the parity table from that repository instead.

#### Scenario: Wrapper row after an adoption
- **WHEN** Codex has added its adoption results to its own row in `hull-jade`, and a maintainer runs `python3 -I tools/parity.py sync`
- **THEN** the Codex row of `hull-jade` is written into the other six tables
- **AND** every other row of `hull-jade` takes the version of its own owner

#### Scenario: Release edits made in the reference
- **WHEN** a maintainer edits several wrapper rows in `hull-core` for a release and runs `python3 -I tools/parity.py sync --from hull-core`
- **THEN** all seven tables become the table of `hull-core`

### Requirement: Check reports every difference
`check` SHALL accept the item names `table`, `block` and `section`, and check all three when none is given. It SHALL print one line for each copy that differs from its source, naming the repository, the file and, for the parity table, the row and its owner. It SHALL also print each `CLAUDE.md` of those repositories and of the root that does not hold exactly `@AGENTS.md`. It SHALL exit 0 when nothing differs and 1 otherwise.

#### Scenario: Kit block edited by hand
- **WHEN** the block of `go-toolchain/AGENTS.md` differs from the block of `hull-core`
- **THEN** `check` prints a line naming `go-toolchain` and `AGENTS.md`, and exits 1

#### Scenario: Only the guidelines are checked
- **WHEN** the parity tables differ between a tag and its adoptions, and a maintainer runs `python3 -I tools/parity.py check block section`
- **THEN** the tool ignores the parity tables, and exits 0 when the blocks and sections match

### Requirement: Sync writes the working tree only
`sync` SHALL write the source text into each copy that differs and print the repository and file it wrote. It SHALL change nothing else in the file and SHALL NOT write a `CLAUDE.md`. It SHALL NOT stage, commit, switch branches or push. After a successful `sync`, `check` SHALL report no difference for the texts that `sync` covered.

#### Scenario: Nothing to write
- **WHEN** every copy already matches its source
- **THEN** `sync` writes no file and says so

#### Scenario: Copies written after an adoption
- **WHEN** `sync` writes the parity table into `hull-core` and five wrappers
- **THEN** those six files show uncommitted changes only inside the table, and the maintainer commits them

### Requirement: Unreadable inputs are refused
The tool SHALL exit 2 and write no file when any of these holds:
- a checkout it covers is missing;
- an `AGENTS.md` lacks the block markers or repeats them;
- a Hull `AGENTS.md` lacks the section;
- a contract lacks the parity table or has more than one;
- a row has a different number of cells than the header;
- a table lacks the row of one of the seven repositories or has a row of no repository.

#### Scenario: Missing kit checkout
- **WHEN** `rust-toolchain` is absent beside `hull-core` and a maintainer runs `sync`
- **THEN** the tool names the missing checkout, exits 2 and leaves every other file unchanged

#### Scenario: Table without a wrapper row
- **WHEN** the table of `hull-slate` has no row labeled with Pi's `display_name`
- **THEN** the tool names `hull-slate`, its contract and the missing row, and exits 2 without writing

### Requirement: Guideline changes select the guideline check
`tools/test-areas.json` SHALL map `AGENTS.md` and `CLAUDE.md` to the check `python3 -I tools/parity.py check block section`, and `tools/parity.py` to its unit test module. It SHALL NOT select the parity table check for any path.

#### Scenario: AGENTS.md edited in hull-core
- **WHEN** a change edits `hull-core/AGENTS.md` and the maintainer runs `python3 -I tools/select-tests.py`
- **THEN** the printed checks include `python3 -I tools/parity.py check block section`
