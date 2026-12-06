# Design

## Context

See proposal.md for the motivation. The behavior to document already ships in `hull-ref-1`:

| | macOS (`launcher/macos/machine.py`) | Windows (`launcher/windows/machine.ps1`) |
| --- | --- | --- |
| Lease directory | `~/.local/state/hull/machines/<machine>/` | `%LOCALAPPDATA%\hull\machines\<machine>\` |
| Lifecycle lock | `lifecycle.lock`, exclusive `flock`, blocking wait | `lifecycle.lock` opened with `FileShare.None`, 100 tries 100 ms apart |
| Session lock | `sessions/<pid>-<uuid>.lock`, created exclusively (`0600`) and held with exclusive `flock` | `sessions\<pid>-<guid>.lock`, `CreateNew`, `FileShare.None`, `DeleteOnClose` |
| Live test | non-blocking `flock` fails; a lockable file is stale and is removed | open with `FileShare.None` and `DeleteOnClose` fails; an openable file is stale and is deleted |
| Join | lifecycle lock, refuse another running machine, refuse a missing machine, session lock, start if stopped, release lifecycle lock | same, with `podman.exe` |
| Leave | lifecycle lock, remove own session lock, stop when no live session lock remains, release lifecycle lock | same |
| `podman machine` calls | standard input closed; `CONTAINER_HOST`, `CONTAINER_CONNECTION`, `DOCKER_HOST` removed | same |

The lease is keyed by machine name, not by wrapper. Every wrapper therefore already shares one lease per machine.

Setup also reads the lease:
- **macOS:** it refuses a host CA import change, or a recreation for disk or volumes, while another session lock is live.
- **Windows:** it refuses a host CA import toggle while another session lock is live.

Existing shared tests already hold a session lock from a foreign process:
- `tests/test_macos_launcher.py`: concurrent sessions, stale cleanup after `SIGKILL`, and setup refusal;
- `tests/windows/shim_tests.ps1`: "Concurrent sessions and stale lock cleanup", and the CA toggle refusal.

The guides `docs/macos.md`, `docs/windows.md` and `docs/toolchains.md` are rendered from `docs/templates/*.md.tmpl` by `tools/render_docs.py`. `tools/propagate.py` renders the same templates into each wrapper at adoption.

## Goals / Non-Goals

**Goals:**
- Give kit authors a precise, stable description of the lease, sufficient to implement it in Python (macOS) and PowerShell (Windows) without reading launcher code.
- Make the "host engine" wording of the `add` error understandable on macOS and Windows.

**Non-Goals:**
- No change to launcher, setup or shared test code, and no reference tag.
- No helper command in the wrappers for host tools. Exploration rejected that option, because it would need a release, adoption in five wrappers and a wrapper on the kit's `PATH`.
- No new wording for the `add` error itself. That is a shared-file change, left for a later release.

## Decisions

### D1. The current behavior is the contract

The documentation describes the `hull-ref-1` implementation as it is. The requirements in `specs/macos-launcher`, `specs/windows-launcher` and `specs/toolchain-library` fix it as an interface.

**Alternative considered:** a separate, simplified protocol for tools, such as a marker file. Rejected: wrappers would need code to honor it, and two protocols could disagree about whether the machine is in use.

### D2. What the contract fixes and what it leaves to each participant

**Fixed by the contract:**
- **Paths:** the directory paths, keyed by machine name; `lifecycle.lock`; the `sessions` directory.
- **Lease files:** any file name ending in `.lock` counts. The recommended form is `<pid>-<random hex>.lock`, created exclusively.
- **Locking:** the locking primitives and the liveness rule. Any program may remove an unlocked lease file, but only while it holds the lifecycle lock.
- **Order of steps:** the join and leave steps in the order above.
- **Lifecycle lock duration:** the lifecycle lock is held only for a transition and never while the machine is in use. A tool that kept it during a build would block wrapper launches:
  - on macOS, indefinitely;
  - on Windows, until their 10-second wait fails.
- **Refusals:** refuse another running machine without stopping it. That machine is any other entry of `podman machine list --format json` whose `Running` or `Starting` is true; a trailing `*`, which marks the default connection, is stripped from `Name` before comparing. Refuse a missing dedicated machine and point to `--hull-setup`.
- **Standard input:** `podman machine` commands run with standard input closed. With a terminal as input, `podman machine start` can wait for an answer about the default connection.

**Left to each participant:**
- timeouts (the wrappers use 180 s to start and 90 s to stop on macOS);
- message wording;
- whether a failed stop is a warning or an error. Both wrappers report it as a warning and keep their exit status.

### D3. Where the contract is written

- **Platform guides:** each of `docs/templates/macos.md.tmpl` and `docs/templates/windows.md.tmpl` gets a section "Machine lease for host tools", next to the existing "Automatic start and stop across wrappers" bullet. The platform details stay with the platform guide, and the rendered guides reach the wrappers at their next adoption.
- **`docs/launcher-contract.md`:** already lists both layouts: the Windows one under the Windows entry, and the macOS one in "macOS dedicated Podman Machine lifecycle". Each gains a note that the layout is a host-tool contract. Changing it breaks kits, so it needs a change to these requirements and to the kits that join the lease.
- **`docs/templates/toolchains.md.tmpl`:** the "Image recipes" section gains a paragraph on local images on machine hosts. It covers where to build, the meaning of "host engine" in the `add` error, and what to do when an image was built in `podman-machine-default` (rebuild in `hull`). It links the two lease sections.

**Alternative considered:** a new `docs/templates/machine-lease.md.tmpl`. Rejected: one more rendered file in every wrapper for two short sections that belong to the platform guides.

### D4. Evidence without new tests

The scenarios describe behavior that existing shared tests already exercise with a lock held by another process. Adding tests to shared files would make this a shared-file change that needs a tag.

The change therefore:
- runs `test_macos_launcher` in the session, as the evidence for the macOS scenarios;
- records the PowerShell shim tests as available only with the pinned PowerShell image, or on Windows;
- leaves conformance testing of a tool to the kits. They cross-validate their lease against this checkout's `launcher/macos/machine.py` when the reference checkout is present.

## Risks / Trade-offs

- **[Risk]** Kits copy the protocol, so a future layout change can break them silently. → **Mitigation:** the requirements make the layout an interface, `docs/launcher-contract.md` states that changing it breaks kits, and the kits' cross-validation tests fail against a changed reference checkout.
- **[Risk]** A tool that crashes after starting the machine leaves it running, as a crashed wrapper does. → **Mitigation:** the next wrapper to leave removes the stale lock and stops the machine. The guides say so.
- **[Risk]** The wrappers' rendered guides lag behind the reference until the next adoption. → **Mitigation:** the kits link the hull-core guides, which are current as soon as this change merges.
- **[Trade-off]** The PowerShell evidence is not rerun in a session without the pinned PowerShell image. The Windows code is unchanged, and its tests passed at `hull-ref-1`.

## Migration Plan

None. The documentation describes existing behavior. The wrappers receive the rendered guides when they adopt the next reference tag.
