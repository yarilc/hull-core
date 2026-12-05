# Spec Delta

## MODIFIED Requirements

### Requirement: Runner runs the checklist of an adopted wrapper
`tools/adoption-run.sh` SHALL take a wrapper checkout, the old tag and the new tag. It SHALL run, from the checkout's root and in order, exactly the commands that `tools/propagate.py --checklist` prints for that checkout. A checkout whose manifest does not name the new tag and its commit SHALL be refused before anything runs.

#### Scenario: Adopted checkout
- **WHEN** the operator runs the runner on a wrapper checkout whose manifest names `hull-ref-36` and its commit, from `hull-ref-35`
- **THEN** it runs each command of the checklist for that range, and only those

#### Scenario: Checkout on another tag
- **WHEN** the wrapper checkout's manifest still names the old tag
- **THEN** the runner exits nonzero naming both tags, and runs no command

### Requirement: Host unit tests with private storage
The runner SHALL run the checklist's host unit tests with `HULL_TEST_TMPDIR` on a new private directory:
- on the host's Python, when it is 3.11 or later;
- otherwise in the wrapper's runtime image, without network and with a private tmpfs.

The summary SHALL say where they ran.

#### Scenario: Host with Python 3.12
- **WHEN** the runner runs on WSL with Python 3.12
- **THEN** the host unit tests run on the host, with `HULL_TEST_TMPDIR` on a directory of mode 0700 that the runner created

#### Scenario: Host with Python 3.9
- **WHEN** the runner runs on the Rocky 9 lab host with Python 3.9
- **THEN** the host unit tests run in the runtime image, and the summary says so
