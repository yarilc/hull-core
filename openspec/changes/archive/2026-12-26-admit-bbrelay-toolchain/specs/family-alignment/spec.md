# Spec Delta

## MODIFIED Requirements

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
