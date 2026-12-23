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
  - Prepare the pinned Rocky Linux base in the engine before the run.
    WSL uses `tests/systemd-sample.x86_64.Containerfile` and the Mac uses
    `tests/systemd-sample.aarch64.Containerfile`. Without it,
    `test_systemd_runs_in_nested_containers` skips and the run exits 1.
    On the Mac, the procedure's pull script prepares it. Its first real run
    records the images it pulled ("Mac host run procedure fixes
    (2026-12-22)").
  - [Host and harness validation](../../../docs/validation.md#change-host-runs-on-wsl-and-macos-2026-12-22).
- `tools/adoption-run.sh` for each wrapper from `hull-ref-15` to the new
  reference, on WSL or the macOS Podman Machine. It covers the
  `hull-ref-21` adoptions' unavailable cases:
  `SessionEngineTests`, the full `--setup-runtime`, `--qualification` and
  `--network`, and the `RuntimeTests` cases that need three containers. They cover the `hull-opal` qualification and network modes
  against its current Rovo Dev policy and the `hull-cobalt` cases of
  "Antigravity CLI update (2026-12-20)".
- Windows: `tools/windows-validate.ps1` on Windows PowerShell 5.1 from `main`
  (the Node.js 24.24.0 recipe), and a session with `$env:<P>_ENGINE='0'` next
  to a default one (`always-start-session-engine`).
- Mac: the Apple Silicon checklist, the first image added during a macOS
  session (`always-start-session-engine`), and the candidate self-check and
  published-release verifier for the seven products (`verify-archives-on-macos`).
- The startup time of a default session and of one with `<P>_ENGINE=0`,
  unrestricted and offline, on WSL and on the Mac, next to the S2 results of
  `always-start-session-engine`.
- Exec exit status through `DOCKER_HOST` with a Docker-compatible client such
  as Testcontainers (`tune-session-engine-capacity`).

## Candidate changes

- **`AF_VSOCK` control of `test_guard`** (found 2026-12-23). The unguarded
  positive control of `test_existing_late_sockets_and_aliases_across_bind_roots`
  creates an `AF_VSOCK` socket, which the standard OCI seccomp profile of
  current engines denies with `EPERM`. The WSL and macOS release runs fail
  `--guard` until a shared test fix under a new `hull-ref` reports that step
  as not applicable. Fix it before the next product release. Record:
  "Windows Podman Machine `--guard` run (2026-12-23)".
- **`hull-opal` nested systemd guide** (found 2026-12-23). The "ARM64 nested
  systemd check" section of its `docs/setup.md` runs
  `test_systemd_runs_in_nested_containers`, which its `tests/test_runtime.py`
  does not define. A documentation maintenance update removes or replaces
  the section. Record: "Adoption of `hull-ref-22`" in `hull-opal`.
- **ACLI deprecation** (`hull-opal`): the ACLI 1.3.43 help announces that
  Atlassian will deprecate ACLI in favor of the Teamwork Graph CLI (`twg`). A
  later change evaluates the move.
