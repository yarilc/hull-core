# Tasks

**Where tests run:**
- Unit tests run on the host, with `SANDBOX_TEST_TMPDIR` on the workspace mount.
- The unit discovery runs in `docgen:1.0.0`. Python 3.9 checks run in the Rocky 9 image (`c7307cfbcff9`).
- Runtime modes run against the session engine with the images prepared in the session.
- Independent checks run at the same time, each on a Haiku subagent. Their reports are checked against the logs before they are recorded.

## 1. Launcher

- [x] 1.1 In `launcher/core.sh`, change the create loop's failure branch as design D1 describes:
  - a create without a published ID whose name is absent (`container exists` exits 1) is created once more under the same name;
  - a name removed between the existence and ownership lookups counts as released after a second existence lookup;
  - a lookup timeout or engine error is reported as today;
  - the extra create resets when the index advances.

  Verify that `bash -n` and `bash tools/shellcheck.sh .` pass.

- [x] 1.2 Add `FAKE_RELEASED` (`1`, `inspect`, `always`) and `FAKE_EXISTS_STATUS` to `tests/fake_podman.py`. Add the four phase 6 cases of design D2 to `tests/test_launcher.py`, and update `test_create_failure_preserved_without_cleanup_of_other_containers` to two creates and one copy of the stderr.

  Verify that `python3 -B tools/parallel_tests.py test_launcher` passes. Run the two mutation checks of design D5 on a tmpfs copy, and confirm that each makes the named case fail.

## 2. Runtime suites

- [x] 2.1 Name each run's workspace with a random suffix in `tests/test_runtime.py` (both classes), `tests/test_network_runtime.py` and `tests/test_qualification.py`. Make the engine listing at `tests/test_runtime.py:701` match the run's own prefix (design D3). Verify the Python 3.9 compile of the changed files.

## 3. Procedure and records

- [x] 3.1 Update the remaining documents:
  - the name-reservation row of `docs/launcher-contract.md` names the extra create of a released name (`retry-released-container-names`);
  - the first-adoption migration list in `docs/propagation.md` gains the unique workspace name (design D4);
  - the "Owned container lifecycle" coverage in the contract names the new cases.

## 4. Verification, record and tag

- [x] 4.1 Run what `python3 -I tools/select-tests.py` prints, then `python3 -I tools/select-tests.py --tag sandbox-ref-53`, with the runtime modes in parallel on the session engine (design D5).

  Record in a `sandbox-ref-54` section of `docs/validation.md`:
  - the selector's output and `map sha256`;
  - each command's result;
  - the parallel load, with any rerun alone and both results;
  - the unavailable checks and the follow-up.

  The section resolves the `sandbox-ref-53` follow-up on the launcher's name race.

- [x] 4.2 Update the `Reference (...)` cell of the `sandbox-container` row in `docs/network-contract.md` to `sandbox-ref-54`. Run `git diff --check`, `python3 -I tools/render_docs.py --check` and `openspec validate retry-released-container-names --strict`.

## Follow-up after closure

- Host runner modes: resolved by the next release, which the operator picks for the wrappers' adoption.
- Each wrapper's first adoption: the unique workspace names in its own runtime suites (design D4).

## Workflow follow-up

- Archive the change with its spec sync, commit and merge on a branch, and tag `sandbox-ref-54` on the merge commit when the operator asks.
