## MODIFIED Requirements

### Requirement: Bounded environment forwarding
The macOS entry SHALL forward only wrapper settings, profile `native.forwarded_env` entries, and contract-permitted names, blocking shell, loader, temp-dir, and Podman control variables (`SHELLOPTS`, `BASHOPTS`, `PS4`, `CDPATH`, `GLOBIGNORE`, `CONTAINERS_*`, `PODMAN_*`, `TMPDIR`, `LD_*`, `DYLD_*`) on both host and guest sides. Credentials SHALL travel privately without appearing in command arguments, workspace files, or diagnostics.

#### Scenario: Approved variables and reserved names
- **WHEN** the operator configures a supported credential, a variable matching `native.forwarded_env`, or an explicitly listed variable alongside guest transport variables
- **THEN** the guest wrapper receives only eligible overrides and continues to apply the selected mode's credential rules
- **AND** the session receives no SSH agent forwarding, connection identity material or host Podman control socket

#### Scenario: Shell and Podman hijack variables blocked
- **WHEN** `<P>_ENV_VARS` lists `SHELLOPTS`, `PS4`, `CONTAINERS_CONF`, or `TMPDIR` on macOS
- **THEN** neither the macOS entry nor the guest launcher forwards those variables into the guest session or `podman` environment

### Requirement: Protected managed installation in the guest
The macOS entry SHALL run setup and launches as the guest non-root user on the guest-local Podman engine. Releases, `setup.json`, egress assets, images, toolchains, guest caches (`~/.cache/hull/{projects,mirror}/`), and scratch (`~/.local/state/hull/scratch/`) SHALL stay on native guest storage. Wrapper state, `preferences.json`, shared dirs, mirrors, ACLs, recipes, and optional `.agents` SHALL default to host `~/.config/hull/`. Setup guidance SHALL name the Mac entry.

#### Scenario: First setup and ordinary launch
- **WHEN** an eligible machine has no managed release and the operator runs `--hull-setup` from its checkout
- **THEN** the entry reaches guided setup, the accepted release is installed in native guest storage, and wrapper configuration/state defaults to `~/.config/hull/<wrapper>/config`
- **AND** ordinary invocation uses that release from other projects and reports setup guidance if the release is missing

#### Scenario: Machine recreation preserves host sandbox data
- **WHEN** the dedicated `hull` Podman Machine is removed and recreated by rerunning `--hull-setup` on the Mac
- **THEN** wrapper configuration/state under `~/.config/hull/<wrapper>/`, shared directories, mirror profiles under `~/.config/hull/shared/mirrors/`, project ACLs under `~/.config/hull/shared/acl/`, optional global skills under `~/.config/hull/shared/.agents`, portable `preferences.json`, and saved toolchain recipes under `~/.config/hull/shared/toolchains/` remain intact on the Mac
- **AND** guest project caches, trusted mirror cache (`~/.cache/hull/mirror/`), and scratch directories are recreated clean inside the new machine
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

### Requirement: Transparent terminal and argument transfer
The macOS entry SHALL preserve the managed launcher's arguments, stdin, stdout, stderr, terminal selection, signals and exit status across the guest transport. Only `--hull-*` options SHALL be the entry's own; every other argument, including a bare `--help`, SHALL reach the session command as on the Linux and Windows entries.

#### Scenario: Pipeline with literal arguments
- **WHEN** the operator pipes input and supplies empty arguments, quotes, whitespace, Unicode or metacharacters
- **THEN** the guest sees the exact arguments and stdin bytes, with separate stdout and stderr and no allocated pseudo-terminal
- **AND** the wrapper returns the session exit status

#### Scenario: Interactive setup or session
- **WHEN** stdin and stdout are terminals
- **THEN** the operator can interact with prompts and the running session and receives terminal resize and interrupt behavior

#### Scenario: Interrupted or disconnected transport
- **WHEN** the operator interrupts launch or the transport disconnects
- **THEN** owned launch resources are cleaned up under the shared lifecycle contract

#### Scenario: Bare --help reaches the session command
- **WHEN** the operator runs `<name> --help` from the macOS entry
- **THEN** the entry does not print the wrapper help and the guest request carries `--help` unchanged to the session command
- **AND** `<name> --hull-help` remains the way to print the wrapper help
