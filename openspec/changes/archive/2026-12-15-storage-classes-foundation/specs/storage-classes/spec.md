# storage-classes Specification

## Purpose

Define the four Hull storage classes (`persistent`, `cache`, `scratch`, and `memory`), isolate agent-writable caches against cross-project and cross-state poisoning, back per-session scratch on native Linux guest storage with crash reconciliation, and standardize profile-declared guest caches, scratch paths, and read-only global skills mounts.

## ADDED Requirements

### Requirement: Four-class storage model
Every Hull session SHALL separate storage into four explicit classes:
- **persistent** (host; survives session exit and VM recreation);
- **cache** (native Linux guest; survives session exit, cleared on VM recreation; split into trusted operator cache and isolated agent-writable cache);
- **scratch** (native Linux guest; private per session, removed on exit and crash-reconciled);
- **memory** (`tmpfs`; private per session, RAM-backed).

#### Scenario: Storage class separation on a Podman Machine host
- **WHEN** a session runs through the macOS or Windows Podman Machine entry
- **THEN** durable wrapper configuration, credentials, workspace files, mirrors, ACLs, toolchain recipes, durable toolchain state, and opted-in read-only `.agents` reside on the host
- **AND** agent-writable caches and per-session scratch reside on native Linux guest storage rather than host shares or `tmpfs`
- **AND** `/tmp`, `/var/tmp`, `/run`, `/dev/shm`, and `/run/secrets` remain `tmpfs`

#### Scenario: Storage class separation on native Linux
- **WHEN** a session runs on native Linux
- **THEN** persistent state, project-isolated cache, per-session scratch, and `tmpfs` keep the same lifecycle, isolation, and mount contracts on local Linux storage

### Requirement: Project- and state-scoped agent-writable guest cache
Every session SHALL mount a private (`0700`), native-guest agent-writable cache at `/hull-cache` (`rw,nosuid,nodev,noexec`) and export `HULL_CACHE_DIR=/hull-cache`. The backing directory under `${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects/<project-hash>/<state-scope>/` SHALL key on `sha256(canonical_project_path)` (resolving verified linked Git worktrees without executing `git`) and state scope (`shared` vs `sha256(state_dir)`), free of symlinks and outside workspace/state/installation mounts.

#### Scenario: Different projects never share writable cache
- **WHEN** session A runs in project A and writes a file in `/hull-cache`, and session B later runs in project B
- **THEN** session B's `/hull-cache` does not contain the file written by session A

#### Scenario: Same project reuses warm cache across sessions and wrappers
- **WHEN** session A writes a cache artifact to `/hull-cache` in project A and exits, and session B later launches in project A (or a verified linked Git worktree of project A) in the same state scope
- **THEN** session B reads that artifact from `/hull-cache`

#### Scenario: Isolated state mode does not share cache with shared state mode
- **WHEN** a session runs in project A with `<P>_STATE_DIR` set and another session runs in project A in shared state mode
- **THEN** the two sessions mount distinct backing directories at `/hull-cache`

#### Scenario: Cache mount enforces noexec
- **WHEN** a process inside a session attempts to execute a binary written to `/hull-cache`
- **THEN** the kernel denies execution because `/hull-cache` is mounted `noexec,nosuid,nodev`

#### Scenario: Read-only state mode substitutes scratch for project cache
- **WHEN** `<P>_READONLY_STATE=1` is set
- **THEN** `/hull-cache` and any declared profile `cache_dirs` are backed by fresh per-session guest scratch directories rather than the persistent project cache
- **AND** existing persistent project cache contents on the guest are neither mutated nor exposed as writable

### Requirement: Isolated home keeps caches on guest storage
When a session runs in isolated state mode (`<P>_STATE_DIR` nonempty and `<P>_READONLY_STATE` disabled), the launcher SHALL overlay `/hull-home/.cache` and `/hull-home/.npm` with private `rw,nosuid,nodev,noexec` subdirectories of the session's project- and state-scoped guest cache so general home caches do not write to host-backed `<P>_STATE_DIR`.

#### Scenario: Isolated session writes to ~/.cache and ~/.npm
- **WHEN** an isolated session writes files under `/hull-home/.cache` or `/hull-home/.npm`
- **THEN** those writes land on native Linux guest cache storage and do not create files under `<P>_STATE_DIR/.cache` or `<P>_STATE_DIR/.npm` on the host

#### Scenario: Isolated home cache persists across restarts of the same isolated profile and project
- **WHEN** an isolated session writes to `/hull-home/.cache/tool-x` and exits, and a later session starts in the same project with the same `<P>_STATE_DIR`
- **THEN** `/hull-home/.cache/tool-x` is still present without sharing it with shared-mode sessions or other projects

### Requirement: Per-session guest scratch root and dedicated executable scratch mount
Every session SHALL allocate a private (`0700`), owner-tagged directory under `${XDG_STATE_HOME:-$HOME/.local/state}/hull/scratch/session.<token>/` on native Linux guest storage (outside host shares, workspace, state, and installation paths) and remove it on shutdown. The launcher SHALL mount `<scratch>/work` executable at `/hull-scratch` (`rw,nosuid,nodev`), export `HULL_SCRATCH_DIR=/hull-scratch`, keep `TMPDIR` on `/tmp`, and warn if the underlying guest filesystem is `noexec`.

#### Scenario: Executable build and test scratch stays off the host workspace
- **WHEN** a session compiles and runs a temporary executable inside `/hull-scratch` (for example via `GOTMPDIR=/hull-scratch/go-tmp` or `HULL_TEST_TMPDIR=/hull-scratch/tests`)
- **THEN** execution succeeds on native Linux guest storage without writing to the workspace
- **AND** `/tmp`, `/var/tmp`, and `/run` remain `tmpfs` with `guard.c` unchanged
- **AND** after the session exits, the temporary files are removed

#### Scenario: Dedicated scratch cannot create Unix sockets in restricted modes
- **WHEN** a restricted session attempts to bind a Unix domain socket inside `/hull-scratch`
- **THEN** Landlock denies socket creation because `MAKE_SOCK` remains restricted to `/tmp`, `/run`, and `/var/tmp` `tmpfs`

#### Scenario: Scratch directory is removed on shutdown
- **WHEN** a session writes data to `/hull-scratch` and exits normally or via `SIGINT`/`SIGTERM`/`SIGHUP`
- **THEN** the per-session directory under `hull/scratch/` is deleted before the launcher exits

### Requirement: Crash reconciliation of orphaned guest scratch directories
Each per-session scratch directory SHALL record its owning launcher identity (`<pid>-<start-time>[-<pidns>]`) using the same format as session container engines. Before creating a new session's scratch directory, the launcher SHALL reconcile existing directories under `hull/scratch/`, removing only directories belonging to dead launchers in the same PID namespace and leaving live or foreign-namespace directories untouched.

#### Scenario: Orphaned scratch after SIGKILL is reclaimed on next launch
- **WHEN** a previous launcher process terminated abruptly (`SIGKILL`) leaving its `session.<token>` directory and owner record behind, and a new session starts in the same PID namespace
- **THEN** the new launcher removes the orphaned scratch directory before starting its own session

#### Scenario: Live concurrent session scratch is untouched
- **WHEN** session A is actively running and session B starts concurrently
- **THEN** session B's reconciliation confirms session A's owner PID and start time are live and leaves session A's scratch directory untouched

#### Scenario: Scratch owned by another PID namespace is untouched
- **WHEN** a scratch directory's owner record names a different PID namespace than the launching process
- **THEN** reconciliation skips that directory without deleting it

### Requirement: Profile-declared guest cache and scratch directories with depth-ordered mounting
An agent profile MAY declare `native.cache_dirs` (`{path, exec=false}`) and `native.scratch_dirs` (`[path]`), backed respectively by project/state guest cache (or scratch under `<P>_READONLY_STATE=1`) and session scratch (`noexec`), mounted at `/hull-home/<path>`. The launcher SHALL sort home/nested binds by ascending target depth so parents never shadow children, and SHALL skip missing child `scratch_dirs` mountpoints below read-only parents without mutating read-only sources.

#### Scenario: Executable agent runtime cache lives on guest storage isolated per project
- **WHEN** a profile declares `native.cache_dirs` containing `{"path": ".local/share/tool", "exec": true}`
- **THEN** `/hull-home/.local/share/tool` is bind-mounted `rw,nosuid,nodev` (executable) from the project- and state-scoped guest cache
- **AND** two different projects receive distinct backing directories so binaries cached in project A cannot poison project B

#### Scenario: Nested cache and scratch mounts respect mount depth ordering
- **WHEN** an isolated session mounts `/hull-home`, `/hull-home/.cache` (`noexec`), and a profile `cache_dirs` entry `/hull-home/.cache/agent` (`exec`), or mounts persistent `/hull-home/.local/share/agent` and a profile `scratch_dirs` entry `/hull-home/.local/share/agent/log`
- **THEN** the launcher passes the shallower mount before the deeper mount to Podman
- **AND** writes to the deeper path land on its declared guest cache or scratch backing directory

#### Scenario: Scratch sub-mount under a read-only parent with missing directory
- **WHEN** `<P>_READONLY_STATE=1` mounts a parent state directory read-only and a declared `scratch_dirs` child path does not exist inside that read-only parent
- **THEN** the launcher does not mutate the read-only parent and skips the unmountable child scratch bind without crashing before container start

### Requirement: Centralized read-only global skills opt-in
Every wrapper SHALL mount operator-managed global skills strictly read-only at `/hull-home/.agents:ro,nosuid,nodev` only when exact `<P>_AGENTS_DIR=1` is set, sourcing `<host_root>/shared/.agents` on Podman Machine hosts or `$HOME/.agents` on native Linux. Any other value leaves it unmounted. When enabled, a missing, inaccessible, or Windows-sandbox-symlink source SHALL fail launch before any engine query without creating the directory.

#### Scenario: Global skills omitted by default
- **WHEN** `<P>_AGENTS_DIR` is unset or set to any value other than `1`
- **THEN** `/hull-home/.agents` is not bind-mounted from the host

#### Scenario: Global skills mounted read-only on Podman Machine host
- **WHEN** `<P>_AGENTS_DIR=1` is set on a macOS or Windows Podman Machine launch and `<host_root>/shared/.agents` exists and is accessible
- **THEN** `<host_root>/shared/.agents` is mounted read-only at `/hull-home/.agents`
- **AND** writes to `/hull-home/.agents` inside the session fail with read-only filesystem errors
- **AND** `<host_root>/shared/.agents` survives VM recreation

#### Scenario: Missing opted-in global skills directory stops launch early
- **WHEN** `<P>_AGENTS_DIR=1` is set and the resolved source directory does not exist
- **THEN** the launcher exits non-zero before any engine query, naming `<P>_AGENTS_DIR` and the missing path
