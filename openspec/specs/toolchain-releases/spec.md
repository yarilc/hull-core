# toolchain-releases Specification

## Purpose

Define how a Hull toolchain kit is versioned, verified and published: the kit version and changelog, the CI gate on `main`, the operator smoke record for both architectures, and the tagged GitHub Release with packaged archives, checksums and build provenance attestations.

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
A kit release SHALL be published as an annotated tag `v<VERSION>` on a commit reachable from published `main` whose kit CI `verify` check passed and whose offline smoke tests an operator confirmed on x86_64 and aarch64.

#### Scenario: Tag matches VERSION
- **WHEN** `VERSION` contains `1.0.0`
- **THEN** the release tag is `v1.0.0` and points to a commit on published `main`

#### Scenario: Smoke confirmed on one architecture only
- **WHEN** a `v1.0.0` tag is pushed and the smoke record confirms aarch64 but not x86_64
- **THEN** the release workflow fails and no GitHub Release is created for that tag

#### Scenario: Candidate without passing CI
- **WHEN** the candidate commit is not on published `main`, or its kit CI run failed, is pending or is missing
- **THEN** the release procedure defers pushing the tag

### Requirement: Current upstream pins at release
At release time each kit SHALL pin the latest available patch release, and for image sources the current digest, of each upstream component's declared release line, with checksums or digests verified for both architectures.

#### Scenario: Newer patch on the same line
- **WHEN** a kit pins Go 1.27.4 and upstream publishes 1.27.5
- **THEN** the kit is updated to 1.27.5 before tagging

#### Scenario: Newer release outside the line
- **WHEN** PowerShell pins the 7.6 LTS line and upstream publishes 7.7.1
- **THEN** the kit keeps the latest 7.6 release

### Requirement: Kit continuous integration
Each toolchain kit SHALL ship a `.github/workflows/ci.yml` triggered on pushes to `main` and pull requests and callable from the release workflow. It SHALL run whitespace and LF checks, `VERSION` and `CHANGELOG.md` validation, the archive packaging dry-run with checksum verification, ShellCheck on tracked shell scripts, PSScriptAnalyzer on tracked PowerShell scripts, and the kit's host unit tests. It SHALL need neither a container runtime nor sibling checkouts.

#### Scenario: Actions are pinned
- **WHEN** a kit workflow references an external GitHub Action
- **THEN** the reference is a full 40-character commit SHA and the job requests only the permissions it uses

#### Scenario: Pull request runs the kit gate
- **WHEN** a pull request targets `main` of a kit
- **THEN** the `verify` job runs every listed check with SHA-pinned actions and fails if any check fails

#### Scenario: Required check blocks a merge
- **WHEN** the `verify` check fails on a pull request into a kit's `main`
- **THEN** the branch rules block the merge

### Requirement: Kit source archive packaging
The kit packager SHALL build `<kit>-vX.Y.Z.tar.gz`, `<kit>-vX.Y.Z.zip` and `SHA256SUMS` from the files tracked at the tagged commit. It SHALL exclude `tests/`, `openspec/`, `.github/`, kit-maintenance `tools/`, `release.json` and `release-smoke.json`, and include everything an operator needs to build the toolchain. Both archives SHALL contain identical files with LF line endings and preserved executable bits.

#### Scenario: Line endings and modes
- **WHEN** a kit release is packaged
- **THEN** text files in both archives use LF and shell scripts keep their executable bit

#### Scenario: Reproducible archives
- **WHEN** the same kit commit is packaged twice with the same `SOURCE_DATE_EPOCH` and no network access
- **THEN** both runs produce byte-identical archives and `SHA256SUMS`

#### Scenario: Archive is usable without the repository
- **WHEN** an operator extracts either archive of a kit release
- **THEN** it contains the README, LICENSE, CHANGELOG, VERSION, the build scripts and every recipe, mirror, image or bundle file the README's build instructions use, and no test, planning or CI tree

#### Scenario: Archive links resolve
- **WHEN** an archived Markdown file links to a file that is not in the payload
- **THEN** the archived link points to that file at the tagged commit on GitHub, and packaging fails if a local link has no destination

### Requirement: Kit release workflow
Each toolchain kit SHALL ship a `.github/workflows/release.yml` triggered by `v*.*.*` tag pushes. Before publication it SHALL verify that the tag equals `v<VERSION>` with a matching `CHANGELOG.md` section, run the kit CI gate, and validate the operator smoke record. It SHALL then package the archives, attest their build provenance and publish the GitHub Release with the changelog section as release notes. It SHALL NOT run smoke tests itself.

#### Scenario: Valid tag publishes a verified release
- **WHEN** an annotated tag `v1.0.0` matching `VERSION` and `CHANGELOG.md` is pushed, CI passes and the smoke record is valid
- **THEN** the GitHub Release `v1.0.0` carries both archives and `SHA256SUMS`, each with a provenance attestation for the kit's release workflow at that tag

#### Scenario: Tag does not match VERSION
- **WHEN** a pushed tag `v1.0.1` does not match `VERSION` `1.0.0` or has no changelog section
- **THEN** the workflow fails and creates no release

### Requirement: Operator smoke record
Each toolchain kit SHALL keep a `release-smoke.json` in which an operator records, per architecture, the offline smoke tests run in a Hull session for a candidate: kit version, candidate commit, architecture, tests run, result, date and operator. The kit SHALL list its required offline smoke tests in `release.json`. The release SHALL accept the record only if it is valid for the tag.

#### Scenario: Validity rules
- **WHEN** the release workflow checks the record for tag `vX.Y.Z`
- **THEN** it requires version `X.Y.Z`, a candidate commit per architecture that is an ancestor of the tagged commit and differs from it only in `release-smoke.json`, and a pass for every required test on both `x86_64` and `aarch64`

#### Scenario: Valid record
- **WHEN** the operator records passing smoke for `1.0.0` on both architectures at commit C, commits only `release-smoke.json` on top of C, and tags that commit `v1.0.0`
- **THEN** the release workflow accepts the record

#### Scenario: Code changed after smoke
- **WHEN** a commit after the recorded candidate changes any file other than `release-smoke.json`
- **THEN** the record is rejected and no release is published

#### Scenario: Required test missing
- **WHEN** `release.json` requires `tests/smoke-systemd.sh` and the aarch64 entry does not list it as passed
- **THEN** the record is rejected and no release is published

#### Scenario: Mirror smoke tests
- **WHEN** a kit has smoke tests that need a dependency mirror
- **THEN** they are not required by the record, and the kit README documents them as manual checks

### Requirement: Systemd confirmation
For the `al2023-systemd` and `rocky9-systemd` kits, the required smoke tests SHALL include the systemd smoke test, which an operator confirms on both architectures. The release SHALL NOT be published without that confirmation.

#### Scenario: Systemd not confirmed
- **WHEN** the `rocky9-systemd` smoke record lacks a passing `tests/smoke-systemd.sh` on either architecture
- **THEN** no `rocky9-systemd` release is published

### Requirement: Shared kit files as a reference copy
`hull-core` SHALL be the source of the kit CI workflow, the kit release workflow and the kit packager. Each kit SHALL carry byte-identical copies, pinned to an annotated `hull-core` tag named `kit-ref-N`, and a `tests/test_reference_copy.py` that records the tag, its commit and the SHA-256 of every copied file. The `kit-ref-N` series SHALL be independent of the `hull-ref-N` series.

#### Scenario: Copy drifts from the reference
- **WHEN** a kit's `.github/workflows/release.yml` differs from the file at its pinned `kit-ref-N`
- **THEN** the kit's unit tests fail and name the file

#### Scenario: Shared defect fixed
- **WHEN** a defect is found in a shared kit file
- **THEN** it is fixed in `hull-core`, a new `kit-ref-N` tag is created, and each kit adopts the new copy and pin

### Requirement: Archive holds the build script inputs
The kit packager SHALL refuse a payload that leaves out a tracked file which the kit's `build.sh` or `build.ps1` references, and SHALL name that file. CI and the release workflow SHALL fail on that refusal before anything is published.

#### Scenario: Excluded file referenced by its path
- **WHEN** `build.sh` or `build.ps1` contains the path of a tracked file, with `/` or `\` separators, that the default exclusions or `release.json` leave out
- **THEN** packaging fails and names the file

#### Scenario: Excluded file referenced by directory and name
- **WHEN** a build script names the file's last directory component and its file name as quoted strings, as in `Join-Path 'tools' 'bundle.py'`
- **THEN** packaging fails and names the file

#### Scenario: Included file
- **WHEN** `release.json` keeps the referenced file with `include`
- **THEN** packaging succeeds and the archives contain it

### Requirement: Published kit releases are verified
After a kit release is published, the operator SHALL verify its assets with the same versioned verification tool in `hull-core` that verifies product releases. For a kit, the tool SHALL check the assets, checksums, attestations and archive formats, and SHALL run nothing from the archives.

#### Scenario: Kit release passes verification
- **WHEN** the operator runs the tool in kit mode for tag `v1.0.0` of a kit repository
- **THEN** it downloads the assets into a new directory, requires exactly `<kit>-v1.0.0.tar.gz`, `<kit>-v1.0.0.zip` and `SHA256SUMS`, verifies the checksums and each archive's attestation for the kit's release workflow, and reports the commit the tag peels to
- **AND** it requires that both archives hold the same safe members with identical bytes and modes under one `<kit>-v1.0.0/` directory

#### Scenario: Kit release asset is wrong or missing
- **WHEN** an asset is missing or extra, a checksum or attestation does not verify, or the two formats differ
- **THEN** the tool exits non-zero naming the kit and the failed check
