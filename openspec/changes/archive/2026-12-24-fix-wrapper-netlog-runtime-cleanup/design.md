# Design

## Context

See `proposal.md`, Why. The current state that shapes the approach:

- **State on 2026-12-24, before the planning artifacts.** Every repository
  below is clean on `main` at:
  - `hull-core` `9c7fb93`;
  - `hull-amber` `e5c4a67`, `hull-cobalt` `f96a17f`, `hull-jade` `9124c58`;
  - `hull-quartz` `3979ef8`, `hull-slate` `fd752ec`, `hull-opal` `d11c68e`.

  All six wrappers pin `hull-ref-22`.
- **The reference helper.** In `hull-core` `tests/test_network_runtime.py`,
  `NetworkRuntime.sessions()` follows `assert_success()`. Its docstring reads
  "Session directories left in the runtime directory; retained traffic logs
  stay in netlog/." It returns a generator over `self.runtime.iterdir()` that
  leaves out the entry named `netlog`:

  ```python
  return (path for path in self.runtime.iterdir() if path.name != 'netlog')
  ```

  Its 24 call sites use `list(self.sessions())`, `next(self.sessions())` or
  `len(list(self.sessions()))`. The launcher names each session directory
  `session.XXXXXXXXXXXX` (`mktemp` in `launcher/core.sh`), never `netlog`.
- **The wrapper call sites.** A scan of the `NetworkRuntime` class body finds
  these `self.runtime.iterdir()` calls, all in
  `self.assertFalse(list(self.runtime.iterdir())…)`:

  - `hull-amber`, 3 sites:
    - lines 344 and 358 in `test_provider_uses_real_proxy_and_cleans_resources`;
    - line 445 in
      `test_cli_permission_modes_and_optional_controls_both_state_modes`.
  - `hull-cobalt`, 3 sites:
    - lines 352 and 366 in `test_provider_uses_real_proxy_and_cleans_resources`;
    - line 456 in `test_cli_credentials_and_optional_controls_both_state_modes`.
  - `hull-jade`, 3 sites:
    - lines 411 and 425 in `test_provider_uses_real_proxy_and_cleans_resources`;
    - line 512 in
      `test_cli_permission_modes_api_key_and_optional_controls_both_state_modes`.
  - `hull-quartz`, 1 site: line 380 in
    `test_cli_credentials_and_optional_controls_both_state_modes`.
  - `hull-slate`, 1 site: line 382 in
    `test_cli_credentials_permission_and_optional_controls_both_state_modes`.

  The first site in each of `hull-amber`, `hull-cobalt` and `hull-jade` passes
  the message `'session transport/configuration leaked'`. The five files have
  no other listing of `self.runtime` (`os.listdir`, `glob`, `scandir`).
- **`hull-opal`.** Its `NetworkRuntimeTests` creates `self.runtime` as
  `<base>/egress` and never lists it. One case expects a provider launch
  without a prepared policy to stop before the application; the other reads
  the policy file.
- **Other wrapper tests.** `tests/test_launcher.py`, a shared test, already
  skips `netlog` (`path.name != 'netlog'`). The other `iterdir()` checks list
  `/dev/shm` and `/run/secrets` (`tests/test_runtime.py`), release directories
  (`tests/test_setup_runtime.py`) and the active log pointers
  (`tests/test_netlog.py`). None of them lists the network runtime directory.
- **A shared test reuses the case name.** `tests/test_guard.py`
  `guarded_multiplex()` builds
  `NetworkRuntime('test_provider_uses_real_proxy_and_cleans_resources')` as a
  harness. It calls `setUp()`, `provider_fixture()` and `podman()`, never the
  case body. The names of the cases must not change.
- **Inventory.** No wrapper's `tests/test_reference_copy.py` manifest or
  `tests/test_alignment.py` names `tests/test_network_runtime.py`. `AGENTS.md`
  lists it among each wrapper's own end-to-end tests.
- **Runtime evidence.** In `hull-quartz` (record "Change:
  `fix-quartz-fd-warning` (2026-12-24)"), every subcheck of
  `test_cli_credentials_and_optional_controls_both_state_modes` passed in both
  state modes. Only the final listing failed. The provider cases run inside
  `tests/run-runtime.sh --network`, with three containers at once (the runner,
  the proxy and the agent). They also need the wrapper's runtime, proxy and
  guard toolchain images. The session engine holds none of them: it has only
  `localhost/powershell:1.1.0`, `localhost/docgen:1.1.0`,
  `localhost/al2023-systemd:1.1.0` and the Rocky Linux 9 image `459155a169a0`.

## Goals / Non-Goals

**Goals:**

- Each provider case in the five wrappers fails on a leaked session
  directory and passes when only `netlog/` remains.
- The helper is the same in `hull-core` and in the five wrappers, so a later
  change can move it to a shared test without reconciling copies.
- Every claim the session can check is checked without an engine, three
  containers or new images.

**Non-Goals:**

- No change to `hull-opal`, to the shared tests or to the launcher's log
  location.
- No new assertion on the contents of `netlog/`.
- No runtime run of the provider cases in the session.

## Decisions

### D1. Copy the reference helper unchanged

Each of the five wrappers adds `sessions()` to `NetworkRuntime`, right after
`assert_success()`, with the reference's name, docstring and body. The helper
skips only the entry named exactly `netlog`. Any other entry, such as
`netlog-old` or a leaked `session.*` directory, still fails the case.

Alternatives considered:

- **Assert that the listing is empty or only `netlog`.** This works, but it
  differs from the reference's 24 call sites and breaks the parity that the
  goals ask for.
- **Move the helper into a shared test module.** It would remove five copies,
  but it changes the shared inventory and needs a reference tag and five
  adoptions. A later change that shares runtime cases, such as the candidate
  "Shared `RuntimeTests` cases" in the shared memory's `open-items.md`, can
  move the helper with them.
- **Remove `netlog/` before the assertion.** That would hide a log that
  outlives its session. It would also delete what `--hull-netlog` reads.

### D2. Change only the listed expression at each site

At each of the 11 sites, `list(self.runtime.iterdir())` becomes
`list(self.sessions())`. The assertion method, its message argument and the
code around it stay unchanged. Each site changes on one line, so a reviewer
can check it against the reference's form.

### D3. Source check against the base

A scratch script parses each `tests/test_network_runtime.py` with `ast`. It
does not import it. Across the whole module, in every class, it counts:

- the `self.runtime.iterdir()` calls outside `sessions()`;
- the `self.runtime.iterdir()` calls inside `sessions()`;
- the `self.sessions()` calls;
- the methods that hold each call.

The whole module is scanned because `hull-opal`'s class is named
`NetworkRuntimeTests`, not `NetworkRuntime`.

It runs on the base commit's file, read with
`git show <base>:tests/test_network_runtime.py`, and on the branch's file. It
covers the six wrappers and `hull-core` `main`.
Expected results:

- **At the base:** 3, 3, 3, 1 and 1 calls outside `sessions()` in `hull-amber`,
  `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate`, in the methods
  that Context lists. `hull-opal` has none. Checked during planning.
- **At the branch:** no call outside `sessions()`, and one inside it, in the
  five. The `self.sessions()` calls are 3, 3, 3, 1 and 1, in the same methods
  as at the base. `hull-opal` still has none.
- **Parity:** `ast.dump()` of each wrapper's `sessions()` equals that of
  `hull-core`'s at `9c7fb93`.

The base run is the negative control: the script must find the known stale
sites there. `git grep -nF "runtime.iterdir()" -- tests/test_network_runtime.py`
in each wrapper then gives the record one line per edited wrapper, the line
inside `sessions()`, and nothing in `hull-opal`.

### D4. Synthetic behavior check of the helper

A second scratch script imports each wrapper's module with `python3 -B -I`
from the branch's `tests/` directory. Its imports already succeed on the
session host without an engine (checked during planning). The class is
skipped without `HULL_RUNTIME_TESTS=1`, but it can still be created:
`NetworkRuntime()` needs no case name, and neither `setUpClass()` nor
`setUp()` runs (checked during planning). The script sets `runtime` on the
instance to a new `0700` directory under the scratch directory. It checks:

1. an empty runtime directory: `list(sessions())` is `[]`;
2. only `netlog/<64 hex digits>/` with a log file in it: `[]`;
3. the same plus `session.abcdef123456/`: exactly that directory;
4. only a directory named `netlog-old`: exactly that directory;
5. two calls return equal lists, so each call lists afresh;
6. the control: in case 2, `list(runtime.iterdir())` holds `netlog`, so the
   old assertion fails on the traffic log alone, as it did in `hull-quartz`.

The script prints one result line per wrapper and case, and exits non-zero on
any mismatch.

### D5. Other session checks

For each of the five wrappers, on the branch:

- **Compilation.** Run
  `compile(source, path, 'exec')` in memory, so that no `__pycache__` is
  written to a repository:
  - with the host Python;
  - with Python 3.9.25 in the cached Rocky Linux 9 image `459155a169a0`, with
    `--network=none`, `--read-only` and the five files mounted read-only at
    their host absolute paths. This uses one container.

  The five base files compiled there during planning (Spike).
- **Host unit modules.** `python3 -B -m unittest` with
  `tests.test_reference_copy`, `tests.test_alignment` and
  `tests.test_agent_profile`. These are the adoption's three fixed modules.
  They check that the wrapper's inventory and profile are unaffected.
- **The edited module on the host.** Run
  `python3 -B -m unittest -v tests.test_network_runtime` with
  `HULL_TEST_TMPDIR` on a new short `0700` directory under the scratch
  directory. `NetworkRuntimeInstallation` runs and must pass, and the
  `NetworkRuntime` cases skip with "requires real rootless engine". If the
  installation case fails, run the same command on the base commit, in a
  `git worktree` under the scratch directory. A failure that both commits
  share is recorded as caused by the session, not by the change.
- **Hygiene.** `python3 -I ../hull-core/tools/legacy-names.py .`,
  `git diff --check <base> HEAD`, and
  `git diff --name-only <base> HEAD`, which must list only
  `tests/test_network_runtime.py` and `docs/validation.md`.
- **Privacy.** `python3 -I .github/scripts/privacy.py check --ref <ref>`,
  with `refs/heads/fix-wrapper-netlog-runtime-cleanup`.

In `hull-core`, the Runner runs what `python3 -I tools/select-tests.py main`
prints with the summary record in the working tree. For this change's files
during planning, that was `git diff --check`,
`python3 -I tools/legacy-names.py` and
`openspec validate fix-wrapper-netlog-runtime-cleanup --strict`, with
`map sha256 66ebebee7b9e6b372c06999491f1481aa89a614cdd9c921aaedb522ea39763b9`.
`privacy.py check` follows on the branch.

All of these checks need no engine except the Python 3.9 compilation, which
runs alone. They may run in parallel per wrapper through subagents on a
cheaper, faster model, as the shared memory's "Subagent runs" describes. Each
subagent gets its own prepared script, scratch directory and log, and every
report is checked against its log.

### D6. The provider cases stay a host follow-up

The eight affected cases are not run in the session. Each provider case needs
three containers at once, above the session's limit of two. It also needs
each wrapper's runtime, proxy and guard toolchain images, which the session
engine lacks. Building them would take minutes per wrapper and network
access, to reach a case that cannot start anyway. Each wrapper's record names
its affected cases as unavailable in the session, with that reason.

D3 and D4 cover the only expression this change edits. The `hull-quartz` run
shows that the rest of its case already passes. The full `--network` mode runs
on WSL and on the macOS Podman Machine through `tools/adoption-run.sh` at the
next product release, as `open-items.md` already plans. That run is the
evidence for the eight cases, and the records list it as pending.

### D7. Delivery, commits and records

- **Branches.** `fix-wrapper-netlog-runtime-cleanup`, created from the `main`
  commits in Context, in `hull-core` and the five wrappers. `hull-opal` gets
  no branch. If a `main` has moved since planning, the Runner stops and
  reports it. It does not rebase.
- **Wrapper commits.** Two commits in each of the five wrappers:
  1. "Ignore retained traffic logs in network cleanup checks", with only
     `tests/test_network_runtime.py`;
  2. "Record the fix-wrapper-netlog-runtime-cleanup change", with only
     `docs/validation.md`. That record names commit 1.
- **`hull-core` commits.**
  1. "Propose fix-wrapper-netlog-runtime-cleanup": the planning artifacts as
     the Coordinator approved them.
  2. "Record the fix-wrapper-netlog-runtime-cleanup change": the summary
     record in `docs/validation.md` and the checked boxes in `tasks.md`;
  3. "Check off fix-wrapper-netlog-runtime-cleanup tasks": `tasks.md` alone,
     with the boxes of the scratch removal and the final checks.

  No wrapper OpenSpec change is created, because no requirement of a wrapper
  changes.
- **Wrapper record.** The record goes at the top of `docs/validation.md`,
  under the heading
  ``## Change: `fix-wrapper-netlog-runtime-cleanup` (<date of the run>)``,
  as in `hull-quartz`. It holds:
  - the cause, in one paragraph;
  - the edited sites by method;
  - the session (host, kernel, Python, engine);
  - a table of checks and results from D3 to D5;
  - the cases unavailable in the session (D6);
  - the pending follow-up.

  In `hull-quartz`, the pending bullet of "Change: `fix-quartz-fd-warning`"
  that asks to update the cleanup assertion also states that this change
  updated it and that the rerun stays pending.
- **`hull-core` record.** The record goes at the top of `docs/validation.md`,
  under ``## Change `fix-wrapper-netlog-runtime-cleanup` (<date of the run>)``.
  It holds:
  - the cause;
  - a table of the five wrappers, with base commit, fix commit, record commit
    and results;
  - the `hull-opal` scan with no edit;
  - the D3 and D4 results, including the base control;
  - the selector output with its `map sha256`;
  - the unavailable cases;
  - the pending follow-up.
- **No `CHANGELOG.md` entry.** Each `CHANGELOG.md` lists product changes.
  This change edits only an opt-in runtime test, and the release archive
  ships no `tests/` path (`FORBIDDEN_PREFIXES` in
  `.github/scripts/package_release.py`). Launchers, images, setup and the
  documentation that users read stay unchanged.

### Spike

Question: do the five base files already compile with Python 3.9, so that a
failure of D5's 3.9 compilation can only come from the change?

- **Environment:** Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, the
  session's rootless Podman engine over TCP. The cached image
  `docker.io/rockylinux/rockylinux` was `459155a169a0`.
- **Command:** `podman run --rm --network=none --read-only`, with the five
  base `tests/test_network_runtime.py` files mounted read-only at their host
  paths, running
  `python3 -I -c '…compile(open(p, encoding="utf-8").read(), p, "exec")…'`.
- **Result:** Python 3.9.25 printed `COMPILE_OK 5`, and the command exited 0.

## Risks / Trade-offs

- [A leaked entry named exactly `netlog` would pass] → The launcher never
  names a session directory `netlog`, and the shared `tests/test_launcher.py`
  and `tests/test_netlog.py` cover what `netlog/` holds.
- [The provider cases fail later for another reason] → `hull-quartz`'s run
  passed every other subcheck of its case. The full `--network` host runs at
  the next product release run all eight cases. A failure there is fixed
  through the continuous cycle.
- [The five copies drift from the reference again] → D3's `ast.dump()`
  comparison records parity now. Moving the helper to a shared test is left to
  a later change that shares runtime cases.
- [A Rocky 9 image is missing on another host] → The Python 3.9 compilation is
  then recorded as unavailable with its reason. The host compilation and D3
  still run.

## Migration Plan

None for users: only an opt-in runtime test changes. To roll back before the
merge, delete the branches. After the merge, revert the commits.
