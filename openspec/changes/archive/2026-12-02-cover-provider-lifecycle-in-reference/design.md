# Design

## Context

See proposal.md for the motivation.

**Current state.**
- `tests/test_network_runtime.py` runs offline sessions through an installed copy of `sandbox-container.sh`. It runs provider sessions through `tests/provider_session.py`, which calls `network/session.py` `prepare`, `start`, `agent-args` and `stop` and starts the agent container itself.
- Provider cases take the fixture profile's variables (`FIXTURE_AGENT_*`) from `provider_fixture()`. The fixture installation is a `fixture_root(AGENT_FIXTURE)` copy with the built guard, created once per test.
- The wrappers run the same provider cases through their own launcher, with a real gate per identity (`ensure_qualification`).

**Spikes in the working session (2026-12-02).**

Environment: Windows Podman Machine on WSL2 6.6.87.2, session container engine (Podman 6.2.0 server, `cgroupfs`, SELinux disabled), 4 CPUs. Images were built in the session from the pinned recipes:
- `localhost/sandbox-container:latest` with the launcher's `build-inputs-hash` label (`ebc237ea…`);
- `localhost/sandbox-container-guard-toolchain:development`.

| Question | Command | Result |
| --- | --- | --- |
| Does the reference's `--network` mode pass in the session? | `bash tests/run-runtime.sh --network` | 20 tests in 199 s: 13 failures, 1 error, 3 skips. 8 cases (11 subtests) fail the gate with `status=qualification-required: [Errno 2] No such file or directory: '…/installed/launcher/macos'`. The proxy budget and resource-exhaustion cases fail on `cgroupfs`: `invalid literal for int() … 'max\n'`, `process budget not enforced`, and a `podman exec` timeout. The engine-image and RPM mirror cases skip |
| Can a provider session run through `fixture-agent.sh --container-shell` with the reference image after `--container-qualify`? | A subclass of `NetworkRuntime` whose `session_command` runs the fixture installation's launcher after its gate, fed to the `run-runtime.sh` runner, for `test_provider_uses_real_proxy_and_cleans_resources`, `test_proxy_death_fails_closed_and_preserves_status` and `test_tls_destination_binding_controlled_profiles` | Every gate failed in the guarded probe: `FileNotFoundError: [Errno 2] No such file or directory: 'fixture'`. The probe runs the profile's agent command with `--version` (`network/qualification_runtime.py:216-220`) |
| Does it with an image that adds a synthetic `fixture` program? | The same, with `FROM <reference image ID>` plus `COPY --chmod=0755 fixture /usr/local/bin/fixture` as the fixture image, and the wrappers' `test_concurrent_policies_and_signal_cleanup_are_owned` ported with fixture variables | 4 tests in 460 s. Proxy death, TLS binding over three profiles, and concurrent policies with signal cleanup passed. Each gate took 36-46 s; a second case with an identity already qualified reused its report in 2.6 s. The provider smoke passed its first session, and its CA session failed only on the expected path: the bundle is below `/fixture-home`, not `/sandbox-home` |

The derived image keeps the base's `build-inputs-hash` label. That label matches the fixture installation, because `fixture_root` copies the checkout's build inputs.

## Goals / Non-Goals

**Goals:**
- Every provider session of the reference starts through a launcher and its gate, so the reference's cases are evidence of the lifecycle that every wrapper ships.
- Gates are paid once per identity and run, not once per test.
- The qualification installations of the runtime tests cannot miss a qualified file again without a failing unit test.

**Non-Goals:**
- Agent-mode launches of the fixture program (the `fixture` entry, executable temporary storage). They need no change here and can come with change 4's perimeter.
- Thinning the wrappers' suites. Wrappers keep running their cases until their adoption perimeter changes.
- Production code changes.

## Decisions

### D1. The fixture installation's launcher replaces the harness

Provider sessions run `fixture-agent.sh --container-shell` from the fixture installation, and `tests/provider_session.py` is removed. The installation is a `fixture_root(AGENT_FIXTURE)` copy with the class's guard build, made protected as today.

Alternative considered: keep the harness and use the launcher only for the five new cases. Rejected:
- it keeps two ways to start a provider session;
- the harness's copied container options can drift from the launcher's;
- most of the existing provider cases already assert lifecycle effects (cleanup, owned proxies) that only the launcher produces in a wrapper.

### D2. A fixture agent image built per class

Once per class, the test builds a session image from the reference runtime image's ID:

```
FROM <IMAGE ID>
COPY --chmod=0755 fixture /usr/local/bin/fixture
```

`fixture` is a short POSIX `sh` program, kept as a string in `tests/test_network_runtime.py`:
- `--version` prints a version and exits 0;
- otherwise it drops the fixture agent part's own options (`--fixture-mode <mode>`, `--fixture-bypass`) and executes `/bin/bash` with the rest.

The image is tagged `<fixture agent image>-test-<uuid>` and removed by a class cleanup, like the proxy and TLS fixture images. Sessions select it with `FIXTURE_AGENT_IMAGE`.

The program stays in the per-wrapper test file. A new file under `tests/fixtures/` would join the shared set and every wrapper.

### D3. One session command for both wrappers

`session_command(environment)` keeps one entry point:
- **Offline and mirror environments** run the checkout's wrapper as today.
- **Provider environments** (`FIXTURE_AGENT_NETWORK=provider`) run the fixture launcher with a base environment: `PATH`, `HOME` and `CONTAINER_HOST`, plus `FIXTURE_AGENT_IMAGE` (D2), `FIXTURE_AGENT_STATE_DIR` (a fixture state directory below the test's base) and `FIXTURE_AGENT_NETWORK_RUNTIME_DIR` (the test's runtime directory, which `owned_proxies()` already relies on).

The case's environment then applies on top:
- a variable of the checkout's wrapper (its prefix) is renamed to the fixture prefix. A case that loops over modes, such as `test_restricted_hardening_identity_and_proxy_readiness`, keeps one environment;
- every other key, such as `PATH` with a test shim or the shims' `NETWORK_*` controls, passes unchanged.

The harness's `PROVIDER_CA` goes. The CA session sets `FIXTURE_AGENT_TRUST_HOST_CA=1` and `FIXTURE_AGENT_CA_BUNDLE`, and expects the bundle at `<fixture home>/ca/bundle.pem` (`/fixture-home` from the fixture profile).

### D4. Gates per identity and per class

`ensure_qualification` takes the installation and its profile:
- **Identity token.** The token is the profile's variables except the state and runtime directories, plus the SHA-256 of the policy file and of the CA bundle when set. The wrappers' helper also digests the policy; the reference's did not need to, because it had no provider gate.
- **Gate.** The helper runs `network/qualify.py check` in that installation, and `--container-qualify` through its launcher when the check fails.

Like the real installation, the fixture installation is created once per class, under the class's guard output. Its reports therefore survive from one test to the next. `provider_fixture()` writes the same policy content each time, so most cases reuse the `controlled-test` report.

The cases that need their own gate are:
- the other policy profiles of TLS binding;
- the added `controlled-denied` profile;
- custom budgets;
- the CA session.

### D5. The five lifecycle cases

They are ported from the wrappers' suites (Claude: `tests/test_network_runtime.py:556-940`), with:
- the fixture's variables (`fixture_env(...)`);
- the fixture's labels (`FIXTURE.label('egress')`, `FIXTURE.label('session')`) in the `podman` shims;
- the reductions below.

| Case | Change |
| --- | --- |
| Budgets and lifetime | The reference's `test_agent_budgets_are_effective_and_lifetime_is_enforced` gains a provider session with the custom budgets, and its lifetime session runs in provider mode. Default budgets stay offline. The lifetime session then asserts no owned proxy and an empty runtime directory. Each mode and each budget set runs once: 3 sessions instead of the wrappers' 5 |
| Concurrent policies and signal cleanup | As in the spike |
| Interrupted and failed creation | Both roles are interrupted; `before` runs for the proxy and `after` for the session: 4 launches instead of 6. The synthetic launcher and session tests cover the remaining combinations |
| Bootstrap failure after proxy setup | As in the wrappers |
| Stalled proxy cleanup | As in the wrappers |

### D6. Installations copied from the qualified code

`network/qualification_records.py` `SHARED_CODE` is the list a gate digests. Each runtime installation therefore copies:
- every `SHARED_CODE` path except the guard pair under `network/bin/`, which comes from the test's guard build;
- the profile and policy, from their sources as today;
- the files the launcher reads at launch: the wrapper, `agent/launcher.sh`, `Containerfile`, `.containerignore`, the profile's `install_files`;
- `engine.INPUTS`.

This applies to:
- **`tests/test_qualification.py` `QualificationRuntime`** (shared). A module function returns the relative paths; `setUp` copies them, and `QualificationContracts` asserts that they include every `SHARED_CODE` path except the guard. This replaces `test_runtime_fixture_installs_every_shared_setup_module`, which checked only `setup/`.
- **`tests/test_network_runtime.py`** (reference). The same rule, with a contract class that is not opt-in, so the unit discovery runs it. That class also checks the fixture installation, a full copy of `network/`, `setup/` and `launcher/`.

Alternative considered: the release `MANIFEST` of `setup/common.py`. Rejected:
- importing it in a test resolves the profile of whichever `agent_profile` module is loaded first, which is the fixture's;
- it lists more than a gate reads.

### D7. The map of the wrappers' network runtime cases

`docs/launcher-test-map.md` gains a section with one row per case name of the five wrappers' `tests/test_network_runtime.py` at their adopted tag. Each row names the repositories that have the case and one of:
- **the covering reference case**;
- **agent-specific**, with the reason: the agent CLI, its TUI or native sandbox, its own arguments, or its real policy profiles and hosts.

The classification compares each case's body with the reference case of the same name, after the agent names are replaced, and reads the cases that differ. Wrappers use the table when their adoption perimeter changes (change 4).

### D8. Verification and tag

`tests/test_qualification.py` is shared, so the change closes with the next free `sandbox-ref-N`. For that file `docs/propagation.md` asks for the unit discovery and `--qualification`. The reference's own `--network` runs because its file changed.

Three runs are independent and can run in parallel:
- the unit discovery through `tools/parallel_tests.py`;
- `--qualification`;
- `--network`.

They share the engine but own their resources, as the concurrent-session cases require.

**Expected session limits.** These are recorded as unavailable in the session with their cause:
- the `cgroupfs` budget and resource-exhaustion failures;
- the engine-image skips;
- the RPM mirror skip.

## Risks / Trade-offs

- **[The provider gates make `--network` longer]** → One gate per identity and run (D4). About 8 identities at about 37 s each in the session, against the same gates in each of five wrappers today. The record states the measured time.
- **[The fixture image is not a real agent image]** → Only shared lifecycle moves to the reference. Agent-image behavior stays in the wrappers, and the map (D7) says which cases.
- **[Renaming the real wrapper's variables could hide a variable a case meant for the other launcher]** → Only provider environments are renamed. A provider case always selects the fixture launcher explicitly through `FIXTURE_AGENT_NETWORK`.
- **[A shared policy file across tests carries one case's changes into the next]** → `provider_fixture()` rewrites the base policy for every case, as today.
- **[Parallel runs on one engine slow each other]** → The timings in the record name the parallel load. A later serial run on a host is follow-up.
- **[The wrappers' own installation lists miss `launcher/macos/guest.py` too]** → Their `test_network_runtime.py` is per-wrapper. Their adoption of this tag must fix it, or drop the cases the map assigns to the reference. The tag's record states this for the adoption.

## Migration Plan

No migration. The wrappers receive the fixed `tests/test_qualification.py` with the tag. Their own network runtime suites are thinned by a later change, using the map. Rollback is a revert of the change's commit before the tag.
