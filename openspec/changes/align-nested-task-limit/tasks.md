# Tasks

Session scratch goes under `.scratch/align-nested-task-limit/` in the workspace root, with one directory and one log per subagent run. `HULL_TEST_TMPDIR` points at a new `0700` directory there, and `PATH` leaves out `/usr/local/bin`. Host unit checks run in parallel subagents on a cheaper, faster model. Each subagent gets a prepared script that runs under `timeout 590`, and each report is checked against its log. At most two containers run at once.

## 1. Engine configuration without the inert default

- [x] 1.1 On a branch `align-nested-task-limit` from `hull-core` `main`, extend `configuration_violations()` in `tests/test_engine.py` (design D3). Any table that sets `pids_limit` reports `pids_limit must stay unset: rootless Podman on cgroupfs ignores it`. Add a test with two cases: `pids_limit = 512` added to `[containers]`, and `pids_limit = 512` added to `[engine]`. Each must report exactly that violation.

  Verify that `python3 -B tools/parallel_tests.py test_engine` fails against the current `launcher/engine/containers.conf` with that violation only, and that both new cases pass.
- [x] 1.2 In `launcher/engine/containers.conf`, replace `pids_limit = 512` with the comment of design D1.

  Verify:
  - `python3 -B tools/parallel_tests.py test_engine test_image_pins test_update_check` passes;
  - `grep -nE '^[[:space:]]*pids_limit' launcher/engine/containers.conf` finds nothing;
  - `podman build --tag localhost/hull-core-engine:latest launcher/engine` succeeds, and `podman run --rm --entrypoint grep localhost/hull-core-engine:latest -cE '^[[:space:]]*pids_limit' /etc/containers/containers.conf` prints `0`. If the session cannot pull the pinned base, keep the error for the record as unavailable in the session.
- [x] 1.3 In `test_engine_cgroup_delegation_in_sessions` in `tests/test_runtime.py`, add the nested run without a limit of design D3, after the explicit-limits run. Assert `NESTED_DEFAULT_PIDS max` when `pids` is among the controllers from `engine_budgets()`, and `NESTED_DEFAULT_PIDS absent` otherwise. Update the case's comment to name "Nested containers have no default task limit".

  Verify:
  - `python3 -B -m py_compile tests/test_runtime.py` passes;
  - the probe's shell text, run against the session's engine with an image the session holds in place of `localhost/hull-test-sample:1` (for example `localhost/al2023-systemd:1.1.0` with `--entrypoint /bin/sh`), prints `NESTED_DEFAULT_PIDS max`;
  - the case still starts one nested container at a time.
- [x] 1.4 Document the rule:
  - in `docs/templates/toolchains.md.tmpl`, the "Nested task limits" bullet of design D4, after "Exec sessions";
  - render it with `python3 -I tools/render_docs.py`;
  - add "Nested containers have no default task limit" to the `SessionEngineTests` row of `docs/launcher-test-map.md`;
  - add the `CHANGELOG.md` `[Unreleased]` "Fixed" entry of design D4.

  Commit group 1 with the co-author trailer, without the change directory. Verify that `python3 -I tools/render_docs.py --check`, `python3 -I tools/legacy-names.py` and `git diff --check` pass, and that the rendered bullet matches the scenario "Nested task limits documented".

## 2. Verification and records

- [x] 2.1 Run `python3 -I tools/select-tests.py main HEAD` and run everything it prints. Keep the output and its `map sha256`. Expected from the areas map (design D5):
  - **unit:** at least `test_engine`, `test_image_pins`, `test_update_check`, `test_render_docs`, `test_propagate` and the release modules of `CHANGELOG.md`, through `tools/parallel_tests.py` in subagents;
  - **compile:** the Python 3.9 compile in the Rocky 9 image of the changed Python files;
  - **checks:** `git diff --check`, `render_docs.py --check`, `legacy-names.py` and `openspec validate align-nested-task-limit --strict`;
  - **runtime:** the engine image preparation, `-k SessionEngineTests` and the `--network` engine case.

  Record the runtime modes as unavailable in the session if the wrapper's own engine stops at `newuidmap` inside the session's engine, as in "Release `hull-ref-21`", and keep the error. Verify that every check passes, or is kept for the record as unavailable with its reason, and that `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-nested-task-limit` passes.
- [x] 2.2 Commit the change directory as "Track the nested task limit change in OpenSpec", with the tasks marked as they stand. Verify that `openspec validate align-nested-task-limit --strict` passes and that `git status` shows no change under `openspec/changes/align-nested-task-limit/`.
- [x] 2.3 In `docs/validation.md`, add "Change `align-nested-task-limit` (<date>)":
  - the cause from spikes S1 to S3 of the design, and the operator's decision of 2026-12-23;
  - the selector output with its `map sha256`, and the results of group 1 and 2.1;
  - the unavailable checks with their reasons;
  - the pending follow-up.

  Commit. Verify that `git diff --check`, `legacy-names.py` and `privacy.py staged` pass.
- [x] 2.4 Update the shared memory on the same branch:
  - `open-items.md`: remove the "Nested task limit" candidate, and add `align-nested-task-limit` to the engine cases of the next product release's host runs, pointing to the new record;
  - `README.md`: the `Updated:` lines of the file and the index.

  Commit, then merge the branch into `main` with `--no-ff`. Verify that the entries name their record, and that `privacy.py check --ref refs/heads/main` passes.
- [ ] 2.5 Check the contents of `.scratch/align-nested-task-limit/` and of the spike sources in `.scratch/nested-pids-limit/`, then remove both. Verify that neither directory exists, that `git worktree list` shows only the main checkout, and that `git status` is clean in `hull-core`.

## Workflow follow-up

- Archive `align-nested-task-limit`, syncing `session-container-engine`, on a branch merged into `main` with `--no-ff`, when the user asks.
- Delete the merged branch on request, with `git branch -d`.
- Include the change in the next `hull-ref-*`, and propagate `launcher/engine/containers.conf` and the shared tests to the six wrappers with `tools/propagate.py` (dry run first), in a separate adoption change. Apply the MODIFIED requirement to `hull-opal`'s `session-container-engine` spec only, and the ADDED requirement to every wrapper.

## Follow-up after closure

- The runner modes of the next product release on WSL and on the macOS Podman Machine, which include `test_engine_cgroup_delegation_in_sessions`. Where the engine has the `pids` controller (S3 found it on the macOS Podman Machine), the case must print `NESTED_DEFAULT_PIDS max`. Elsewhere it must print `NESTED_DEFAULT_PIDS absent`. Its `NESTED_LIMITS` result must not change.
