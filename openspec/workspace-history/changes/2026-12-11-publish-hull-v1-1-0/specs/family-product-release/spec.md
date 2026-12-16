# Spec Delta

## ADDED Requirements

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

- **WHEN** all seven Hull products have verified published releases for `v1.1.0`
- **THEN** the family release record contains the final candidate, CI and release run, tag, release URL, and asset verification for each product
- **AND** Opal has its first public release at `v1.1.0`
