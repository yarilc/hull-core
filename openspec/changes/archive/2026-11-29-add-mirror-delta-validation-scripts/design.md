# Design

## Context

See `proposal.md` for motivation. Both `tools/mirror-validate.sh` and `tools/mirror-validate.ps1` are **reference-only** tools living in `sandbox-container/tools/`; they are never copied by `tools/propagate.py` and do not require a new `sandbox-ref-*` tag.

Key environment constraints observed across the three target hosts:
1. **Rocky Linux 9 native:** host Python `3.9.25`, Podman `5.8.0` rootless with `systemd` cgroups (`[memory pids]`), no IPv6, installed wrapper at `~/.local/bin/<name>`.
2. **WSL native:** host Python `3.11+`, Podman rootless with `systemd` cgroups (`[cpu memory pids]`), IPv6 present, installed wrapper at `~/.local/bin/<name>`.
3. **Windows + Podman Machine:**
   - Inside `podman-machine-default`: `cgroupfs` rootless Podman, `systemd` runs in a child PID/mount namespace; invoking from a plain `wsl -d podman-machine-default` shell requires entering that namespace through `launcher/windows/enter.sh`.
   - From Windows PowerShell (`5.1` and `7`): `<checkout>\<name>.ps1` invokes `launcher/windows/core.ps1`, which intentionally blocks forwarding `XDG_*` into WSL (`$reservedPrefixes`). PowerShell 5.1 reads files without a BOM as ANSI, so `tools/mirror-validate.ps1` must stay ASCII-only with LF line endings and pass PSScriptAnalyzer (`tools/powershell.sh .`).

## Goals / Non-Goals

**Goals:**
- Provide fast (~1–2 minute), repeatable end-to-end validation of the `sandbox-ref-36 -> sandbox-ref-37` delta across all three host environments and all six repositories (`sandbox-container` + 5 wrappers).
- Catch real-host issues invisible to container-hosted synthetic suites (host Python 3.9 compatibility, live TLS/no-IPv6 upstreams, Windows drvfs `C:\...` profile import, wrapper build-context omissions, and `provider` + `/mirror/` coexistence).
- Leave operator mirror profiles, preferences, and checkout git status completely clean after every run.

**Non-Goals:**
- Replacing `tools/adoption-run.sh` or `tools/windows-validate.ps1` (those remain authoritative for `propagate.py --checklist` suites and the full Windows launcher scenario matrix).
- Automating interactive `--container-setup` / `--container-install` or requiring real agent provider credentials/API calls.
- Modifying any shared file in `network/`, `setup/`, or `launcher/`.

## Decisions

### D1: Profile-driven discovery from `<checkout>/agent/profile.json`
- Both scripts default `<checkout>` to `sandbox-container` (parent of `tools/`) and accept any sibling wrapper checkout path.
- They read `name`, `env_prefix`, `native.command`, and `authentication` from `<checkout>/agent/profile.json`:
  - `shell_args`: `('--container-shell')` when `native.command != 'bash'`, else `()`.
  - `has_provider`: true when `authentication` is a non-empty object.
  - Managed command on Linux/WSL: `--command <path>` override, else `$HOME/.local/bin/<name>`.
  - Managed preferences: `$HOME/.local/lib/<name>/current/setup.json` (read-only inspection for `network` saved mode).
  - Windows entry: `<checkout>\<name>.ps1`, reading `$HOME/.local/lib/<name>/current/setup.json` inside `$distro` (`<P>_WSL_DISTRO` or `podman-machine-default`) just like `tools/windows-validate.ps1`.
- **Alternative considered:** Hardcoding wrapper names/prefixes in a lookup table. Rejected because reading `agent/profile.json` matches `tools/windows-validate.ps1` and stays automatically accurate for all six repositories.

### D2: Zero-impact isolation strategy per platform
- **`tools/mirror-validate.sh` (Linux/WSL/inside Podman Machine):**
  - Creates a private `0700` temp root under `$HOME/.cache/` (or `$SANDBOX_MIRROR_VALIDATE_TMPDIR` for tests) containing:
    - `xdg-data/` (`0700`, exported as `XDG_DATA_HOME`) so `--container-mirror` and live sessions use an isolated mirror library without touching `~/.local/share/sandbox-mirrors`;
    - `workspace/` (holding `.sandbox-mirrors.json`);
    - `profiles/` (`0700`, holding custom `validate-mirror-langs.json` with mode `0600`).
  - Always cleans up temp dirs and `/tmp/sbx-mirror-bad-*.json` in `EXIT` trap; preserves only the per-run log directory (`$HOME/sbx-mirror-validate-<name>-<host>-<time>` or `--log-dir <dir>`).
- **`tools/mirror-validate.ps1` (Windows PowerShell 5.1 & 7):**
  - Because `core.ps1` intentionally drops `XDG_*`, the script snapshots the existing installed profile names via `<name>.ps1 --container-mirror list` before adding anything.
  - Uses unique profile name `validate-mirror-langs` for the custom 5-ecosystem Windows-drive profile, records whether `rocky9` and `al2023` were pre-existing, and removes ONLY the profiles it added in a `finally` block.
  - Creates its temporary workspace and custom profile directory beside the checkout (never under `AppData` / `$env:TEMP` to avoid sensitive-workspace refusal and 8.3 short paths, following `tools/windows-validate.ps1`), plus a nested directory inside the workspace/worktree/entry to test overlap refusals, and removes all temporary directories in `finally`.

### D3: Automatic Podman Machine namespace re-entry in `tools/mirror-validate.sh`
- At startup (unless `--no-enter` or `SANDBOX_MIRROR_VALIDATE_NO_ENTER=1` is set for unit tests), if `/proc/1/comm` is not `systemd` AND a root child-namespace `systemd` exists (matching the detection in `launcher/windows/enter.sh`), `tools/mirror-validate.sh` locates `launcher/windows/enter.sh` in the reference checkout and `exec`s itself inside the Podman Machine's namespaces.
- On native Rocky Linux 9 and systemd-enabled WSL distros, `/proc/1/comm` is `systemd`, so no re-entry occurs.

### D4: Static build-context check + 5-group test matrix with `--no-live` and `--require-nested`
- **Group 1 (Preflight & build-context):** records host Python, Podman version, cgroup manager/controllers, saved mode, and checks `Containerfile` + `.containerignore` for `network/revisions.py` and `network/.containerignore` for every `COPY`ed `mirror*.py` file from `network/Containerfile` (reusing simple Python stdlib checks runnable on Python 3.9+).
- **Group 2 (Host CLI `--container-mirror`):** `add rocky9`, `add al2023`, `list`, live `verify` (skipped under `--no-live`), negative boundary test (`/tmp` on Linux; workspace, widened worktree, and entry overlaps on Windows), custom 5-ecosystem profile (`maven`, `pypi`, `npm`, `cargo`, `go`) `add` + live `verify` (skipped under `--no-live`) + `remove`.
- **Group 3 (Live `mirror` session):** requires saved mode `mirror` or `provider` (otherwise `SKIP` with actionable setup guidance). Qualifies `<P>_NETWORK=mirror --container-qualify`, then launches a single mirror session verifying `CapEff=0`, `NoNewPrivs=1`, expected client env vars and `/opt/sandbox-egress/client/{cargo.toml,maven-settings.xml}`, direct egress blocked, 6x HTTP `403` controls + sanitized diagnostics, and (unless `--no-live`) live `repomd.xml` HTTP `200` for Rocky 9 and AL2023 plus fresh-cache `npm install ms`.
- **Group 4 (Nested `systemd` + DNF via mirror):** inspects `podman images` inside a mirror session for Rocky 9 and AL2023 target images (`rocky` / `al2023`). If absent (or `--no-live`), reports `SKIP` by default or `FAIL` with `--require-nested`. When present and live is enabled, runs Rocky 9 `dnf install tree` (`gpgcheck=1`), `--network=none` negative control, nested `podman build --pull=never --network=host`, and AL2023 split-CDN `dnf install tree` (`gpgcheck=1`).
- **Group 5 (`offline` regression & `provider` coexistence):** runs `<P>_NETWORK=offline --container-qualify` and an `offline` session verifying `127.0.0.1:18081` is unreachable and `/toolchains` is mounted read-only (when present). If `has_provider` and `savedMode == 'provider'`, runs a credential-free `provider` session confirming `127.0.0.1:18081/mirror/` serves `repomd.xml` (HTTP `200`, unless `--no-live`), rejects `POST`/traversal (HTTP `403`), and blocks direct egress.

### D5: Testability with synthetic stubs (`tests/test_mirror_validate.py`)
- `tools/mirror-validate.sh` honors `--command <path>`, `--log-dir <dir>`, `--no-enter`, and `SANDBOX_MIRROR_VALIDATE_TMPDIR` so `tests/test_mirror_validate.py` can exercise real script execution end-to-end against disposable checkouts and stub `podman`/wrapper commands without requiring a container engine or internet access (just like `tests/test_adoption_run.py`).
- Static tests also check `tools/mirror-validate.ps1` for ASCII-only content, LF endings, balanced syntax/profile loading conventions, and absence of CRLF.

## Risks / Trade-offs

- [AL2023 catalog GUID can advance on future catalog updates] -> Both scripts dynamically read the AL2023 `base_url` path from `<checkout>/setup/mirror-catalog/al2023.json` instead of hardcoding a GUID string.
- [Windows PowerShell 5.1 quoting rules across `wsl.exe`] -> Follow `tools/windows-validate.ps1` conventions: write JSON with UTF-8 without BOM (`New-Object Text.UTF8Encoding($false)`), keep single-quoted inline snippets or pass scripts safely via files in the mounted workspace to avoid PowerShell 5.1 double-quote stripping across `wsl.exe`.
- [PSScriptAnalyzer and ShellCheck images absent in offline working session] -> Run `bash -n`, `tests/test_alignment.py` (`LineEndings`), ASCII check, and `tests/test_mirror_validate.py` in the working session; list `tools/shellcheck.sh .`, `tools/powershell.sh .`, and real-host runs on Rocky 9 / WSL / Windows PowerShell 5.1 & 7 under `Follow-up after closure`.
