# Spec Delta

## MODIFIED Requirements

### Requirement: Candidates are at least 36 hours old
A candidate SHALL have been public for at least 36 hours at the check, unless the exemption for bbrelay releases before `1.0.0` applies. The time SHALL be the release's publication time on its source: the registry publish time, the release page time or the artifact's `Last-Modified` time, and for an image digest the registry's push time or, when it reports none, the image creation time. When sources disagree, the later time SHALL count.

#### Scenario: Release too new
- **WHEN** a release was published 20 hours before the check
- **THEN** it is not a candidate
- **AND** the record states the time at which it reaches 36 hours

#### Scenario: Sources disagree
- **WHEN** the registry publish time and the release page time of a release differ
- **THEN** the later of the two counts

## ADDED Requirements

### Requirement: bbrelay releases before 1.0.0 need no 36-hour wait
A release of the `bbrelay` input whose version is below `1.0.0` SHALL NOT need 36 hours of publication to be a candidate. Every other condition of this policy SHALL still apply to it, including the review and the record, and the record SHALL state that the 36-hour condition does not apply before `1.0.0`. From `1.0.0` on, every condition SHALL apply, the 36-hour wait included. No other input SHALL be exempt from the wait, except through the emergency path.

#### Scenario: Young release before 1.0.0
- **WHEN** bbrelay `0.2.0` was published 3 hours before the check and meets every other condition
- **THEN** it is a candidate
- **AND** the record states that the 36-hour condition does not apply before `1.0.0`

#### Scenario: Young release from 1.0.0
- **WHEN** bbrelay `1.0.0` was published 3 hours before the check
- **THEN** it is not a candidate
- **AND** the record states the time at which it reaches 36 hours

#### Scenario: Other conditions still apply
- **WHEN** bbrelay `0.3.0-rc.1` is a pre-release, or bbrelay `0.2.1` was withdrawn
- **THEN** neither is a candidate, whatever its age

#### Scenario: Another input before its 1.0.0
- **WHEN** another kit component publishes `0.9.0`, 3 hours before the check
- **THEN** it is not a candidate until it reaches 36 hours
