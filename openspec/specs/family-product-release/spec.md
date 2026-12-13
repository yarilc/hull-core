# family-product-release Specification

## Purpose

Define the release metadata and evidence that operators can verify when preparing a coordinated product release across the Hull family.

## Requirements

### Requirement: Product release metadata agrees with the family decision

Each product candidate SHALL expose its approved release version in `VERSION` and `--hull-version`. Its changelog SHALL contain a release entry for that version and describe the changes since the product's previous public release or the capabilities available at its first public release.

#### Scenario: Coordinated release candidates

- **WHEN** every Hull product is prepared for the coordinated release version `X.Y.Z`
- **THEN** each candidate reports `X.Y.Z` and its release notes are available under the matching changelog entry
- **AND** a product released for the first time describes the capabilities available at that release

#### Scenario: Upgrade across a breaking change

- **WHEN** an operator reads the notes for a candidate that removes or moves a bundled tool, a mount or a setting, as when bundled OpenSpec moved to the standalone toolchain kit
- **THEN** the notes describe what changed for the CLI and the host configuration
- **AND** the notes explain the migration steps for the operator's host platform

### Requirement: Coordinated release evidence identifies the tested revisions

The family release record SHALL identify the adopted reference and each product's proposed tag, exact candidate commit and local readiness results. It SHALL distinguish local verification from the checks required on published candidates.

#### Scenario: Candidate archives match product metadata

- **WHEN** a product candidate is recorded as locally ready
- **THEN** its proposed tag matches the product metadata and its notes can be extracted
- **AND** both archive formats contain the version and user guides from that exact commit with resolving documentation links and passing checksums

#### Scenario: Publication checks are still pending

- **WHEN** candidate verification succeeds locally while a published commit or its successful GitHub `verify` result is unavailable
- **THEN** the family release record marks publication verification as pending for that product

### Requirement: Product tags identify verified published candidates

An annotated product tag SHALL identify the approved candidate commit in the product repository. Before the tag is pushed, the commit SHALL be reachable from published `main` and have a successful `verify` job on `main` for that exact SHA, including the release packaging and checksum step. For a coordinated release, the adopted Core reference tag SHALL be available on its origin and peel to the commit recorded by the wrappers.

#### Scenario: Candidate reaches the publication gate

- **WHEN** a product candidate is ready for tagging
- **THEN** the family release record identifies its final SHA, the published `main` tip used to verify reachability, and the successful CI run for that SHA
- **AND** the recorded Core reference tag resolves to the commit adopted by the wrappers

#### Scenario: Integration changes the candidate revision

- **WHEN** integrating a product results in a different candidate SHA
- **THEN** the release record identifies the new SHA and records its metadata and archive verification
- **AND** publication eligibility depends on the successful `verify` job for that new SHA on `main`

#### Scenario: Publication is blocked or resumed

- **WHEN** the candidate is unreachable from published `main`, CI evidence is missing or unsuccessful, or the intended tag resolves to a different commit
- **THEN** the operator records the blocker and leaves the existing refs intact
- **AND** a later attempt can resume from an existing matching annotated tag once the same SHA and publication checks are confirmed

### Requirement: Published release assets are verified against their source

Each published product release SHALL provide the `.tar.gz` and `.zip` archives and `SHA256SUMS`, release notes from the tagged revision, and build provenance from the product's GitHub Release workflow. The family record SHALL identify the release URL and workflow run and report the results of downloading and verifying the assets.

#### Scenario: Published product release is verified

- **WHEN** a product's tag-triggered Release workflow succeeds
- **THEN** the published tag peels to the recorded candidate SHA and the notes match that revision's release entry and package metadata
- **AND** the downloaded archives pass `SHA256SUMS`, contain matching payloads with the approved version, and include the user guides with working archive-local links
- **AND** the published assets have verifiable attestations from the expected repository and release workflow

#### Scenario: Coordinated release is complete

- **WHEN** every Hull product has a verified published release for the coordinated version
- **THEN** the family release record contains the final candidate, CI and release run, tag, release URL, and asset verification for each product
