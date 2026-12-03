# Design

## Context

See proposal.md for the motivation.

**How the runner reaches the engine.** `tests/run-runtime.sh` starts a runner container from the runtime image, with:
- the checkout, or a copy of it in a disposable volume;
- a disposable native volume at its identical path (`SANDBOX_TEST_STATE_ROOT`);
- the engine's Unix socket as `/run/podman/podman.sock`.

The launcher runs inside the runner and asks the engine to bind host paths. Only paths that exist at the same place for both reach the container: the checkout and the native volume. The runner's `/tmp` exists only in the runner.

**Where the launcher puts the session directory** (`launcher/core.sh:1734-1752`):
- restricted modes: under `NETWORK_RUNTIME_DIR`, which the network suites set to native paths;
- unrestricted mode: `mktemp -d`, under `TMPDIR`.

With host CA trust, the launcher stages `ca-bundle.pem` there and binds it into the session at `/sandbox-home/ca/bundle.pem`.

**The two classes of `tests/test_runtime.py`:**
- `SessionEngineTests.setUp` sets `'TMPDIR': str(self.native)`. Its comment says the bind sources, including the session's `hosts` file, must exist at the same path for the engine service.
- `RuntimeTests.setUp` sets `PATH`, `HOME`, the network mode, maintenance, the image and the state directory, but no `TMPDIR`.

Of the five wrappers, only `claude-container/tests/test_runtime.py` defines `test_ca_mount_and_environment`, and the wrappers are still on `sandbox-ref-38`, before the staging.

## Goals / Non-Goals

**Goals:**
- `test_ca_mount_and_environment` passes in the runner, in both state modes, and checks the staged bundle as before.
- Every unrestricted session that `RuntimeTests` starts keeps its session directory where the engine can bind from it.

**Non-Goals:**
- Moving the launcher's session directory or staging. On a host, `TMPDIR` is visible to a same-host launch service.
- The `--setup-runtime` CA prompt answered with a path that exists only in the runner.

## Decisions

### D1. `TMPDIR` for the whole `RuntimeTests` class

`RuntimeTests.setUp` adds `'TMPDIR': str(self.native)` to `self.env`, as `SessionEngineTests` does, with a comment that ties it to the identical-path rule.

Every launch of the class then puts its session directory, and the build-time CA stage of `--container-build`, on the native volume. The launcher removes its session directory at shutdown, and the class's cleanup removes the native volume's directory with anything left in it.

Alternative considered: **setting `TMPDIR` only in the CA test's launches.** Rejected. The next case that stages a file in the session directory would fail the same way, and the two classes of the file would follow different rules.

### D2. The wrappers

`docs/propagation.md` step 2, first adoption, gains an item: a wrapper's own `tests/test_runtime.py` sets `TMPDIR` to the identical-path native volume in every class that starts unrestricted sessions, as the reference's does since this change. Today that affects Claude's `test_ca_mount_and_environment` once Claude adopts a tag at or after `sandbox-ref-48`.

### D3. Verification

The selector prints the session checks: `python3 -I tools/select-tests.py`.
- **The default runtime mode, alone, on the session engine.** `test_ca_mount_and_environment` must pass. The other `RuntimeTests` cases must keep their results.
- **Expected:** `SessionEngineTests` skips without an engine image, which this session cannot run (`sandbox-ref-54` record).
- **Before the change:** the failure of `8ffba97` and `c712cd3` in the `sandbox-ref-54` record.
- **Python 3.9 compile** of `tests/test_runtime.py`.

## Risks / Trade-offs

- **[A `RuntimeTests` case relied on the runner's `/tmp`]** → The full default mode runs alone, and its result is compared with the `sandbox-ref-54` runs.
- **[The native volume fills with session directories]** → The launcher removes them at shutdown, and the volume is disposable.
