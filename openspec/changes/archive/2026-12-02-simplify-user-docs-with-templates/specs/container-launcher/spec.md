# Spec Delta

## MODIFIED Requirements

### Requirement: First-user setup and migration guidance
`README.md`, wrapper help, and linked platform guides (`docs/linux.md`, `docs/macos.md`, `docs/windows.md`) SHALL identify `--container-setup` (or `--container-install` on Windows) as the first step, explain adding `~/.local/bin` to `PATH` and using the managed command, state that `offline` is the default mode without `provider` in the reference, and document explicit `unrestricted` direct checkout invocations.

#### Scenario: User follows first-run guidance
- **WHEN** a new user reads wrapper help or `README.md`
- **THEN** concise Quick Start instructions show how to prepare `PATH`, run setup, and start sessions with the managed command
- **AND** explain that an offline session has no external network and no unrestricted fallback is automatic

#### Scenario: Operator migrates an existing direct invocation
- **WHEN** an operator reads the direct-invocation guidance in `docs/linux.md` (linked from `README.md`)
- **THEN** it gives explicit `unrestricted` examples, including separately authorized maintenance, and states that a direct offline invocation needs a protected installation
- **AND** it does not imply that mode selection proves restricted readiness

### Requirement: Hardening controls are documented
Wrapper help and `docs/security.md` (linked from `README.md`) SHALL document:
- the budget variables, their defaults and accepted formats;
- the process rlimit fallback, its per-session scope, the condition under which it applies, and that memory and CPU have no fallback;
- the lifetime variable;
- the unsafe-workspace override and the refused directories;
- that capabilities are dropped in every mode.

Help SHALL remain side effect free.

#### Scenario: Operator reads wrapper help
- **WHEN** the operator runs `--container-help`
- **THEN** the output lists `SANDBOX_CONTAINER_MEMORY_LIMIT`, `SANDBOX_CONTAINER_CPU_LIMIT`, `SANDBOX_CONTAINER_PIDS_LIMIT`, `SANDBOX_CONTAINER_RUN_TIMEOUT` and `SANDBOX_CONTAINER_ALLOW_UNSAFE_WORKSPACE` with their defaults
- **AND** no engine query or state creation occurs

#### Scenario: Operator reads about the process rlimit fallback
- **WHEN** the operator reads `docs/security.md` or wrapper help
- **THEN** it states that, without the `pids` controller, the process budget is enforced through the process rlimit per session when the host counts it per container
- **AND** it states that the usable process count is slightly below the budget because of container startup tasks

### Requirement: Leftover delegation opt-in is refused
An exact `SANDBOX_CONTAINER_PODMAN=1` in the launch environment SHALL stop every session launch and build-only operation, in every network mode, before any engine query or image operation. The diagnostic SHALL state that host Podman delegation was removed. It SHALL direct the operator to add needed images as toolchains and to unset the variable. Other values of the variable, and the former socket override, SHALL be ignored.

#### Scenario: Unrestricted launch with the old opt-in
- **WHEN** an operator starts an unrestricted session with `SANDBOX_CONTAINER_PODMAN=1`
- **THEN** the wrapper exits nonzero before querying an engine, names the variable, and points to image toolchains and `docs/toolchains.md`

#### Scenario: Other values
- **WHEN** `SANDBOX_CONTAINER_PODMAN` is empty or `0`, or `SANDBOX_CONTAINER_PODMAN_SOCKET` is set
- **THEN** the launch proceeds as if the variables were unset, and no Podman socket is mounted

#### Scenario: Help and toolchain commands
- **WHEN** `--container-help` or `--container-toolchain list` runs with `SANDBOX_CONTAINER_PODMAN=1`
- **THEN** the command succeeds unchanged
