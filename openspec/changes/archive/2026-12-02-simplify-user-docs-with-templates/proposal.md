# Proposal

## Why

`README.md` has grown to ~1,400–1,556 lines (~78–90 KB) across `sandbox-container` and the five agent wrappers, burying basic usage hundreds of lines below platform internals, manual guard build instructions, JSON schemas, and obsolete pre-release migration notes. A new user needs a concise landing page that explains how to install and launch in a few lines, backed by focused per-topic guides generated from one template set so all six repositories stay accurate, copy-pasteable, and drift-free.

## What Changes

- Introduce a single, agent-neutral template set in `sandbox-container/docs/templates/` (`README.md.tmpl`, `linux.md.tmpl`, `macos.md.tmpl`, `windows.md.tmpl`, `toolchains.md.tmpl`, `mirrors.md.tmpl`, `security.md.tmpl`) and an optional per-repository `agent/readme-notes.md` slot for brief wrapper-specific notes.
- Add `tools/render_docs.py` (Python 3.9+ stdlib) to render the seven user-facing docs from `docs/templates/` using `<repo>/agent/profile.json` (reusing `network/agent_profile.py`), failing closed on any unknown or unresolved placeholder, with `--check` drift verification for `sandbox-container`.
- Replace `sandbox-container/README.md` with a concise ~110–140 line Quick Start landing page covering Linux/WSL, macOS (Apple Silicon), and Windows (PowerShell), everyday commands, network modes/authentication, and links to the six focused guides (`docs/linux.md`, `docs/macos.md`, `docs/windows.md`, `docs/toolchains.md`, `docs/mirrors.md`, `docs/security.md`), moving contracts and maintainer docs (`docs/setup.md`, `docs/network-contract.md`, `docs/validation.md`, `docs/propagation.md`, `docs/launcher-contract.md`) to a compact footer.
- Incorporate Apple Silicon testing feedback into the macOS Quick Start and `docs/macos.md`: recommend installing Podman via Homebrew (`brew update && brew install podman`) instead of the desktop/app installer, configure `~/.config/containers/containers.conf` (`[machine]` `volumes = ["/Users:/Users", "/Volumes:/Volumes"]`) before `podman machine init`, and include adding `~/.local/bin` to `PATH` (`~/.zshrc` on macOS, shell profile on Linux/WSL) as a preliminary step.
- Extend `tools/propagate.py` so dry-run and `--apply` render `docs/templates/` from `<new-tag>` into each target wrapper using its `agent/profile.json` (and optional `agent/readme-notes.md`) without copying raw `.tmpl` files into wrappers, while keeping `docs/setup.md`, `docs/network-contract.md`, and other non-templated docs under existing tag-reference rewriting.
- Update error and tool pointers referencing moved README headings (`launcher/core.sh`, `launcher/windows/core.ps1`, `tools/propagate.py`, `tools/windows-validate.ps1`) to point to `docs/toolchains.md`, `docs/macos.md`, and `docs/windows.md`.
- Add `tests/test_render_docs.py` and extend `tests/test_propagate.py` to enforce template neutrality, zero drift in `sandbox-container`, valid internal doc links, and deterministic rendering across shell and agent profiles.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `reference-propagation`: Render templated user documentation (`README.md` and `docs/{linux,macos,windows,toolchains,mirrors,security}.md`) from `sandbox-container/docs/templates/` using each target's `agent/profile.json` during propagation, keep templates agent-neutral and verified against drift, and point the macOS adoption step to `docs/macos.md`.
- `macos-launcher`: Recommend Homebrew Podman installation, `~/.config/containers/containers.conf` volume mapping before `podman machine init`, and preliminary `~/.local/bin` PATH configuration across `README.md` and the linked `docs/macos.md` guide.
- `container-launcher`: Keep `README.md` as a concise Quick Start with detailed hardening, rlimit, and direct-invocation guidance in linked `docs/` guides, drop obsolete pre-release Claude-reference migration prose, and point the removed-delegation refusal to `docs/toolchains.md`.
- `container-isolation`: Allow detailed access-boundary and persistent-storage budget documentation to reside in `docs/security.md` linked from `README.md`.
- `session-container-engine`: Document container tests, session engine limits/exceptions, and nested systemd guidance in `docs/toolchains.md` linked from `README.md`.
- `toolchain-library`: Document toolchain SELinux/AppArmor guidance in `docs/toolchains.md` / `docs/security.md` and Windows toolchain library location in `docs/windows.md`, both linked from `README.md`.
- `workspace-mounts`: Keep quick `--container-git-worktree` usage in `README.md` and full parent-mount, sibling-access, shell-composition, and external-reference details in `docs/security.md`.

## Impact

- New reference-only files: `docs/templates/{README,linux,macos,windows,toolchains,mirrors,security}.md.tmpl`, `agent/readme-notes.md`, `tools/render_docs.py`, `tests/test_render_docs.py`.
- Generated user documentation in `sandbox-container`: `README.md` (rewritten from ~1,396 lines to ~110–140 lines) and `docs/{linux,macos,windows,toolchains,mirrors,security}.md`.
- Modified shared/reference files: `launcher/core.sh`, `launcher/windows/core.ps1`, `tools/propagate.py`, `tools/windows-validate.ps1`, `docs/propagation.md`, `docs/setup.md` (stale links only), `tests/test_propagate.py`, `docs/validation.md`, `docs/network-contract.md`.
- Because `launcher/core.sh` and `launcher/windows/core.ps1` change (error pointer update) alongside `docs/templates/`, closing this change produces `sandbox-ref-50`, allowing a single `sandbox-ref-38 -> sandbox-ref-50` propagation pass to deliver the new templated docs together with macOS, SELinux, and catalog-removal updates to all five sibling wrappers.
