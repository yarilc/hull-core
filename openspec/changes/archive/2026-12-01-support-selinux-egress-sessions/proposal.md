# Proposal

## Why

On the Apple Silicon Podman Machine with SELinux `Enforcing`, `sandbox-ref-45` setup in mirror mode failed in the qualification gate. The error was `egress proxy unavailable: readiness deadline expired; check immutable image and policy`. The guest evidence shows what happened:

- `container_t` was denied `read` on `/config/manifest.json`, which is labeled `default_t`;
- one second later the session's egress proxy container exited with status 1;
- the session helper then waited out its 10-second readiness deadline.

The proxy's `config`, `transport` and `logs` mounts come from the session directory, which the launch creates without a label. In the gate that directory lies inside the gate's scratch tree, and outside the gate inside the egress runtime directory. Both are in the guest home.

This also corrects an assumption of `sandbox-ref-44`: confined containers cannot read unlabeled home files either, not only map or write them. The guard's exec had stopped at `map`, which hid this. Mirror and provider sessions, their qualification phases and the session container engine all mount files from such directories. The message also hid the proxy's exit, so finding the cause needed another round of guest logs.

## What Changes

- **Session directory.** On engines with SELinux enabled, every launch gives its new session directory the shared container label before creating anything in it, qualification probes included. Its files inherit the label: the proxy's configuration, transport and logs, the agent's transport and mirror client settings, and the session engine's `hosts` file.
- **Gate scratch.** On such engines, the qualification gate gives its own scratch directory the shared label when it creates it. Its fixtures, inputs, state layouts and probe runtime directories inherit it. The TLS fixture proxy mounts a staged copy of its release program.
- **Proxy startup diagnostics.** When the session's proxy exits before readiness, session start stops at once. It reports the proxy's exit status and a bounded, sanitized tail of its output. The deadline message is kept for a proxy that is still running without becoming ready.
- **Provider mode.** The shared code covers provider mode with the same paths, which the fixture profile exercises. The reference profile has no provider mode, so a real provider session needs a sibling wrapper's adoption or the network runner on the guest. Both are follow-up after closure.
- **Documentation and validation:**
  - Update the README security section, `network/README.md` and `docs/launcher-contract.md`.
  - Record the mirror result in the `sandbox-ref-45` section of `docs/validation.md`, together with its other Apple Silicon follow-up results, still uncommitted on `main`.
  - Record the working-session checks for closure as `sandbox-ref-46`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `container-isolation`: the launch input requirement for SELinux hosts also labels the session directory the launch creates.
- `network-egress`: new requirements for egress sessions and their qualification under enforcing SELinux, and for diagnostics when the proxy exits before readiness.

## Impact

Affected areas:

- **Launcher:** session directory creation in `launcher/core.sh`.
- **Session helper:** proxy start, readiness and the TLS fixture's staged program in `network/session.py`.
- **Gate:** scratch creation in `network/qualify.py`.
- **Tests:** `test_launcher.py`, `test_session.py` and `test_qualification.py`.
- **Documentation:** README, `network/README.md`, `docs/launcher-contract.md` and `docs/validation.md`.

Unchanged: the proxy image and program, policy and mirror inputs, the guard, setup labeling and the workspace contract. All files are shared, so the sibling wrappers adopt the change through `tools/propagate.py`.
