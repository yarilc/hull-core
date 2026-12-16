# Spec Delta

## MODIFIED Requirements

### Requirement: Network contract references
In `docs/network-contract.md`, an applied run SHALL replace only:
- the old tag where the reference line names it with the old commit;
- the old commit outside the parity table;
- the old tag and commit in the contract adoption cells of the target's own row and of the reference row.

The target's own row SHALL be the row labeled with the `display_name` of the target's `agent/profile.json`. The dry run SHALL report the references it will replace and the old tag and commit mentions it keeps.

#### Scenario: Parity history keeps the old tag
- **WHEN** a real enforcement cell of the target's parity table records a result as `hull-ref-34 modes passed`, and the target adopts `hull-ref-35` from `hull-ref-34`
- **THEN** that cell still names `hull-ref-34` after the applied run, while the target's and the reference's contract adoption cells name `hull-ref-35`

#### Scenario: Parity history keeps commit-pinned record links
- **WHEN** the reference row's real enforcement cell links a release record at the old tag's commit, as in `https://github.com/yarilc/hull-core/blob/<hull-ref-18 commit>/docs/validation.md#release-hull-ref-18-2026-12-15`, and the target adopts `hull-ref-19` from `hull-ref-18`
- **THEN** that link still names the `hull-ref-18` commit after the applied run
- **AND** the reference line names `hull-ref-19` with the `hull-ref-19` commit

#### Scenario: Other wrappers keep their adoption
- **WHEN** Codex adopts `hull-ref-35` from `hull-ref-28`, and the Antigravity row of its parity table reads `Adopted hull-ref-28`
- **THEN** the Antigravity row is unchanged after the applied run, and only the Codex row's contract adoption cell names `hull-ref-35`

#### Scenario: Reference line
- **WHEN** the target's network contract says that the shared components come from `hull-core` at the old tag, with its commit
- **THEN** after the applied run that line names the new tag and the new commit

#### Scenario: Dry run counts kept mentions
- **WHEN** the tool runs without `--apply` against a target whose network contract mentions the old tag or the old commit in parity history entries
- **THEN** the documents line reports the references to replace and the mentions kept in the network contract, counting kept old-tag and old-commit mentions, and the target is unchanged
