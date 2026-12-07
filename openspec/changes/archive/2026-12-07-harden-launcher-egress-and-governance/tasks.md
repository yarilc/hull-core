# Tasks

## 1. Host-to-guest boundary hardening (macOS, Windows, `TMPDIR`)

- [x] 1.1 Update `launcher/macos/entry.py` and `launcher/macos/guest.py` to block `SHELLOPTS`, `BASHOPTS`, `PS4`, `CDPATH`, `GLOBIGNORE`, `CONTAINERS_*`, `PODMAN_*`, `TMPDIR`, `LD_*`, and `DYLD_*` at both host and guest boundaries, and remove `.hull-macos-share-<token>` inside `guest.py` immediately after verifying the workspace share (keeping `unlink(missing_ok=True)` in `entry.py`'s `finally:`). Add unit tests in `tests/test_macos_launcher.py` and verify with `python3 -B -m unittest tests.test_macos_launcher`.
- [x] 1.2 Update `launcher/windows/core.ps1` and `launcher/windows/machine.ps1` to block `PODMAN_*` forwarding, require `<P>_WINDOWS_MACHINE`/`<P>_WSL_DISTRO`/`<P>_WSL_USER` to start with an alphanumeric character and reject `..`, and validate `<P>_WSL_INSTALLATION` against `..`, `/mnt/` drive paths, and non-native/untrusted WSL directories before executing `bootstrap.sh`. Add test cases in `tests/windows/shim_tests.ps1` and verify with `bash tools/powershell.sh .`.
- [x] 1.3 Add `session_dir` and `build_ca_stage` validation in `launcher/core.sh` and `setup/setup.py` rejecting `TMPDIR` values with `:`, `,`, CR, or LF and refusing paths overlapping `$workspace_mount` or agent-writable state. Add regression cases in `tests/test_launcher.py` and `tests/test_setup.py` and verify with `python3 -B -m unittest tests.test_launcher tests.test_setup`.

## 2. Egress relay & IPv6 policy hardening

- [x] 2.1 Update `network/guard.c` and `network/relay.py` so the guard and relay worker set `prctl(PR_SET_DUMPABLE, 0)` and the relay runs detached from the untrusted application's direct parent-child lineage (reparented to PID 1 `guard`, preserving exit status forwarding, signal cleanup, and loopback listeners `127.0.0.1:18080` and `127.0.0.1:18081`). Add tests in `tests/test_guard.py` / `tests/test_mux.py` confirming `/proc/<relay_pid>/mem` access is denied from the confined application and verify with `bash tests/run-runtime.sh --guard` and `--mux`.
- [x] 2.2 Update `network/policy.py` to add `'fec0::/10'` to `SPECIAL_NETWORKS` and check `is_site_local` in `public_address()`. Add unit tests in `tests/test_network_policy.py` asserting `public_address('fec0::1')` is `False` and verify with `python3 -B -m unittest tests.test_network_policy`.

## 3. Toolchain & setup resilience

- [x] 3.1 Expand `NEUTRAL_ENV` in `network/agent_profile.py` with `NODE_TLS_REJECT_UNAUTHORIZED`, `OPENSSL_CONF`, `GIT_EXEC_PATH`, `GIT_SSH_COMMAND`, `GIT_CONFIG_PARAMETERS`, `GIT_CONFIG_COUNT`, `PYTHONUSERBASE`, `PYTHONINSPECT`, `PROMPT_COMMAND`, and `CDPATH`; harden `setup/toolchains.py` `check_recipe_location()` (using `common.same_or_inside()`), `load_recipe()` (`O_NOFOLLOW | O_NONBLOCK`, `RECIPE_MAX_BYTES`, `st_nlink == 1`, `unique_object`, owner + `!(mode & 0o022)` allowing `0o644` recipes from `rocky9-systemd-toolchain` and `al2023-systemd-toolchain`), and management command `avoid` lists (`Path.cwd()`). Add unit tests in `tests/test_agent_profile.py` and `tests/test_toolchains.py` and verify both pass.
- [x] 3.2 Update `setup/common.py` so `load(..., migrate=True)` and `load_host_preferences()` gracefully reset removed/obsolete `auth` methods (and `yolo=True` without `approval_bypass_env`) to valid profile defaults with a stderr notice while keeping `load(..., migrate=False)` strict. Add unit tests in `tests/test_setup.py` and verify with `python3 -B -m unittest tests.test_setup`.

## 4. Alignment & legacy-name governance

- [x] 4.1 Update `tests/test_alignment.py` to replace `SANDBOX_` with `HULL_` in `NEUTRAL_NAME` (and its self-test) and `(?!sandbox-)` with `(?!hull-)`, and update `tools/legacy-names.py` to detect `io.(opencode|claude|codex|antigravity|pi)` label prefixes and `*_RUNTIME_TESTS` / `*_TEST_TOOLS_IMAGE` / `*_TEST_STATE_ROOT` variables (updating its deliberate-citation list where needed). Verify with `python3 -B -m unittest tests.test_alignment` and `python3 -I tools/legacy-names.py .`.

## 5. End-to-end verification and validation record

- [x] 5.1 Run `python3 -I tools/select-tests.py` for the changed files and execute the selected unit, static (`bash -n`, `tools/shellcheck.sh .`, `tools/powershell.sh .`, `tools/legacy-names.py .`, `git diff --check`, `openspec validate harden-launcher-egress-and-governance --strict`), and session-supported runtime suites in parallel via Gemini Hydrogen sub-agents; verify compatibility with `rocky9-systemd-toolchain` and `al2023-systemd-toolchain` recipes (`0o644` acceptance) and mirror `127.0.0.1:18081`.
- [x] 5.2 Record the `select-tests.py` map SHA-256, suite results, and any session-unavailable checks in `docs/validation.md`, and confirm zero leftover containers or volumes.

## Workflow follow-up

- Sync delta specs and archive `harden-launcher-egress-and-governance` after review requirements are satisfied.
- Tag `hull-ref-3` in `hull-core` and propagate shared files to `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, and `hull-slate` via `tools/propagate.py` (fixing any newly surfaced legacy symbols such as `hull-slate/tests/test_runtime.py:590` during adoption).
- Run native-host `tools/adoption-run.sh`, Apple Silicon macOS checks (verifying `.hull-macos-share-*` removal and `al2023-systemd-toolchain/tools/machine_lease.py`), and Windows PowerShell 5.1 `tools/windows-validate.ps1` as release follow-up.
