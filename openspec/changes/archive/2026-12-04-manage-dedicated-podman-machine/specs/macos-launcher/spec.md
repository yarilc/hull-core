# Spec Delta

## ADDED Requirements

### Requirement: Dedicated macOS machine provisioning in setup
During `--container-setup` or `--container-advanced-setup`, the macOS entry SHALL initialize the dedicated rootless machine if absent, persist shared settings in `~/.config/sandboxes/machine.json`, and configure `/Users:/Users`, `/Volumes:/Volumes`, and host CA import before guest setup starts. Basic setup SHALL default to 4 CPUs, 8 GiB memory (capped safely for host RAM), and 100 GiB disk; advanced setup SHALL allow changing resources, extra volumes, and CA import.

#### Scenario: First basic setup initializes the dedicated machine
- **WHEN** the dedicated `sandboxes` machine does not exist and the operator runs `--container-setup` in an interactive terminal
- **THEN** the entry asks whether to import the macOS host CA certificates, initializes the rootless `sandboxes` machine with 4 CPUs, up to 8 GiB memory, 100 GiB disk, `/Users:/Users`, `/Volumes:/Volumes`, and `--import-native-ca` when opted in
- **AND** it saves the machine configuration in `~/.config/sandboxes/machine.json` before starting the machine and running guest setup

#### Scenario: Home directory outside /Users and /Volumes
- **WHEN** the operator's `$HOME` lies outside `/Users` and `/Volumes` during machine initialization
- **THEN** setup also mounts `~/.config/sandboxes` at the same absolute path inside the machine
- **AND** when `$HOME` is already under `/Users`, no overlapping nested mount is added

#### Scenario: Advanced setup updates in-place machine resources
- **WHEN** the operator changes CPU count, memory size, or host CA import in `--container-advanced-setup` and no other sandbox wrapper session is active
- **THEN** the entry applies the updated settings to the stopped dedicated machine, updates `~/.config/sandboxes/machine.json`, starts the machine, and runs guest advanced setup
- **AND** if another sandbox wrapper session is active, the entry stops with an actionable busy message without mutating the machine

#### Scenario: Advanced setup confirms recreation for disk or volume changes
- **WHEN** the operator changes disk size or machine volume mounts in `--container-advanced-setup` on `libkrun`
- **THEN** the entry explains that applying those changes recreates the dedicated machine and removes guest-resident installations and state, and requires explicit confirmation while no other wrapper session is active
- **AND** on confirmation it removes and recreates the machine with the new settings, clears stale `known_hosts` for that machine, and saves `~/.config/sandboxes/machine.json`
- **AND** if the operator declines confirmation, the existing machine and configuration stay unchanged

#### Scenario: Recreating a lost dedicated machine from saved configuration
- **WHEN** `~/.config/sandboxes/machine.json` exists, the dedicated machine was removed, and the operator runs `--container-setup`
- **THEN** the entry recreates the dedicated machine using the saved settings, clears stale `known_hosts` for that machine, and proceeds with guest setup

### Requirement: Shared macOS machine start and stop across sessions
The macOS entry SHALL coordinate dedicated Podman Machine startup and shutdown across all sandbox wrappers using kernel-released per-session host locks. The first active wrapper SHALL start the dedicated machine when stopped, concurrent sessions across any wrapper SHALL share the running machine without restarting it, and the last active wrapper to exit SHALL stop the dedicated machine.

#### Scenario: First wrapper starts a stopped dedicated machine
- **WHEN** the dedicated `sandboxes` machine exists and is stopped and an operator launches any sandbox wrapper
- **THEN** the entry acquires a session lock, starts the dedicated machine, runs the guest session, releases its lock on exit, and stops the machine when no other wrapper lock remains

#### Scenario: Concurrent sessions across wrappers share one running machine
- **WHEN** two sandbox wrapper sessions run concurrently against the dedicated machine and the first session exits
- **THEN** the second session shares the running machine without restarting it
- **AND** the first exit releases its lock and leaves the machine running until the second session exits

#### Scenario: Crashed session does not block shutdown
- **WHEN** a wrapper process terminates abruptly while another wrapper session is active
- **THEN** the operating system releases the crashed process's lock automatically
- **AND** when the remaining wrapper exits, it detects no live session locks and stops the dedicated machine

## MODIFIED Requirements

### Requirement: Local machine selection
The macOS entry SHALL target the shared dedicated `sandboxes` Podman Machine by default, or the local machine explicitly named by `<P>_MACOS_MACHINE`. Setup and session entry SHALL verify rootless Linux `aarch64` operation and SHALL refuse to start or modify any machine when another Podman Machine (such as `podman-machine-default`) is already running. Ordinary launches SHALL NOT initialize or recreate a missing machine, and help SHALL work without Podman or a running machine.

#### Scenario: Explicit machine
- **WHEN** the default Podman connection points elsewhere and the operator selects another local Podman Machine with `<P>_MACOS_MACHINE`
- **THEN** setup and launch stay bound to the selected machine and its non-root user

#### Scenario: Machine is unavailable or ineligible
- **WHEN** an ordinary launch targets a missing or rootful machine or an unsupported host or guest architecture
- **THEN** the entry reports the failed prerequisite (directing a missing machine to `--container-setup`) before changing installation state, preparing images or starting a session
- **AND** it does not create, reconfigure or substitute a machine

#### Scenario: Another Podman Machine is running
- **WHEN** another Podman Machine such as `podman-machine-default` is already running during setup or launch
- **THEN** the entry exits with status 1 naming the conflicting machine and asking the operator to stop it
- **AND** it does not stop or modify the conflicting machine

#### Scenario: Help on a fresh Mac
- **WHEN** the operator invokes help without Podman, a running machine or installed release
- **THEN** the entry describes requirements, the default dedicated `sandboxes` machine and both setup commands without querying, initializing or starting a machine or creating state

### Requirement: Workspace mapping and entry protection
The macOS entry SHALL forward the canonical current project directory through an existing filesystem share at the same absolute path in the guest. The selected workspace scope SHALL apply in the guest, including its parent in worktree mode. Session-writable binds SHALL exclude protected guest assets, macOS launch and machine control files, `~/.config/sandboxes`, and the shared session-lock state directory.

#### Scenario: Shared project and Git worktree
- **WHEN** setup or launch runs from a shared project path containing spaces or Unicode and the required worktree parent is also shared
- **THEN** the guest receives the corresponding directory and the session retains the requested Git worktree access
- **AND** ordinary writes in the project are visible on the Mac and keep caller ownership

#### Scenario: Unsupported or ambiguous workspace
- **WHEN** the requested workspace or its worktree parent is outside a mapped share, resolves ambiguously or is read-only
- **THEN** launch fails with workspace guidance before session creation

#### Scenario: Writable mount reaches the entry or control files
- **WHEN** any effective writable bind would expose the host entry, an entry alias or its writable ancestor, machine connection state, `~/.config/sandboxes`, shared session-lock state, or protected guest assets
- **THEN** the entry refuses the launch, including when overlap is reached through a path alias or case-folded spelling

### Requirement: macOS validation instructions
`README.md` (Quick Start) and the linked `docs/macos.md` guide SHALL describe Apple Silicon rootless Podman Machine (`libkrun`) prerequisites, Homebrew installation, wrapper-managed provisioning and automatic start/stop of the dedicated `sandboxes` machine (with default 4 CPUs, 8 GiB memory, 100 GiB disk, `/Users` and `/Volumes` mounts, and `--container-advanced-setup` reconfiguration), conflict handling when `podman-machine-default` is running, preliminary `~/.local/bin` PATH setup in `~/.zshrc`, protected guest installation, the managed Mac command, network modes, and validation checks, stating that mount root directories must deny group write.

#### Scenario: Working session has no Apple Silicon machine
- **WHEN** synthetic launcher tests and Linux or Windows regressions run without the target macOS host
- **THEN** the validation record distinguishes that evidence from pending real terminal, shared filesystem, restricted mode, mirror and nested systemd checks

#### Scenario: Homebrew installation and default machine volumes
- **WHEN** an operator follows the macOS Quick Start in `README.md` or `docs/macos.md`
- **THEN** the instructions recommend installing Podman with `brew update && brew install podman` rather than the desktop/app installer
- **AND** they explain that `--container-setup` initializes and manages the dedicated `sandboxes` machine automatically with `/Users` and `/Volumes` mounted (without editing `~/.config/containers/containers.conf`), plus adding `~/.local/bin` to `~/.zshrc` before running `--container-setup`

#### Scenario: Workspace on an external Mac volume
- **WHEN** an operator prepares a Podman Machine for a checkout or projects on an external volume or custom mount set
- **THEN** `docs/macos.md` explains that `/Users` and `/Volumes` are mounted by default and how `--container-advanced-setup` configures extra machine volumes, CPU, memory, and disk size
- **AND** it distinguishes a read/write share for the operator from group write permissions on the Mac
- **AND** it explains that machine control paths, `~/.config/sandboxes`, and their ancestors are rejected if writable by the group or by others

#### Scenario: Operator reads how to start sessions on the Mac
- **WHEN** an operator reads the macOS Quick Start in `README.md` and `docs/macos.md`
- **THEN** they show sessions started with the managed command from a shared project, automatic machine start/stop across concurrent sessions, stopping `podman-machine-default` if it is running, how to add `~/.local/bin` to `~/.zshrc`, where the installed copy lives, and how to remove the command and copy by hand
