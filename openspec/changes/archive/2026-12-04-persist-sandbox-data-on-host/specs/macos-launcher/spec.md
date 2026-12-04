## ADDED Requirements

### Requirement: Host sandbox data directory handoff on macOS
The macOS entry SHALL verify that `~/.config/sandboxes` is caller-owned, non-symlink, and private (`0700` when present) and SHALL forward it to the guest for setup and ordinary launches. The guest launcher SHALL verify that the forwarded path resolves on a writable `virtiofs` share and SHALL admit wrapper state mounts strictly inside that root's wrapper or shared subtrees while enforcing POSIX `0700`.

#### Scenario: Host sandbox root forwarded and verified on virtiofs
- **WHEN** the macOS entry runs `--container-setup`, `--container-advanced-setup`, or an ordinary launch
- **THEN** it verifies `~/.config/sandboxes` on the Mac and forwards its absolute path to the guest in the private launch payload
- **AND** the guest launcher verifies the path resides on a writable `virtiofs` share before admitting host-backed wrapper state mounts

#### Scenario: Unsafe host sandbox root permissions refused on macOS
- **WHEN** `~/.config/sandboxes` on the Mac is a symlink, belongs to another user, or grants group/other permissions
- **THEN** the macOS entry stops before contacting the guest with a path-specific error and does not modify existing permissions

#### Scenario: Cross-wrapper or control path overlap under ~/.config/sandboxes refused
- **WHEN** a macOS launch or setup attempts to mount `~/.config/sandboxes`, `~/.config/sandboxes/machine.json`, `shared/mirrors/`, `shared/toolchains/`, `preferences.json`, or another wrapper's directory as writable state
- **THEN** the guest launcher refuses the launch before container creation

## MODIFIED Requirements

### Requirement: Protected managed installation in the guest
The macOS entry SHALL run both setup commands and every subsequent managed launch as the guest's non-root user. The active release, managed guest `setup.json`, egress control assets, container images, and extracted toolchain binaries/OCI store SHALL reside on protected native guest storage, while wrapper persistent state (`<wrapper>/config`, `<wrapper>/state`), portable `preferences.json`, shared directories (`shared/<relative>`), mirror profiles (`shared/mirrors/`), and saved toolchain recipes (`shared/toolchains/`) SHALL default to host `~/.config/sandboxes/` over the verified `virtiofs` share. The Linux launcher SHALL operate on the guest-local verified Podman engine. Setup guidance that the Linux launcher gives for a launch from the macOS entry SHALL name the macOS entry's setup, not a path inside the guest.

#### Scenario: First setup and ordinary launch
- **WHEN** an eligible machine has no managed release and the operator runs `--container-setup` from the reference checkout
- **THEN** the entry reaches guided setup, the accepted release is installed in native guest storage, and wrapper configuration/state defaults to `~/.config/sandboxes/<wrapper>/config`
- **AND** ordinary invocation uses that release from other projects and reports setup guidance if the release is missing

#### Scenario: Machine recreation preserves host sandbox data
- **WHEN** the dedicated `sandboxes` Podman Machine is removed and recreated by rerunning `--container-setup` on the Mac
- **THEN** wrapper configuration/state under `~/.config/sandboxes/<wrapper>/`, shared directories, mirror profiles under `~/.config/sandboxes/shared/mirrors/`, portable `preferences.json`, and saved toolchain recipes under `~/.config/sandboxes/shared/toolchains/` remain intact on the Mac
- **AND** setup seeds defaults from `preferences.json` and offers to restore missing saved toolchains

#### Scenario: Advanced setup from a checkout
- **WHEN** the operator invokes `--container-advanced-setup` alone in an interactive terminal
- **THEN** the selected guest runs the advanced questionnaire using the same staged setup inputs as basic setup
- **AND** the prompts distinguish guest paths from Mac paths

#### Scenario: Setup option combined with another argument
- **WHEN** either setup option is combined with another setup or session argument without a help request
- **THEN** the entry rejects the invocation before contacting the machine

#### Scenario: Interrupted update or declined setup
- **WHEN** a refresh fails, is cancelled or is declined before activation
- **THEN** a previously working release stays selectable and the launcher reports the result

#### Scenario: Guest service unavailable
- **WHEN** the saved restricted mode cannot use a verified guest-local rootless Unix service
- **THEN** ordinary launch fails with setup guidance and starts no session
- **AND** no host Podman socket or forwarded engine endpoint reaches the session

#### Scenario: Setup guidance names the macOS entry
- **WHEN** a launch from the macOS entry stops with setup guidance, for example because a restricted mode has no protected installation or a state directory has no container label on an SELinux guest
- **THEN** the guidance names the wrapper's `--container-setup` from its checkout on the Mac
- **AND** it names neither the release path in the guest nor the guest's managed launcher
- **AND** a label refusal says to run its `chcon` command inside the machine

### Requirement: Workspace mapping and entry protection
The macOS entry SHALL forward the canonical current project directory through an existing filesystem share at the same absolute path in the guest. The selected workspace scope SHALL apply in the guest, including its parent in worktree mode. Workspace binds SHALL exclude protected guest assets, macOS launch and machine control files, `~/.config/sandboxes`, and the shared session-lock state directory. Wrapper state binds under `~/.config/sandboxes` SHALL be restricted to that wrapper's own state subdirectories and declared shared directories, excluding `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, and sibling wrapper directories.

#### Scenario: Shared project and Git worktree
- **WHEN** setup or launch runs from a shared project path containing spaces or Unicode and the required worktree parent is also shared
- **THEN** the guest receives the corresponding directory and the session retains the requested Git worktree access
- **AND** ordinary writes in the project are visible on the Mac and keep caller ownership

#### Scenario: Unsupported or ambiguous workspace
- **WHEN** the requested workspace or its worktree parent is outside a mapped share, resolves ambiguously or is read-only
- **THEN** launch fails with workspace guidance before session creation

#### Scenario: Writable mount reaches the entry or control files
- **WHEN** any workspace bind would expose the host entry, an entry alias or its writable ancestor, machine connection state, `~/.config/sandboxes`, shared session-lock state, or protected guest assets, or when a state bind would expose `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, or another wrapper's directory
- **THEN** the entry or guest launcher refuses the launch, including when overlap is reached through a path alias or case-folded spelling

### Requirement: macOS validation instructions
`README.md` (Quick Start) and the linked `docs/macos.md` guide SHALL describe Apple Silicon rootless Podman Machine (`libkrun`) prerequisites, Homebrew installation, wrapper-managed provisioning and automatic start/stop of the dedicated `sandboxes` machine (with default 4 CPUs, 8 GiB memory, 100 GiB disk, `/Users` and `/Volumes` mounts, and `--container-advanced-setup` reconfiguration), conflict handling when `podman-machine-default` is running, preliminary `~/.local/bin` PATH setup in `~/.zshrc`, protected guest installation, the `~/.config/sandboxes/` host persistence layout and machine recovery workflow (including `--container-toolchain restore`), the managed Mac command, network modes, and validation checks, stating that mount root directories must deny group write.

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
- **THEN** they show sessions started with the managed command from a shared project, automatic machine start/stop across concurrent sessions, stopping `podman-machine-default` if it is running, how to add `~/.local/bin` to `~/.zshrc`, where the installed copy and `~/.config/sandboxes/` host data live, and how to remove the command and copy by hand

#### Scenario: Operator reads host persistence and machine recovery guidance
- **WHEN** an operator reads `docs/macos.md`
- **THEN** it documents the `~/.config/sandboxes/` layout (per-wrapper `config/`, `state/`, `preferences.json`, and `shared/` mirrors, toolchains, and shared directories), what stays inside the guest machine, and how recreating the dedicated machine preserves host data and restores toolchains via `--container-toolchain restore` or the post-setup prompt
