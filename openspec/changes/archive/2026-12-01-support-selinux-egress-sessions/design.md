# Design

## Context

See proposal.md for the failure. These session files come from directories that the launch or the gate creates:

| Consumer | Mounts | Source directory |
| --- | --- | --- |
| Egress proxy (`network/session.py start`) | `config` read-only, `transport` and `logs` read/write | session directory |
| Agent (`agent-args`) | `transport` and mirror `client-settings`, read-only | session directory |
| Session container engine | `hosts`, read-only | session directory (in `$TMPDIR` for offline sessions) |
| Mirror and provider probe | `qualification.json` and `cert.pem` read-only; state layouts read/write (only offline probes add `Z`) | gate scratch |
| TLS phase | `openssl` writes the phase; the fixture proxy reads `/qualification` and `qualification_proxy.py` | gate scratch and release |

The launcher creates the session directory with `mktemp -d`: in the egress runtime directory for mirror and provider, in `$TMPDIR` otherwise. In the gate, the egress runtime directory is a phase directory of the gate's scratch tree, `.<name>-qualification-<token>-*` beside the release. Offline qualification already stages or relabels everything it mounts, which is why it passed on the guest.

### Evidence from the Apple Silicon guest

The environment was the same as for `sandbox-ref-44`: Fedora CoreOS, SELinux `Enforcing`, rootless Podman 6.2.1. The release was `sandbox-ref-45`, and setup ran in mirror mode.

**Command:** run by the operator after the failed setup:
- `journalctl` filtered for AVC denials;
- `podman events` for `died` events;
- `ls -dZ` on the release and state paths.

**Result:**
- The only container AVC was `container_t:s0:c914,c978` denied `read` on `manifest.json`, `default_t`, `permissive=0`, at 18:18:23. `control.py snapshot` writes that file into `session/config`, and `network/proxy.py` reads it first.
- `sandbox-container-egress-session.6NzSgabOXf98` died with `exit=1` at 17:18:24 UTC, which is 18:18:24 in the guest's local time.
- The `releases` directory and `~/.local/state` were `default_t`.

**Correction to `sandbox-ref-44`.** That change assumed that confined containers can read unlabeled home files and are only denied `map` and writes. They cannot read them either. Running the guard needs `execute` and `map`, not `read`, so its denial showed only `map`.

## Goals / Non-Goals

**Goals:**

- Mirror sessions and mirror qualification run under enforcing SELinux. Provider mode uses the same paths.
- Labels change only on directories that the launch or the gate creates, as in `sandbox-ref-44`.
- A proxy that dies during startup is reported with its own error.

**Non-Goals:**

- Labeling the egress runtime directory itself, or adding it to the setup plan.
- Host CA trust under enforcing SELinux: the agent mounts the selected bundle from its host path. The proxy gets a copy inside the session configuration.
- Running the proxy at level `s0`, unless the follow-up shows that the agent cannot connect to a socket the proxy created.

## Decisions

1. **The launcher labels each new session directory.** Right after `mktemp -d`, the launcher calls `label_new_directory`: `chcon -t container_file_t -l s0` on the empty directory, unless it is already usable.
   - It does this when the engine reports SELinux enabled (`selinux_enabled`), in every mode, qualification probes included. The session directory belongs to the launch, not to the gate's state, so the probe exemption from `sandbox-ref-44` does not apply.
   - Every file later created in it inherits the label: the snapshot, transport, logs, client settings, `hosts` and the engine seccomp profile.
   - A failure stops the launch before any container exists, and shutdown removes the directory.
   - *Alternatives:*
     - Podman's `z` on the proxy's three mounts would not cover the agent's `client-settings` or the engine's `hosts`, and would relabel at every container creation.
     - Having setup label the runtime directory would make a persistent change and need a launch check. It would also leave the offline `$TMPDIR` session directory unlabeled.
2. **The gate labels its scratch tree.** `qualify()` creates its scratch directory beside the release. When `identity['platform']['selinux']` is true, it labels that directory before writing anything into it.
   - The phase directories, inputs, synthetic projects, state layouts, probe runtime directories and their session directories inherit the label.
   - The offline probe's staged copies and private `Z` state, and the Unix fixture's `z` project, relabel their own paths as before.
   - A failing `chcon` is a gate error carrying its message.
3. **The TLS fixture proxy runs a staged copy.** `session.py start` copies `network/qualification_proxy.py` into the session directory, with mode `0400`, and mounts it `ro,Z` through `staged_mounts`. It no longer mounts it from the release.
4. **Report a proxy that exits before readiness.**
   - **Polling.** While waiting for readiness, `start` checks the file and socket first. At most every 0.5 seconds it queries `podman inspect --format '{{.State.Status}} {{.State.ExitCode}}'`, bounded by `CHECK_SECONDS`.
   - **Exit report.** When the status is `exited`, `stopped` or `dead`, `start` reads `podman logs --tail 20` with the same bound. It then stops with one record: `egress proxy exited before readiness (status N); last output: <line> | <line>`.
   - **Sanitizing.** Control characters are removed, each line is cut to 300 characters, and the record to 2,048.
   - **Failed query.** An inspect query that fails or times out does not end the wait. The deadline report stays for a proxy that is still running.
   - Owned cleanup still removes the proxy through `stop`.
   - *Alternative:* reading the state only at the deadline would give the same report 9 seconds later.
5. **Provider mode.** There is no provider-specific code. The provider proxy, the TLS phase with the fixture policy and the agent's relay use the paths of decisions 1 to 3, and the fixture profile tests them.
   - The reference has no provider mode, so a real provider check runs after closure: `tests/run-runtime.sh --network` in the guest, never tried there, or a sibling wrapper after its adoption.

## Risks / Trade-offs

- [The proxy creates `proxy.sock` with its own MCS categories, and the agent runs with others] → In the `sandbox-ref-42` spike, containers with default labels exchanged stream, seqpacket and datagram traffic. If the follow-up shows a `connectto` or `write` denial, a new change runs the proxy at `label=level:s0`, as the Unix fixture already does.
- [`chcon` on a `$TMPDIR` that does not support labels] → `label_new_directory` first accepts a fixed-context filesystem. Otherwise the launch stops with `chcon`'s error, and only on SELinux engines.
- [Up to 20 extra `inspect` queries while waiting] → Each is bounded, and there are none once readiness appears.
- [Proxy output in the report] → Before readiness the proxy has handled no request. Its output is cut, stripped of control characters and kept on one record.
- [Further denials on paths not listed here] → The follow-up records the stage and AVC evidence. A defect then opens a new change.

## Migration Plan

No operator action is needed beyond updating the installation with setup. The labels apply to new session and gate directories. The change closes as `sandbox-ref-46`, and the sibling wrappers adopt it through `tools/propagate.py`.
