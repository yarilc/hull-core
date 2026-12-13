# reference-release-adoption Specification

## Purpose

Define what constitutes coordinated adoption of a Hull reference release across the wrapper repositories and how operators can verify the adopted baseline.

## Requirements

### Requirement: Family adopts a single reference commit

A family-wide adoption SHALL resolve to one annotated `hull-ref-N` tag in `hull-core`. Every wrapper in the family inventory SHALL pin that tag and its peeled commit, with byte-identical copies of the release's shared inventory.

#### Scenario: Completed adoption

- **WHEN** a family-wide adoption is complete
- **THEN** every wrapper manifest names the same reference tag and commit and covers every shared file declared by the release
- **AND** every file in those manifests matches the corresponding file in the release

#### Scenario: Candidate cannot propagate to one wrapper

- **WHEN** a propagation dry run from an adopted tag to the proposed release candidate fails for any wrapper
- **THEN** the candidate is ineligible for a family release tag until the failure is resolved

### Requirement: Parity records distinguish adoption and runtime evidence

The reference and all wrappers SHALL carry identical family parity tables at adoption completion. Each table SHALL name the reference and every wrapper, record the current adoption tag and retain the release and result of previously recorded runtime checks.

#### Scenario: One runtime check remains pending

- **WHEN** a wrapper adopts a release with a runtime check outstanding on another host
- **THEN** its adoption cell names the adopted release and its validation record identifies the outstanding check as pending
- **AND** earlier runtime results retain their original tag and outcome

### Requirement: Adoption carries required wrapper migrations

Every wrapper SHALL complete the runtime, image and operator documentation migrations required by the adopted reference release. The wrapper's validation record SHALL distinguish checks run in the working session, reference evidence for shared checks and host follow-up. When the adoption changes the release packager or documentation shipped in release archives, the adoption SHALL record successful archive dry-runs for the adopted revisions.

#### Scenario: The reference moves a bundled tool into the toolchain library

- **WHEN** a wrapper adopts a reference release that removes bundled OpenSpec in favor of a schema 3 toolchain
- **THEN** its rebuilt base runtime image omits bundled OpenSpec and the launcher accepts the supported schema 3 recipe with persistent state
- **AND** its guides describe how to register the kit and resolve any overlap with wrapper-owned state

#### Scenario: Current documentation reflects the OpenSpec migration

- **WHEN** a current Hull guide or wrapper specification mentions OpenSpec in the context of image contents, image maintenance, or session state after the migration
- **THEN** the image inventory and update procedure describe the inputs and commands provided by the wrapper image
- **AND** the guide or specification describes OpenSpec availability through the standalone kit registered by the operator
- **AND** any OpenSpec persistence it describes follows the declared toolchain state and the selected session state mode

#### Scenario: Adoption includes a release documentation change

- **WHEN** a family-wide adoption changes the shared release packager or the documentation shipped by a wrapper
- **THEN** the adoption evidence identifies the exact adopted commit verified in each affected repository and records a passing dry-run for its `.tar.gz` and `.zip` archives and their `SHA256SUMS`
- **AND** both archives contain the linked wrapper guides and resolve local document paths and anchors
- **AND** repository-only links identify the repository and revision that contain their destinations
