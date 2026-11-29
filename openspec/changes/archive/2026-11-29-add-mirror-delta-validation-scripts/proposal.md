# Proposal

## Why

The automated adoption runner (`tools/adoption-run.sh`) executes synthetic and container-hosted suites inside the runtime image (`Python 3.11+`), so it never exercises real host-Python CLI commands (such as `--container-mirror verify` on Rocky Linux 9's `Python 3.9`), live public mirror traffic on no-IPv6 hosts, nested `systemd` + DNF installs, Windows-drive (`C:\...`) profile imports, or `provider` + `/mirror/` coexistence across the five sibling wrappers. Operators currently have to run these `sandbox-ref-36 -> sandbox-ref-37` delta checks manually across Rocky Linux 9, WSL, and Windows Podman Machine.

## What Changes

- Add reference-only `tools/mirror-validate.sh` to run the end-to-end `sandbox-ref-37` delta validation suite on native Linux (Rocky Linux 9), WSL, and inside a Windows Podman Machine WSL distribution (with automatic namespace re-entry through `launcher/windows/enter.sh` when invoked outside the machine's `systemd` namespaces).
- Add reference-only `tools/mirror-validate.ps1` (compatible with Windows PowerShell 5.1 and PowerShell 7) to run the matching delta validation matrix through the real `<wrapper>.ps1` Windows entry, including `C:\...` drvfs operator profile imports and workspace/worktree/Windows-entry overlap refusals.
- Make both scripts profile-driven via `<checkout>/agent/profile.json` so they work unchanged for `sandbox-container` and all five agent wrappers (`claude-container`, `codex-container`, `antigravity-container`, `opencode-container`, `pi-container`), including automatic `--container-shell` insertion, static build-context verification (`network/revisions.py`, `network/.containerignore`), live `mirror` session checks, adaptive nested `systemd` + DNF checks (with `--require-nested` / `-RequireNested` and `--no-live` / `-NoLive`), `offline` regression checks, and `provider` + `/mirror/` coexistence checks when applicable.
- Keep operator state untouched: isolate the mirror library under a private `0700` `XDG_DATA_HOME` in `tools/mirror-validate.sh`, and track/remove only script-created profiles and temporary directories in `tools/mirror-validate.ps1`.
- Add reference-only unit tests in `tests/test_mirror_validate.py` (with synthetic stubs, following `tests/test_adoption_run.py`) and document usage in `docs/propagation.md`.

## Capabilities

### New Capabilities
- `mirror-validation`: Reference-only end-to-end delta validation scripts (`tools/mirror-validate.sh` and `tools/mirror-validate.ps1`) verifying the `sandbox-ref-37` dependency mirror surface on Rocky Linux 9, WSL, and Windows Podman Machine for `sandbox-container` and the five sibling wrappers.

### Modified Capabilities
<!-- None -->

## Impact

- New reference-only scripts: `tools/mirror-validate.sh`, `tools/mirror-validate.ps1`.
- New reference-only unit tests: `tests/test_mirror_validate.py`.
- Reference-only docs: `docs/propagation.md`, `docs/validation.md`.
- Shared files and `sandbox-ref-37` are untouched; no new `sandbox-ref-*` tag is required.
