# Open items

Updated: 2026-12-23

Open follow-ups and backlog. Each item names the record or change it comes
from. When an item closes, record the result there, then remove the item here.
The user reviewed every item on 2026-12-22 and dropped those that serve no
Windows or macOS use or add no information: record "Open items review
(2026-12-22)" in `hull-core` `docs/validation.md`.

## Host runs of the next product release

They resolve every pending host follow-up from `hull-ref-19` to the new
reference ("Open items review (2026-12-22)"). Record them in the new release
record.
- `tools/release-run.sh <new reference>` on WSL and on the macOS Podman
  Machine, all modes in full. Follow the [host run procedure](../../../docs/propagation.md#releases).
  They cover the whole `--guard` mode
  (`fix-non-dumpable-guard-tests`, `add-relay-memory-denial-test`), the mirror
  CONNECT gate and mirror runtime case (`add-acl-tunnel-grants`) and the
  engine cases (`always-start-session-engine`,
  `tune-session-engine-capacity`,
  [`align-nested-task-limit`](../../../docs/validation.md#change-align-nested-task-limit-2026-12-23)).
  - On the macOS Podman Machine (SELinux), check that the guard tests'
    privileged observer works. If an engine refuses it, a new change decides.
  - Follow the procedure's image pull step on each host and record the
    images it pulled ("Mac host run procedure fixes (2026-12-22)", "Host
    run follow-ups review (2026-12-23)").
  - [Host and harness validation](../../../docs/validation.md#change-host-runs-on-wsl-and-macos-2026-12-22).
- `tools/adoption-run.sh` for each wrapper from `hull-ref-15` to the new
  reference, on WSL or the macOS Podman Machine. It covers the
  `hull-ref-21` adoptions' unavailable cases:
  `SessionEngineTests`, the full `--setup-runtime`, `--qualification` and
  `--network`, and the `RuntimeTests` cases that need three containers. They cover the `hull-opal` qualification and network modes
  against its current Rovo Dev policy and the `hull-cobalt` cases of
  "Antigravity CLI update (2026-12-20)".
- Windows: `tools/windows-validate.ps1` on Windows PowerShell 5.1 from `main`
  (the Node.js 24.24.0 recipe).
- Mac: the Apple Silicon checklist, and the candidate self-check and
  published-release verifier for the seven products (`verify-archives-on-macos`).
- Engine sessions on Windows and on the Mac (`always-start-session-engine`),
  in one pass per host with the installed release: a default session and
  one with `<P>_ENGINE=0` (`$env:<P>_ENGINE='0'` on Windows), each timed,
  unrestricted and offline, next to the S2 results. On the Mac, also add
  the first image toolchain from another shell during a session and run it
  there without a restart. Record: "Host run follow-ups review
  (2026-12-23)".

## Candidate changes

- **`AF_VSOCK` control of `test_guard`** (found 2026-12-23). The unguarded
  positive control of `test_existing_late_sockets_and_aliases_across_bind_roots`
  creates an `AF_VSOCK` socket, which the standard OCI seccomp profile of
  current engines denies with `EPERM`. The WSL and macOS release runs fail
  `--guard` until a shared test fix under a new `hull-ref` reports that step
  as not applicable. Fix it before the next product release. Record:
  "Windows Podman Machine `--guard` run (2026-12-23)".
- **Exec exit status through the Docker-compatible API**
  (`tune-session-engine-capacity`, chosen 2026-12-23). The requirement
  "Prompt cleanup of finished exec sessions" of `session-container-engine`
  lets a client read an exec session's exit status until the engine cleans
  it up, 15 seconds after the exec ends, but
  `test_exec_sessions_release_their_engine_tasks` reads it only through
  `podman exec`. A new `SessionEngineTests` case creates, starts and
  inspects an exec of `sh -c 'exit 3'` with `curl` through `$DOCKER_HOST`
  (`POST /containers/{id}/exec`, `POST /exec/{id}/start`,
  `GET /exec/{id}/json`) and expects `ExitCode` 3 with `Running` false. It
  replaces the manual check with a client such as Testcontainers, and can
  share a reference tag with the `AF_VSOCK` fix. Record: "Host run
  follow-ups review (2026-12-23)".
- **`hull-opal` nested systemd guide** (found 2026-12-23). The "ARM64 nested
  systemd check" section of its `docs/setup.md` runs
  `test_systemd_runs_in_nested_containers`, which its `tests/test_runtime.py`
  does not define. A documentation maintenance update removes or replaces
  the section. Record: "Adoption of `hull-ref-22`" in `hull-opal`.
- **ACLI deprecation** (`hull-opal`): the ACLI 1.3.43 help announces that
  Atlassian will deprecate ACLI in favor of the Teamwork Graph CLI (`twg`). A
  later change evaluates the move.
