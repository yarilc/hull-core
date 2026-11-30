# Tasks

## 1. Native inputs and restricted enforcement

- [x] 1.1 Resolve the pinned runtime, proxy, guard-build and engine base manifests for native aarch64 and x86_64. Update incompatible required pins through the existing maintenance procedure and record the selected platforms and digests. Verify the image-pin suite and the preflight refusal for missing or incompatible required inputs.
- [x] 1.2 Implement native aarch64 platform eligibility, guard build and verification alongside x86_64. Add platform and guard tests for normalized architecture names, matching and mismatched ELF identities, blocked or unknown prerequisites and both native filter variants. Compile the target guard with available pinned build inputs and document the architecture and ABI requirements in the guard and setup guides.
- [x] 1.3 Carry the guard and architecture identity through setup, proxy manifests and readiness, and qualification reports. Test crossed or stale identities, protected report reuse, and fail-closed preparation in the offline, mirror and synthetic provider fixtures. Preserve the reference profile's offline default.
- [x] 1.4 Extend the protected qualification for guest-to-host connectivity and guest-visible alternate transports. Use the existing credential-free fixtures and verify explicit denials and controlled positive cases with the available runners. Document the evidence required for a measured macOS installation.

## 2. macOS launcher and managed setup

- [x] 2.1 Add the thin Darwin dispatch and shared macOS helpers, with help before engine access and bounded selection of an existing local rootless machine. Test unavailable, unexpected, rootful and wrong-architecture machines with synthetic machine metadata. Document native Apple Silicon, the initial libkrun target and the required host and guest tooling.
- [x] 2.2 Route first-run setup and managed launches into protected guest storage, including the guest bootstrap in the release inputs. Verify missing installation, cancellation, rollback, protected state, and guest-local service checks in synthetic setup and launch tests. Document the setup entry path and the operator-controlled launch location on the Mac.
- [x] 2.3 Implement and test same-path workspace and worktree sharing, permissions and overlap refusal for the host entry, machine control data and protected guest paths. Include spaced and Unicode paths, alias and case handling, and unmatched shares. Document how to use an existing narrow share and configure the worktree parent.
- [x] 2.4 Implement and test argument and environment transfer, private control requests, separate streams, TTY selection, resize, signal and exit-status forwarding, and cleanup. Exercise fake-transport pipe and PTY cases and check that forwarded credentials are absent from command arguments, writable workspace and diagnostics.
- [x] 2.5 Register the shared macOS files and tests for reference propagation. Update the propagation checklist to include the thin entry and macOS follow-up. Run alignment and propagation tests plus the repository's static shell checks for the new entry files.

## 3. Native catalog and nested-engine inputs

- [x] 3.1 Audit the reviewed catalog sources by Linux architecture and add or reuse compatible pinned variants. Verify native variant selection, unchanged x86_64 selection, missing ARM64 variants rejected before fetch, and preserved language mirror notes and registry suggestions. Document the supported recipes and constraints on architecture-specific RPM mirror routes.
- [x] 3.2 Select a digest-pinned native ARM64 systemd image for the disposable nested-engine check. Verify the documented architecture and input digest and exercise available image-library and engine containment checks. Document the test invocation and applicable cgroup prerequisites.

## 4. Working-session integration

- [x] 4.1 Run the available shared launcher, setup, guard, qualification, mirror, toolchain and wrapper integration checks in this session. Use the existing Linux and Windows regression fixtures and runner modes where available. Record results and precise reasons for unavailable environments or checks in `docs/validation.md`. Verify strict OpenSpec validation and whitespace integrity.

## Follow-up after closure

- On Apple Silicon with rootless `libkrun`, record macOS, Podman, guest kernel, architecture, Landlock ABI, backend and image identities. Run guided setup and repeat launch, check a mapped workspace and Git worktree, interactive TTY, pipe, resize, interrupt, exit status, disconnect and cleanup.
- On the same Mac, qualify `offline` and `mirror`, verify the host-facing network and IPC boundary, verify an allowed read and a denied mirror request, start a native nested systemd container, and record results per target and revision.
- Run the applicable reference checks on native Linux, WSL and Windows using the existing follow-up workflow. File a separate change for defects found outside the working session.
- Adopt the resulting reference tag in Codex through a separate change and run a macOS provider session with an API call after that adoption.
