# Design

## Context

See proposal.md, Why. The current state that shapes the approach:

- In mirror and provider sessions, `network/session.py agent-args` runs the
  guard as `--<mode> -- /usr/bin/python3 -I /opt/hull-egress/relay.py
  [--mirror-with-provider] <application…>` (`RELAY` and `EGRESS` in
  `session.py`). It stages `relay.py`, `mux.py` and `revisions.py` read-only
  under `/opt/hull-egress`. The guard connects to the proxy socket, passes the
  channel as descriptor 3 to its only child, and closes its own copy.
- `relay.py` forks a child that forks the worker and exits, so the guard
  (PID 1) adopts the worker. The worker sets `PR_SET_DUMPABLE=0`, completes
  the multiplex handshake (each side sends `mux.MAGIC`, then reads the other's
  within 10 seconds), opens its loopback listeners and reports ready. The
  first relay process waits at most 15 seconds for that readiness, closes
  descriptor 3 and `execv`s the application. In the container that leaves
  three processes: the guard, the application and the relay worker. Only the
  worker holds the channel.
- For a non-dumpable process, the kernel allows `/proc/<pid>/fd` and
  `/proc/<pid>/mem` only to a caller with `CAP_SYS_PTRACE` in the process's
  user namespace. `/proc/<pid>/status` and `/proc/<pid>/cmdline` stay
  readable. Yama's attach restriction also refuses `/proc/<pid>/mem` to a
  caller that is not the target's ancestor, but it does not restrict the
  descriptor listing.
- `tests/test_guard.py` already has what the case needs:
  `production_command()`, the provider socket setup of
  `test_real_provider_preconnect_and_descriptor_contract`,
  `observed_container()` with its `ready` handshake, and the privileged
  observer of `fix-non-dumpable-guard-tests` (its design D1). The only
  `--guard` cases that run the relay today are the three
  `test_guarded_multiplex_*` cases. They need the proxy image and a third
  container, and the session cannot run them.
- The requirement text of "Trusted bootstrap and descriptor hygiene" is 498
  characters long, two under the 500-character limit of strict validation.

## Goals / Non-Goals

**Goals:**

- Give host evidence, under the production guard, that the relay worker is
  non-dumpable and is not the application's child. A relay that regresses on
  either property must fail the case.
- Show that the refused process is the one that holds the egress channel.

**Non-Goals:**

- Any change to `network/relay.py`, `network/guard.c`, the launcher or the
  proxy.
- Assertions on the relay worker's other descriptors, `ptrace` attach,
  `pidfd_getfd`, or a mirror-mode variant (proposal, Impact).

## Decisions

### D1. Run the shipped relay against a handshake-only peer

The case runs `production_command()` in provider mode. Its program is the
launcher's relay command (`session.RELAY`) followed by the application,
`/usr/bin/python3 -I -c <script>`. It mounts `network/relay.py`, `mux.py` and
`revisions.py` read-only under `session.EGRESS`, as `agent-args` stages them,
and the provider socket directory read-only at `/run/hull-egress`.

The test binds the provider socket as
`test_real_provider_preconnect_and_descriptor_contract` does. Both cases
share that setup through one helper. A peer thread accepts one connection,
reads `len(mux.MAGIC)` bytes and records whether they equal `mux.MAGIC`,
sends `mux.MAGIC`, then reads until end of file. The relay's channel then
starts, its listeners open, and the application starts. An idle channel does
not expire, so nothing else must cross it.

Alternatives considered:
- **Add the checks to `guarded_multiplex()`.** The proxy traffic adds nothing
  to the denial. Those cases need the proxy image and a third container, so
  the session and the two-container limit could not run them.
- **A unit test in `tests/test_mux.py`.** It calls `relay.run()` in process
  and never reaches the `__main__` fork and `prctl` path, nor the guard.
- **A stand-in relay.** It would test the stand-in, not the shipped relay.

### D2. The application finds the relay worker by its command line

The application scans `/proc`. It skips PID 1 and its own PID, and keeps the
entries whose `cmdline` has the relay path (`session.EGRESS + '/relay.py'`)
as its third argument. The worker never calls `exec`, so its command line
still names the relay. The application's own command line, after the relay's
`execv`, starts with the application. Exactly one entry must match.

From `/proc/<relay_pid>/status`, the application asserts:
- `PPid` is `1`: the guard adopted the worker, which is not the
  application's child;
- the `Uid` line equals its own: a denial cannot come from another owner.

Alternatives considered:
- **The observer finds the PID and sends it on standard input.** That needs a
  second round trip and gives no stronger evidence, because D4 checks the
  match from outside.
- **Match by process name.** Every Python process is named `python3`.

### D3. In-app assertions

Before it opens any file, the application asserts that `os.fstat(3)` fails
with `EBADF`: the relay closed the channel in its application branch, so the
worker holds the only copy. After D2, it asserts two denials on the worker,
each a `PermissionError` with `errno.EACCES`:
- `os.listdir('/proc/<relay_pid>/fd')`;
- `open('/proc/<relay_pid>/mem', 'rb')`, the denial that the scenario names.

The listing denial is the check specific to the non-dumpable state. Under
Yama, the `/proc/<relay_pid>/mem` denial holds even for a dumpable worker,
because the worker is not the application's descendant (spike, control run).
This is the same split as design D3 of `fix-non-dumpable-guard-tests`.

The in-app denial snippet becomes a function of the PID. It serves the guard
(PID 1) in the two existing cases, with the same assertions, and the relay
worker here.

### D4. The observer confirms the refused process holds the channel

The application prints `ready <relay_pid>` and waits for one line on
standard input. `observed_container()` accepts words after `ready` and takes
an optional callback, which it calls with the container name and those words
after its guard check. The existing callers do not change, and the guard
check also runs in this session with a relay: the waiting guard keeps only
descriptor 2.

The callback runs the read-only observer
`podman exec --privileged --user 0 <name> /usr/bin/python3 -I -c …`. It
prints `os.readlink('/proc/<relay_pid>/fd/3')`, which must start with
`socket:`. The worker's descriptors are stable after readiness, so this
observer does not poll. A failure shows the observer's standard error. The
test then writes the line. The application prints its success marker and
exits 0. The peer must have recorded the handshake, and its thread must end
within its bound, because the namespace ends with the guard.

Alternatives considered:
- **No positive control.** A denial alone could come from a wrong match, such
  as another non-dumpable process. The observer ties the denial to the
  process that holds the channel.
- **Compare socket inodes with the peer's connection.** The engine's socket
  numbering is not visible from the test process, so this adds no evidence.

### D5. Bounds and cleanup

- The peer's accept bound is 20 seconds, which covers the image start and the
  relay's own 10-second handshake bound. Its end-of-file read is bounded at
  60 seconds, and the test joins the thread for at most 25 seconds after the
  container ends.
- `observed_container()` keeps its `finally` block, which removes the named
  container with `podman rm --force --time 0`. The case runs one container at
  a time.

### D6. Specification and documentation

The change has no spec delta and declares `skip_specs: true`. The requirement
and its scenario already state both properties, and the requirement text has
no room for more. Wrappers receive only the test and the documentation.

- `network/README.md` (shared): next to "The confined relay must close FD 3
  in its application exec branch", the relay worker is non-dumpable and a
  child of the guard, not of the application, so the application can neither
  list its descriptors nor open its memory.
- `docs/network-contract.md`: the sentence "The relay is confined" adds the
  same property.
- `docs/launcher-test-map.md`: a new `tests/test_guard.py` (`--guard`) row
  names the case and the requirement "Trusted bootstrap and descriptor
  hygiene (`network-egress`)".

`CHANGELOG.md` gets no entry, because no product behavior changes.

### Spike

Question: under a non-dumpable relay worker, do the planned in-app checks
hold and does the observer read the worker's descriptor 3? Would they catch a
worker that stayed dumpable?

- **Environment:** a Linux `aarch64` session, kernel
  `7.2.11-300.fc45.aarch64`, a rootless Podman 6.2.1 server with crun and
  SELinux disabled. A Podman 4.3.1 client reached it over TCP.
  `/proc/sys/kernel/yama/ptrace_scope` read `1` in the container. Image:
  `localhost/docgen:1.1.0`, with Python 3.12.
- **Command:** `podman run --rm --interactive --name … --network=none
  --pid=private --ipc=private --read-only --cap-drop=all
  --security-opt=no-new-privileges --userns=keep-id --user 1000:1000`, with
  `network/relay.py`, `mux.py` and `revisions.py` mounted read-only under
  `/opt/hull-egress`. The entry point was a Python stand-in for the guard as
  PID 1. It passed one end of a socket pair as descriptor 3, ran a
  handshake-only peer on the other end, and started `python3 -I
  /opt/hull-egress/relay.py python3 -I /spike/app.py`. The application ran
  the checks of D2 and D3 and printed `ready <pid>`. A driver then ran
  `podman exec --privileged --user 0` and `podman exec --user 1000:1000`.
  Both read `/proc/<pid>/fd` and the link of descriptor 3. A control run
  mounted a copy of `relay.py` without its `PR_SET_DUMPABLE` call.
- **Result, shipped relay:**
  - one worker matched, PID 5, with `PPid` 1 and the application's `Uid`;
  - descriptor 3 was closed in the application;
  - the application got `EACCES` on `/proc/5/fd` and on `/proc/5/mem`;
  - the privileged observer read descriptor 3 as `socket:[…]`, and the
    unprivileged observer got `PermissionError` (errno 13);
  - the peer recorded the handshake, and the container exited 0.
- **Result, control relay:** the application and the unprivileged observer
  both listed `/proc/5/fd`. `/proc/5/mem` still failed with `EACCES`, from
  Yama.
- **Limit:** the stand-in had neither Landlock nor seccomp. The case runs
  under the production guard, whose domain the worker and the application
  share.

## Risks / Trade-offs

- [The match picks the wrong process] → Exactly one match is required, never
  PID 1 or the application. The observer confirms that the match holds the
  channel on descriptor 3.
- [A dumpable relay passes the `/proc/<relay_pid>/mem` check under Yama] →
  The listing denial fails for a dumpable worker (spike, control run).
- [The relay's command line or path changes] → The case takes them from
  `session.RELAY` and `session.EGRESS`. A layout that no longer names the
  relay as the third argument gives zero matches and fails loudly.
- [An engine refuses the privileged observer, for example in the
  SELinux-enabled macOS machine] → The case fails with the observer's
  standard error. The pending `--guard` runs in the Podman machines check the
  observer for both changes. If an engine refuses it, a follow-up change
  decides, as `fix-non-dumpable-guard-tests` provides.
- [The wrappers lack the case until they adopt the next reference] → The
  record and the shared memory say so.

## Migration Plan

None: tests and documentation only. To roll back, revert the change's
commits.
