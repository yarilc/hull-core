## MODIFIED Requirements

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
