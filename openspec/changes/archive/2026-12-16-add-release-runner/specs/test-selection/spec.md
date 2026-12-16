# Spec Delta

## ADDED Requirements

### Requirement: Checklist output for runners
With `--checklist`, `tools/select-tests.py` SHALL print the selection as tab-separated `kind`, `name` and `command` lines, in the grouped output's order and without the digest line. The kinds SHALL be `image`, `prepare`, `unit`, `lint`, `check`, `workspace`, `mode` and `manual`. Names SHALL be unique among the `image` and `prepare` entries, which name the builds, and among the others. A mode's name SHALL be the mode without `--`, or `runtime` for the default mode.

#### Scenario: Full tier for the release runner
- **WHEN** a maintainer runs `python3 -I tools/select-tests.py --full --checklist` in a clean checkout
- **THEN** every line has three tab-separated fields, the builds are named `runtime`, `toolchain` and `engine`, the unit entry is named `unit`, the mode entries are named `setup` to `network` with `runtime` for the default mode, and the manual steps have the kind `manual`

#### Scenario: Description that is not a command
- **WHEN** the selection includes the Python 3.9 compile of changed files
- **THEN** it is printed with the kind `manual` and the name `py39`, so that a runner lists it and does not run it

### Requirement: Workspace checks
`tools/test-areas.json` SHALL list in `workspace_checks` each check that needs every sibling checkout beside `hull-core`, and the map's validation SHALL refuse a name that is not one of its checks. The grouped output SHALL print a workspace check under the checks like any other. `--checklist` SHALL print it with the kind `workspace` instead of `check`, so that a host runner lists it without running it.

#### Scenario: Guideline check in a session
- **WHEN** a change edits `AGENTS.md` and the maintainer runs `python3 -I tools/select-tests.py` in the workspace
- **THEN** the checks include `python3 -I tools/parity.py check block section`

#### Scenario: Guideline check in the full checklist
- **WHEN** a maintainer runs `python3 -I tools/select-tests.py --full --checklist`
- **THEN** the line for `guidelines` has the kind `workspace`, and every other check has the kind `check`

#### Scenario: Unknown workspace check
- **WHEN** `workspace_checks` names a check that the map's `checks` does not define
- **THEN** the selector refuses the map, naming the unknown check
