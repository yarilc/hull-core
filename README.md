<!-- Generated from docs/templates/README.md.tmpl via tools/render_docs.py. Edit the template or agent/readme-notes.md, then rerun tools/render_docs.py. -->
# Sandbox in Podman

`sandbox-container` opens a Bash shell inside a read-only, rootless Podman container with offline-by-default networking (Landlock + seccomp), local qualification, resource budgets, a shared host toolchain library, optional dependency mirroring, and a private container engine for container-based tests.

## Quick Start

Clone this repository **outside** your project directories, then follow your platform below.

### Linux / WSL

Prerequisites: rootless Podman, Python 3.9+, Bash, and GNU coreutils (see [docs/linux.md](docs/linux.md)).

```bash
# Make sure ~/.local/bin is on PATH (add this line to ~/.bashrc or ~/.zshrc)
export PATH="$HOME/.local/bin:$PATH"

# Run guided setup once from the checkout
cd /path/to/sandbox-container
./sandbox-container.sh --container-setup

# Start a session from any project directory
cd /path/to/my-project
sandbox-container
```

### macOS (Apple Silicon)

Install Podman via **Homebrew** rather than the desktop/app installer, configure default machine volumes before `podman machine init`, and ensure `~/.local/bin` is on your `PATH` (see [docs/macos.md](docs/macos.md)):

```bash
brew update && brew install podman

mkdir -p ~/.config/containers
cat << 'EOF' > ~/.config/containers/containers.conf
[machine]
volumes = [
  "/Users:/Users",
  "/Volumes:/Volumes"
]
EOF

podman machine init
podman machine start

# Add ~/.local/bin to ~/.zshrc (open a new terminal or export it now)
export PATH="$HOME/.local/bin:$PATH"

# Run guided setup once from a shared checkout on the Mac
cd /path/to/sandbox-container
./sandbox-container.sh --container-setup

# Start a session from any shared project directory
cd /path/to/my-project
sandbox-container
```

### Windows (PowerShell 5.1 / 7)

Prerequisites: a running rootless Podman Machine with the WSL provider (`podman machine start`) and PowerShell script execution enabled (`RemoteSigned`; see [docs/windows.md](docs/windows.md)).

```powershell
# Install the managed command into %LOCALAPPDATA%\Programs\sandbox-container and run setup
cd C:\Work\sandbox-container
.\sandbox-container.ps1 --container-install

# Open a new PowerShell window, then start a session from any project folder
cd C:\Work\my-project
sandbox-container
```

## Everyday Usage

| Task | Command |
| --- | --- |
| Start an interactive session in the current project | `sandbox-container` |
| Run a command in the container shell | `sandbox-container -c 'git status'` |
| Work inside a Git worktree (mounts parent directory) | `sandbox-container --container-git-worktree` |
| Add or list host toolchains | `sandbox-container --container-toolchain add <recipe.json>` / `list` |
| Add or list dependency mirror profiles | `sandbox-container --container-mirror add <profile.json>` / `list` |
| Run basic setup or refresh after an update | `sandbox-container --container-setup` (Windows: `.\sandbox-container.ps1 --container-install`) |
| Choose networking, paths and other setup options | `sandbox-container --container-advanced-setup` |
| Show all options and environment variables | `sandbox-container --container-help` |

## Network Modes

| `SANDBOX_CONTAINER_NETWORK` | Behavior |
| --- | --- |
| `offline` *(default)* | No external network (`--network=none` + Landlock/seccomp guard); loopback only |
| `mirror` | Restricted read-only access to operator-approved dependency mirrors ([docs/mirrors.md](docs/mirrors.md)) |
| `unrestricted` | Explicit ordinary runtime networking (same capability drop and resource budgets) |

Sessions are **offline by default** and never fall back to `unrestricted` automatically. `provider` mode is not offered because this reference shell declares no authentication method; each agent wrapper documents its own provider hosts and residual-exfiltration limit.

## Reference Role

This repository is the single source of truth for the shared sandbox components (`network/`, `setup/`, `launcher/`, shared tests, and `docs/templates/`) adopted by `claude-container`, `codex-container`, `opencode-container`, `pi-container`, and `antigravity-container` from annotated `sandbox-ref-N` tags. See [docs/propagation.md](docs/propagation.md) for the propagation workflow.

## Guides

| Guide | What it covers |
| --- | --- |
| [Linux & WSL](docs/linux.md) | Rootless Podman prerequisites, `podman.socket` (with/without systemd), direct launches, troubleshooting |
| [macOS (Apple Silicon)](docs/macos.md) | Homebrew Podman, `containers.conf` / `--volume` mounts, managed Mac command, `known_hosts` reset, verification |
| [Windows (PowerShell)](docs/windows.md) | Podman Machine WSL setup, `--container-install` / uninstall, Windows paths, Host CA, toolchains, limits |
| [Toolchains & Container Tests](docs/toolchains.md) | Shared `/toolchains` library, the 9 standalone toolchain kits, custom recipes, session container engine & nested systemd |
| [Dependency Mirrors & Host CA](docs/mirrors.md) | `--container-mirror` profiles, `.sandbox-mirrors.json`, LAN/public registries, corporate TLS proxy CA trust |
| [Security, Mounts & Budgets](docs/security.md) | Workspace & Git worktree mounts, shared vs isolated state, capability drop, memory/CPU/process budgets, SELinux/AppArmor |

**Contracts & maintainers:** [Setup reference](docs/setup.md) · [Network contract](docs/network-contract.md) · [Validation record](docs/validation.md) · [Launcher contract](docs/launcher-contract.md) · [Propagation guide](docs/propagation.md)
