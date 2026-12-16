## Purpose

Define the release metadata and evidence that operators can verify when preparing a coordinated product release across the Hull family.

## ADDED Requirements

### Requirement: Product release metadata agrees with the family decision

Each product candidate SHALL expose its approved release version in `VERSION` and `--hull-version`. Its changelog SHALL contain a release entry for that version and describe the changes since the product's previous public release or the capabilities available at its first public release.

#### Scenario: Coordinated v1.1.0 candidates

- **WHEN** the seven Hull products are prepared for `v1.1.0`
- **THEN** each candidate reports `1.1.0` and its release notes are available under the matching changelog entry
- **AND** Opal's notes describe its first public release at `1.1.0`

#### Scenario: Upgrade from a release with bundled OpenSpec

- **WHEN** an operator reads the notes for a candidate that moves bundled OpenSpec to the standalone toolchain kit
- **THEN** the notes describe the CLI and host configuration mount changes
- **AND** the notes explain how to register the kit and where to copy existing configuration manually for the operator's host platform

### Requirement: Coordinated release evidence identifies the tested revisions

The family release record SHALL identify the adopted reference and each product's proposed tag, exact candidate commit and local readiness results. It SHALL distinguish local verification from the checks required on published candidates.

#### Scenario: Candidate archives match product metadata

- **WHEN** a product candidate is recorded as locally ready
- **THEN** its proposed tag matches the product metadata and its notes can be extracted
- **AND** both archive formats contain the version and user guides from that exact commit with resolving documentation links and passing checksums

#### Scenario: Publication checks are still pending

- **WHEN** candidate verification succeeds locally while a published commit or its successful GitHub `verify` result is unavailable
- **THEN** the family release record marks publication verification as pending for that product
