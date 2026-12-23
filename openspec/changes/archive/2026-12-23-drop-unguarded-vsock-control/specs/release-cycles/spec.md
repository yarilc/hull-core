## MODIFIED Requirements

### Requirement: Test harness runs on both release hosts
The unit tests and runner modes of `hull-core` and of each wrapper SHALL make no architecture, SELinux or seccomp profile assumption that fails on a release host. Default test images and fixtures SHALL follow the host's architecture, with admitted pins. `tests/run-runtime.sh` SHALL pass on the `HULL_TEST_*_SAMPLE` overrides that the tests read. No container SHALL run without SELinux labels, except the runner container of `tests/run-runtime.sh`, which holds the engine socket.

#### Scenario: Default samples on aarch64
- **WHEN** `hull-core`'s `SessionEngineTests` run on the macOS Podman Machine without sample overrides
- **THEN** the engine sample is the `arm64` Alpine child, and the systemd sample builds from the `arm64` Rocky Linux 9 UBI Init child
- **AND** a wrapper's `SessionEngineTests` use the same `arm64` Alpine child

#### Scenario: Guard fixture on aarch64
- **WHEN** `test_production_filter_and_landlock_on_real_rootless_kernel` runs on `aarch64`
- **THEN** the fixture checks the guard with the `aarch64` syscall numbers
- **AND** its output reports the i386 compatibility step as not applicable

#### Scenario: Engine profile that denies AF_VSOCK
- **WHEN** `test_existing_late_sockets_and_aliases_across_bind_roots` runs on an engine whose seccomp profile denies `AF_VSOCK` sockets
- **THEN** its unguarded control passes with its three `AF_UNIX` sends and creates no `AF_VSOCK` socket
- **AND** the test then runs its guarded half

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
