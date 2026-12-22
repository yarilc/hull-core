# Spec Delta

## MODIFIED Requirements

### Requirement: Engine budgets
At launch the private engine SHALL use the effective sandbox CPU limit, the sandbox memory limit minus 2 GiB, and 90% of the task limit rounded down. Memory SHALL have a minimum of 512 MiB, capped at the sandbox memory limit. The task limit SHALL be at least 128. Enforcement, fallback, verification and reporting SHALL follow the agent's rules. Enforced cgroup budgets SHALL bound the engine and its nested containers together.

#### Scenario: Delegated controllers
- **WHEN** the outer rootless Podman uses the systemd cgroup manager and delegates `memory`, `cpu`, and `pids`
- **THEN** the launch applies and verifies the derived limits on the engine container while applying the full selected sandbox limits to the agent container

#### Scenario: Default engine budgets
- **WHEN** a private engine starts with the default sandbox limits and all three controllers are delegated
- **THEN** the engine receives 4 CPUs, 4 GiB, and 921 tasks
- **AND** these limits cover all its nested containers together

#### Scenario: Larger sandbox budgets
- **WHEN** the effective sandbox limits are 8 CPUs, 12 GiB, and 2048 tasks, and all three controllers are delegated
- **THEN** the engine receives 8 CPUs, 10 GiB, and 1843 tasks

#### Scenario: Engine CPU budget equals the agent's
- **WHEN** a private engine starts with a sandbox CPU limit of 3 CPUs and the `cpu` controller is delegated
- **THEN** the agent container and the engine container each receive 3 CPUs
- **AND** neither container is given a CPU weight other than the outer Podman's default, so the two share the CPU equally when both are busy

#### Scenario: Minimum budgets warn
- **WHEN** a private engine starts with 2.5 CPUs, 2 GiB, and 100 tasks configured for the sandbox
- **THEN** the selected engine budgets are 2.5 CPUs, 512 MiB, and 128 tasks
- **AND** launch emits a `WARNING` for each adjustment that names the engine resource, the sandbox limit, the result of the formula, and the selected engine budget
- **AND** launch emits no CPU budget adjustment warning

#### Scenario: CPU and memory minima respect smaller sandbox limits
- **WHEN** the effective sandbox limits are 0.5 CPU and 256 MiB
- **THEN** the selected engine CPU and memory budgets are 0.5 CPU and 256 MiB respectively
- **AND** the launcher warns about the memory adjustment only

#### Scenario: Result equal to a minimum
- **WHEN** the result of a formula already equals that resource's minimum
- **THEN** the launcher issues no adjustment warning for that resource

#### Scenario: Cgroupfs engine
- **WHEN** the outer rootless Podman uses the cgroupfs cgroup manager
- **THEN** the launcher announces the engine's unenforced budgets with the same reasons as the agent's
- **AND** it applies and verifies the derived engine task budget through the engine's startup rlimit where the fallback is supported

#### Scenario: Derived limits fail verification
- **WHEN** the engine container omits or changes a required budget, applies a budget required to be absent, or its PID 1 process limit differs from the derived value on the fallback path
- **THEN** the launcher reports an engine budget mismatch and stops before starting the agent

## ADDED Requirements

### Requirement: Prompt cleanup of finished exec sessions
The engine SHALL clean up an exec session started through its API 15 seconds after the exec process ends, instead of after Podman's default of 300 seconds. The engine processes that wait for this cleanup SHALL then exit and release their tasks. Until the cleanup, a client SHALL be able to read the session's exit status. The container-tests section of `docs/toolchains.md` SHALL state the delay and the engine tasks each exec holds until then.

#### Scenario: Exit status reaches the client
- **WHEN** a session runs `podman exec` against its engine for a command in a nested container that exits with status 3
- **THEN** the `podman exec` command exits with status 3

#### Scenario: Exec processes leave the engine
- **WHEN** a session runs 40 `podman exec` commands in a nested container, and each of them ends
- **THEN** within 30 seconds of the last one, the engine holds no more `conmon` processes than before the first one

#### Scenario: Delay configured in the engine image
- **WHEN** the engine image's `containers.conf` is read
- **THEN** its `[engine]` table sets `exit_command_delay = 15`

#### Scenario: Exec cleanup documented
- **WHEN** an operator reads the container-tests section of `docs/toolchains.md`
- **THEN** it states that the engine cleans up a finished exec session after 15 seconds, and that each exec holds two engine tasks until then
