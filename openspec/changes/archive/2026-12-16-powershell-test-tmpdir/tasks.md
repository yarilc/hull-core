# Tasks

## 1. Reproduce and fix the stub storage

- [x] 1.1 Create the branch `powershell-test-tmpdir` from hull-core `main`, and confirm with `findmnt -no OPTIONS /tmp` that `/tmp` is `noexec`. Then reproduce the failure: run `python3 -B tools/parallel_tests.py test_powershell_tool` in a Haiku sub-agent from a prepared script, with:
  - `/usr/local/bin` out of `PATH`;
  - `HULL_TEST_TMPDIR` set to a new `0700` directory on the workspace mount, removed afterwards;
  - its own scratch directory and log.

  Check the report against the log. Verify that the four tests named in the proposal fail because their stubs cannot be executed, and note the exact failing IDs and error.
- [x] 1.2 In `tests/test_powershell_tool.py`, create the temporary directory of both `setUp` methods with `tempfile.TemporaryDirectory(prefix=..., dir=os.environ.get('HULL_TEST_TMPDIR'))`:
  - `TestPowerShellTool`, with the prefix `powershell-tool-`;
  - `TestAnalyzerPin`, with the prefix `analyzer-pin-`.

  Verify:
  - the run of 1.1, repeated, passes all 12 tests on the `noexec` `/tmp`;
  - a run with `HULL_TEST_TMPDIR` unset and `TMPDIR` set to a new directory on the workspace mount also passes, so the default temporary directory still works;
  - no `tempfile.TemporaryDirectory()` without `dir=` is left in the module.

## 2. Integration and record

- [x] 2.1 Commit the fix on the branch, and run `python3 -I tools/select-tests.py main HEAD` and every check it prints. For unit runs:
  - keep `/usr/local/bin` out of `PATH`;
  - set `HULL_TEST_TMPDIR` to a new directory on the workspace mount, removed afterwards;
  - run independent checks in parallel on Haiku sub-agents, each from a prepared script with its own scratch directory;
  - check every report against its log.

  Verify that every printed check passes, or is recorded as unavailable in the session with its reason.
- [x] 2.2 Add an entry at the top of `docs/validation.md` with:
  - the selector output and its `map sha256`;
  - the reproduction of 1.1 and the results of 1.2 and 2.1, naming the checks that shared an engine;
  - a note that this resolves the observation on `tests/test_powershell_tool.py` in the `hull-ref-16` record;
  - the checks unavailable in the session;
  - the follow-up items below as pending.

  Commit the entry on the branch. Verify that `openspec validate powershell-test-tmpdir --strict`, `python3 -I tools/legacy-names.py` and `git diff --check main` pass.

## Follow-up after closure

- Push hull-core and check that its `verify` job is green, including the "Host unit tests" step.

## Workflow follow-up

- Archive the change after review, sync the `unit-test-runner` spec, then commit and merge the branch into hull-core `main` with `--no-ff`.
