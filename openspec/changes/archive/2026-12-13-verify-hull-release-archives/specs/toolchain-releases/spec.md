## ADDED Requirements

### Requirement: Published kit releases are verified
After a kit release is published, the operator SHALL verify its assets with the same versioned verification tool in `hull-core` that verifies product releases. For a kit, the tool SHALL check the assets, checksums, attestations and archive formats, and SHALL run nothing from the archives.

#### Scenario: Kit release passes verification
- **WHEN** the operator runs the tool in kit mode for tag `v1.0.0` of a kit repository
- **THEN** it downloads the assets into a new directory, requires exactly `<kit>-v1.0.0.tar.gz`, `<kit>-v1.0.0.zip` and `SHA256SUMS`, verifies the checksums and each archive's attestation for the kit's release workflow, and reports the commit the tag peels to
- **AND** it requires that both archives hold the same safe members with identical bytes and modes under one `<kit>-v1.0.0/` directory

#### Scenario: Kit release asset is wrong or missing
- **WHEN** an asset is missing or extra, a checksum or attestation does not verify, or the two formats differ
- **THEN** the tool exits non-zero naming the kit and the failed check
