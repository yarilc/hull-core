# Spec Delta

## MODIFIED Requirements

### Requirement: Native hosts verify a tag after it is created
A release is a product release `vX.Y.Z`. Its reference is the `hull-ref` tag that every wrapper pins at its candidates. After the release tags, every mode of the full tier SHALL run without `-k` on WSL and on a native Linux host as follow-up, through `tools/release-run.sh` at the reference tag. The product release record SHALL record each result per host and name the tags it covers. Other tags SHALL NOT need their own host runs. New work under a new tag SHALL fix a failure caused by shared code.

#### Scenario: Host results under the tag's section
- **WHEN** `v1.3.0` has the reference `hull-ref-55` and `v1.2.0` had `hull-ref-50`
- **THEN** the follow-up runs every mode in full at `hull-ref-55` on WSL and on the native Linux host once, the record of `v1.3.0` holds both, and the pending host follow-ups of `hull-ref-51` to `hull-ref-54` resolve to it

#### Scenario: Tag that is not a release
- **WHEN** a tag is created and a later tag becomes the next release's reference
- **THEN** its record holds the session's checks and names no host run of its own

#### Scenario: Shared defect found after the tag
- **WHEN** a follow-up run on the native Linux host fails because of shared code
- **THEN** a planned change or a maintenance update fixes it under a new tag, and the wrappers adopt that tag

#### Scenario: Adoption before the host runs
- **WHEN** a wrapper adopts a tag whose host runs wait for the next product release
- **THEN** the adoption proceeds, and its record cites that pending follow-up

#### Scenario: Runner line in the release follow-up
- **WHEN** a product release record lists its host follow-up as pending
- **THEN** it names `bash tools/release-run.sh hull-ref-N` at the release's reference tag for WSL and for the native Linux host, and the archive of each run holds the results that replace the pending entry

## ADDED Requirements

### Requirement: Each shared change is tagged when it merges
Shared work SHALL be tagged once per working session. Shared work is a planned change or a maintenance update of this repository that modifies, adds or removes a file of the shared inventory. The tag `hull-ref-N` goes on the last merge commit into `main` of that work in the session, after the reference's runs before tagging. The work's own `docs/validation.md` record SHALL name the tag, with no separate release section. Work that touches no shared file SHALL create no tag.

#### Scenario: Shared update merged
- **WHEN** a maintenance update moves the proxy base under `network/` and merges into `main`
- **THEN** its merge commit gets the next `hull-ref` tag, and the update's record names the tag and the modes run before tagging

#### Scenario: Two pieces of shared work in one session
- **WHEN** a planned change and a maintenance update that both touch `setup/` merge in one session
- **THEN** one tag on the later merge commit covers both, and both records name it

#### Scenario: Work outside the shared inventory
- **WHEN** a change modifies only `tools/` and `docs/`
- **THEN** no tag is created, and the wrappers have nothing to adopt

### Requirement: Adoptions are maintenance updates
A wrapper SHALL adopt each new `hull-ref` tag in the continuous cycle as a maintenance update, with no OpenSpec change. The adoption SHALL apply the spec deltas of the range's reference changes to the wrapper's main specs, for the capabilities the wrapper has, with the wrapper's names. An adoption that needs a design decision of its own in the wrapper SHALL be a planned change in that wrapper.

#### Scenario: Range with a delta for a wrapper capability
- **WHEN** the plan lists a reference change with a `session-container-engine` delta, and the wrapper has that main spec
- **THEN** the adoption branch updates the wrapper's main spec with that delta, and its record names the reference change

#### Scenario: Reference-only capability
- **WHEN** a reference change of the range has a delta marked `[not in target]`
- **THEN** the adoption leaves the wrapper's specs unchanged for that capability

#### Scenario: Adoption that needs a decision
- **WHEN** an adopted tag removes a hook whose replacement in the wrapper has more than one reasonable form
- **THEN** the wrapper opens a planned change for the adoption, and the tag is adopted through it
