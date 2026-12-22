# Design

## Context

See `proposal.md` for the motivation, and the `container-setup` delta for the one new requirement.

**State on 2026-12-22:**

- `hull-core` `main` is `1eb7b33`, equal to `origin/main` and clean. No other change is active. `hull-opal` `main` is `826193d` and `hull-quartz` `main` is `f3adae1`. Both are equal to `origin/main` and clean, and both pin `hull-ref-20`.
- **Shared setup.** `setup/setup.py:263` prints the state explanation with `', '.join(PROFILE.shared_dirs or ('no other'))`. The same line is in all six wrappers. `setup/family-paths.json` and the profiles show who gets the wrong text: `hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade` and `hull-quartz` have empty `shared_dirs`; `hull-opal` (`.config/acli`) and `hull-slate` (two directories) do not. The fixture profile `tests/fixtures/agent/profile.json` declares `.config/fixture-shared`, so `tests/test_setup.py` never runs the empty case. The defect dates from `dd5b2e5` ("Extract agent profile for shared sandbox components"). `tests/test_setup.py` already has `questionnaire_output()`, which runs the advanced questionnaire with scripted answers and returns everything printed.
- **`hull-opal` login gate.**
  - `agent/launcher.sh` puts `rovodev` in front of every application argument, so `hull-opal --version` runs `acli rovodev --version`.
  - The plugin download spike of 2026-12-18 (design of the archived `allow-opal-acli-plugin-download`) found that, when not logged in, every `acli rovodev` command stops at ACLI's local login gate before any plugin request.
  - The adoption run on 2026-12-19 saw the gate with `1.3.42-stable`: "to get started, authenticate your Atlassian account", exit 1.
  - The startup spike of the ACLI `1.3.43-stable` update found the same version, startup and help results. In a container with no network, `acli --version` printed `acli version 1.3.43-stable`.
- **`hull-opal` tests that expect `--version` to succeed:**
  - in `tests/test_runtime.py`, `test_unauthenticated_version_and_argument_boundaries` and `test_both_state_modes`;
  - in `tests/test_setup_runtime.py`, the provider `--version` of `test_fresh_provider_new_terminal_rerun_offline_and_failed_update` and the relocated command's `--version` of `test_unrestricted_fresh_setup_and_shell`. Both expect exit 0 and `Rovo Dev` in stdout.
  - `tests/test_network_runtime.py` expects `--version` to fail in provider mode without a prepared policy. That case passes, but only because the launch stops anyway.
- **`hull-opal` environment.**
  - The runtime image sets `HULL_OPAL_CONFIG_DIR=/hull-home/.rovodev`. `tests/run-runtime.sh` runs the tests in that image.
  - `test_runtime.py` and `test_network_runtime.py` build their environment as `os.environ | {...}`, so the variable reaches the wrapper on the runner's engine host.
  - `test_setup_runtime.py` builds its environment from nothing.
  - `hull-quartz` and `hull-cobalt` already drop their agent variables from the inherited environment.
- **`hull-opal` cleanup case.**
  - `test_owned_cleanup_leaves_no_session` runs `podman ps --all --quiet` and expects no output. The runner container is always listed.
  - The launcher labels each session container and its engine container `io.hull-opal.session=<token>`. It names them after the workspace's last path component, with other characters replaced by `-`.
- **`hull-quartz`.**
  - `setup_run()` answers `('Run Pi pi sign-in now?', 'n')`. The shared `yes()` accepts only `yes` or `no`, and asks again.
  - The image declares `SHELL ["/bin/bash", "-o", "pipefail", "-c"]`, and `test_build_context_excludes_sensitive_and_unknown_inputs` builds `FROM` that image. Its last `RUN` step ends with `python3 /context/network/relay.py 2>&1 | grep -Fx "relay requires an absolute application path"`. `relay.py` ends with `sys.exit(<message>)`, so its exit status is 1, and with `pipefail` the pipeline fails.
  - Only `hull-quartz` declares a `SHELL`, and no other wrapper's build context case runs the relay.
- **Where the evidence goes.** `tools/test-areas.json` puts `setup/setup.py` in the `core-entry-points` area. The selector prints its checks.

## Goals / Non-Goals

**Goals:**

- Advanced setup prints a correct state explanation for every profile, and a shared test covers both profile shapes.
- The `hull-opal` and `hull-quartz` runtime cases that failed in the adoption run pass in a session, or are recorded as unavailable with their reason.
- The credential-free `hull-opal` cases keep testing the application path, up to the point that an unauthenticated user reaches.

**Non-Goals:**

- No reference tag, and no propagation of the shared fix in this change.
- No change to wrapper behavior or images. `hull-opal --version` keeps its meaning, and the `hull-quartz` image keeps its `SHELL`.
- No synthetic login in tests.
- No change to the shared runtime runner method or to the two-container limit.

## Decisions

### D1. A one-element tuple, and a shared test for both shapes

`('no other',)` keeps the current sentence. A profile without shared directories prints "… credentials and shared no other configuration." A new `tests/test_setup.py` case runs `questionnaire_output()` twice, patching `setup.PROFILE.shared_dirs`: once with no directory, and once with two. It asserts the exact sentence each time. The fixture profiles stay as they are.

**Alternatives:**
- Rewrite the sentence with a separate branch for the empty case. That would also change the text that `hull-opal` and `hull-slate` already print correctly, for no gain.
- Add a fixture profile without shared directories. That is heavier than a patch, and a new fixture adds files to the shared inventory.

### D2. The login gate is the end of the unauthenticated application path

The credential-free `hull-opal` cases expect ACLI's login gate where they expected a successful `--version`. The gate is printed by `acli rovodev` inside the session, so seeing it proves that the wrapper built the container, applied the state mode and dispatched `acli rovodev --version`. Each test module defines the gate text once (`authenticate your Atlassian account`), and the cases expect a non-zero exit with that text in the output:

- `test_unauthenticated_version_and_argument_boundaries` expects the gate for `--version`, and takes the ACLI version from `--hull-shell -c 'acli --version'`, compared with `ARG ACLI_VERSION`. The `--help 'argument with spaces'` call stays as it is (see Risks).
- `test_both_state_modes` expects the gate in shared and isolated state. The conflict case expects the wrapper's refusal: a non-zero exit, without the gate text.
- In `test_setup_runtime.py`, both `--version` checks expect the gate instead of exit 0 and `Rovo Dev`. The provider check keeps its guard and restart assertions on stderr, which come from the session and not from the application.
- In `test_network_runtime.py`, the provider case without a prepared policy also expects no gate text. That proves the launch stopped before the application.

**Alternatives:**
- A synthetic login, as the spike used. It needs TLS interception and a forged claims answer, and after the gate ACLI downloads a 198 MB plugin. Authenticated checks belong to operator verification.
- Make `hull-opal --version` run `acli --version`. That changes the wrapper's contract, in which every application argument follows the protected `rovodev` prefix unchanged, and it would print the ACLI version instead of Rovo Dev's.
- Skip the cases. They would no longer cover the application path in either state mode.

### D3. The tests drop inherited wrapper variables

`test_runtime.py` and `test_network_runtime.py` build their environment from `os.environ` without these variables, then set their own values:
- every variable starting with `HULL_OPAL_`;
- the profile's protected prefixes `ATLASSIAN_` and `ACLI_`;
- `CONTAINER_CONNECTION`.

The module-level `IMAGE` is read before the cleanup and set again afterwards. The next adoption sets the default `HULL_OPAL_ENGINE=0` of the `always-start-session-engine` follow-up after this cleanup, so the cleanup does not drop it.

**Alternative:** `--unsetenv HULL_OPAL_CONFIG_DIR` in `tests/run-runtime.sh`. That fixes only runs through the runner. A direct host run with an operator's real `HULL_OPAL_CONFIG_DIR` exported would still point the tests at the real account state, and the module docstring promises disposable synthetic state.

### D4. The cleanup case counts only its own sessions

`test_owned_cleanup_leaves_no_session` first runs `--hull-shell -c true` in its project. Then it lists `podman ps --all --filter label=io.hull-opal.session --format '{{.Names}}'` and keeps the names that start with the project's session prefix, built the way the launcher builds it. It expects none. The runner, other users' containers and other projects' sessions are no longer counted, and the case now tests the cleanup of a session it actually started.

**Alternative:** exclude the runner by its host name or container ID. That ties the test to the runner's internals, and an unrelated container on the same engine would still fail it.

### D5. `hull-quartz`: answer `no`, and check the relay without a pipeline

`setup_run()` answers `no`, the way the other wrappers' runtime setup tests already answer their login prompt. The build context step replaces the pipeline with a group inside the existing `&&` chain:

```sh
... && { out=$(python3 /context/network/relay.py 2>&1); test $? = 1; } && test "$out" = "relay requires an absolute application path"
```

This works in `sh` and in `bash`, with or without `pipefail`, and in either build format. It checks both the exit status and the exact message. The group must stay inside the chain: a bare `out=$(…); test $? = 1` after the chain would see the status of an earlier failed `test`.

**Alternatives:**
- `set +o pipefail` in the step. That would keep the pipeline, but the exit status would still go unchecked.
- `|| true`. That hides a relay that fails for another reason.
- Drop the image's `SHELL`. That changes the image identity and requires a rebuild everywhere, to fix a test.

### D6. Delivery and records

Each of the three repositories gets a branch `fix-hull-ref-20-adoption-defects` from `main`, its commits and a local `--no-ff` merge, as in `fix-wrapper-image-pin-tests` (D4 there). No wrapper requirement changes, so no wrapper OpenSpec change is needed.

- **`hull-core`:**
  - the setup fix and its test;
  - a `Fixed` entry under `## [Unreleased]` in `CHANGELOG.md`, because the printed setup text is product behavior;
  - the record "Change `fix-hull-ref-20-adoption-defects`" in `docs/validation.md`. It holds the selector output with its `map sha256`, the unit results, the baseline comparison and pointers to the wrapper records. In "Release `hull-ref-20`", the sentence on the setup defect points to the new record;
  - the shared memory: close the "`hull-ref-20` adoption defects" item, and add the setup fix to the list for the next `hull-ref-*`.
- **`hull-opal`:**
  - the test edits;
  - one sentence in `docs/rovo-dev.md`, "Command dispatch and state": without an ACLI login, every application command, `--version` included, stops at ACLI's login request, and `--hull-version` prints the wrapper version. A `Changed` entry under `## [Unreleased]` covers it, as a user guide instruction;
  - a record "Change: fix-hull-ref-20-adoption-defects" with the session's runtime results. In "Adoption of `hull-ref-20`", the pending follow-up line for the fix points to it.
- **`hull-quartz`:** the test edits and a record of the same form. Tests need no changelog entry.

### D7. Verification in the session

The runner modes run serially, with at most two containers at once, by the method of the adoption records: an image built with `podman build --format docker` and the launcher's `build-inputs-hash` label, and a scratch copy of `tests/run-runtime.sh` adapted to the session engine. For each case, the same image runs at `main` and at the fix branch, and the record names both results.

- **`hull-core`:** what `python3 -I tools/select-tests.py` prints for the change, run with `tools/parallel_tests.py`. The new case must fail with the old line and pass with the fix.
- **`hull-opal`:**
  - before any edit, confirm the gate in the built image: `acli rovodev --version` with an empty home and no network;
  - then the default mode's 8 `RuntimeTests` cases, the 2 cases of `--network`, and `--setup-runtime -k test_unrestricted_fresh_setup_and_shell`.
- **`hull-quartz`:** `--setup-runtime` with `test_unrestricted_fresh_setup_and_shell` and `test_wrapper_built_runtime_passes_the_staleness_check`, and the default mode with `-k test_build_context_excludes_sensitive_and_unknown_inputs`.
- **Both wrappers:**
  - the unit triad `tests.test_reference_copy tests.test_alignment tests.test_agent_profile`;
  - `legacy-names.py`, `git diff --check` and `privacy.py check` for the branch;
  - the CI-equivalent packaging dry-run at the fix commit.

Independent host checks go to Claude Haiku subagents, each with a prepared script, its own scratch directory under `.scratch/fix-hull-ref-20-adoption-defects/` and its own log. Every report is checked against its log.

## Risks / Trade-offs

- [The gate text is vendor output, and a later ACLI may word it differently] → The text is defined once per module. An ACLI update goes through the admission policy and its startup spike, and the runtime modes would show the change. The cases fail loudly; they never pass silently.
- [`acli rovodev --help` may also stop at the gate] → The spike captured `rovodev` help without a login, so help comes before the gate. If the session run shows otherwise, the `--help` call takes the D2 gate check too, and the record says so.
- [The provider `--version` check in `test_setup_runtime.py` sits in a case that needs three containers at once] → That edit is checked only by reading it and compiling it in the session. Its run is host follow-up, with the other cases over two containers.
- [Dropping every `HULL_OPAL_*` variable also drops a deliberate override, such as `HULL_OPAL_IMAGE`] → `IMAGE` is read before the cleanup and set again. Any other override a case needs is set by the case itself.
- [The shared fix reaches the wrappers only with the next tag] → Until then, wrapper setups keep printing the wrong text. Only printed text is affected, and the next `hull-ref-*` already waits for the user's request.
