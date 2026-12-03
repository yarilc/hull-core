## MODIFIED Requirements

### Requirement: Checklist commands by changed component
The checklist SHALL name the host unit tests of the reference copy, the alignment and the agent profile, which read the target's real profile. For the changed files it SHALL add what `tools/test-areas.json` selects, limited to the map's wrapper modes that the target's runner offers, including the modes of each changed shared test module and of the target's test modules that import it. It SHALL name each command once, and drop a `-k` selection of a mode it already names in full.

#### Scenario: Launcher core changed
- **WHEN** the range changes `launcher/core.sh`
- **THEN** the checklist names `--setup-runtime`, `--qualification`, `--wrapper`, the default runtime mode and `--network`

#### Scenario: Setup module run by the launcher changed
- **WHEN** the range changes `setup/toolchains.py`
- **THEN** the checklist names `--setup-runtime` and `--wrapper`, and not `--setup`

#### Scenario: Session code changed
- **WHEN** the range changes `network/session.py`
- **THEN** the checklist names `--network` and `--qualification`, and not `--guard`

#### Scenario: Fixture-only modes stay in the reference
- **WHEN** the range changes `network/mux.py`, and the target's runner offers `--shared`, `--mux` and `--guard`
- **THEN** the checklist names the default runtime mode and `--network`, and names neither `--shared`, `--mux` nor `--guard`

#### Scenario: Engine inputs changed in a target with the engine cases
- **WHEN** the range changes `setup/engine.py` or a file under `launcher/engine/`, and the target's `tests/test_runtime.py` defines `SessionEngineTests` and its `tests/test_network_runtime.py` defines `test_offline_session_engine_has_no_external_path`
- **THEN** the checklist names `bash tests/run-runtime.sh -k SessionEngineTests` and `bash tests/run-runtime.sh --network -k test_offline_session_engine_has_no_external_path`, unless it names the full mode

#### Scenario: Engine inputs changed in a target without the engine cases
- **WHEN** the range changes `launcher/engine/Containerfile`, and the target's tests do not define those cases
- **THEN** the checklist names the full default runtime mode and the full `--network` mode

#### Scenario: Qualified file changed
- **WHEN** the range changes a file listed in the new tag's `SHARED_CODE`, such as `network/session.py`
- **THEN** the checklist names `--qualification`

#### Scenario: Shared test module without a runner mode
- **WHEN** the range changes `tests/test_engine.py` and `tests/test_toolchains.py`
- **THEN** the checklist's host unit command lists only `tests.test_reference_copy`, `tests.test_alignment` and `tests.test_agent_profile`

#### Scenario: Shared test helper changed
- **WHEN** the range changes `tests/fake_podman.py`, and the target's `tests/test_launcher.py` names it
- **THEN** the checklist names `--wrapper`, the mode that runs `tests/test_launcher.py`

#### Scenario: Windows files changed
- **WHEN** the range changes a file under `launcher/windows/`
- **THEN** the checklist names a manual step: `tools/windows-validate.ps1` on a Windows host

#### Scenario: File the map does not cover
- **WHEN** the range changes a shared file that no area of the map covers
- **THEN** the checklist names every wrapper mode the target's runner offers, and the report names the file

#### Scenario: Claude's adoption of sandbox-ref-36
- **WHEN** the checklist is computed for `claude-container` from `sandbox-ref-35` to `sandbox-ref-36`
- **THEN** it names, in order, the host unit tests of `tests.test_reference_copy`, `tests.test_alignment` and `tests.test_agent_profile`, then `--setup-runtime`, `--qualification`, `--wrapper`, the default runtime mode and `--network` in full

### Requirement: Verification checklist after adoption
After a run, the tool SHALL print, ready to run in the target's working session, the commands that "Checklist commands by changed component" defines, and the digest of `tools/test-areas.json`. Host unit tests SHALL run with `SANDBOX_TEST_TMPDIR` on private storage. The tool SHALL also print the follow-up after closure, a validation-record template and a commit message. It SHALL NOT run the suites, commit, merge or push.

#### Scenario: Setup files changed
- **WHEN** the propagated files include `setup/setup.py`
- **THEN** the checklist names the target's `--setup-runtime` mode when the target offers it, and not `--setup`

#### Scenario: Two modes in one runner condition
- **WHEN** the target's `tests/run-runtime.sh` offers `--network` in a `[[ … ]]` condition joined by `||` to another mode, and the propagated files include `network/session.py`
- **THEN** the checklist names the target's `--network` mode

#### Scenario: Host unit tests carry private storage
- **WHEN** the checklist names host unit tests
- **THEN** their printed command sets `SANDBOX_TEST_TMPDIR` to a private directory

#### Scenario: Map digest in the report
- **WHEN** the tool prints its report
- **THEN** it names the SHA-256 of the `tools/test-areas.json` the checklist came from

#### Scenario: No version-control side effects
- **WHEN** an applied run finishes
- **THEN** the target has an uncommitted working tree on `adopt-<new tag>`, and no commit, merge, tag or push was made

### Requirement: Native hosts verify a tag after it is created
A release is the reference tag that the operator picks for the wrappers' next adoption. After a release tag, every mode of the full tier SHALL run without `-k` on WSL and on a native Linux host as follow-up, and the release's section SHALL record each result per host and name the tags it covers. Tags between releases SHALL NOT need their own host runs. A failure caused by shared code SHALL be fixed by a new change under a new tag.

#### Scenario: Host results under the tag's section
- **WHEN** `sandbox-ref-55` is a release after `sandbox-ref-50`
- **THEN** the follow-up runs every mode in full on WSL and on the native Linux host once, its section records both, and the pending host follow-ups of `sandbox-ref-51` to `sandbox-ref-54` resolve to it

#### Scenario: Tag that is not a release
- **WHEN** a tag is created and the operator does not pick it for an adoption
- **THEN** its section records the session's checks and names no host run of its own

#### Scenario: Shared defect found after the tag
- **WHEN** a follow-up run on the native Linux host fails because of shared code
- **THEN** a new reference change fixes it under a new tag, and the wrappers adopt that tag

#### Scenario: Adoption before the host runs
- **WHEN** a wrapper adopts a release whose follow-up runs are still pending
- **THEN** the adoption proceeds, and its record cites the release's pending follow-up

### Requirement: Adoption validation perimeter
The procedure SHALL state that a wrapper validates an adoption in its working session with the checklist's commands, which cover only its own image, profile and tests, and, for its own files changed in the adoption, the mode or cases that run them. Fixture-only shared tests SHALL NOT be rerun: the SHA-256 pin and the reference's record are their evidence. `tools/adoption-run.sh` on WSL or a native Linux host SHALL be follow-up after closure.

#### Scenario: Maintainer reads the verification step
- **WHEN** a maintainer reads the step of `docs/propagation.md` that verifies an adoption
- **THEN** it names the working session, the narrow perimeter with the reference's record as evidence, and the runner as follow-up after closure

#### Scenario: First adoption after the perimeter changed
- **WHEN** a wrapper adopts the first release after this rule
- **THEN** its adoption narrows its own `--wrapper` mode to `tests/test_wrapper.py`, removes `--shared`, and drops the network runtime cases that `docs/launcher-test-map.md` assigns to the reference

#### Scenario: Wrapper test changed in the adoption
- **WHEN** an adoption changes the fixture setup of the wrapper's own `tests/test_network_runtime.py`
- **THEN** the validation runs at least one `--network` case that uses that setup in the session, or records it as unavailable there and lists it in the follow-up, and the record names it
