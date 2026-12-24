# Spec Delta

## ADDED Requirements

### Requirement: Shared common runtime cases

The runtime cases of shared launcher, setup and storage behavior SHALL be one shared set, `CommonRuntimeTests`, that every product's `tests/test_runtime.py` imports, so that its default runner mode runs them against the product's own image. The cases SHALL take the entry script, the variable names, the image and every expected path from the checkout's real profile. A product's own `RuntimeTests` SHALL hold only cases of its own image or agent.

#### Scenario: Same cases in every product

- **WHEN** `bash tests/run-runtime.sh -k CommonRuntimeTests` runs in `hull-amber`
- **THEN** the shared cases run through `hull-amber.sh`, with the `HULL_AMBER_` variables and the `localhost/hull-amber` image
- **AND** the same command in `hull-core` runs the same cases through `hull-core.sh`

#### Scenario: Temporary storage follows the profile

- **WHEN** the shared temporary storage case runs in `hull-slate`, whose profile sets `native.exec_tmp`
- **THEN** it expects an executable `/tmp`, and in `hull-core` the same case expects a `noexec` `/tmp`

#### Scenario: Profile without the value a case needs

- **WHEN** a shared case checks the profile's guest cache and scratch directories, and the profile declares none
- **THEN** the case is skipped with a reason that names the missing profile value

#### Scenario: Harness settings are neutral

- **WHEN** the shared cases choose their state root and workspace root
- **THEN** they read only `HULL_RUNTIME_TESTS`, `HULL_TEST_STATE_ROOT`, `CONTAINER_HOST`, `XDG_RUNTIME_DIR` and the variables that the checkout's profile names

#### Scenario: Reference image cases stay in the reference

- **WHEN** the default runner mode runs in `hull-core`
- **THEN** its own `RuntimeTests` check the build context, the image smoke script and the Bash entrypoint, and the shared cases name no agent command

#### Scenario: Product defines its own common class

- **WHEN** a product's `tests/test_runtime.py` defines a class named `CommonRuntimeTests`, or does not import the shared one
- **THEN** the alignment checkout check fails and names `tests/test_runtime.py`

### Requirement: Plan names the common runtime case migration

The adoption plan SHALL print a `migration:` line while the target's `tests/test_runtime.py` does not import the shared `CommonRuntimeTests` or defines its own. The line SHALL name the file, the import, and the adoption section that lists the cases to remove and the cases to keep.

#### Scenario: Wrapper without the shared runtime cases

- **WHEN** the plan runs for `hull-jade`, whose `tests/test_runtime.py` does not import `CommonRuntimeTests`
- **THEN** it prints a `migration:` line that names `tests/test_runtime.py` and the import

#### Scenario: Wrapper with its own common class

- **WHEN** the target's `tests/test_runtime.py` imports `CommonRuntimeTests` and also defines a class of that name
- **THEN** the plan prints the same `migration:` line

#### Scenario: Migrated wrapper

- **WHEN** the target's `tests/test_runtime.py` imports `CommonRuntimeTests` at module level and defines none
- **THEN** the plan prints no common runtime case migration line

#### Scenario: Plan and checkout check agree

- **WHEN** the plan and the alignment checkout check read the same `tests/test_runtime.py`
- **THEN** the plan prints the migration line exactly when the check reports a problem

## MODIFIED Requirements

### Requirement: Shared mechanics tests use a fixed fixture profile

The shared test set SHALL include an agent-neutral fixture profile and policy with at least two authentication methods on synthetic `.test` hosts, an approval-bypass variable and an agent-variable prefix. Shared tests that exercise the shared modules SHALL use that fixture, never the checkout's profile. Tests that launch the checkout's wrapper SHALL be per-agent, except the qualification gate, the session engine runtime cases and the common runtime cases, which SHALL use the real profile.

#### Scenario: Provider mechanics in the reference

- **WHEN** the shared suite runs in `hull-core`, whose own profile declares no authentication method
- **THEN** provider policy, proxy and setup tests still run against the fixture profile and pass

#### Scenario: Same result in every wrapper

- **WHEN** an adopting wrapper runs the shared mechanics tests
- **THEN** the module-level tests read no value from that wrapper's profile

#### Scenario: Tests that launch the wrapper

- **WHEN** a test runs the checkout's wrapper for setup entry, questionnaire or managed-launch admission
- **THEN** it lives in the per-agent `tests/test_setup_wrapper.py`, outside the shared set, because wrappers differ in mode admission

#### Scenario: Qualification gate through the wrapper

- **WHEN** the shared qualification runtime tests run `--hull-qualify` through the checkout's wrapper
- **THEN** they use the real profile and wrapper, because the gate behaves the same in every wrapper

#### Scenario: Session engine cases through the wrapper

- **WHEN** the shared session engine runtime cases run `--hull-shell` through the checkout's wrapper
- **THEN** they use the real profile, wrapper and images, because the engine behaves the same in every product

#### Scenario: Common runtime cases through the wrapper

- **WHEN** the shared common runtime cases run `--hull-shell` through the checkout's wrapper
- **THEN** they use the real profile, wrapper and image, because the launcher, setup and storage behave the same in every product

#### Scenario: Production code never loads the fixture

- **WHEN** a launcher, setup or qualification command runs outside the test suites
- **THEN** it loads only the checkout's or installation's own `agent/profile.json`; no variable or argument selects the fixture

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

- **WHEN** the range changes `setup/engine.py` or a file under `launcher/engine/`, and the target's `tests/test_runtime.py` imports the shared `SessionEngineTests` or defines its own, and its `tests/test_network_runtime.py` defines `test_offline_session_engine_has_no_external_path`
- **THEN** the checklist names `bash tests/run-runtime.sh -k SessionEngineTests` and `bash tests/run-runtime.sh --network -k test_offline_session_engine_has_no_external_path`, unless it names the full mode

#### Scenario: Engine inputs changed in a target without the engine cases

- **WHEN** the range changes `launcher/engine/Containerfile`, and the target's tests neither import nor define those cases
- **THEN** the checklist names the full default runtime mode and the full `--network` mode

#### Scenario: Shared engine cases changed

- **WHEN** the range changes `tests/engine_runtime_cases.py`, and the target's `tests/test_runtime.py` imports it
- **THEN** the checklist names the full default runtime mode, the mode that runs `tests/test_runtime.py`

#### Scenario: Shared common runtime cases changed

- **WHEN** the range changes `tests/common_runtime_cases.py`, and the target's `tests/test_runtime.py` imports it
- **THEN** the checklist names the full default runtime mode, the mode that runs `tests/test_runtime.py`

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

### Requirement: Runtime case map

`docs/launcher-test-map.md` SHALL classify every case of the `RuntimeTests` classes in the reference's and the six wrappers' `tests/test_runtime.py`, as measured before the move to the shared runtime cases. Each row SHALL list the repositories that hold the case, give its class (`shared`, `shared (profile)`, `image` or `agent`), its outcome and the shared case that runs the same behavior, if one does. The section SHALL name the commit at which each repository was measured.

#### Scenario: Shared behavior under several names

- **WHEN** two wrappers test the same shared launcher behavior under different case names
- **THEN** each name has its own row, and both rows name the same reference case

#### Scenario: Expectations from the profile

- **WHEN** a case tests shared behavior whose expected paths come from profile values, such as the shared directories or the storage classes
- **THEN** its row classes it `shared (profile)`

#### Scenario: Case of the wrapper's own image

- **WHEN** a case checks a package, the entrypoint or the build context of the repository's own image
- **THEN** its row classes it `image`

#### Scenario: Agent case

- **WHEN** a case runs the agent's CLI, its authentication or its own state
- **THEN** its row classes it `agent`

#### Scenario: Wrapper case that moves

- **WHEN** a wrapper case tests shared behavior that a `CommonRuntimeTests` case runs
- **THEN** its row gives the outcome `dropped` and names that case, and an assertion the shared case lacked is listed as folded in

#### Scenario: Wrapper case that stays

- **WHEN** a wrapper case checks the wrapper's own image or agent
- **THEN** its row gives the outcome `kept`, and the adoption keeps the case in the wrapper's `RuntimeTests`
