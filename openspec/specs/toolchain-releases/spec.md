# toolchain-releases Specification

## Purpose

TBD - created by archiving change release-toolchains-v1-0-0. Update Purpose after archive.

## Requirements

### Requirement: Kit release version
Each Hull toolchain kit repository SHALL store its kit release version in a root `VERSION` file containing a single-line semantic version (`X.Y.Z`) followed by LF. The kit version SHALL be independent of the upstream software versions recorded in its recipes or image arguments.

#### Scenario: Kit without VERSION
- **WHEN** a toolchain kit repository is prepared for release
- **THEN** its root contains `VERSION` with `1.0.0` and a trailing LF

#### Scenario: Recipe version differs from kit version
- **WHEN** a recipe declares upstream version `1.27.5` and `VERSION` contains `1.0.0`
- **THEN** both values are valid and neither is derived from the other

### Requirement: Kit changelog
Each toolchain kit SHALL provide a Keep-a-Changelog `CHANGELOG.md` whose section for the released version lists the pinned upstream software versions.

#### Scenario: 1.0.0 changelog
- **WHEN** a kit is tagged `v1.0.0`
- **THEN** `CHANGELOG.md` contains a `[1.0.0]` section naming each pinned upstream component and version

### Requirement: Release tag
A kit release SHALL be published as an annotated tag `v<VERSION>` on a commit reachable from `main` whose smoke tests passed on aarch64 and x86_64.

#### Scenario: Tag matches VERSION
- **WHEN** `VERSION` contains `1.0.0`
- **THEN** the release tag is `v1.0.0` and points to a commit on `main`

### Requirement: Current upstream pins at release
At release time each kit SHALL pin the latest available patch release, and for image sources the current digest, of each upstream component's declared release line, with checksums or digests verified for both architectures.

#### Scenario: Newer patch on the same line
- **WHEN** a kit pins Go 1.27.4 and upstream publishes 1.27.5
- **THEN** the kit is updated to 1.27.5 before tagging

#### Scenario: Newer release outside the line
- **WHEN** PowerShell pins the 7.6 LTS line and upstream publishes 7.7.1
- **THEN** the kit keeps the latest 7.6 release
