# test-selection Specification

## Purpose
Select the checks a change, a tag or a wrapper adoption needs from one map of the reference's source areas, and keep that map complete, so that a change runs the tests that exercise it and no hand-written list goes stale.

## Requirements

### Requirement: One map of source areas
`tools/test-areas.json` SHALL map path patterns of the reference to the unit test modules, runner modes and their `-k` selections, images to prepare, lint, checks and manual steps that exercise them. It SHALL also list ignored paths and paths whose change selects everything. Python imports between repository files SHALL NOT need entries: the selector resolves them.

#### Scenario: File executed by the launcher
- **WHEN** a file is run by `launcher/core.sh` rather than imported, such as `setup/toolchains.py`
- **THEN** the map names the launcher tests for it

#### Scenario: Imported module
- **WHEN** `network/mirror_policy.py` changes and `tests/test_mirror_profiles.py` imports it, directly or through another repository module
- **THEN** the selector selects `test_mirror_profiles` without a map entry for that import

### Requirement: Selector prints the checks of a change
`tools/select-tests.py` SHALL read the files changed since a base, by default `HEAD` with the working tree and untracked files, and print each selected command once, grouped as images to prepare, unit tests, lint, checks, runner modes and manual steps. The unit tests SHALL be the changed test modules, the modules that import a changed file, and the map's modules for the changed paths. The output SHALL end with the map's digest.

#### Scenario: Tools-only change
- **WHEN** only `tools/render_docs.py` changed
- **THEN** the selector prints the render and propagation unit tests and the render check, and no runner mode and no launcher test

#### Scenario: Launcher core change
- **WHEN** `launcher/core.sh` changed
- **THEN** the selector prints `test_launcher` and `test_wrapper`, ShellCheck, and the `--wrapper`, default runtime, `--network` and `--qualification` modes

#### Scenario: Spec or documentation change
- **WHEN** only a main spec under `openspec/specs/`, a file under `docs/` other than the validation record, `README.md` or `AGENTS.md` changed
- **THEN** the selector prints the legacy-name check `python3 -I tools/legacy-names.py` with the diff check, as CI runs it on every push

### Requirement: Selector tiers
By default the selector SHALL print runner modes with the map's `-k` selections. With `--tag` it SHALL print every selected mode in full and the whole unit discovery, as required before a reference tag. With `--full` it SHALL print every unit module, mode, lint and check of the map.

#### Scenario: Engine change before a tag
- **WHEN** only `launcher/engine/start.sh` changed and the selector runs with `--tag`
- **THEN** it prints the default runtime mode and `--network` in full, with no `-k` selection

### Requirement: Uncovered paths select everything
A changed file that matches no area and is not ignored, or that matches a path listed as selecting everything, SHALL select every unit module, mode, lint and check of the map. The selector SHALL name each such file and why it selected everything.

#### Scenario: New top-level file
- **WHEN** a change adds a file that no area covers
- **THEN** the selector prints the full selection and names the file as unmapped

#### Scenario: Fixture profile changed
- **WHEN** a file under `tests/fixtures/` changes
- **THEN** the selector prints the full selection and names the file as selecting everything

### Requirement: Guard keeps the map complete
`tests/test_areas.py` SHALL fail, naming the item, when a tracked file matches no area and is not ignored, a runner mode of `tests/run-runtime.sh` is never selected, a `SHARED_CODE` path does not select `--qualification`, a Python entry point that `launcher/core.sh` runs does not select `test_launcher`, or an area names a missing test module or an unknown mode.

#### Scenario: New file without an area
- **WHEN** a change adds `network/new_helper.py` and no area pattern matches it
- **THEN** the guard fails naming `network/new_helper.py`

#### Scenario: Qualified file without the qualification mode
- **WHEN** a path is added to `SHARED_CODE` and its area does not select `--qualification`
- **THEN** the guard fails naming the path

### Requirement: Map and selector run on the hosts that run tests
The map SHALL be JSON and the selector SHALL need only Git and the Python standard library, from Python 3.9 on.

#### Scenario: Rocky 9 host Python
- **WHEN** the selector runs under Python 3.9 in a Git checkout
- **THEN** it prints the same selection as under Python 3.12

### Requirement: Test area map covers release and CI files
`tools/test-areas.json` SHALL map `.github/`, `VERSION`, `CHANGELOG.md`, and the release packaging test module so `tests/test_areas.py` passes with full coverage of all tracked files.

#### Scenario: Tracked CI and release files are mapped in test-areas.json
- **WHEN** `tests/test_areas.py` runs after adding `.github/`, `VERSION`, `CHANGELOG.md`, and `tests/test_release_packaging.py`
- **THEN** every tracked file matches a defined area or ignore rule and `tests/test_areas.py` exits 0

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
