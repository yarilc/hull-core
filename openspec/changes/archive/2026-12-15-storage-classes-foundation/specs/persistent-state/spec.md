# persistent-state Spec Delta

## MODIFIED Requirements

### Requirement: Explicit isolated application home
A nonempty `HULL_CORE_STATE_DIR` SHALL select a dedicated writable `/hull-home`, while overlaying `/hull-home/.cache` and `/hull-home/.npm` with `noexec` guest project-cache subdirectories so caches stay off host storage. No shared host config or shared toolchain state mounts SHALL be added. A simultaneous nonempty host `HULL_CORE_CONFIG_DIR` SHALL fail before launch. With a host sandbox root active, setup's default isolated path SHALL be `<host_root>/<wrapper>/state`.

#### Scenario: Fresh isolated profile
- **WHEN** a dedicated state directory is selected and host `HULL_CORE_CONFIG_DIR` is unset or empty
- **THEN** the container uses `HOME=/hull-home` and `HULL_CORE_CONFIG_DIR=/hull-home/.config/hull-core` with configuration persisted under the selected directory
- **AND** writes to `/hull-home/.cache` and `/hull-home/.npm` land on guest cache storage rather than the host state directory
- **AND** the wrapper adds no shared host configuration mounts or automatic imports

#### Scenario: Conflicting profile controls
- **WHEN** dedicated state and a nonempty host `HULL_CORE_CONFIG_DIR` are both selected
- **THEN** startup fails before image operations with instructions to select one state mode

#### Scenario: Podman Machine isolated state persists on host
- **WHEN** isolated state is selected during setup through the macOS or Windows entry
- **THEN** the default isolated state directory is `<host_root>/<wrapper>/state` under the host's `~/.config/hull/`
- **AND** its contents persist on the host if the Podman Machine is later recreated

### Requirement: Shared shell state by default
With `HULL_CORE_STATE_DIR` unset or empty, the wrapper SHALL mount `${HULL_CORE_CONFIG_DIR:-$HOME/.config/hull-core}` (or `<host_root>/<wrapper>/config` when a host sandbox root is active) read/write at `/hull-home/.config/hull-core` below a fresh per-session guest scratch `/hull-home`. Other home content, except toolchain state, profile `cache_dirs`, and opted-in read-only `.agents`, SHALL disappear with the session, without creating unused host cache or share directories.

#### Scenario: Existing default profile
- **WHEN** no state or configuration-directory override is selected on native Linux
- **THEN** host `~/.config/hull-core` is the shared persistent source
- **AND** Bash history written in one session is available in the next

#### Scenario: Host-backed shared profile on Podman Machine
- **WHEN** no override is selected and the session launches through the macOS or Windows entry with `<host_root>` active
- **THEN** `<host_root>/<wrapper>/config` supplies the wrapper's persistent configuration
- **AND** Bash history and configuration survive recreation of the Podman Machine

#### Scenario: Custom shared configuration directory
- **WHEN** `HULL_CORE_CONFIG_DIR` names a custom directory and isolated state is not selected
- **THEN** that directory supplies the shell state

#### Scenario: Host OpenSpec configuration is not shared
- **WHEN** the host has `~/.config/openspec` and a shared-state session starts
- **THEN** the session has no mount from that directory
- **AND** `/hull-home/.config/openspec` persists only when an installed toolchain declares it as state

#### Scenario: Ephemeral home content
- **WHEN** a shared-state session writes a file directly in `/hull-home`
- **THEN** the write lands on per-session guest scratch (not host storage and not RAM `tmpfs`) and the file is absent in the next session

### Requirement: Read-only state
`HULL_CORE_READONLY_STATE` (`1`/`true`/`yes` vs empty/`0`/`false`/`no`) SHALL mount existing accessible config and shared directories read-only below the guest scratch `/hull-home`, without creating them, checking privacy, or marking them writable. The isolated home itself SHALL NOT be mounted. In read-only state mode, `/hull-cache` and profile `cache_dirs` SHALL use per-session guest scratch instead of persistent project caches.

#### Scenario: Read-only shared state
- **WHEN** `HULL_CORE_READONLY_STATE=1` is set and the shared configuration directories exist
- **THEN** the session sees them read-only and writes there fail
- **AND** `/hull-cache` is backed by ephemeral per-session scratch without mutating persistent project cache

#### Scenario: Read-only host-backed shared state on Podman Machine
- **WHEN** `HULL_CORE_READONLY_STATE=1` is set on a macOS or Windows Podman Machine launch with `<host_root>` active and `<host_root>/<wrapper>/config` and `<host_root>/shared/<relative>` exist
- **THEN** the launcher mounts both host-backed directories read-only below the guest scratch `/hull-home` without creating missing directories or treating them as writable

#### Scenario: Missing state
- **WHEN** read-only state is selected and a configuration directory does not exist
- **THEN** the launch stops before the engine names the missing directory

#### Scenario: Inaccessible read-only state
- **WHEN** read-only state is selected and a configuration directory exists but the caller cannot enter it
- **THEN** the launch stops before image operations with a prefixed error naming that directory, without a shell error
