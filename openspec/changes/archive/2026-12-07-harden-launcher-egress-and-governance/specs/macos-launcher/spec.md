# macos-launcher Spec Delta

## MODIFIED Requirements

### Requirement: Workspace mapping and entry protection
The macOS entry SHALL map the canonical project directory at the same absolute guest path, honoring worktree parent scope, and SHALL exclude protected guest assets, launch/machine control files, `~/.config/hull`, and session-lock state from workspace binds. State binds under `~/.config/hull` SHALL exclude `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, and sibling wrappers. Temporary share-probe files written in the workspace SHALL be removed before the session starts.

#### Scenario: Shared project and Git worktree
- **WHEN** setup or launch runs from a shared project path containing spaces or Unicode and the required worktree parent is also shared
- **THEN** the guest receives the corresponding directory and the session retains the requested Git worktree access
- **AND** ordinary writes in the project are visible on the Mac and keep caller ownership

#### Scenario: Unsupported or ambiguous workspace
- **WHEN** the requested workspace or its worktree parent is outside a mapped share, resolves ambiguously or is read-only
- **THEN** launch fails with workspace guidance before session creation

#### Scenario: Writable mount reaches the entry or control files
- **WHEN** any workspace bind would expose the host entry, an entry alias or its writable ancestor, machine connection state, `~/.config/hull`, shared session-lock state, or protected guest assets, or when a state bind would expose `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, or another wrapper's directory
- **THEN** the entry or guest launcher refuses the launch, including when overlap is reached through a path alias or case-folded spelling

#### Scenario: Share probe removed before agent starts
- **WHEN** the macOS entry verifies a workspace share using a `.hull-macos-share-<token>` probe file
- **THEN** the guest removes the probe file immediately after verifying the mount, before launching the agent container
- **AND** the running session does not see an active `.hull-macos-share-*` file in the workspace root

### Requirement: Bounded environment forwarding
The macOS entry SHALL forward only wrapper settings and environment names permitted by the launcher contract, blocking guest shell, loader, temporary-directory, and Podman configuration variables (`SHELLOPTS`, `BASHOPTS`, `PS4`, `CDPATH`, `GLOBIGNORE`, `CONTAINERS_*`, `PODMAN_*`, `TMPDIR`, `LD_*`, `DYLD_*`) at both host and guest boundaries. Credentials SHALL travel through a private channel without appearing in remote command arguments, workspace files, or diagnostics.

#### Scenario: Approved variables and reserved names
- **WHEN** the operator configures a supported credential or explicitly lists a permitted variable alongside guest transport variables
- **THEN** the guest wrapper receives only eligible overrides and continues to apply the selected mode's credential rules
- **AND** the session receives no SSH agent forwarding, connection identity material or host Podman control socket

#### Scenario: Shell and Podman hijack variables blocked
- **WHEN** `<P>_ENV_VARS` lists `SHELLOPTS`, `PS4`, `CONTAINERS_CONF`, or `TMPDIR` on macOS
- **THEN** neither the macOS entry nor the guest launcher forwards those variables into the guest shell or `podman` environment
