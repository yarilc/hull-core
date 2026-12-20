<!-- Generated from docs/templates/README.md.tmpl via tools/render_docs.py. Edit the template or agent/readme-notes.md, then rerun tools/render_docs.py. -->
# hull-core

*Hardened Unprivileged Landlock Launcher: the reference shell and source of the shared hull components.*

`hull-core` opens a Bash shell inside a read-only, rootless Podman container with offline-by-default networking (Landlock + seccomp), local qualification, resource budgets, a shared host toolchain library, optional dependency mirroring, and a private container engine for container-based tests.

## Quick Start

Download and verify the latest release archive (`SHA256SUMS`) from GitHub Releases—or clone this repository—**outside** your project directories, then follow your platform below. Managed restricted launches qualify automatically when needed, so the first launch after a reboot can take longer.

### Linux / WSL

Prerequisites: rootless Podman, Python 3.9+, Bash, and GNU coreutils (see [docs/linux.md](docs/linux.md)).

```bash
# Make sure ~/.local/bin is on PATH (add this line to ~/.bashrc or ~/.zshrc)
export PATH="$HOME/.local/bin:$PATH"

# Run guided setup once from the checkout
cd /path/to/hull-core
./hull-core.sh --hull-setup

# Start a session from any project directory
cd /path/to/my-project
hull-core
```

### macOS (Apple Silicon)

Install Podman via **Homebrew** rather than the desktop/app installer and ensure `~/.local/bin` is on your `PATH`. Stop `podman-machine-default` if it is running; `--hull-setup` automatically initializes and manages a dedicated rootless `hull` Podman Machine (4 CPUs, 8 GiB memory, 100 GiB disk, `/Users` and `/Volumes` mounted) and persists wrapper state, shared directories, toolchain state, mirror profiles, preferences, and toolchain recipes on the Mac under `~/.config/hull/` (see [docs/macos.md](docs/macos.md)):

```bash
brew update && brew install podman

# Add ~/.local/bin to ~/.zshrc (open a new terminal or export it now)
export PATH="$HOME/.local/bin:$PATH"

# Run guided setup once from a shared checkout on the Mac
cd /path/to/hull-core
./hull-core.sh --hull-setup

# Start a session from any shared project directory (starts/stops the machine automatically)
cd /path/to/my-project
hull-core
```

Both setup modes ask for the Podman Machine's CPU count and memory. To change
either value on an existing machine, follow setup's manual removal guidance
and rerun setup. Removing the machine deletes its guest-resident data.

### Windows (PowerShell 5.1 / 7)

Prerequisites: `podman.exe` (Podman 6.0+ recommended for host CA import), WSL, and PowerShell script execution enabled (`RemoteSigned`). Stop `podman-machine-default` if it is running; `--hull-install` initializes and manages the shared dedicated `hull` Podman Machine automatically and persists wrapper state, shared directories, toolchain state, mirror profiles, preferences, and toolchain recipes on Windows under `%USERPROFILE%\.config\hull\` with user-only NTFS permissions (see [docs/windows.md](docs/windows.md)):

```powershell
# Install the managed command into %LOCALAPPDATA%\Programs\hull-core and run setup
cd C:\Work\hull-core
.\hull-core.ps1 --hull-install

# Open a new PowerShell window, then start a session from any project folder
cd C:\Work\my-project
hull-core
```

## Everyday Usage

| Task | Command |
| --- | --- |
| Start an interactive session in the current project | `hull-core` |
| Run a command in the container shell | `hull-core -c 'git status'` |
| Work inside a Git worktree (mounts parent directory) | `hull-core --hull-git-worktree` |
| Add or list host toolchains | `hull-core --hull-toolchain add <recipe.json>` / `list` |
| Add or list dependency mirror profiles | `hull-core --hull-mirror add <profile.json>` / `list` |
| Grant this project read-only web access | `hull-core --hull-acl add <rule>` / `list` / `remove <id>` |
| Show the session traffic log | `hull-core --hull-netlog [--follow] [--session <n>] [--json]` |
| Inspect or prune guest cache and scratch | `hull-core --hull-cache list` / `prune <targets...>` |
| Run basic setup or refresh after an update | `hull-core --hull-setup` (Windows: `.\hull-core.ps1 --hull-install`) |
| Choose networking, paths and other setup options | `hull-core --hull-advanced-setup` |
| Show the installed product version | `hull-core --hull-version` |
| Show all options and environment variables | `hull-core --hull-help` |
| Show the subcommands of a management command | `hull-core --hull-toolchain help` (also `--hull-mirror`, `--hull-acl`, `--hull-netlog`, `--hull-cache`) |

The runtime image no longer includes the OpenSpec CLI, and sessions no longer share the host's `~/.config/openspec`. To keep using OpenSpec, add the OpenSpec toolchain from the [`openspec-toolchain`](docs/toolchains.md#standalone-toolchain-repositories) kit; its configuration then persists as [toolchain state](docs/toolchains.md#toolchain-state). Copy an existing configuration by hand if you want it, into `<area>/openspec/.config/openspec/` as described by the host layout in [toolchain state](docs/toolchains.md#toolchain-state): for example `~/.config/hull-toolchain-state/openspec/.config/openspec/` on native Linux, below `${HOME}/.config/hull/shared/.config/hull-toolchain-state` on macOS and Windows Podman Machine hosts.

## Network Modes

| `HULL_CORE_NETWORK` | Behavior |
| --- | --- |
| `offline` *(default)* | No external network (`--network=none` + Landlock/seccomp guard); loopback only |
| `mirror` | Restricted read-only access to operator-approved dependency mirrors ([docs/mirrors.md](docs/mirrors.md)) |
| `unrestricted` | Explicit ordinary runtime networking (same capability drop and resource budgets) |

Sessions are **offline by default** and never fall back to `unrestricted` automatically. `provider` mode is not offered because this reference shell declares no authentication method. Each agent wrapper lists its own approved provider hosts.

## Reference Role

This repository is the single source of truth for the shared sandbox components (`network/`, `setup/`, `launcher/`, shared tests, and `docs/templates/`) adopted by `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, and `hull-slate` from annotated `hull-ref-N` tags. See [docs/propagation.md](docs/propagation.md) for the propagation workflow.

## Guides

| Guide | What it covers |
| --- | --- |
| [Linux & WSL](docs/linux.md) | Rootless Podman prerequisites, `podman.socket` (with/without systemd), direct launches, troubleshooting |
| [macOS (Apple Silicon)](docs/macos.md) | Homebrew Podman, dedicated `hull` machine & auto start/stop, managed Mac command, verification |
| [Windows (PowerShell)](docs/windows.md) | Dedicated `hull` WSL machine & auto start/stop, `--hull-install` / uninstall, Host CA, toolchains, limits |
| [Toolchains & Container Tests](docs/toolchains.md) | Shared `/toolchains` library, the 10 standalone toolchain kits (OpenSpec included), custom recipes and `check`, persistent toolchain state, session container engine & nested systemd |
| [Dependency Mirrors & Host CA](docs/mirrors.md) | `--hull-mirror` profiles, `.hull-mirrors.json`, LAN/public registries, project ACLs and tunnel grants (`--hull-acl`, `hull-fetch`), traffic log and denied destinations (`--hull-netlog`), corporate TLS proxy CA trust |
| [Security, Mounts & Budgets](docs/security.md) | Workspace & Git worktree mounts, shared vs isolated state, capability drop, memory/CPU/process budgets, SELinux/AppArmor |

**Contracts & maintainers:** [Setup reference](docs/setup.md) · [Network contract](docs/network-contract.md) · [Validation record](docs/validation.md) · [Launcher contract](docs/launcher-contract.md) · [Propagation guide](docs/propagation.md)
