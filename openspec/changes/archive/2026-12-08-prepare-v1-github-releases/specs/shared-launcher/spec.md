# Spec Delta

## ADDED Requirements

### Requirement: Product version reporting via --hull-version
The shared launcher core `launcher/core.sh` SHALL accept `--hull-version`, handle it before host engine, setup, or Python checks, print `<name> <version>` from the checkout or installation `VERSION` file, fail closed on a missing or malformed `VERSION`, and document `--hull-version` in `--hull-help`.

#### Scenario: Print product version without Podman
- **WHEN** the operator runs `<name>.sh --hull-version` from a checkout or installed command where `VERSION` contains `1.0.0`
- **THEN** the launcher prints `<name> 1.0.0` and exits 0 without querying Podman or creating state

#### Scenario: Fail closed when VERSION is missing or invalid
- **WHEN** the operator runs `<name>.sh --hull-version` with a missing or malformed `VERSION` file
- **THEN** the launcher prints an actionable error to stderr and exits non-zero
