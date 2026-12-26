# upstream-update-admission Specification

## Purpose

Defines how a pinned upstream input of any Hull family repository may change: which releases are admitted, how changelogs and documentation are reviewed, how emergency fixes for security and critical defects get in, and what every update check records. Stability and security come before novelty.

## Requirements

### Requirement: Pinned inputs change only to admitted releases
A pinned upstream input SHALL change only to a release that this policy admits at an update check. Pinned upstream inputs are the versions, digests, checksums and lock entries by which `hull-core`, a wrapper or a toolchain kit selects third-party software, such as agent CLIs, images, kit components, locked packages and GitHub Actions. Keeping the current pin SHALL be allowed unless a requirement of this policy forces a move.

#### Scenario: Newer releases, none admitted
- **WHEN** a check finds newer releases of an input and admits none of them
- **THEN** the pin stays
- **AND** the record states when the next candidate can become admissible

#### Scenario: Every kind of input
- **WHEN** a maintainer updates a pinned GitHub Action, a package of a lock file or a kit's image digest
- **THEN** the same conditions apply as for an agent CLI

### Requirement: Only general-availability builds are candidates
A candidate SHALL be a general-availability release of the input's declared release line. Builds that the version, the registry or the vendor marks as not final SHALL be excluded: semantic-version pre-release identifiers, registry pre-release flags, and nightly, canary, alpha, beta, release candidate, preview, insiders, next, dev, test, snapshot or experimental builds, channels and tags. A floating tag SHALL NOT be pinned.

#### Scenario: Registry pre-release channel
- **WHEN** an npm package's `next` dist-tag designates a version with a pre-release identifier
- **THEN** that version is not a candidate

#### Scenario: Pre-release on a release page
- **WHEN** a GitHub release is flagged as a pre-release, or its tag carries `-rc.1`
- **THEN** it is not a candidate

#### Scenario: Vendor suffix for final builds
- **WHEN** a vendor marks its final builds with a suffix, such as ACLI `1.3.42-stable`
- **THEN** the suffix does not exclude the release

### Requirement: The vendor's stability channel comes first
When the vendor publishes a stability or long-term-support channel for an input, a candidate SHALL be a release that this channel designates at the check, and the input's declared release line SHALL follow that channel. A faster channel SHALL be used only through the emergency path.

#### Scenario: Stable and latest channels
- **WHEN** the `stable` dist-tag of `@anthropic-ai/claude-code` designates 2.1.345 and `latest` designates 2.1.352
- **THEN** 2.1.345 is the candidate
- **AND** 2.1.352 is considered only as an emergency fix

#### Scenario: Long-term-support line
- **WHEN** PowerShell publishes releases on the 7.6 LTS line and on the 7.7 line
- **THEN** candidates come from the 7.6 line

### Requirement: Withdrawn releases are excluded
A release that its vendor has deprecated, unpublished, yanked or retracted, removed from its update manifest or release page, or told users to skip SHALL NOT be a candidate. When the current pin is withdrawn, the check SHALL handle the input through the emergency path.

#### Scenario: Deprecated on the registry
- **WHEN** the npm metadata of a version carries a `deprecated` message
- **THEN** that version is not a candidate

#### Scenario: Manifest rolled back
- **WHEN** a vendor's update manifest returns to an earlier version after announcing a newer one
- **THEN** the newer version is not a candidate

#### Scenario: Current pin withdrawn
- **WHEN** the pinned version is deprecated after it was admitted
- **THEN** the check evaluates a move under the emergency path

### Requirement: Candidates are at least 36 hours old
A candidate SHALL have been public for at least 36 hours at the check, unless the exemption for bbrelay releases before `1.0.0` applies. The time SHALL be the release's publication time on its source: the registry publish time, the release page time or the artifact's `Last-Modified` time, and for an image digest the registry's push time or, when it reports none, the image creation time. When sources disagree, the later time SHALL count.

#### Scenario: Release too new
- **WHEN** a release was published 20 hours before the check
- **THEN** it is not a candidate
- **AND** the record states the time at which it reaches 36 hours

#### Scenario: Sources disagree
- **WHEN** the registry publish time and the release page time of a release differ
- **THEN** the later of the two counts

### Requirement: Releases with a recent fix are excluded
A candidate SHALL be excluded when a newer release, public for less than 36 hours, fixes a defect that affects the family's use, that the candidate carries and that came in after the current pin, or presents itself as a hotfix of the candidate. The check SHALL then choose the newest earlier release free of that defect that meets every condition, or keep the current pin until the fix is admitted.

#### Scenario: Regression fixed by a younger release
- **WHEN** release X.Y.0 reaches 36 hours, and X.Y.1, 10 hours old, fixes a crash that X.Y.0 introduced in a command the wrapper uses
- **THEN** X.Y.0 is excluded
- **AND** the check chooses the newest earlier admissible release, or keeps the pin

#### Scenario: Defect already in the current pin
- **WHEN** the younger release fixes a defect that the current pin also carries
- **THEN** the candidate is not excluded for that defect, because the update does not make it worse

#### Scenario: Defect outside the family's use
- **WHEN** the younger release fixes only a feature the family does not use, such as a desktop application
- **THEN** the candidate is not excluded for it
- **AND** the record says why

### Requirement: Changelogs and documentation are reviewed
Before admitting a release, the check SHALL read the vendor's release notes or changelog for every release after the current pin up to the newest one published, including those too new to be candidates, and the vendor's upgrade notes, known issues and security advisories. The review SHALL note breaking changes, new or changed network endpoints, runtime requirements, state or configuration paths and license changes.

#### Scenario: New network host in the notes
- **WHEN** the notes of a candidate agent CLI add a network host
- **THEN** the record lists it
- **AND** the wrapper updates its endpoint inventory and policy revision in the same change as the pin

#### Scenario: Image digest of the same tag
- **WHEN** only the digest of a pinned image tag changes
- **THEN** the review reads the distribution's security announcements and the image's version labels for that period

#### Scenario: No published notes
- **WHEN** the vendor publishes no notes for a candidate
- **THEN** the record says so
- **AND** the candidate is admitted only after the comparison that the input's own procedure provides, such as a static endpoint inventory, or the pin is kept

### Requirement: Emergency fixes are always considered
Every check SHALL look for releases after the current pin that fix a security vulnerability or a critical defect, such as a crash at startup, data loss, broken authentication or a broken installation. When the defect affects the family's use of the current pin, the check SHALL evaluate the fixing release even if it is under 36 hours old, has a recent fix or lies outside the stability channel.

#### Scenario: Vulnerable pin
- **WHEN** a security advisory names the pinned version as vulnerable in a feature the wrapper uses, and the fixed release is 6 hours old
- **THEN** the check evaluates the fixed release under the emergency conditions

#### Scenario: Defect outside the family's use
- **WHEN** an advisory concerns only a feature the family does not use
- **THEN** no emergency applies, the regular conditions decide
- **AND** the record says why

### Requirement: Emergency admissions are confirmed and rechecked
An emergency release SHALL be a general-availability release that is not withdrawn and has passed the review. A vendor source other than the package registry, such as a security advisory, a CVE record or the release notes in the vendor's repository, SHALL confirm the fix. The record SHALL name the defect, that source and each waived condition, and a recheck SHALL follow once the release is 36 hours old.

#### Scenario: Claim only in the registry
- **WHEN** only the package metadata claims a security fix and no other vendor source confirms it
- **THEN** no emergency admission takes place, and the regular conditions decide

#### Scenario: Recheck finds a withdrawal
- **WHEN** the recheck finds the emergency release withdrawn or superseded by a fix of its own
- **THEN** a new emergency check runs for the input

### Requirement: Support windows are reported
Every check SHALL report, with the date, each pinned input whose release line has lost security support from its vendor or distribution, or loses it within 180 days. Long-term support from the vendor or distribution counts as support. An input past its end of support SHALL move to a supported line through its own change, which follows this policy.

#### Scenario: Line out of support
- **WHEN** the guard compiler pins Alpine 3.20, out of support since 2026-04-01
- **THEN** the check reports it as past its end of support
- **AND** the move to a supported line gets its own change

#### Scenario: Line ending soon
- **WHEN** a check on 2026-12-18 finds a Node.js 22 base, supported until 2027-04-30
- **THEN** it reports the line as ending within 180 days

#### Scenario: Long-term support
- **WHEN** Debian 12 has left regular security support, and Debian LTS supports it until 2028-06-30
- **THEN** the line counts as supported until 2028-06-30, and the record names the LTS source

### Requirement: Every check is recorded
Each update check SHALL be recorded in the `docs/validation.md` of the repository whose pins it evaluates, or of `hull-core` for a family-wide check. The record SHALL hold the check time in UTC, the current pins, each release considered with its publication time, each exclusion with its condition, the sources read, the decision and, for each pending release, when it can become a candidate.

#### Scenario: Pin held
- **WHEN** a check admits no release for an input
- **THEN** the record still lists the releases considered and their exclusions

#### Scenario: Later question
- **WHEN** a later check needs to know why a version was skipped
- **THEN** it finds the condition and the source in the earlier record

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
