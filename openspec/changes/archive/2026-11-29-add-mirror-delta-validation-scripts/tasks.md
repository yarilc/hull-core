# Tasks

## 1. Linux / WSL / Podman Machine validator (`tools/mirror-validate.sh`)

- [x] 1.1 Create `tools/mirror-validate.sh` implementing profile discovery from `<checkout>/agent/profile.json`, automatic Podman Machine namespace re-entry via `launcher/windows/enter.sh`, isolated `0700` `XDG_DATA_HOME` and workspace cleanup, static build-context preflight (`network/revisions.py`, `network/.containerignore`), host `--container-mirror` CLI tests, live `mirror` session checks (hardening, client config, direct egress blocked, 6x HTTP `403`, live `repomd.xml` HTTP `200`, fresh-cache `npm install ms`), adaptive nested `systemd` + DNF (`gpgcheck=1`, `--network=none`, nested `podman build`, `--require-nested`, `--no-live`), `offline` regression, `provider` + `/mirror/` coexistence for agent wrappers, and per-run logs/summary with `RESULT PASS|FAIL|SKIP` lines. Verify `bash -n tools/mirror-validate.sh` passes and the script has mode `0755`.
- [x] 1.2 Add unit tests in `tests/test_mirror_validate.py` exercising `tools/mirror-validate.sh` end-to-end with stub wrapper/Podman commands (covering reference shell vs agent wrapper `--container-shell` and `provider` coexistence, build-context failure detection, isolated `XDG_DATA_HOME`, `--no-live`, adaptive nested `SKIP` vs `--require-nested` `FAIL`, mid-run failure continuation, and exit codes). Verify `tests/test_mirror_validate.py` passes on host Python 3.11 and Rocky Linux 9 `Python 3.9.25` (`c7307cfbcff9`).

## 2. Windows PowerShell validator (`tools/mirror-validate.ps1`)

- [x] 2.1 Create ASCII-only LF `tools/mirror-validate.ps1` (Windows PowerShell 5.1 and PowerShell 7 compatible) implementing the matching profile-driven `sandbox-ref-37` delta matrix through `<checkout>\<name>.ps1`, including build-context preflight, Windows-drive (`C:\...`) custom profile import and verification, workspace/worktree/Windows-entry overlap refusals, live `mirror` session checks, adaptive nested `systemd` + DNF (`-RequireNested`, `-NoLive`), `offline` regression, `provider` + `/mirror/` coexistence, snapshot/restore cleanup of only script-created profiles and temporary folders, and `RESULT` summary reporting. Verify with static checks in `tests/test_mirror_validate.py` (ASCII-only, LF, parameter/function conventions) and `tests.test_alignment.LineEndings`.

## 3. Documentation and working-session verification

- [x] 3.1 Document `tools/mirror-validate.sh` and `tools/mirror-validate.ps1` usage for Rocky Linux 9, WSL, and Windows Podman Machine in `docs/propagation.md` (and note their reference-only status), and verify `tests.test_alignment`, `tests.test_propagate`, `tests.test_adoption_run`, `tests.test_mirror_validate`, `bash -n`, `git diff --check`, and `openspec validate add-mirror-delta-validation-scripts --strict` all pass; record the working-session results in `docs/validation.md`.

## Follow-up after closure

- Run `bash tools/shellcheck.sh .` and `bash tools/powershell.sh .` on a host with the pinned linter images (Rocky Linux 9 or WSL).
- Run `bash tools/mirror-validate.sh` on native Rocky Linux 9 (`Python 3.9.25`) and on WSL against `sandbox-container` (at `sandbox-ref-37`) and against each sibling wrapper after propagation.
- Run `.\tools\mirror-validate.ps1 -Checkout <checkout>` on Windows PowerShell 5.1 and PowerShell 7 against `sandbox-container` and each sibling wrapper after propagation.
