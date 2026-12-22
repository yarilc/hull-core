## RENAMED Requirements

- FROM: `### Requirement: Native hosts verify a tag after it is created`
- TO: `### Requirement: Release hosts verify a tag after it is created`

## MODIFIED Requirements

### Requirement: Reference runs the adoption suites before tagging
Before a new `hull-ref-N` tag is created, this repository SHALL pass in its working session every checklist mode for the shared files changed since the previous tag that the session can run, in full and without `-k` selections, and the qualification mode whenever a changed file is digested by qualification. A mode the session cannot run SHALL be recorded as unavailable with its reason. No tag SHALL be created while a mode run there fails because of the change.

#### Scenario: Qualification inputs changed
- **WHEN** a change modifies a file that qualification digests, such as the qualification records or a setup module listed as shared code
- **THEN** `bash tests/run-runtime.sh --qualification` passes in the working session before the tag is created, or is recorded as unavailable there with its reason, and the validation record shows the result

#### Scenario: Shared test fixture misses a new shared file
- **WHEN** a change adds a file to the shared code digested by qualification, and a shared runtime fixture builds an installation without it
- **THEN** the reference's qualification mode fails: in the session, the change fixes the defect before the tag; on a release host after the tag, a new change fixes it under a new tag

#### Scenario: Both native hosts
- **WHEN** the checklist for a new tag names `--network -k test_offline_session_engine_has_no_external_path` and the session can run `--network`
- **THEN** the reference runs the whole `--network` mode in the session before tagging, and on WSL and on the macOS Podman Machine after the tag as follow-up, and records each result

#### Scenario: Session without an engine
- **WHEN** the working session has no container engine and the checklist names `--network`
- **THEN** the record shows `--network` as unavailable in the session with that reason, the tag can be created, and the follow-up lists `--network` on both release hosts

#### Scenario: Procedure states the rule
- **WHEN** a maintainer reads the step that prepares a new tag in `docs/propagation.md`
- **THEN** it names the checklist that `tools/propagate.py` prints as the minimum set of reference runner modes, the qualification rule, the working session, and the runs on the two release hosts after the tag

### Requirement: Adoption validation perimeter
The procedure SHALL state that a wrapper validates an adoption in its working session with the checklist's commands, which cover only its own image, profile and tests, and, for its own files changed in the adoption, the mode or cases that run them. Fixture-only shared tests SHALL NOT be rerun: the SHA-256 pin and the reference's record are their evidence. `tools/adoption-run.sh` on WSL or on the macOS Podman Machine SHALL be follow-up after closure.

#### Scenario: Maintainer reads the verification step
- **WHEN** a maintainer reads the step of `docs/propagation.md` that verifies an adoption
- **THEN** it names the working session, the narrow perimeter with the reference's record as evidence, and the runner as follow-up after closure

#### Scenario: First adoption after the perimeter changed
- **WHEN** a wrapper adopts the first release after this rule
- **THEN** its adoption narrows its own `--wrapper` mode to `tests/test_wrapper.py`, removes `--shared`, and drops the network runtime cases that `docs/launcher-test-map.md` assigns to the reference

#### Scenario: Wrapper test changed in the adoption
- **WHEN** an adoption changes the fixture setup of the wrapper's own `tests/test_network_runtime.py`
- **THEN** the validation runs at least one `--network` case that uses that setup in the session, or records it as unavailable there and lists it in the follow-up, and the record names it

#### Scenario: Wrapper used on the Mac
- **WHEN** a wrapper is used on the macOS Podman Machine and the next product release is published
- **THEN** its adoption run can run there instead of on WSL, and the release record names the host

### Requirement: Release hosts verify a tag after it is created
A release is a product release `vX.Y.Z`. Its reference is the `hull-ref` tag that every wrapper pins at its candidates. After the release tags, every mode of the full tier SHALL run without `-k` on both release hosts as follow-up, through `tools/release-run.sh` at the reference tag. The product release record SHALL record each result per host and name the tags it covers. Other tags SHALL NOT need their own host runs. New work under a new tag SHALL fix a failure caused by shared code.

#### Scenario: Host results under the tag's section
- **WHEN** `v1.3.0` has the reference `hull-ref-55` and `v1.2.0` had `hull-ref-50`
- **THEN** the follow-up runs every mode in full at `hull-ref-55` on WSL and on the macOS Podman Machine once, the record of `v1.3.0` holds both, and the pending host follow-ups of `hull-ref-51` to `hull-ref-54` resolve to it

#### Scenario: Tag that is not a release
- **WHEN** a tag is created and a later tag becomes the next release's reference
- **THEN** its record holds the session's checks and names no host run of its own

#### Scenario: Shared defect found after the tag
- **WHEN** a follow-up run on the macOS Podman Machine fails because of shared code
- **THEN** a planned change or a maintenance update fixes it under a new tag, and the wrappers adopt that tag

#### Scenario: Adoption before the host runs
- **WHEN** a wrapper adopts a tag whose host runs wait for the next product release
- **THEN** the adoption proceeds, and its record cites that pending follow-up

#### Scenario: Runner line in the release follow-up
- **WHEN** a product release record lists its host follow-up as pending
- **THEN** it names `bash tools/release-run.sh hull-ref-N` at the release's reference tag for WSL and for the macOS Podman Machine, and the archive of each run holds the results that replace the pending entry

### Requirement: Report separates the follow-up after closure
The report SHALL list the follow-up after closure apart from the session commands: the `tools/adoption-run.sh` line for WSL or the macOS Podman Machine and every manual step. The record template SHALL have one table row per session command and list each follow-up entry as pending. The report SHALL also print the follow-up as plain bullets for `tasks.md`, without checkboxes.

#### Scenario: Windows step is follow-up
- **WHEN** the range changes a file under `launcher/windows/`
- **THEN** the Windows validation step is listed under "Follow-up after closure" with the runner line, the template's table has no row for it, and the template lists it as pending

#### Scenario: Follow-up block for the tasks
- **WHEN** the report is printed
- **THEN** it holds a "Follow-up after closure" block of plain bullets that names the runner line and each manual step, ready to paste into `tasks.md`

#### Scenario: Checklist lines for the runner
- **WHEN** the tool prints `--checklist` for an adopted target
- **THEN** each line still gives the kind, the name and the command, and a manual step keeps the kind `manual`

#### Scenario: Hosts in the runner line
- **WHEN** the report is printed for `hull-jade` from `hull-ref-21` to `hull-ref-22`
- **THEN** its runner line starts with `on WSL or the macOS Podman Machine, from hull-core: bash tools/adoption-run.sh`, followed by the wrapper checkout, `hull-ref-21` and `hull-ref-22`
