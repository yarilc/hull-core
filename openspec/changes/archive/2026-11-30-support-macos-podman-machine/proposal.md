# Proposal

## Why

Developers on Apple Silicon need the same Podman-based sandbox workflow available on Linux and Windows. Podman Machine provides a Linux guest on macOS, but the current launcher has no macOS entry path and the restricted guard only admits x86_64.

## What Changes

- Add a macOS launcher path for an existing, running rootless Podman Machine on Apple Silicon, with `libkrun` as the initial validation target. Use the existing managed setup and launch inside the Linux guest.
- Share the selected project with the session, preserve Git worktree access and terminal behavior, and keep the installation, private state and egress controls on protected guest storage.
- Add a native Linux `aarch64` guard and architecture-bound qualification for `offline`, `mirror` and, for wrappers with an authentication profile, `provider` mode. Keep `offline` as the reference wrapper default.
- Verify the native image inputs for the reference setup and session engine. Make the toolchain catalog select reviewed native inputs where available and report recipes without a compatible variant.
- Prepare an Apple Silicon verification checklist covering setup, restricted launch, the mirror and nested systemd. Validate the reference first, then adopt the shared reference in Codex through a separate change.

## Capabilities

### New Capabilities

- `macos-launcher` — managed setup and session entry from macOS into a selected rootless Podman Machine.

### Modified Capabilities

- `network-egress` — native aarch64 enforcement, host-facing transport checks and architecture-bound qualification.
- `shared-launcher` — agent-neutral macOS dispatch, guest bootstrap and shared entry tests.
- `toolchain-library` — architecture-aware selection and diagnostics for the reviewed toolchain catalog.

## Impact

- Shared launcher entry, setup release inputs, platform admission, guard build and verification, proxy readiness, and qualification records.
- Digest-pinned runtime, proxy, guard-build and session engine image inputs and reviewed toolchain catalog recipes.
- Reference documentation, shared registry and launcher tests, and the reference adoption checklist.
- First release scope is Apple Silicon with `libkrun` as the measured provider. Mac hardware validation is follow-up after closure in the current Windows Podman Machine working session.
