# Proposal

## Why

`tests/test_powershell_tool.py` writes its stub `podman` and `curl` into
`tempfile.TemporaryDirectory()` and ignores `HULL_TEST_TMPDIR`. In a working
session, `/tmp` is `noexec`, so `tools/powershell.sh` cannot run the stubs and
four tests fail for the session's reasons:
- `test_explicit_override_present`;
- `test_explicit_override_missing_fails_closed`;
- `test_toolchain_index_discovery_present`;
- `test_toolchain_index_missing_image_falls_back_and_fails_offline`.

`AGENTS.md` asks every test with stubs to honor `HULL_TEST_TMPDIR`. The
`hull-ref-16` record (`docs/validation.md`) found that all 12 tests pass with
`TMPDIR` on the workspace, and noted that the defect "needs a new change". The
`hull-ref-18` full host suite still lists the same four IDs among its failures. Each release and each change that selects
`lint-tools` records these four failures and explains them again.

## What Changes

- `tests/test_powershell_tool.py` creates its temporary directories under
  `HULL_TEST_TMPDIR` when it is set, and under the default temporary directory
  otherwise, in both of its classes:
  - `TestPowerShellTool`, which writes the executable stubs;
  - `TestAnalyzerPin`, which writes only a synthetic kit `build.sh`.

  This is the pattern the other host tests use:
  `tempfile.TemporaryDirectory(prefix=..., dir=os.environ.get('HULL_TEST_TMPDIR'))`.
- The convention that `AGENTS.md` states for tests with stubs becomes a
  requirement of the `unit-test-runner` capability. That capability already
  holds the host unit test fixture rules.

An audit of `tests/*.py` during planning found no other module that executes
a file it writes into a temporary directory created without
`HULL_TEST_TMPDIR`:
- `test_engine`, `test_adoption_run`, `test_launcher`, `test_mirror_validate`
  and `test_qualification` already pass the variable for their stubs;
- `test_network_policy`'s synthetic guard is never executed;
- `test_propagate` runs only `git` and the tool from the checkout.

The two `test_launcher` cases that warn `/hull-scratch inherited noexec`
place the test's guest storage under `/tmp` on purpose: guest storage must not
lie on a host share such as the workspace mount. They stay out of scope.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `unit-test-runner`: adds "Host unit test stubs run from the test temporary
  directory". A host unit test that writes executable stubs creates them under
  `HULL_TEST_TMPDIR` when the variable is set.

## Impact

- **Code:** `tests/test_powershell_tool.py` only. It is reference-only (not in
  `SHARED_TESTS`) and never copied to wrappers, so no tag and no adoption are
  needed. `tools/powershell.sh` is unchanged.
- **Documentation:** the change's record in `docs/validation.md`. `AGENTS.md`
  already states the rule.
- **Validation:** runs here. `test_powershell_tool` runs on the session's
  `noexec` `/tmp` with `HULL_TEST_TMPDIR` on the workspace mount, before and
  after the fix. The other checks are the ones `tools/select-tests.py` prints.
