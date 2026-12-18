# Design

## Context

See proposal.md, Why. The current state that shapes the approach:

- `tests/run-runtime.sh --guard` runs `tests/test_guard.py` inside a runner
  container from the runtime image. That container gets the engine's Unix
  socket and `--userns=keep-id`. The tests start the guarded containers
  through that socket, so their processes live in other PID namespaces, which
  the test process cannot see in its own `/proc`.
- `production_command()` starts each guarded container with
  `--pid=private`, `--cap-drop=all`, `--security-opt=no-new-privileges`,
  `--read-only` and the caller's identity. The guard is PID 1, and the
  application is its only child.
- In `network/guard.c`, `main()` calls `prctl(PR_SET_DUMPABLE, 0)` before
  `no_new_privs`, Landlock and seccomp. `supervise()` forks the application
  and then closes standard input, standard output and, in provider mode,
  descriptor 3 in the parent. The application's `execv` makes the application
  dumpable again, but the guard stays non-dumpable.
- For a non-dumpable process, the kernel allows `/proc/<pid>/fd` and
  `/proc/<pid>/mem` only to a caller with `CAP_SYS_PTRACE` in the process's
  user namespace. `/proc/<pid>/status` and `/proc/<pid>/comm` stay readable.

## Goals / Non-Goals

**Goals:**

- Restore host evidence that the waiting guard keeps only standard error, in
  offline and in provider mode, without weakening or instrumenting the guard.
- Turn the guard's non-dumpable state into an asserted property, seen from the
  application.

**Non-Goals:**

- Any change to `network/guard.c`, to `production_command()`'s confinement
  options, or to the launcher.
- New guard tests beyond the two failing ones, a relay `/proc/<pid>/mem`
  test, and the runner's shape.

## Decisions

### D1. Observe the guard with `podman exec --privileged --user 0`

The tests read the guard's descriptor list with
`podman exec --privileged --user 0 <name> /usr/bin/python3 -I -c …`, which
prints `sorted(os.listdir('/proc/1/fd'))`. Neither layer of the guard's
confinement applies to the exec'd process:
- it joins the container's PID namespace, so `/proc/1` is the guard;
- it is not a descendant of the guard, so the guard's Landlock domain and
  seccomp filter do not apply to it;
- `--privileged --user 0` gives it `CAP_SYS_PTRACE` in the container's user
  namespace, which the kernel requires for a non-dumpable process.

The observer only reads. It changes neither the guard's nor the application's
configuration, and launcher code never uses it.

Alternatives considered:
- **The guard's host PID** (`podman inspect --format '{{.State.Pid}}'`, then
  `/proc/<pid>/fd` on the host). The test process runs in the runner
  container's PID namespace, so it cannot reach that PID. Running the runner
  with `--pid=host` would widen the runner for every mode.
- **An unprivileged `podman exec`.** The kernel refuses it (spike 2).
- **A dumpable guard, or a guard that reports its descriptors.** That weakens
  the shipped bootstrap, or puts test instrumentation into it. The project
  forbids both.
- **Only the in-app denial** (D3). It proves that the guard is non-dumpable,
  but it gives no evidence of which descriptors the guard keeps.
- **`podman top`.** It has no descriptor field.

### D2. Synchronize with `ready`, then poll with a bound

The application runs its in-app checks (D3), prints `ready`, and blocks on one
line from standard input, which the guard leaves to it. The test starts the
container with `--name` through `subprocess.Popen`, as
`test_term_sent_to_the_container_reaches_the_application` does. It reads
`ready`, runs the observer, writes one line and closes standard input. In
provider mode, the application then exchanges the channel bytes on
descriptor 3.

The guard closes its descriptors right after `fork()`. Nothing synchronizes
that close with the application's `ready`. The observer therefore repeats the
listing for at most 5 seconds, every 0.1 seconds, until it reads exactly
`['2']`. Otherwise the test fails with the last listing and the observer's
standard error. A guard that keeps a descriptor still fails, and a scheduling
race cannot make the test flaky.

On any failure, a `finally` block removes the named container with
`podman rm --force --time 0`. The provider peer's accept and receive timeouts
must cover the observer step: raise them, and the thread join, to at least 20
seconds.

### D3. In-app assertions become denials

Inside the application, both tests assert two denials:
- `os.listdir('/proc/1/fd')` raises `PermissionError` with `errno.EACCES`;
- `open('/proc/1/mem', 'rb')` raises the same.

The other checks stay unchanged:
- `/proc/1/comm` is `guard`;
- `NoNewPrivs`, `Seccomp` and `Seccomp_filters` in `/proc/1/status` equal the
  application's own, and are `1` and `2`;
- in provider mode, the exchange of `approved-channel` and
  `policy-channel-only` on descriptor 3.

The listing denial is the check specific to the non-dumpable state. The
`/proc/1/mem` denial can also come from Yama's attach restriction on some
hosts, so the listing denial carries that evidence.

### D4. Specification

The requirement "Restricted sessions run the application under a confined
init" in `network-egress` adds "SHALL be non-dumpable". Its text grows from 419
to 445 characters, under the 500-character limit of strict validation. The
"Confined supervisor" scenario adds the application-side denial. The wrappers'
copies of `network-egress` receive the delta at their next adoption.

### D5. Documentation and release notes

- `network/README.md`, a shared file: the paragraph on the waiting guard adds
  that the guard is non-dumpable, so the application cannot list its
  descriptors or open its memory.
- `docs/network-contract.md`: the guard sentence adds the same property.
- `docs/launcher-test-map.md`: the `tests/test_guard.py` row notes that the
  two tests observe the guard's descriptors from outside its confinement.

`CHANGELOG.md` gets no entry, because no product behavior changes.

### Spikes

Both spikes ran in the proposal session, outside any Hull session:
- **Environment:** Linux `x86_64` under WSL2, kernel
  `6.18.58.1-microsoft-standard-WSL2`.
- **Engine:** a Podman 4.3.1 client against a rootless Podman 6.2.0 server,
  reached over TCP. Like the runner's, the client was a remote one.
- **Image:** `localhost/docgen:1.0.0`, with Python 3.12.3.

**Spike 1.** Question: does a non-dumpable PID 1 deny `/proc/1/fd` to a child
without capabilities, on a kernel other than the lab host's?
- Command: `podman run --rm --network=none --cap-drop=all
  --security-opt=no-new-privileges --user 1000:1000 … python3 -I
  dumpable.py {1,0}`. The script sets PID 1's dumpable flag to the argument,
  then runs a child that reads `/proc/1/fd`, `/proc/1/status` and
  `/proc/1/comm`.
- Result: with flag `0`, the child got `PermissionError` (errno 13) on
  `/proc/1/fd` and read the other two. With flag `1`, it read all three. The
  record "Native Linux release run of `hull-ref-19`" keeps this result.

**Spike 2.** Question: can an exec'd observer read the descriptors of a
non-dumpable PID 1, in a container started like the guard tests' containers?
- Command: `podman run -d --name … --network=none --pid=private
  --ipc=private --read-only --cap-drop=all --security-opt=no-new-privileges
  --userns=keep-id --user "$(id -u):$(id -g)" … python3 -I pid1.py`. PID 1
  makes itself non-dumpable, starts a child, and closes its own standard input
  and output, keeping only standard error. The child tries `/proc/1/fd` and
  `/proc/1/mem`, then sleeps. Then
  `podman exec --user "$(id -u):$(id -g)" … os.listdir('/proc/1/fd')`, and
  `podman exec --privileged --user 0 …` with the same listing.
- Result:
  - the child got errno 13 on both paths;
  - the unprivileged observer got `PermissionError` (errno 13);
  - the privileged observer printed `['2']`, standard error on the log pipe;
  - PID 1's effective capabilities stayed `0`.

## Risks / Trade-offs

- [An engine refuses or restricts `podman exec --privileged`, for example
  under SELinux in a Podman machine] → The test fails with the observer's
  standard error, so the record shows the cause. Each environment runs
  `--guard` as follow-up after closure. If an engine cannot run the
  observer, a follow-up change decides between a skip that names the cause
  and a different observer.
- [The observer runs with full capabilities in the test container] → It is a
  read-only exec session in a disposable test container. The guard and the
  application keep `--cap-drop=all` and `no-new-privileges`, and no launcher
  or setup code gains the option.
- [The proof of the non-dumpable state rests on one denial] → The `/proc/1/fd`
  denial is specific to it. Under Yama, the `/proc/1/mem` denial adds
  nothing beyond it (D3).
- [The wrappers keep failing `--guard` until they adopt the next reference]
  → The `hull-core` record and the shared memory say so. The adoption change
  carries the test and the spec delta.

## Migration Plan

None: tests and documentation only. To roll back, revert the change's
commits.
