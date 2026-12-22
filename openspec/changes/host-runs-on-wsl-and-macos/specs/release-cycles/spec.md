## MODIFIED Requirements

### Requirement: Host runs follow the release tags
After the `vX.Y.Z` tags, `tools/release-run.sh` SHALL run at the release's reference tag on the two release hosts, WSL and the macOS Podman Machine, as follow-up. `tools/adoption-run.sh` SHALL run for each wrapper from the previous release's reference tag, on either host. The release record SHALL list each run as pending, then its result. A defect they find SHALL be fixed in the continuous cycle, and SHALL ship in a patch release when the user asks.

#### Scenario: Host runs pass
- **WHEN** the release runs pass on WSL and on the macOS Podman Machine
- **THEN** the release record holds their summaries, and the pending host follow-ups of the tags since the previous release resolve to it

#### Scenario: Host run finds a defect
- **WHEN** a host run fails because of shared code after `v1.2.0` is published
- **THEN** a planned change or a maintenance update fixes it under a new `hull-ref` tag, the wrappers adopt it, and `v1.2.1` ships it when the user asks

#### Scenario: No release run on the native Linux host
- **WHEN** `v1.3.0` is published
- **THEN** its record lists a pending release run for WSL and one for the macOS Podman Machine, and none for the native Linux host
- **AND** the native Linux host keeps its documentation and its support

#### Scenario: Adoption run on the Mac
- **WHEN** `hull-amber`'s adoption run for the release runs on the macOS Podman Machine
- **THEN** the release record names that host with the run's result

## ADDED Requirements

### Requirement: Host runs on the macOS Podman Machine
On the macOS Podman Machine, `tools/release-run.sh` and `tools/adoption-run.sh` SHALL run inside the `hull` machine, from clones kept on the Mac in a directory that the machine shares. The procedure in `docs/propagation.md` SHALL copy each run's archive to the Mac before the record cites it, because anything inside the machine may be deleted at any time.

#### Scenario: Machine recreated after a run
- **WHEN** the operator recreates the `hull` machine after a release run there
- **THEN** the clones and the archive that the record cites are still on the Mac

#### Scenario: Procedure for the Mac
- **WHEN** a maintainer reads the release host runs in `docs/propagation.md`
- **THEN** it names the clone location, the command that runs inside the machine, the samples to pull for `arm64` and the copy of the archive to the Mac

### Requirement: Test harness runs on both release hosts
The unit tests and runner modes of `hull-core` and of each wrapper SHALL make no architecture or SELinux assumption that fails on a release host. Default test images and fixtures SHALL follow the host's architecture, with admitted pins. `tests/run-runtime.sh` SHALL pass on the `HULL_TEST_*_SAMPLE` overrides that the tests read. No container SHALL run without SELinux labels, except the runner container of `tests/run-runtime.sh`, which holds the engine socket.

#### Scenario: Default samples on aarch64
- **WHEN** `hull-core`'s `SessionEngineTests` run on the macOS Podman Machine without sample overrides
- **THEN** the engine sample is the `arm64` Alpine child, and the systemd sample builds from the `arm64` Rocky Linux 9 UBI Init child
- **AND** a wrapper's `SessionEngineTests` use the same `arm64` Alpine child

#### Scenario: Guard fixture on aarch64
- **WHEN** `test_production_filter_and_landlock_on_real_rootless_kernel` runs on `aarch64`
- **THEN** the fixture checks the guard with the `aarch64` syscall numbers
- **AND** its output reports the i386 compatibility step as not applicable

#### Scenario: Runner under SELinux
- **WHEN** `bash tests/run-runtime.sh --wrapper` runs on an engine that reports SELinux enabled
- **THEN** the runner container runs with `label=disable` and reaches the engine socket
- **AND** every container that the tests start keeps its SELinux labels

#### Scenario: Engine without SELinux
- **WHEN** `bash tests/run-runtime.sh` runs on an engine that reports SELinux disabled
- **THEN** the runner container gets no `label` option

#### Scenario: Sample override
- **WHEN** the operator sets `HULL_TEST_SYSTEMD_SAMPLE` and runs `bash tests/run-runtime.sh`
- **THEN** the tests in the runner container use that image

#### Scenario: Report that is not reusable
- **WHEN** `bash tests/run-runtime.sh --setup-runtime` runs where qualification reports are not reusable
- **THEN** the test checks that the first release's report keeps its identity, fingerprint and checks, and accepts a new measurement time

#### Scenario: Fake engine on aarch64
- **WHEN** `tests/test_setup.py` or `tests/test_session.py` runs on `aarch64`
- **THEN** the fake engine reports `arm64`, the restricted-platform rules accept it, and the expected guard filter is `native-aarch64-v1`
