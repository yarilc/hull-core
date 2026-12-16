# Spec Delta

## MODIFIED Requirements

### Requirement: Native hosts verify a tag after it is created
A release is the reference tag that the operator picks for the wrappers' next adoption. After a release tag, every mode of the full tier SHALL run without `-k` on WSL and on a native Linux host as follow-up, through `tools/release-run.sh` at the tag, and the release's section SHALL record each result per host and name the tags it covers. Tags between releases SHALL NOT need their own host runs. A failure caused by shared code SHALL be fixed by a new change under a new tag.

#### Scenario: Host results under the tag's section
- **WHEN** `hull-ref-55` is a release after `hull-ref-50`
- **THEN** the follow-up runs every mode in full on WSL and on the native Linux host once, its section records both, and the pending host follow-ups of `hull-ref-51` to `hull-ref-54` resolve to it

#### Scenario: Tag that is not a release
- **WHEN** a tag is created and the operator does not pick it for an adoption
- **THEN** its section records the session's checks and names no host run of its own

#### Scenario: Shared defect found after the tag
- **WHEN** a follow-up run on the native Linux host fails because of shared code
- **THEN** a new reference change fixes it under a new tag, and the wrappers adopt that tag

#### Scenario: Adoption before the host runs
- **WHEN** a wrapper adopts a release whose follow-up runs are still pending
- **THEN** the adoption proceeds, and its record cites the release's pending follow-up

#### Scenario: Runner line in the release follow-up
- **WHEN** a release section lists its host follow-up as pending
- **THEN** it names `bash tools/release-run.sh hull-ref-N` for WSL and for the native Linux host, and the archive of each run holds the results that replace the pending entry
