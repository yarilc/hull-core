# reference-propagation Spec Delta

## MODIFIED Requirements

### Requirement: Legacy-name check

`hull-core` SHALL provide `tools/legacy-names.py` to scan tracked files of `hull-core` or a sibling checkout for old product names, env prefixes, options, shared variables, paths, images, pre-rename label prefixes (`io.opencode`, `io.claude`, `io.codex`, `io.antigravity`, `io.pi`), `*_RUNTIME_TESTS` variables, and release tag prefixes, exiting nonzero naming each file and line. `tests/test_alignment.py` SHALL also check neutral `HULL_` prefix collisions and `hull-egress-guard` references.

#### Scenario: History is not scanned

- **WHEN** an old name appears only in `openspec/changes/` (archived and active planning), `docs/validation.md`, a released section of `CHANGELOG.md`, the parity table of `docs/network-contract.md`, or `tools/legacy-names.py` and its tests
- **THEN** the tool does not report it

#### Scenario: Deliberate citation

- **WHEN** an old name appears in a file and form that the tool lists as a deliberate citation, such as the requirement and the launcher test that give the old option prefix no meaning
- **THEN** the tool does not report it, and the same name elsewhere in that file is still reported

#### Scenario: Old name in a current file

- **WHEN** a tracked current-state file of the checked checkout names `SANDBOX_CONTAINER_NETWORK`, `--container-setup`, `/opt/sandbox-egress`, `io.opencode`, or `OPENCODE_RUNTIME_TESTS`
- **THEN** the tool exits nonzero and names the file, the line and the old name

#### Scenario: Neutral HULL_ prefix collision caught by alignment tests

- **WHEN** a shared file introduces a neutral `HULL_` variable whose prefix collides with a wrapper's `HULL_<NAME>_` namespace
- **THEN** `tests/test_alignment.py` detects and fails on the collision

#### Scenario: Adoption checklist

- **WHEN** `tools/propagate.py --checklist` prints the validation commands of an adopted target
- **THEN** they include the legacy-name check of that target
