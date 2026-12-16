# Spec Delta

## ADDED Requirements

### Requirement: Host unit test stubs run from the test temporary directory
A host unit test that writes an executable stub, such as a fake `podman` or `curl` placed on `PATH`, SHALL create it in a temporary directory under `HULL_TEST_TMPDIR` when that variable is set, and under the default temporary directory otherwise. With `HULL_TEST_TMPDIR` on executable storage, the test's result SHALL NOT depend on whether `/tmp` allows execution.

#### Scenario: Session whose /tmp is noexec
- **WHEN** `/tmp` is mounted `noexec`, `HULL_TEST_TMPDIR` names a private directory on executable storage, and `tests/test_powershell_tool.py` runs
- **THEN** its stub `podman` and `curl` are created under `HULL_TEST_TMPDIR`, and every test of the module passes

#### Scenario: Variable unset
- **WHEN** `HULL_TEST_TMPDIR` is unset
- **THEN** the test creates its stubs under the default temporary directory, as before
