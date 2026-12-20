# Spec Delta

## ADDED Requirements

### Requirement: Checklist runs the target's own unit modules for changed shared files
The checklist's host unit command SHALL also name each unit module that `tools/test-areas.json` names for a changed file, when the target has that module, the module is not in the release's shared inventory, and no mode of the map runs it. These modules follow the three that read the target's profile, in the map's order, each named once.

#### Scenario: Shared recipe checked by the target's own test
- **WHEN** the range changes `network/guard-build.Containerfile`, and the target has its own `tests/test_image_pins.py`
- **THEN** the checklist's host unit command lists `tests.test_image_pins` after `tests.test_reference_copy`, `tests.test_alignment` and `tests.test_agent_profile`

#### Scenario: Shared module named by the map
- **WHEN** the range changes `network/guard-build.Containerfile`, whose area also names the shared `test_guard` and `test_setup`
- **THEN** the host unit command lists neither `tests.test_guard` nor `tests.test_setup`

#### Scenario: Own module that a mode runs
- **WHEN** the range changes `launcher/core.sh`, whose area names `test_wrapper`, and the map runs `test_wrapper` through `--wrapper`
- **THEN** the host unit command does not list `tests.test_wrapper`, and the checklist names `--wrapper`

#### Scenario: Target without the module
- **WHEN** the range changes `network/Containerfile`, and the target has no `tests/test_image_pins.py`
- **THEN** the host unit command lists only `tests.test_reference_copy`, `tests.test_alignment` and `tests.test_agent_profile`

## MODIFIED Requirements

### Requirement: Checklist commands for each changed component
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

#### Scenario: Claude's adoption of hull-ref-36
- **WHEN** the checklist is computed for `hull-amber` from `hull-ref-35` to `hull-ref-36`
- **THEN** it names, in order, the host unit tests of `tests.test_reference_copy`, `tests.test_alignment`, `tests.test_agent_profile`, `tests.test_image_pins` and `tests.test_setup_wrapper`, then `--setup-runtime`, `--qualification`, `--wrapper`, the default runtime mode and `--network` in full
