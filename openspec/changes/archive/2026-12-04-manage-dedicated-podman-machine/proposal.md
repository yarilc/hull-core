# Proposal

## Why

On macOS (`libkrun`) and Windows (`wsl`), the launchers currently depend on a manually created and manually started `podman-machine-default`, forcing operators to edit `~/.config/containers/containers.conf` by hand on macOS, configure `--import-native-ca` manually on both platforms, and share the machine lifecycle with unrelated host workloads. Moving every sandbox wrapper onto one shared, wrapper-managed dedicated Podman Machine (`sandboxes`) with persisted host machine settings under `${HOME}/.config/sandboxes/machine.json` isolates sandbox infrastructure from `podman-machine-default`, automates machine start/stop across concurrent sessions, and establishes the host-side foundation for persisting sandbox state outside the VM in a follow-up change.

## What Changes

- **BREAKING**: Change the default Podman Machine targeted by the macOS and Windows entries from `podman-machine-default` to a dedicated shared machine named `sandboxes` (still overrideable via environment variables).
- **BREAKING**: Require `podman.exe` on `PATH` alongside `wsl.exe` on Windows so the Windows entry can inspect, initialize, configure (`--import-native-ca`), start, and stop the dedicated Podman Machine while continuing to run setup and sessions inside the machine's WSL distribution via `wsl.exe` and `sudo nsenter` (no SSH or Windows Podman API forwarding).
- Initialize and configure the dedicated `sandboxes` machine automatically when the first sandbox wrapper runs setup (`--container-setup`, `--container-advanced-setup`, or Windows `--container-install`), persisting shared machine settings in `${HOME}/.config/sandboxes/machine.json` (`%USERPROFILE%\.config\sandboxes\machine.json` on Windows).
- On macOS (`libkrun`), create the dedicated machine with safe defaults (4 CPUs, 8 GiB memory capped safely on lower-memory hosts, 100 GiB disk, `/Users:/Users` and `/Volumes:/Volumes` volume mounts plus `${HOME}/.config/sandboxes` if `$HOME` lies outside those mounts, and `--import-native-ca` when host CA trust is opted in), eliminating manual `~/.config/containers/containers.conf` edits; allow changing CPU, memory, disk size, extra volumes, and CA import in `--container-advanced-setup`, with explicit confirmation before recreating the machine when `libkrun` cannot modify an attribute in place.
- On Windows (`wsl`), leave VM CPU, memory, and drive mounts to WSL without modifying `.wslconfig`, while managing dedicated machine creation, `--import-native-ca` configuration, and WSL distribution discovery via `podman machine inspect`.
- Capture the host CA trust choice on the host before machine initialization/start on macOS and Windows so `--import-native-ca` applies before guest setup runs, and pass that selection to guest `setup.py` so the operator is not prompted twice.
- Coordinate automatic machine start and stop across all sandbox wrappers using kernel-managed OS file locks: the first active wrapper starts the dedicated machine, concurrent sessions across any wrapper share it, and the last running wrapper to exit stops it cleanly (with crashed sessions releasing their locks automatically).
- Refuse setup, install, and ordinary launches when another Podman Machine (such as `podman-machine-default`) is already running, naming the conflicting machine and asking the operator to stop it rather than stopping an unrelated machine silently.
- Keep `--container-help` and Windows `--container-uninstall` side-effect-free (never initializing, starting, modifying, or stopping any Podman Machine), and keep ordinary launches from recreating a missing machine (directing the operator to rerun `--container-setup`).
- Protect `${HOME}/.config/sandboxes` (`%USERPROFILE%\.config\sandboxes`) and session lock state directories from writable workspace mounts, and update rendered guides and launcher contracts.

## Capabilities

### New Capabilities

### Modified Capabilities
- `macos-launcher`: Target the shared dedicated `sandboxes` machine by default; initialize, configure, and reconfigure it during setup with `libkrun` defaults and required `/Users` + `/Volumes` shares; persist `machine.json`; auto-start/auto-stop via OS session locks; refuse active unrelated machines; protect `~/.config/sandboxes` and lock state; and update macOS setup and validation documentation.
- `windows-launcher`: Target the shared dedicated `sandboxes` machine by default using `podman.exe` for machine inspection, initialization, `--import-native-ca`, start, and stop while resolving its WSL distribution name dynamically; auto-start/auto-stop via OS session locks; refuse active unrelated machines; keep `--container-help` side-effect-free; and update Windows entry help and documentation.
- `windows-installation`: Update `--container-install` pre-checks and lifecycle so install refuses missing `podman.exe` or an active unrelated machine before copying, initializes/starts the dedicated machine to inspect the manifest and run basic setup, and stops the machine on exit when no other wrapper session is active.
- `container-setup`: Accept host-captured CA trust selection from macOS and Windows pre-setup so `--import-native-ca` configures the dedicated machine before guest setup runs and guest setup uses the imported system bundle without asking a second time, while keeping Linux setup unchanged and preserving the prohibition on installing host packages, privilege escalation, or modifying `.wslconfig`.

## Impact

- **Code**: `launcher/macos/entry.py`, new `launcher/macos/machine.py`, `launcher/windows/core.ps1`, `launcher/windows/install.ps1`, new `launcher/windows/machine.ps1`, `setup/common.py` (`MANIFEST`), `setup/setup.py` (host CA handoff), `launcher/core.sh` (help summary).
- **Documentation & Validation**: `docs/templates/README.md.tmpl`, `docs/templates/macos.md.tmpl`, `docs/templates/windows.md.tmpl`, `docs/templates/mirrors.md.tmpl` (and their rendered outputs), `docs/setup.md`, `docs/launcher-contract.md`, `tools/windows-validate.ps1`, `tools/mirror-validate.ps1`.
- **Tests**: `tests/test_macos_launcher.py`, `tests/test_setup.py`, `tests/windows/shim_tests.ps1`, `tests/test_render_docs.py`, `tests/test_alignment.py`.
- **Roadmap boundary (out of scope here)**: Moving per-wrapper configuration, isolated state, shared mirror profiles, and shared toolchain recipes out of the Podman Machine onto `${HOME}/.config/sandboxes/` is deferred to a separate follow-up change (`persist-sandbox-data-on-host`) that builds on this change's dedicated machine and host directory contract.
