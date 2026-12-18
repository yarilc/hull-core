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
At release time each kit SHALL pin the newest patch release of each upstream component's declared release line that the update admission policy admits, and for image sources the newest admitted digest, with checksums or digests verified for both architectures.

#### Scenario: Newer patch on the same line
- **WHEN** a kit pins Go 1.27.4, and upstream publishes 1.27.5, which the release's update check admits
- **THEN** the kit is updated to 1.27.5 before tagging

#### Scenario: Newer patch not yet admitted
- **WHEN** a kit pins Go 1.27.4, and 1.27.5 is 20 hours old at the release's update check
- **THEN** the kit keeps 1.27.4
- **AND** the record states when 1.27.5 can become a candidate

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
The kit packager SHALL build `<kit>-vX.Y.Z.tar.gz`, `<kit>-vX.Y.Z.zip` and `SHA256SUMS` from the files tracked at the tagged commit. It SHALL exclude `tests/`, `openspec/`, `.github/`, kit-maintenance `tools/`, `release.json`, `release-smoke.json`, `AGENTS.md`, `CLAUDE.md` and `docs/validation.md`, and include everything an operator needs to build the toolchain. Both archives SHALL contain identical files with LF line endings and preserved executable bits.

#### Scenario: Line endings and modes
- **WHEN** a kit release is packaged
- **THEN** text files in both archives use LF and shell scripts keep their executable bit

#### Scenario: Reproducible archives
- **WHEN** the same kit commit is packaged twice with the same `SOURCE_DATE_EPOCH` and no network access
- **THEN** both runs produce byte-identical archives and `SHA256SUMS`

#### Scenario: Archive is usable without the repository
- **WHEN** an operator extracts either archive of a kit release
- **THEN** it contains the README, LICENSE, CHANGELOG, VERSION, the build scripts and every recipe, mirror, image or bundle file that the README's operator sections use, and no test, planning or CI tree
- **AND** the README's operator sections can be followed from the extracted directory alone

#### Scenario: Archive links resolve
- **WHEN** an archived Markdown file links to a file that is not in the payload
- **THEN** the archived link points to that file at the tagged commit on GitHub, and packaging fails if a local link has no destination

#### Scenario: Repository-only material cannot be included
- **WHEN** a kit tracks `AGENTS.md`, `CLAUDE.md` and `docs/validation.md` and requests them by name or by containing directory in `release.json`
- **THEN** none is included in either archive, regardless of `include`
- **AND** a valid relative link to the validation report becomes a commit-pinned source link retaining its fragment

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
- **WHEN** `release.json` keeps an eligible build input with `include`
- **THEN** packaging succeeds and the archives contain it

#### Scenario: Build refers to a private record
- **WHEN** a build script references `docs/validation.md`, `AGENTS.md` or `CLAUDE.md`, even with a matching `include`
- **THEN** packaging fails and identifies the forbidden dependency
- **AND** the diagnostic directs the maintainer to separate the build input from the record

### Requirement: Published kit releases are verified
After a kit release is published, the operator SHALL verify its assets with the same versioned verification tool in `hull-core` that verifies product releases. For a kit, the tool SHALL check the assets, checksums, attestations and archive formats, and SHALL run nothing from the archives.

#### Scenario: Kit release passes verification
- **WHEN** the operator runs the tool in kit mode for tag `v1.0.0` of a kit repository
- **THEN** it downloads the assets into a new directory, requires exactly `<kit>-v1.0.0.tar.gz`, `<kit>-v1.0.0.zip` and `SHA256SUMS`, verifies the checksums and each archive's attestation for the kit's release workflow, and reports the commit the tag peels to
- **AND** it requires that both archives hold the same safe members with identical bytes and modes under one `<kit>-v1.0.0/` directory

#### Scenario: Kit release asset is wrong or missing
- **WHEN** an asset is missing or extra, a checksum or attestation does not verify, or the two formats differ
- **THEN** the tool exits non-zero naming the kit and the failed check

### Requirement: Operators install kits from verified releases
Each kit README SHALL describe, for every platform it supports, installation from the kit's published release: download, checksum and attestation verification, extraction into a subdirectory such as `~/kits/` or `C:\Kits\`, build and registration with the printed commands. Upgrade and rollback SHALL also use releases. `git clone` and `git pull` SHALL appear only in a maintainer section.

#### Scenario: First installation on Linux, WSL2 or macOS
- **WHEN** an operator follows the README's Linux and WSL2 or macOS section for kit version `X.Y.Z`
- **THEN** the steps download `<kit>-vX.Y.Z.tar.gz` and `SHA256SUMS` from the kit's GitHub Release, verify the archive's checksum and its attestation with `gh attestation verify`, extract it under `~/kits/` into `<kit>-vX.Y.Z/`, and run `./build.sh` and the printed registration commands from there

#### Scenario: First installation on Windows
- **WHEN** an operator follows the README's Windows section for kit version `X.Y.Z`
- **THEN** the steps download `<kit>-vX.Y.Z.zip` and `SHA256SUMS`, compare the archive's SHA-256 with its `SHA256SUMS` line in PowerShell, verify its attestation, extract it under `C:\Kits\`, and run `.\build.ps1` and the printed commands from `<kit>-vX.Y.Z\`
- **AND** the section explains how to unblock the extracted scripts when the archive was downloaded with a browser

#### Scenario: Attestation tool unavailable
- **WHEN** the operator cannot install the GitHub CLI
- **THEN** the README states that the checksum alone detects a damaged download but does not prove that the archive came from the kit's release workflow

#### Scenario: Upgrade and rollback
- **WHEN** an operator reads the README's upgrade section
- **THEN** it installs the new release next to the previous one, builds it and registers its printed recipe, and keeps the previous directory until rollback is no longer needed
- **AND** rollback registers the previous version's recipe again

#### Scenario: Operator steps use only archive files
- **WHEN** an operator follows any operator section of the README from an extracted archive
- **THEN** every file and command it uses is in the archive or installed by the wrappers, and an installation is checked with `--hull-toolchain verify`
- **AND** smoke tests, host unit tests and other repository-only checks appear only in the maintainer section, which starts from a clone

### Requirement: The README names the kit's own release
The kit packager SHALL refuse a README in which any `<kit>-vX.Y.Z` archive name or `<kit>/releases/download/vX.Y.Z/` path of the kit's own repository names a version other than `VERSION`, or which names neither archive of the `VERSION` release. CI and the release workflow SHALL fail on that refusal before anything is published.

#### Scenario: README matches VERSION
- **WHEN** `VERSION` is `1.1.0` and the README downloads `go-toolchain-v1.1.0.tar.gz` and `go-toolchain-v1.1.0.zip` from `releases/download/v1.1.0/`
- **THEN** the check passes

#### Scenario: Stale README after a version bump
- **WHEN** `VERSION` becomes `1.1.0` while the README still names `go-toolchain-v1.0.0.tar.gz`
- **THEN** CI fails, naming the README and the stale version

#### Scenario: Placeholders and other projects' releases
- **WHEN** the README uses `<kit>-vX.Y.Z.tar.gz` as a placeholder in general text, or links to another project's `releases/download/v7.5.0/` path
- **THEN** neither is treated as a version of the kit

### Requirement: A kit outside a subdirectory stops with relocation guidance
When `build.sh` or `build.ps1` would register from the kit's `tests/` directory, and that directory is missing, as in an extracted release archive placed directly in the home directory, the script SHALL stop before writing any file. Its message SHALL name the missing directory and tell the operator to move the kit into a subdirectory such as `~/kits/` or `C:\Kits\`.

#### Scenario: Archive extracted in the home directory
- **WHEN** an operator runs `./build.sh` from `~/go-toolchain-v1.0.0`, extracted from the release archive, with the default recipe directory under `~/.config`
- **THEN** the script exits non-zero, writes no recipe, and tells the operator to move the kit into a subdirectory such as `~/kits/`

#### Scenario: Archive extracted under a kit directory
- **WHEN** the operator extracts the same archive under `~/kits/` and runs `./build.sh`
- **THEN** the script writes the recipe and prints registration commands that enter `~/kits/go-toolchain-v1.0.0`

### Requirement: Kit verification checks publication privacy
Each kit's CI `verify` job SHALL apply the family Git identity and documentation checks on pull requests, pushes to `main` and release verification, including the annotated release tagger. Both the packaging dry-run and tagged release SHALL inspect the actual tar and ZIP members and final notes before attestation or publication. Failures SHALL stop the job with redacted diagnostics. All checks SHALL work without sibling repositories.

#### Scenario: A kit contains an identifying validation transcript
- **WHEN** a tracked validation report identifies a Windows user
- **THEN** verification fails even if the report is excluded from the payload

#### Scenario: A tag or commit fails the identity check
- **WHEN** a kit release tag has a private tagger or its history after the baseline includes a private author or committer
- **THEN** verification fails and the release produces no attestation or publication

#### Scenario: One final output fails
- **WHEN** either finished archive contains a forbidden member, a packaged guide exposes a private profile or the generated notes contain a personal email address
- **THEN** the privacy check fails before attestation or publication, even with correct checksums

#### Scenario: A usable kit stays reproducible
- **WHEN** the kit is clean and its build requires an explicitly included helper
- **THEN** both formats keep that helper, the guide and the required recipes with matching contents and modes
- **AND** the check leaves the checksums and the verification of existing releases unchanged
