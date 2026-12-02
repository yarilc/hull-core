# Design

## Context

See `proposal.md` for motivation and scope.

All six repositories (`sandbox-container`, `claude-container`, `codex-container`, `opencode-container`, `pi-container`, `antigravity-container`) already declare every wrapper-specific identifier, image name, state directory, environment prefix, native command, and provider authentication method (including exact allowed hosts) in `agent/profile.json`, parsed strictly by `network/agent_profile.py`. Meanwhile, `tools/propagate.py` already manages copying shared directories (`launcher/`, `network/`, `setup/`) and shared tests from a `sandbox-ref-N` tag to each wrapper and updating current-state references.

`tests/test_reference_copy.py` enforces byte-identity only over `CLOSED_DIRECTORIES = ('launcher', 'network', 'setup')` and `SHARED_TESTS`. `README.md` and `docs/*.md` sit outside those closed directories, so rendering target-specific user guides into `README.md` and `docs/` fits cleanly alongside existing propagation guarantees.

## Goals / Non-Goals

**Goals:**
- Reduce `README.md` to a concise (~110–140 line) Quick Start landing page where an operator can install and run on Linux/WSL, macOS (Apple Silicon), or Windows (PowerShell) in a few lines.
- Organize deep user documentation into six topic-focused guides (`docs/linux.md`, `docs/macos.md`, `docs/windows.md`, `docs/toolchains.md`, `docs/mirrors.md`, `docs/security.md`) while keeping contracts and maintainer docs (`docs/setup.md`, `docs/network-contract.md`, `docs/validation.md`, `docs/propagation.md`, `docs/launcher-contract.md`) linked in a compact footer.
- Maintain a single, agent-neutral template set in `sandbox-container/docs/templates/*.md.tmpl` and render target-specific copy-pasteable docs using Python 3.9+ stdlib (`tools/render_docs.py`) driven by `<target>/agent/profile.json` and optional `<target>/agent/readme-notes.md`.
- Integrate templated doc rendering into `tools/propagate.py` (dry-run and `--apply`) whenever `<new>` contains `docs/templates/`, failing closed on any unresolved placeholder or invalid profile before touching target files.
- Reflect real Apple Silicon findings in the macOS Quick Start and `docs/macos.md`: Homebrew installation (`brew update && brew install podman`), pre-`init` `~/.config/containers/containers.conf` volume mapping, and preliminary `~/.local/bin` PATH setup in `~/.zshrc` (plus shell profile on Linux/WSL).

**Non-Goals:**
- Rewriting `docs/setup.md`, `docs/network-contract.md`, `docs/launcher-contract.md`, `docs/launcher-test-map.md`, or `docs/validation.md` (only fixing stale links if needed).
- Introducing a third-party templating dependency (such as Jinja2) or copying raw `.tmpl` files into sibling wrappers.
- Propagating `sandbox-ref-38 -> sandbox-ref-50` into the five sibling wrappers during this change (propagation stays a separate follow-up pass after `sandbox-ref-50` is tagged).

## Decisions

### 1. Seven templates under `docs/templates/` rendered by stdlib `tools/render_docs.py`
**Decision:** Place seven templates in `sandbox-container/docs/templates/`:
- `README.md.tmpl` -> `README.md`
- `linux.md.tmpl` -> `docs/linux.md`
- `macos.md.tmpl` -> `docs/macos.md`
- `windows.md.tmpl` -> `docs/windows.md`
- `toolchains.md.tmpl` -> `docs/toolchains.md`
- `mirrors.md.tmpl` -> `docs/mirrors.md`
- `security.md.tmpl` -> `docs/security.md`

Render them with a dedicated Python 3.9+ stdlib module `tools/render_docs.py` using explicit `{{TOKEN}}` substitution (scalar fields from `network/agent_profile.py` plus a small closed set of deterministic markdown block builders).

**Rationale:** Avoids external dependencies, keeps templates readable as plain Markdown, guarantees deterministic LF output on Python 3.9–3.12, and makes it trivial to fail closed whenever any `{{...}}` token is unknown or left unexpanded.

**Alternatives considered:**
- *Neutral unrendered guides copied verbatim to wrappers*: forces operators on wrappers to mentally substitute `<wrapper>` / `<PREFIX>` in every command.
- *Jinja2 or custom control-flow DSL inside templates*: unnecessary dependency/complexity when only 6–7 small profile-driven blocks vary between the shell reference and agent wrappers.
- *Hand-maintained README per wrapper*: reintroduces 6-way Quick Start drift.

### 2. Closed token and derived-block contract
**Decision:** `tools/render_docs.py` loads `<target>/agent/profile.json` via `network/agent_profile.py` and builds a fixed dictionary:
- **Scalar tokens:** `NAME`, `DISPLAY_NAME`, `WRAPPER_SH`, `WRAPPER_PS1` (`<name>.ps1`), `ENV_PREFIX`, `AGENT_IMAGE`, `PROXY_IMAGE`, `TOOLCHAIN_IMAGE`, `ENGINE_IMAGE`, `STATE_NAME`, `NATIVE_HOME`, `NATIVE_COMMAND`, `CONFIG_DIR_ENV`, `CONFIG_HOME`, `GENERATED_NOTICE`.
- **Derived blocks (pure Python helpers in `tools/render_docs.py`):**
  - `HERO_SUMMARY`: concise 2–3 line summary tailored to shell (`native.command == 'bash'`) vs agent CLI (`claude`, `codex`, `opencode`, `pi`, `agy`).
  - `EVERYDAY_USAGE_ROWS`: compact table rows covering normal session launch, running a shell/command (`-c` vs `--container-shell -c`), `--container-git-worktree`, `--container-toolchain`, `--container-mirror`, `--container-setup`, and `--container-help`.
  - `NETWORK_AND_AUTH_SECTION`: compact 3-row (shell) or 4-row (agent) network modes table; when `profile.auth` is non-empty, renders each auth method's description, login command or `credential_env`, exact `hosts` list, and the mandatory concise residual-exfiltration warning (stating that `offline` has no external channel); when `profile.auth` is empty, states `offline` is the default, `provider` is not offered, and wrappers document their own provider hosts.
  - `AGENT_NOTES`: trimmed contents of `<target>/agent/readme-notes.md` (with heading/spacing normalized) when present, or empty string when absent.
  - `DIRECT_LAUNCH_SECTION`: direct checkout invocation behavior (reference `offline` default vs agent setup-guidance exit) and explicit `unrestricted` + `MAINTENANCE=1` example for `docs/linux.md`.
  - `WORKTREE_SHELL_EXAMPLE`: worktree composition example (`--container-git-worktree -c ...` on shell vs `--container-git-worktree --container-shell -c ...` on agent wrappers) for `docs/security.md`.
  - `STATE_AND_APPROVAL_DETAILS`: config home, `CONFIG_DIR_ENV`, optional `shared_dirs` (`private_shared_dirs`), and optional `approval_bypass_env` for `docs/security.md`.
  - `CONTRACTS_FOOTER`: compact footer linking `docs/setup.md`, `docs/network-contract.md`, `docs/validation.md`, plus `docs/propagation.md` and `docs/launcher-contract.md` when rendering the reference (or naming `sandbox-container` tag `<reference_tag>` when rendering a wrapper).

Any unknown `{{...}}` token in a template or any `{{...}}` remaining after substitution raises a fatal error before writing files.

### 3. `tools/propagate.py` integration without breaking legacy tags
**Decision:**
- Inspect `new_files` for entries matching `docs/templates/*.md.tmpl`.
- If none exist (e.g., older tags or existing `tests/test_propagate.py` fixtures), skip template rendering completely so existing behavior stays unchanged.
- If templates exist at `<new>`:
  - Read every template blob from `<new>` via `git show <new>:<path>`.
  - Render all outputs in `plan()` against `<target>/agent/profile.json` and optional `<target>/agent/readme-notes.md` (passing `reference_tag=new`, `reference_commit=new_commit`, `is_reference=False`) so dry-run validates everything and prints `rendered docs: ...` without modifying the target.
  - Exclude paths produced by templates (such as `README.md`) from the legacy regex `DOCUMENTS` tag-rewriting pass while preserving `DOCUMENTS` rewriting for non-templated docs (`AGENTS.md`, `CONTRIBUTING.md`, `docs/setup.md`, `docs/network-contract.md`).
  - Write rendered files atomically (`0o644`, LF endings) during `apply()`, without copying `docs/templates/` or touching `MANIFEST` / `CLOSED_DIRECTORIES`.

### 4. macOS Quick Start and `docs/macos.md` grounded in Apple Silicon testing
**Decision:**
- Present Homebrew (`brew update && brew install podman`) as the recommended Podman installation method on Apple Silicon, explicitly noting that the desktop/app installer has shown issues in practice.
- Show writing `~/.config/containers/containers.conf` (`[machine]` `volumes = ["/Users:/Users", "/Volumes:/Volumes"]`) before `podman machine init && podman machine start` so project directories, toolchain recipes, and mirror profiles share matching absolute paths automatically.
- Show adding `~/.local/bin` to `PATH` (`export PATH="$HOME/.local/bin:$PATH"` in `~/.zshrc` on macOS and shell profile on Linux/WSL) as a preliminary Quick Start step so the managed command works immediately after `--container-setup`.
- In `docs/macos.md`, document how to narrow `volumes` in `containers.conf` or use `podman machine init --volume` for operators who want tighter VM-level mount scope, while keeping the mount-root non-group-write rule, `known_hosts` reset, multi-machine env vars, and verification checklist.

### 5. Reference-only drift, neutrality, and link checks (`tests/test_render_docs.py`)
**Decision:** Keep `docs/templates/` out of `SHARED_DIRECTORIES` (never copied to wrappers) and add `tests/test_render_docs.py` in `sandbox-container` to verify:
1. Zero agent identifiers (reference or sibling) appear in `docs/templates/*.md.tmpl`.
2. `tools/render_docs.py --check` passes on `sandbox-container` (committed docs match rendered output byte for byte).
3. Rendering succeeds against both `sandbox-container` and a fixture agent profile (with `auth` hosts, `approval_bypass_env`, `shared_dirs`, and `agent/readme-notes.md`) with zero leftover `{{...}}` tokens, concise `README.md` size, required disclosures, and valid relative Markdown links across all rendered files.
4. Unknown or unexpanded placeholders fail closed without writing files.

## Risks / Trade-offs

- **[Risk] Manual edits to rendered `README.md` or `docs/*.md` in a wrapper are overwritten on the next propagation** → Mitigation: prepend an HTML comment (`<!-- Generated from sandbox-container docs/templates/...; put wrapper-specific notes in agent/readme-notes.md -->`), document the rule in `docs/propagation.md`, and give every wrapper an explicit `agent/readme-notes.md` escape hatch.
- **[Risk] Splitting deep content out of `README.md` breaks references in code or tests** → Mitigation: update the two delegation error strings (`launcher/core.sh`, `launcher/windows/core.ps1`), `tools/propagate.py` (`MACOS_STEP`), `tools/windows-validate.ps1` comment, and `docs/setup.md` stale links; verify all relative Markdown links programmatically in `tests/test_render_docs.py`.
- **[Risk] Broader default `containers.conf` volumes (`/Users:/Users`, `/Volumes:/Volumes`) could be misunderstood as exposing all of `/Users` to containers** → Mitigation: explicitly clarify in `docs/macos.md` that those volumes are shared with the Podman Machine VM only while each sandbox container mounts only the current project directory, and show how to narrow `volumes` to specific workspaces.
- **[Risk] `launcher/core.sh` and `launcher/windows/core.ps1` edits alter shared files** → Mitigation: run the full unit suites across Docgen Python 3.12, host Python 3.11.2, Rocky Linux 9 Python 3.9.25, and ShellCheck 0.11.0, and tag `sandbox-ref-50` after review/archive.
