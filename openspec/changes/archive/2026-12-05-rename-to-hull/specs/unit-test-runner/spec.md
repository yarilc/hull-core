# Spec Delta

## MODIFIED Requirements

### Requirement: Runner runs the same tests as a serial run
For the same selection, the runner SHALL run exactly the tests that `python3 -m unittest` runs. Tests that skip SHALL skip with the same reasons, and the environment, including `HULL_TEST_TMPDIR`, SHALL reach every worker unchanged.

#### Scenario: Same count as unit discovery
- **WHEN** the runner and `python3 -m unittest discover -s tests` run on the same checkout
- **THEN** both report the same number of tests run and skipped

#### Scenario: Runtime opt-ins
- **WHEN** `HULL_RUNTIME_TESTS` is unset
- **THEN** the opt-in runtime tests skip in the runner exactly as in a serial run
