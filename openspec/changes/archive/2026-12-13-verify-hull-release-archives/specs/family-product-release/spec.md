## MODIFIED Requirements

### Requirement: Coordinated release evidence identifies the tested revisions

The family release record SHALL identify the adopted reference and each product's proposed tag, exact candidate commit and local readiness results. It SHALL distinguish local verification from the checks required on published candidates.

#### Scenario: Candidate archives match product metadata

- **WHEN** a product candidate is recorded as locally ready
- **THEN** its proposed tag matches the product metadata and its notes can be extracted
- **AND** both archive formats contain the version and user guides from that exact commit with resolving documentation links and passing checksums
- **AND** the extracted-archive self-check passes for that commit

#### Scenario: Operator smoke evidence for the candidate

- **WHEN** a product candidate is ready for tagging
- **THEN** the family release record cites the product's `release-smoke.json` runs for `x86_64` and `aarch64`, with their candidate commit, host and operator
- **AND** the record's candidate commit differs from the commit to be tagged only in `release-smoke.json`

#### Scenario: Publication checks are still pending

- **WHEN** candidate verification succeeds locally while a published commit or its successful GitHub `verify` result is unavailable
- **THEN** the family release record marks publication verification as pending for that product

### Requirement: Published release assets are verified against their source

Each published product release SHALL provide the `.tar.gz` and `.zip` archives and `SHA256SUMS`, release notes from the tagged revision, and build provenance from the product's GitHub Release workflow. The operator SHALL verify the published assets with the versioned verification tool in `hull-core`, and the family record SHALL identify the release URL and workflow run and report the tool's results.

#### Scenario: Published product release is verified

- **WHEN** a product's tag-triggered Release workflow succeeds
- **THEN** the published tag peels to the recorded candidate SHA and the notes match that revision's release entry and package metadata
- **AND** the downloaded archives pass `SHA256SUMS`, contain matching payloads with the approved version, and include the user guides with working archive-local links
- **AND** the published assets have verifiable attestations from the expected repository and release workflow
- **AND** the downloaded archives pass the extracted-archive self-check

#### Scenario: Verification tool run on a product release

- **WHEN** the operator runs the verification tool for a tag and one or more product repositories
- **THEN** for each repository it downloads the release assets into a new directory, requires exactly the two archives and `SHA256SUMS`, verifies the checksums and each archive's attestation for that repository's release workflow, reports the commit the tag peels to, and runs the self-check on the downloaded archives
- **AND** it runs no file from an archive before the checksum and attestation checks of that archive pass
- **AND** it exits non-zero naming every repository and check that failed

#### Scenario: Coordinated release is complete

- **WHEN** every Hull product has a verified published release for the coordinated version
- **THEN** the family release record contains the final candidate, CI and release run, tag, release URL, and asset verification for each product
