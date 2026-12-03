# Tasks

**Where tests run:** runtime modes on the session engine, alone; the Python 3.9 compile in the Rocky 9 image (`c7307cfbcff9`). Independent checks run at the same time on Haiku subagents, and their reports are checked against the logs.

## 1. Runtime test environment

- [x] 1.1 Add `'TMPDIR': str(self.native)` to `RuntimeTests.setUp` in `tests/test_runtime.py`, with a comment tying it to the identical-path rule, as in `SessionEngineTests` (design D1).

  Verify that `bash tests/run-runtime.sh -k test_ca_mount_and_environment` passes in both state modes, and that the Python 3.9 compile of the file passes.

## 2. Procedure and record

- [x] 2.1 Add the item of design D2 to the first-adoption list of `docs/propagation.md`, step 2.

- [x] 2.2 Run what `python3 -I tools/select-tests.py` prints. Run the default runtime mode in full and alone, and compare its results with the `sandbox-ref-54` runs (design D3).

  Record in this change's section of `docs/validation.md`:
  - the selector's output and `map sha256`;
  - each command's result, and the unavailable checks.

  The section resolves the `sandbox-ref-54` finding on `test_ca_mount_and_environment`.

## Follow-up after closure

- The default runtime mode on WSL and on the native Linux host: resolved by the next release.
- Claude's first adoption at or after `sandbox-ref-48`: the `TMPDIR` item of `docs/propagation.md` step 2.

## Workflow follow-up

- Archive the change, then commit and merge on a branch when the operator asks. No tag is needed.
