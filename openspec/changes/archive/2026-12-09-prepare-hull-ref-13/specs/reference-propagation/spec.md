# reference-propagation Delta

## MODIFIED Requirements

### Requirement: Documented propagation procedure
The repository SHALL document how shared changes reach the six wrappers: when a tag is needed, how to create and adopt it, which suites to run, how to record results, and how to update the seven-row family parity table. An adoption-only exception SHALL be eligible only while the owning sibling still pins the release that created the overlap.

#### Scenario: Maintainer prepares a new reference
- **WHEN** a maintainer changes a shared file and reads the procedure
- **THEN** it states that the change needs a new annotated tag, lists the adoption steps for Claude, Codex, OpenCode, Pi, Antigravity and Rovo Dev, and names the tool that performs the mechanical part

#### Scenario: Adoption reveals a shared defect
- **WHEN** a wrapper's suites fail because of shared code during adoption
- **THEN** the procedure directs the fix to this repository under a new tag, followed by a new adoption, instead of an edit in the wrapper

#### Scenario: Amber moves off the bundled OpenSpec release
- **WHEN** a release removes `.config/openspec` from Amber's profile and launcher and Amber adopts it
- **THEN** the documented exception for that path is no longer eligible and the reference drops it from its pending-entry check in the same release

### Requirement: Parity table names the reference
The parity table in `docs/network-contract.md` SHALL have a row for `hull-core` and one row for each of the six wrappers: Claude, Codex, Antigravity, OpenCode, Pi and Rovo Dev. The rows SHALL be identical in every repository. The reference cell SHALL name the latest tag; each wrapper cell SHALL name its adopted tag. Real enforcement cells SHALL keep the tag each result ran at.

#### Scenario: Tag created
- **WHEN** `hull-ref-13` is created
- **THEN** the reference row names it, and each of the six wrapper rows names the tag that wrapper has adopted

#### Scenario: Results from an earlier tag
- **WHEN** a wrapper adopts a new tag, and its real enforcement cell records results from the previous tag
- **THEN** those results still name the previous tag, and results of the new tag are added beside them
