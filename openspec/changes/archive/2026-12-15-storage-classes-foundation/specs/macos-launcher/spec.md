# macos-launcher Spec Delta

## MODIFIED Requirements

### Requirement: Protected managed installation in the guest
The macOS entry SHALL run setup and launches as the guest's non-root user on the guest-local Podman engine. Releases, guest `setup.json`, egress assets, images, toolchain store, guest cache (`~/.cache/hull/projects/`), and guest scratch (`~/.local/state/hull/scratch/`) SHALL stay on native guest storage. Wrapper state, `preferences.json`, shared dirs, mirrors, ACLs, recipes, and optional read-only `.agents` SHALL default to host `~/.config/hull/`. Setup guidance SHALL name the Mac entry.

#### Scenario: First setup and ordinary launch
- **WHEN** an eligible machine has no managed release and the operator runs `--hull-setup` from the reference checkout
- **THEN** the entry reaches guided setup, the accepted release is installed in native guest storage, and wrapper configuration/state defaults to `~/.config/hull/<wrapper>/config`
- **AND** ordinary invocation uses that release from other projects and reports setup guidance if the release is missing

#### Scenario: Machine recreation preserves host sandbox data
- **WHEN** the dedicated `hull` Podman Machine is removed and recreated by rerunning `--hull-setup` on the Mac
- **THEN** wrapper configuration/state under `~/.config/hull/<wrapper>/`, shared directories, mirror profiles under `~/.config/hull/shared/mirrors/`, project ACLs under `~/.config/hull/shared/acl/`, optional global skills under `~/.config/hull/shared/.agents`, portable `preferences.json`, and saved toolchain recipes under `~/.config/hull/shared/toolchains/` remain intact on the Mac
- **AND** guest project caches and scratch directories are recreated clean inside the new machine
- **AND** setup seeds defaults from `preferences.json` and offers to restore missing saved toolchains

#### Scenario: Advanced setup from a checkout
- **WHEN** the operator invokes `--hull-advanced-setup` alone in an interactive terminal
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
- **THEN** the guidance names the wrapper's `--hull-setup` from its checkout on the Mac
- **AND** it names neither the release path in the guest nor the guest's managed launcher
- **AND** a label refusal says to run its `chcon` command inside the machine

### Requirement: Workspace mapping and entry protection
The macOS entry SHALL map the canonical project at the same absolute guest path (honoring worktree scope) while excluding protected guest assets, launch/machine control files, `~/.config/hull`, and session locks from workspace binds. Writable state binds under `~/.config/hull` SHALL exclude `machine.json`, `preferences.json`, `shared/{mirrors,toolchains,acl,.agents}`, and siblings. Share-probe files SHALL be removed before session start.

#### Scenario: Shared project and Git worktree
- **WHEN** setup or launch runs from a shared project path containing spaces or Unicode and the required worktree parent is also shared
- **THEN** the guest receives the corresponding directory and the session retains the requested Git worktree access
- **AND** ordinary writes in the project are visible on the Mac and keep caller ownership

#### Scenario: Unsupported or ambiguous workspace
- **WHEN** the requested workspace or its worktree parent is outside a mapped share, resolves ambiguously or is read-only
- **THEN** launch fails with workspace guidance before session creation

#### Scenario: Writable mount reaches the entry or control files
- **WHEN** any workspace bind would expose the host entry, an entry alias or its writable ancestor, machine connection state, `~/.config/hull`, shared session-lock state, or protected guest assets, or when a writable state bind would expose `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, `shared/acl/`, `shared/.agents`, or another wrapper's directory
- **THEN** the entry or guest launcher refuses the launch, including when overlap is reached through a path alias or case-folded spelling

#### Scenario: Share probe removed before agent starts
- **WHEN** the macOS entry verifies a workspace share using a `.hull-macos-share-<token>` probe file
- **THEN** the guest removes the probe file immediately after verifying the mount, before launching the agent container
- **AND** the running session does not see an active `.hull-macos-share-*` file in the workspace root

### Requirement: Host data directory handoff on macOS
The macOS entry SHALL verify `~/.config/hull` is caller-owned, non-symlink, and `0700`, forwarding it to the guest. The guest SHALL verify it lies on writable `virtiofs`, admit writable state mounts only inside wrapper/shared subtrees (excluding `shared/acl` and `shared/.agents`) with `0700`, admit `shared/.agents` strictly read-only under `<P>_AGENTS_DIR=1`, and require native guest storage for cache/scratch roots.

#### Scenario: Host sandbox root forwarded and verified on virtiofs
- **WHEN** the macOS entry runs `--hull-setup`, `--hull-advanced-setup`, or an ordinary launch
- **THEN** it verifies `~/.config/hull` on the Mac and forwards its absolute path to the guest in the private launch payload
- **AND** the guest launcher verifies the path resides on a writable `virtiofs` share before admitting host-backed wrapper state mounts

#### Scenario: Unsafe host sandbox root permissions refused on macOS
- **WHEN** `~/.config/hull` on the Mac is a symlink, belongs to another user, or grants group/other permissions
- **THEN** the macOS entry stops before contacting the guest with a path-specific error and does not modify existing permissions

#### Scenario: Cross-wrapper or control path overlap under ~/.config/hull refused
- **WHEN** a macOS launch or setup attempts to mount `~/.config/hull`, `~/.config/hull/machine.json`, `shared/mirrors/`, `shared/toolchains/`, `shared/acl/`, `shared/.agents`, `preferences.json`, or another wrapper's directory as writable state
- **THEN** the guest launcher refuses the launch before container creation

#### Scenario: Read-only global skills admitted under ~/.config/hull
- **WHEN** `<P>_AGENTS_DIR=1` is forwarded on macOS and `~/.config/hull/shared/.agents` exists and is accessible
- **THEN** the guest launcher mounts `~/.config/hull/shared/.agents` read-only at `/hull-home/.agents`

#### Scenario: Guest cache or scratch redirected onto virtiofs refused
- **WHEN** `XDG_CACHE_HOME` or `XDG_STATE_HOME` inside the guest points onto a `virtiofs` host share
- **THEN** the guest launcher refuses the launch before container creation naming the non-native storage path
