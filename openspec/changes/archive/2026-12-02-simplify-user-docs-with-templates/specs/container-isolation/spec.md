# Spec Delta

## MODIFIED Requirements

### Requirement: Evidence-based isolation documentation
Documentation SHALL distinguish internal sandboxing, filesystem isolation, network egress enforcement, and socket authority. A validation record SHALL identify environment and versions and label checks as passed, failed, or unavailable. A sandboxed tool operation and its expected output SHALL be verified before claiming internal sandbox compatibility; executable availability or exit status alone SHALL NOT establish it.

#### Scenario: Synthetic runtime checks
- **WHEN** automated boundary checks run
- **THEN** they use synthetic state without real credentials and check external sentinels, ownership, state persistence, and temporary storage

#### Scenario: Sandbox operation unavailable or unsuccessful
- **WHEN** an internal sandbox check cannot run or fails to produce the expected result
- **THEN** the validation record reports unavailable or failed rather than passed, even if `bwrap` probes succeed or the command exits zero

#### Scenario: User reviews access boundaries
- **WHEN** the user reads `README.md` and the linked `docs/security.md` guide
- **THEN** they explain shared-state write access, parent/worktree expansion, and absence of host Podman socket access, and identify offline enforcement, explicit unrestricted networking, and why the reference offers no provider mode

### Requirement: Resource budgets are verified, not assumed
Before starting the application, each launch SHALL inspect the created agent container and require each cgroup-enforced budget to equal its selected value and each budget whose controller is not delegated to have no cgroup limit. Setup smoke and restricted qualification SHALL verify the effective cgroup v2 limits inside the agent container in the same way. A mismatch SHALL stop startup or setup with an actionable diagnostic, without a retry using weaker limits.

#### Scenario: Engine ignores a budget
- **WHEN** the created container reports no limit or a different limit for a budget whose controller the engine delegates
- **THEN** the wrapper removes only its own container and exits non-zero before the application starts
- **AND** the diagnostic names rootless cgroup v2 controller delegation

#### Scenario: Effective limits are measured
- **WHEN** setup smoke or the restricted qualification probe runs inside the agent container
- **THEN** it reads the container's cgroup v2 `memory.max`, `pids.max` and `cpu.max` for every cgroup-enforced budget and requires them to match the selected budgets
- **AND** for every budget whose controller is not delegated it requires the controller interface to be absent or unlimited

#### Scenario: Budgets do not bound persistent storage
- **WHEN** the operator reads `docs/security.md` (linked from `README.md`) or wrapper help
- **THEN** it states that the budgets and tmpfs sizes do not limit workspace or state storage growth
