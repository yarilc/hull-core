# Tasks

**Images.** Runtime modes use the images built in the working session:
- `localhost/sandbox-container:latest`, with the launcher's `build-inputs-hash` label;
- `localhost/sandbox-container-guard-toolchain:development`.

Rebuild them if the session no longer has them; design, Context.

**Where tests run.**
- Unit tests run in `docgen:1.0.0` with a private executable tmpfs as `SANDBOX_TEST_TMPDIR`.
- Mutation checks run on a copy of the checkout in that tmpfs, never in the working tree.

## 1. Runtime installations hold the qualified code

- [x] 1.1 In `tests/test_qualification.py` (shared), add a module function that returns the relative paths of the runtime installation (design D6). Make `QualificationRuntime.setUp` copy them. Replace `test_runtime_fixture_installs_every_shared_setup_module` with a contract test: the paths include every `records.SHARED_CODE` path except the guard pair.

  Verify:
  - `QualificationContracts` passes;
  - on a mutated copy whose function drops `launcher/macos/guest.py`, the contract test fails naming that path;
  - `bash tests/run-runtime.sh --qualification` no longer fails on a missing `launcher/macos` path.

- [x] 1.2 In `tests/test_network_runtime.py`, build the checkout wrapper's installation with the same rule (design D6). Add a contract class that is not opt-in, checking the real and the fixture installation.

  Verify:
  - the class runs and passes in the unit discovery;
  - on a mutated copy that drops `launcher/macos/guest.py`, it fails naming that path;
  - `bash tests/run-runtime.sh --network -k test_offline_defaults_and_leftover_delegation_refusal` passes its gate.

## 2. Provider sessions through the fixture launcher

- [x] 2.1 In `tests/test_network_runtime.py`:
  - build the fixture agent image per class (design D2);
  - create the fixture installation once per class;
  - make `ensure_qualification` take the installation and its profile, with the policy and CA digests in its token (D4);
  - route provider environments through `fixture-agent.sh --container-shell` with the renamed variables (D3);
  - change the CA session to `FIXTURE_AGENT_TRUST_HOST_CA` and `FIXTURE_AGENT_CA_BUNDLE`, expecting the bundle below the fixture home.

  Remove `tests/provider_session.py`, `HARNESS` and the harness's `PROVIDER_*` variables, and update the module docstring.

  Verify:
  - `grep -rn provider_session tests docs/launcher-test-map.md AGENTS.md` finds nothing;
  - the existing provider cases pass through the launcher in `--network`;
  - the run's output shows one gate per identity, and reports reused by later cases.

## 3. The five lifecycle cases in the reference

- [x] 3.1 Extend `test_agent_budgets_are_effective_and_lifetime_is_enforced` as in design D5: offline default budgets, provider custom budgets, and a provider lifetime session followed by no owned proxy and an empty runtime directory. Verify with `--network -k test_agent_budgets_are_effective_and_lifetime_is_enforced`.

- [x] 3.2 Port `test_concurrent_policies_and_signal_cleanup_are_owned`, `test_bootstrap_failure_after_proxy_setup_cleans_owned_resources` and `test_stalled_proxy_cleanup_keeps_exit_status_and_deadline`, with the fixture's variables and labels. Verify with `--network -k` for the three names.

- [x] 3.3 Port `test_interrupted_and_failed_creation_recovers_both_roles` with the four launches of design D5. Verify with `--network -k test_interrupted_and_failed_creation_recovers_both_roles`, and read that its subtests cover both roles interrupted, `before` and `after`.

## 4. Map of the wrappers' network runtime cases

- [x] 4.1 Add the section of design D7 to `docs/launcher-test-map.md`, for the five wrappers at their adopted tag. Verify with a script that every `test_` method of the five wrappers' `tests/test_network_runtime.py` appears exactly once, and that every reference case the table names exists in `tests/test_network_runtime.py`.

## 5. Guidelines, verification and record

- [x] 5.1 Update the network runtime paragraph of `AGENTS.md` "Testing Guidelines": provider sessions go through the fixture agent's launcher with a derived test image, and authenticated checks stay in the agent wrappers. Also update the reference row of `docs/network-contract.md`. Check the text against the implementation.

- [x] 5.2 Run in the working session, in parallel:
  - the unit discovery through `python3 -B tools/parallel_tests.py`;
  - `bash tests/run-runtime.sh --qualification`;
  - `bash tests/run-runtime.sh --network`.

  Also run:
  - a Python 3.9 compile of `tests/test_network_runtime.py` and `tests/test_qualification.py` in the Rocky 9 image;
  - `git diff --check`;
  - `openspec validate cover-provider-lifecycle-in-reference --strict`.

  Every failure must be either fixed or traced to the session: the `cgroupfs` budget cases, the engine-image skips and the RPM mirror skip.

  Record in `docs/validation.md`, under a section for the next free `sandbox-ref-N`:
  - the spikes and the baseline of design, Context;
  - the results with times and the parallel load;
  - the gates per identity;
  - the unavailable checks with their cause;
  - the follow-up as pending.

  Update the reference row's tag in `docs/network-contract.md`.

## Follow-up after closure

- On WSL and on the native Linux host (Rocky 9), run `bash tests/run-runtime.sh --network` and `--qualification` in full, serially, on an engine with the `systemd` cgroup manager, and record the budget and resource-exhaustion cases there.
- When a wrapper adopts this tag, its own `tests/test_network_runtime.py` installation list also misses `launcher/macos/guest.py`: the adoption fixes it, or drops the cases the map assigns to the reference.

## Workflow follow-up

- Archive the change with its spec sync, commit on a branch, merge into `main` and tag the next free `sandbox-ref-N` when the operator asks.
