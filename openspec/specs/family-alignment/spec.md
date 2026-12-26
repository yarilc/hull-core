# family-alignment Specification

## Purpose

Keep the texts that must be identical across the Hull family aligned with one reference tool. The texts are the parity table, the "Family workspace" block and the shared guideline section. The tool checks every copy against its source and writes the source into the copies that differ.

## Requirements

### Requirement: Shared texts and where they live
`tools/parity.py` in `hull-core` SHALL work on the checkouts beside it. It SHALL cover three texts:
- the parity table of `docs/network-contract.md`, in the seven Hull repositories that `setup/family-paths.json` lists as products;
- the "Family workspace" block of `AGENTS.md`, between its markers, in those seven, in the eleven toolchain kits and in the workspace root;
- the body of the "Change workflow and validation environments" section of `AGENTS.md`, in the seven Hull repositories.

#### Scenario: Workspace with every checkout
- **WHEN** a maintainer runs `python3 -I tools/parity.py check` in a workspace that holds `hull-core`, the six wrappers and the eleven kits
- **THEN** the tool compares the parity table in seven repositories, the block in eighteen repositories and the root, and the section in seven repositories

#### Scenario: Eleventh kit
- **WHEN** the block of `bbrelay-toolchain/AGENTS.md` differs from the block of `hull-core`, and a maintainer runs `python3 -I tools/parity.py sync`
- **THEN** the tool writes the block of `hull-core` into `bbrelay-toolchain/AGENTS.md`, as for the other ten kits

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
`check` SHALL accept the item names `table`, `block`, `section` and `specs`, and check all four when none is given. It SHALL print one line for each copy that differs from its source, naming the repository, the file and, for the parity table, the row and its owner. It SHALL also print each `CLAUDE.md` of those repositories and of the root that does not hold exactly `@AGENTS.md`. It SHALL exit 0 when nothing differs and 1 otherwise.

#### Scenario: Kit block edited by hand
- **WHEN** the block of `go-toolchain/AGENTS.md` differs from the block of `hull-core`
- **THEN** `check` prints a line naming `go-toolchain` and `AGENTS.md`, and exits 1

#### Scenario: Only the guidelines are checked
- **WHEN** the parity tables differ between a tag and its adoptions, and a maintainer runs `python3 -I tools/parity.py check block section`
- **THEN** the tool ignores the parity tables and the specs, and exits 0 when the blocks and sections match

#### Scenario: Only the specs are checked
- **WHEN** a maintainer runs `python3 -I tools/parity.py check specs`
- **THEN** the tool compares only the wrappers' specs, and exits 0 when no wrapper departs from its pinned tag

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

### Requirement: Specs are compared at each wrapper's pinned tag
For the item `specs`, the tool SHALL compare each of the six wrappers as the wrapper check of `wrapper-spec-alignment` does. It SHALL compute the expected digests from `hull-core` at the tag that the wrapper's `tests/test_reference_copy.py` names, with that tag's capability classes, or with those of the checkout it runs from when the tag has none. It SHALL work whether or not the wrapper holds a manifest.

#### Scenario: Wrapper without a manifest
- **WHEN** a maintainer runs `python3 -I tools/parity.py check specs` while the wrappers pin `hull-ref-22` and hold no requirement manifest
- **THEN** the tool compares each wrapper's specs with the reference's main specs at `hull-ref-22`, and reports the departures

#### Scenario: Wrappers on different tags
- **WHEN** `hull-amber` has adopted `hull-ref-23` and `hull-jade` still pins `hull-ref-22`
- **THEN** the tool compares `hull-amber` with `hull-ref-23` and `hull-jade` with `hull-ref-22`

#### Scenario: Capability reclassified after the pinned tag
- **WHEN** `hull-core` `main` classes a capability as `family` that `hull-amber`'s pinned tag classes as `product`, and `hull-amber` holds the manifest that its adoption wrote
- **THEN** the tool compares `hull-amber` with the classes of its pinned tag, and reports no difference for that capability or for the manifest

### Requirement: Spec departures are reported and never written
For `specs`, `check` SHALL print one line for each departure, naming the repository, the capability, the requirement and the kind of departure. For a different text it SHALL add a word diff against the reference. It SHALL report a wrapper manifest that differs from the computed digests. `sync` SHALL write no spec, manifest or exception file.

#### Scenario: Different text
- **WHEN** a requirement of `hull-slate` `network-egress` differs from the reference after normalization, and no exception covers it
- **THEN** `check specs` prints the repository, capability and requirement, followed by the words that differ, and exits 1

#### Scenario: Hand-edited manifest
- **WHEN** a digest in a wrapper's `openspec/reference-requirements.json` differs from the one computed at its pinned tag
- **THEN** `check specs` names the wrapper, the manifest and the requirement, and exits 1

#### Scenario: Sync leaves specs alone
- **WHEN** `check specs` reports departures and a maintainer runs `python3 -I tools/parity.py sync`
- **THEN** no file under any wrapper's `openspec/` is written

### Requirement: Unreadable spec inputs are refused
For `specs`, the tool SHALL exit 2 and print the cause when a wrapper's pinned tag is absent from `hull-core`, when the capability classes used for that tag do not class one of its capabilities, or when a spec, class, manifest or exception file cannot be parsed. It SHALL still write no file.

#### Scenario: Unknown pinned tag
- **WHEN** a wrapper's `tests/test_reference_copy.py` names a tag that the `hull-core` checkout does not have
- **THEN** `check specs` names the wrapper and the tag, and exits 2

#### Scenario: Malformed exception file
- **WHEN** a wrapper's `openspec/reference-exceptions.json` is not valid JSON, or an entry lacks its reason
- **THEN** `check specs` names the wrapper, the file and the entry, and exits 2

#### Scenario: Malformed class file at a pinned tag
- **WHEN** a wrapper pins a tag whose `tools/spec-classes.json` is not valid JSON, or classes a capability twice
- **THEN** `check specs` names the wrapper, the file and the tag, exits 2, and writes no file
