# Design

## Context

See `proposal.md` for motivation and the four delta specs under `specs/` for behavioral contracts.

Several hard platform constraints govern this design:
- **Single running Podman Machine limit**: Podman 5/6 allows at most one Podman Machine to run at a time (`VM already running`). Separate VMs per wrapper would prevent concurrent sessions across different wrappers and duplicate guest images and disk usage.
- **Provider asymmetry between macOS (`libkrun`) and Windows (`wsl`)**:
  - On Apple Silicon macOS (`libkrun`), `podman machine init` honors `--cpus`, `--memory`, `--disk-size`, `--volume`, and `--import-native-ca` (Podman 6.0+). `podman machine set` requires the machine to be stopped and cannot change `--volume` mounts or reconfigure `--disk-size` in place on `libkrun`; changing those requires recreating the machine (`stop` -> `rm` -> `init`).
  - On Windows (`wsl`), `podman machine init` ignores `--cpus`, `--memory`, `--disk-size`, and `--volume` because WSL2 shares one global utility VM governed by `%USERPROFILE%\.wslconfig` and auto-mounts Windows drives at `/mnt/<letter>`. However, `--import-native-ca` is supported, and `podman machine init <name>` creates a rootless WSL distribution (for example `podman-sandboxes` for machine `sandboxes`).
- **Host-first setup boundary**: Currently `setup/setup.py` runs exclusively inside the Linux guest after `launcher/macos/entry.py` or `launcher/windows/core.ps1` verifies an already-running machine. Initializing a dedicated machine and configuring `--import-native-ca` before guest boot requires a host pre-setup stage prior to launching the guest setup workflow.
- **Codebase invariants**: All shared files in `sandbox-container` must remain strictly agent-neutral (`tests/test_alignment.py`), Python code must use Python 3.9+ standard library only, PowerShell scripts must remain ASCII-only and run on both Windows PowerShell 5.1 and PowerShell 7, and every new shared runtime module must be packaged in `setup/common.py` `MANIFEST` (macOS) or `launcher/windows/*.ps1` (Windows) and mapped in `tools/test-areas.json`.

## Goals / Non-Goals

**Goals:**
- Route all sandbox wrappers on macOS and Windows through one shared dedicated rootless Podman Machine (`sandboxes` by default, overrideable via environment variables).
- Persist shared host-side machine configuration in `${HOME}/.config/sandboxes/machine.json` (`%USERPROFILE%\.config\sandboxes\machine.json` on Windows) so lost machines can be recreated consistently from `--container-setup`.
- Automate dedicated machine start (`0 -> 1`) and stop (`1 -> 0`) across concurrent sessions of any sandbox wrapper using kernel-released OS file locks that self-heal on process crashes.
- Refuse setup, install, and ordinary launches whenever another Podman Machine (such as `podman-machine-default`) is already running, without modifying or stopping it.
- Eliminate manual `~/.config/containers/containers.conf` edits on macOS and manual `podman machine set --import-native-ca` steps on macOS and Windows, while avoiding double-prompting on host CA trust.
- Keep `--container-help` and Windows `--container-uninstall` completely side-effect-free.

**Non-Goals:**
- Moving per-wrapper configuration (`config/`), isolated state (`state/`), shared mirror profiles, or shared toolchain recipes onto `${HOME}/.config/sandboxes/` (explicitly deferred to follow-up change `persist-sandbox-data-on-host`).
- Modifying host `~/.config/containers/containers.conf`, `%USERPROFILE%\.wslconfig`, shell profiles, or system packages, or escalating privileges.
- Running multiple Podman Machines simultaneously or automatically stopping an unrelated running machine.
- Forwarding Windows Podman APIs or SSH into Windows sessions (Windows sessions continue using `wsl.exe` + `launcher/windows/bootstrap.sh` + `launcher/windows/enter.sh`).

## Decisions

### D1: Single shared dedicated machine (`sandboxes`) with explicit overrides
- **Choice**: Default the target Podman Machine name to `sandboxes` on both macOS and Windows, shared across all sandbox wrappers. Retain `<P>_MACOS_MACHINE` on macOS, introduce `<P>_WINDOWS_MACHINE` on Windows (excluding `<P>_WINDOWS_*` from guest environment forwarding alongside `<P>_WSL_*`), and keep `<P>_WSL_DISTRO` / `<P>_WSL_USER` for explicit Windows overrides.
- **Rationale**: Respects Podman's one-running-VM limit, allows concurrent sessions across multiple wrappers, shares base/toolchain/engine/mirror storage inside the VM, and cleanly isolates sandboxes from `podman-machine-default`.
- **Alternatives considered**:
  - One Podman Machine per wrapper: rejected because two different wrappers could never run concurrently under Podman's single-active-VM constraint.
  - Continuing to default to `podman-machine-default`: rejected because sandbox setup and auto-stop would interfere with unrelated host Podman workloads.

### D2: Dedicated host machine modules (`launcher/macos/machine.py`, `launcher/windows/machine.ps1`)
- **Choice**: Encapsulate machine discovery, conflict detection, `machine.json` persistence, OS lock lifecycle, and host pre-setup in two dedicated modules:
  - `launcher/macos/machine.py` (Python 3.9+ stdlib only), imported by `launcher/macos/entry.py` and added to `setup/common.py` `MANIFEST`.
  - `launcher/windows/machine.ps1` (ASCII-only PowerShell 5.1/7), dot-sourced by `launcher/windows/core.ps1` and automatically packaged into `%LOCALAPPDATA%\Programs\<name>` by `Get-InstallManifest`'s `launcher/windows/*.ps1` scan.
- **Rationale**: Keeps `entry.py` and `core.ps1` maintainable, isolates external `podman` subprocess interactions for deterministic unit/synthetic testing, and fits existing `tools/test-areas.json` directory prefixes (`launcher/macos/` and `launcher/windows/`).
- **Alternatives considered**: Inlining all machine lifecycle logic into `entry.py` and `core.ps1` (harder to test cleanly and bloats transport/entry files).

### D3: Shared host machine configuration (`machine.json`) and protected paths
- **Choice**: Store versioned machine settings in:
  - macOS: `${HOME}/.config/sandboxes/machine.json` (directory `0o700`, file `0o600`, validated with ancestor ownership and non-group/other-write checks).
  - Windows: `%USERPROFILE%\.config\sandboxes\machine.json` (directory and file checked against reparse points and validated for caller/Administrators ownership).
- **Schema (`schema_version: 1`)**:
  ```json
  {
    "schema_version": 1,
    "machine": "sandboxes",
    "import_native_ca": false,
    "cpus": 4,
    "memory_mib": 8192,
    "disk_size_gib": 100,
    "extra_volumes": []
  }
  ```
  - On Windows, only `schema_version`, `machine`, and `import_native_ca` are written and read (VM CPU, memory, disk, and volumes are not managed on WSL).
  - Unknown `schema_version`, unknown keys, or invalid value types fail closed with actionable guidance; files are written atomically (`tmp` + `os.replace` on macOS, `IO.File.Replace` / `Move` on Windows).
- **Workspace protection**: Add `${HOME}/.config/sandboxes` and `~/.local/state/sandboxes` (macOS), and `%USERPROFILE%\.config\sandboxes` and `%LOCALAPPDATA%\sandboxes` (Windows), to the launchers' protected host path sets so no writable workspace or worktree-parent mount can expose machine config or session lock files (including through symlinks or case-folded paths).

### D4: Kernel-released OS file locks for multi-session auto-start and auto-stop
- **Choice**: Coordinate machine startup, shutdown, and setup mutations across all sandbox wrappers using per-machine OS lock directories rather than a mutable reference counter file:
  - macOS: `~/.local/state/sandboxes/machines/<machine>/` (`0o700`) with `lifecycle.lock` (`fcntl.flock(LOCK_EX)`) and per-session `sessions/<pid>-<uuid>.lock` (`O_CLOEXEC`, `fcntl.flock(LOCK_EX | LOCK_NB)`).
  - Windows: `%LOCALAPPDATA%\sandboxes\machines\<machine>\` with `lifecycle.lock` (`IO.FileStream` with `FileShare.None` and bounded retry/backoff) and per-session `sessions\<pid>-<guid>.lock` (`FileShare.None`, `FileOptions.DeleteOnClose`).
- **Lifecycle protocol**:
  - **Acquire & start** (under `lifecycle.lock`):
    1. Run `podman machine list --format json` with `CONTAINER_HOST`, `CONTAINER_CONNECTION`, and `DOCKER_HOST` stripped from the subprocess environment.
    2. If any machine with `Name != target` reports running/starting, fail closed immediately naming the conflicting machine and `podman machine stop <name>`.
    3. Create and lock this wrapper's `sessions/<id>.lock`.
    4. If the target machine is stopped, run `podman machine start <target>`. On startup failure, release and unlink `sessions/<id>.lock` before exiting.
    5. Release `lifecycle.lock`; keep `sessions/<id>.lock` open until the session or setup exits.
  - **Release & stop** (in `finally`, under `lifecycle.lock`):
    1. Close and unlink this wrapper's `sessions/<id>.lock`.
    2. Scan all remaining files in `sessions/`: attempt a non-blocking exclusive lock on each. If the lock succeeds, the previous owner exited/crashed without cleanup, so close and unlink the stale file. If locking fails with `EWOULDBLOCK` / sharing violation, another wrapper session is live.
    3. Only when zero live session locks remain, run `podman machine stop <target>` (ignoring already-stopped responses; logging stop failures to stderr without masking a non-zero session exit code).
    4. Release `lifecycle.lock`.
  - **Setup mutation guard**: Before stopping, modifying (`set`), or recreating (`rm` + `init`) the dedicated machine in setup, acquire `lifecycle.lock` and verify zero live session locks exist; if another wrapper session is active, fail closed with an actionable busy message.
- **Alternatives considered**: Plain integer refcount file (rejected because `SIGKILL`, power loss, or closing a Windows console window permanently leaks the count).

### D5: macOS `libkrun` defaults, volume construction, and confirmed recreate
- **Choice**:
  - **Defaults**: `4` CPUs, `min(8192, max(2048, host_ram_mib // 2))` MiB memory (8 GiB on 16 GiB+ Macs, safely capped on 8 GiB Macs so host macOS is not starved; 8 GiB accommodates the 4 GiB default agent budget plus guest OS, proxy, engine, and concurrent sessions), and `100` GiB disk.
  - **Volumes**: Always mount `/Users:/Users` and `/Volumes:/Volumes` via explicit `--volume` flags to `podman machine init` (eliminating manual `~/.config/containers/containers.conf` edits). Compute the host config directory `${HOME}/.config/sandboxes`; add `--volume <dir>:<dir>` ONLY when its resolved path does not already lie inside `/Users` or `/Volumes` (preventing nested duplicate `virtiofs` mounts under `/Users`). Any extra volumes chosen in `--container-advanced-setup` must be existing absolute directories with non-group-writable roots, matching host and guest paths, and no overlap with baseline mounts.
  - **Init**: Always rootless (`podman machine init --cpus <c> --memory <m> --disk-size <d> [--volume <p>:<p> ...] [--import-native-ca] <machine>`).
  - **In-place vs recreate in `--container-advanced-setup`**:
    - CPU, memory, and `import_native_ca` changes apply in place via `podman machine set` while the machine is stopped (and no other wrapper session holds a lock).
    - Disk size or volume changes cannot be applied cleanly in place on `libkrun`: display an explicit warning that recreating `<machine>` deletes guest-resident installations, images, toolchains, mirrors, and state, require explicit confirmation, refuse while another wrapper session is active, and on confirmation execute `stop` -> `rm -f` -> `init`, remove stale `podman-machine-<name>` host keys from `~/.local/state/<wrapper>/macos/known_hosts`, and save `machine.json`.
  - **Host key refresh on fresh creation**: Whenever setup initializes a new machine (first setup, recreating a lost machine from `machine.json`, or confirmed advanced recreate), remove any stale `podman-machine-<name>` entry in `~/.local/state/<wrapper>/macos/known_hosts` so `StrictHostKeyChecking=accept-new` enrolls the newly created machine cleanly.

### D6: Windows `podman.exe` lifecycle and WSL distribution resolution
- **Choice**:
  - Require both `podman.exe` and `wsl.exe` on `PATH` for setup, install, and ordinary launch (help and uninstall require neither).
  - Strip `CONTAINER_HOST`, `CONTAINER_CONNECTION`, and `DOCKER_HOST` when invoking `podman.exe machine ...`.
  - Resolve the target machine and WSL distribution:
    - Default machine name `sandboxes` (override `<P>_WINDOWS_MACHINE`).
    - Inspect machine metadata via `podman.exe machine list --format json` and `podman.exe machine inspect <machine>`: verify rootless (`Rootful == false`), read `SSHConfig.RemoteUsername` (default `user`, override `<P>_WSL_USER`), and resolve the WSL distribution name (`podman-machine-default` for `podman-machine-default`, otherwise `podman-<name>` validated against `wsl.exe -l -q`, or the explicit `<P>_WSL_DISTRO` override).
    - When `<P>_WSL_DISTRO` is set without `<P>_WINDOWS_MACHINE`, infer the matching Podman Machine name (`podman-machine-default` -> `podman-machine-default`; `podman-<x>` -> `<x>`) against `podman machine list --format json` so conflict detection and start/stop remain consistent.
  - Never pass `--cpus`, `--memory`, `--disk-size`, or `--volume` on Windows, and never read or write `%USERPROFILE%\.wslconfig`. Only `--import-native-ca` is configured on `init` / `set`.
  - Keep session execution unchanged (`wsl.exe` + `bootstrap.sh` + `enter.sh` with `sudo nsenter`, plus `/run/user/<uid>` verification to refuse distributions started by `wsl.exe` alone).
  - `--container-install` sequence:
    1. Run local validations first (`LOCALAPPDATA`, drive paths, not invoked from installed copy, CRLF checkout check, target reparse-point & ownership pre-check).
    2. Verify `podman.exe` and `wsl.exe` are present and no other Podman Machine is running.
    3. Run host machine pre-setup (CA trust prompt, `init` if absent or `set` if changed, persist `machine.json`), acquire session lock, start dedicated machine, and verify `/run/user/<uid>`.
    4. Read setup manifest via `Get-InstallManifest`, copy files and update user `PATH` via `install.ps1`, run guest basic setup with the host CA handoff.
    5. In `finally`, release session lock and stop dedicated machine if no other active wrapper session remains.

### D7: Host-to-guest CA trust handoff (`setup/setup.py`)
- **Choice**: Capture the host CA trust choice in the macOS/Windows pre-setup stage before initializing/starting the dedicated machine so `--import-native-ca` is applied before guest boot, then pass `WRAPPER_HOST_CA_TRUST=1` or `0` to guest `setup/setup.py` (through macOS `request_env` and Windows `WSLENV`, both already reserved from ordinary session forwarding).
- **Behavior in `setup/setup.py`**:
  - When `WRAPPER_HOST_CA_TRUST` is `'0'` or `'1'`:
    - Apply `value['trust_ca']` directly without asking `Trust a host CA bundle?` a second time.
    - When `'1'`, auto-detect the guest's imported system bundle from `('/etc/ssl/certs/ca-certificates.crt', '/etc/pki/tls/certs/ca-bundle.crt')`. Basic setup uses that path directly; advanced setup proposes it as the default while still letting the operator pick a custom guest-readable bundle path. Existing regular-file readability checks remain enforced before image preparation.
  - When `WRAPPER_HOST_CA_TRUST` is unset (native Linux or direct guest invocation): existing behavior is completely unchanged.
- **Rerun default across multiple wrappers**: When `machine.json` does not yet exist, host pre-setup defaults CA import to `no`. When `machine.json` already exists, host pre-setup proposes the saved `import_native_ca` value so setting up a second wrapper on the shared machine does not unexpectedly disable native CA import for the first wrapper.

### D8: Documentation, validation tools, and test coverage
- Update `docs/templates/README.md.tmpl`, `docs/templates/macos.md.tmpl`, `docs/templates/windows.md.tmpl`, and `docs/templates/mirrors.md.tmpl`, regenerate rendered docs (`python3 -I tools/render_docs.py`), and update `docs/setup.md`, `docs/launcher-contract.md`, `launcher/core.sh` help text, `tools/windows-validate.ps1`, and `tools/mirror-validate.ps1`.
- Expand synthetic and unit tests:
  - `tests/test_macos_launcher.py`: dedicated machine init/defaults/RAM cap/volumes (both `$HOME` under `/Users` and outside `/Users`), `machine.json` round-trip and validation, conflict refusal when another machine is running, `flock` multi-session start/share/stop and stale-lock recovery, advanced setup in-place `set` vs confirmed recreate + busy refusal, `known_hosts` refresh, protected `~/.config/sandboxes` and lock state, and `WRAPPER_HOST_CA_TRUST` handoff.
  - `tests/windows/shim_tests.ps1`: fake `podman.exe` alongside fake `wsl.exe` testing dedicated `sandboxes` init, `--import-native-ca`, dynamic WSL distro resolution (`podman-sandboxes`), conflict refusal when `podman-machine-default` is running, exclusive `FileStream` multi-session start/share/stop and stale-lock cleanup, `--container-install` pre-checks + init/start/stop, `--container-uninstall` & `--container-help` side-effect-free guarantees, `<P>_WINDOWS_*` non-forwarding, and protected `%USERPROFILE%\.config\sandboxes` / `%LOCALAPPDATA%\sandboxes`.
  - `tests/test_setup.py`: `WRAPPER_HOST_CA_TRUST=0` and `1` in basic and advanced setup, auto-resolution of guest bundle paths, readability validation, and unchanged native Linux behavior.

## Risks / Trade-offs

- **[Podman < 6.0 lacks `--import-native-ca`]** -> Pass `--import-native-ca` only when host CA trust is enabled (or when toggling off a machine that previously enabled it). Detect unsupported-flag failures from `podman` and exit with clear guidance to upgrade to Podman 6.0+ or disable host CA trust.
- **[Another Podman Machine is running (`podman-machine-default`)]** -> Detect via `podman machine list --format json` under `lifecycle.lock` before any mutation or start, fail closed naming the exact `podman machine stop <name>` command, and never stop an unrelated machine.
- **[Concurrent startup/shutdown race across wrappers]** -> Serialize all machine state transitions under per-machine `lifecycle.lock` and rely on kernel-released per-session locks so crashes cannot leak active counts.
- **[Machine recreation on `libkrun` removes guest-resident state]** -> Require explicit confirmation in `--container-advanced-setup` explaining data loss, refuse recreation while any other wrapper session is active, and address persistent host-side sandbox data in follow-up change `persist-sandbox-data-on-host`.
- **[Low-memory Apple Silicon hosts (8 GiB RAM)]** -> Cap fresh default VM memory to `min(8192, max(2048, host_ram_mib // 2))` MiB while keeping 8 GiB on 16 GiB+ Macs and permitting explicit adjustment in `--container-advanced-setup`.
- **[Windows `podman machine inspect` schema variations]** -> Parse JSON defensively across Podman 5/6 layouts and verify the resolved WSL distribution against `wsl.exe -l -q`, covering multiple JSON fixtures in `tests/windows/shim_tests.ps1`.
- **[Real host verification unavailable inside Linux container environment]** -> Verify all logic deterministically in Python 3.9/3.12 and PowerShell 7 container suites during implementation, and record real Apple Silicon `libkrun` and Windows PowerShell 5.1 host validation as post-closure follow-up per repository workflow rules.

## Migration Plan

- **Existing macOS/Windows operators currently on `podman-machine-default`**:
  1. Stop `podman-machine-default` (`podman machine stop`) before running the updated `--container-setup` (or Windows `--container-install`).
  2. Run `--container-setup` (or `--container-install` on Windows) to initialize and configure the dedicated `sandboxes` machine and persist `~/.config/sandboxes/machine.json` (`%USERPROFILE%\.config\sandboxes\machine.json`).
  3. Operators who need to stay on `podman-machine-default` temporarily can export `<P>_MACOS_MACHINE=podman-machine-default` (macOS) or `$env:<P>_WINDOWS_MACHINE = 'podman-machine-default'` (Windows).
- **Rollback**: Existing `podman-machine-default` machines and `~/.config/containers/containers.conf` / `%USERPROFILE%\.wslconfig` are never modified or deleted by this change, so reverting to a previous wrapper release immediately restores the prior workflow.
