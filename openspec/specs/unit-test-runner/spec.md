# unit-test-runner Specification

## Purpose
Run the reference's unit test modules in parallel worker processes, with the same tests and the same verdict as a serial `unittest` run, so a change's unit checks take a fraction of the serial time.

## Requirements

### Requirement: Runner runs unit tests in parallel workers
`tools/parallel_tests.py` SHALL run unit tests from the checkout's `tests` directory in parallel worker processes. The tests come from a discovery pattern, from module, class or test names, or from every `test_*.py` module. The default number of workers SHALL be the host's CPU count, at most 4; an option SHALL set another number. Each worker SHALL be a new interpreter, never a fork of the runner, so the fixtures a module creates when imported stay private to that worker.

#### Scenario: Default run on four CPUs
- **WHEN** the operator runs the runner without options from the repository root on a host with 4 CPUs
- **THEN** four workers run every unit test module, and each test runs once

#### Scenario: Fixture roots created at import
- **WHEN** two workers import `tests/test_launcher.py`
- **THEN** each worker uses its own private fixture root and removes it when it exits

### Requirement: Runner runs the same tests as a serial run
For the same selection, the runner SHALL run exactly the tests that `python3 -m unittest` runs. Tests that skip SHALL skip with the same reasons, and the environment, including `HULL_TEST_TMPDIR`, SHALL reach every worker unchanged.

#### Scenario: Same count as unit discovery
- **WHEN** the runner and `python3 -m unittest discover -s tests` run on the same checkout
- **THEN** both report the same number of tests run and skipped

#### Scenario: Runtime opt-ins
- **WHEN** `HULL_RUNTIME_TESTS` is unset
- **THEN** the opt-in runtime tests skip in the runner exactly as in a serial run

### Requirement: Runner schedules fixture classes and run-alone classes
The runner SHALL schedule single tests, so a free worker takes the next test. A class with class-level fixtures, or in a module with module-level fixtures, SHALL run whole in one worker. A class marked to run alone SHALL run after all other tests have finished, with no other test running at the same time.

#### Scenario: Class with class-level fixtures
- **WHEN** a selected class defines `setUpClass`
- **THEN** all its selected tests run in one worker, and its fixtures are set up once

#### Scenario: Timing-sensitive class
- **WHEN** a class that measures short elapsed times is marked to run alone
- **THEN** it runs after the parallel phase, while no other test runs

### Requirement: Runner reports results, durations and exit status
The runner SHALL print:
- each failure and error with its traceback, failed subtests included, and each unexpected success;
- the totals of tests run, failures, errors and skips;
- the wall time;
- the slowest tests with their durations.

It SHALL exit nonzero when a test fails or errors, or when a worker stops before its tests finish, naming the tests that worker left unfinished.

#### Scenario: Failed subtest
- **WHEN** one subtest of a selected test fails
- **THEN** the report shows that subtest's parameters and traceback, and the runner exits nonzero

#### Scenario: Worker killed
- **WHEN** a worker process is killed while it runs a test
- **THEN** the runner reports that test as unfinished and exits nonzero

#### Scenario: Durations
- **WHEN** a run finishes
- **THEN** the report lists the slowest tests, slowest first, with their durations in seconds

### Requirement: Runner works on the hosts that run unit tests
The runner SHALL need only the Python standard library, and SHALL work with Python 3.9 and later. Python 3.9 is the version on the Rocky 9 lab host.

#### Scenario: Rocky 9 host Python
- **WHEN** the runner runs under Python 3.9
- **THEN** it runs and reports as under Python 3.12

### Requirement: Host unit test fixtures tolerate deep temporary paths and concurrent process reaping
Shared host unit test fixtures SHALL bind `AF_UNIX` sockets independently of the absolute length of `HULL_TEST_TMPDIR` or wrapper temporary directory prefixes so tests do not fail with Linux's 108-byte `sun_path` limit on CI runners or deep workspaces. Process-termination checks in host unit tests SHALL treat a vanishing `/proc/<pid>/stat` entry as an already-terminated process rather than failing with `FileNotFoundError`.

#### Scenario: Synthetic restricted launch under a deep `HULL_TEST_TMPDIR`
- **WHEN** host unit tests run with a temporary directory root whose full path to `transport/proxy.sock` exceeds 108 bytes
- **THEN** synthetic restricted-mode fixtures create the proxy socket without raising an `AF_UNIX` path-length `OSError`

#### Scenario: Process reaped between `/proc/<pid>` check and stat read
- **WHEN** a killed subprocess is reaped by the kernel after its `/proc/<pid>` directory is observed and before `/proc/<pid>/stat` is read
- **THEN** the termination check treats the process as exited and completes without raising `FileNotFoundError`

### Requirement: Host unit test stubs run from the test temporary directory
A host unit test that writes an executable stub, such as a fake `podman` or `curl` placed on `PATH`, SHALL create it in a temporary directory under `HULL_TEST_TMPDIR` when that variable is set, and under the default temporary directory otherwise. With `HULL_TEST_TMPDIR` on executable storage, the test's result SHALL NOT depend on whether `/tmp` allows execution.

#### Scenario: Session whose /tmp is noexec
- **WHEN** `/tmp` is mounted `noexec`, `HULL_TEST_TMPDIR` names a private directory on executable storage, and `tests/test_powershell_tool.py` runs
- **THEN** its stub `podman` and `curl` are created under `HULL_TEST_TMPDIR`, and every test of the module passes

#### Scenario: Variable unset
- **WHEN** `HULL_TEST_TMPDIR` is unset
- **THEN** the test creates its stubs under the default temporary directory, as before
