# github-releases Specification

## Purpose

Defines per-repository product versioning, deterministic release archive packaging, SHA-pinned GitHub Actions CI and release workflows with build provenance attestations, and release hygiene across every Hull repository.

## Requirements

### Requirement: Per-repository product version file
Each Hull repository SHALL store its product release version in a root `VERSION` file containing a single-line semantic version (`X.Y.Z`) followed by LF. This file SHALL be per-repository, excluded from `tests/test_reference_copy.py`, and distinct from harness CLI version files such as `.version`.

#### Scenario: Repository defines its own semantic version
- **WHEN** a wrapper repository pins a `VERSION` of `1.0.0` while keeping its harness CLI version file unchanged
- **THEN** `VERSION` is read as `1.0.0` without conflicting with reference-copy byte-identity checks or harness CLI version pins

### Requirement: Deterministic release archive packaging
The shared release packager SHALL derive the runtime payload from `setup/common.py --manifest` plus `<name>.ps1`, `launcher/windows/*.ps1`, `LICENSE`, `README.md`, `CHANGELOG.md`, and user-facing `docs/` guides, excluding `tests/`, `openspec/`, `tools/`, and `.github/`, and emit `<name>-vX.Y.Z.tar.gz`, `<name>-vX.Y.Z.zip`, and `SHA256SUMS`.

#### Scenario: Release archives preserve LF line endings and executable bits
- **WHEN** the packager builds release artifacts from a clean checkout at `VERSION` `1.0.0`
- **THEN** `.tar.gz` and `.zip` contain only LF text files, preserve executable permissions on shell scripts, exclude test/planning/CI trees, and match `SHA256SUMS`

#### Scenario: A wrapper README links to a user-facing guide

- **WHEN** the packager builds a reference or wrapper release whose README links to a common or product-specific user guide
- **THEN** both archive formats contain that guide at the documented path and the archived README links to it locally
- **AND** both archive formats carry identical documentation bytes

### Requirement: Documentation links resolve from release archives

The packager SHALL verify local documentation links against each archive during the packaging dry-run and tagged release. It SHALL preserve local navigation within the payload and link explicitly identified repository-only material to the corresponding GitHub source revision.

#### Scenario: A local link stays within the extracted archive

- **WHEN** archived Markdown links to a file or heading in the payload
- **THEN** the destination resolves from the document's archive path in both formats

#### Scenario: A document links to repository-only material

- **WHEN** archived Markdown links to maintained repository material outside the release payload
- **THEN** the archived link uses an HTTPS source URL for the file or directory at the build's commit and preserves any query or fragment
- **AND** the repository-only material stays outside the payload

#### Scenario: A relative target cannot resolve

- **WHEN** an archive link targets a missing member or heading, escapes the archive root, or refers to repository-only material that cannot be located at the source revision
- **THEN** packaging exits unsuccessfully and identifies the referring document and invalid destination

#### Scenario: Build artifacts are verified without network access

- **WHEN** the same source inputs and timestamp are packaged twice
- **THEN** both archive formats and their checksums are byte-for-byte reproducible and documentation link validation requires no network access

### Requirement: Hardened continuous integration workflow
Each repository SHALL ship a shared `.github/workflows/ci.yml` triggered on pushes to `main` and pull requests and callable from release verification. It SHALL make Git history and published tags available to its checks. All external GitHub Actions SHALL be pinned to full 40-character commit SHAs and use least-privilege permissions. CI SHALL run static checks, LF checks, ShellCheck, PSScriptAnalyzer, and host unit tests.

#### Scenario: Pull request triggers shared CI gate
- **WHEN** a pull request or push to `main` runs `.github/workflows/ci.yml`
- **THEN** static checks, linters, and host unit suites run using SHA-pinned actions without requiring container runtime execution or sibling checkouts

#### Scenario: Fresh checkout has the historical inventory input
- **WHEN** `hull-core` starts CI from a fresh checkout for a pull request, push to `main`, or release verification, and the historical reference tag is published in the repository
- **THEN** the commit selected by the event stays checked out and the host unit suite can read the tag's inventory

#### Scenario: Historical reference tag is unavailable
- **WHEN** the historical inventory check in `hull-core` cannot resolve its required Git tag to a readable tree
- **THEN** the check fails with a diagnostic that names the exact tag and explains how to verify its presence on the remote and fetch it

### Requirement: Release gate, attestation, and publication workflow
Each repository SHALL ship a shared `.github/workflows/release.yml` triggered on `v*.*.*` tag pushes. Before publication it SHALL verify that the tag matches `v<VERSION>` with a matching `CHANGELOG.md` section, run the CI gate, validate the operator smoke record for the tag, package the archives and run the extracted-archive self-check. It SHALL then emit `actions/attest-build-provenance` attestations for public repositories and publish the GitHub Release via `gh release create`.

#### Scenario: Matching version tag publishes verified GitHub Release
- **WHEN** an annotated tag `v1.0.0` matching `VERSION` and `CHANGELOG.md` is pushed to a public Hull repository, CI passes, the smoke record is valid and the self-check passes
- **THEN** the workflow publishes the GitHub Release with `.tar.gz`, `.zip`, `SHA256SUMS`, build provenance attestations, and release notes

#### Scenario: Mismatched tag and VERSION fails before publication
- **WHEN** a pushed tag `v1.0.1` does not match `VERSION` (`1.0.0`) or lacks a `CHANGELOG.md` entry
- **THEN** the release workflow fails during validation and creates no GitHub Release

#### Scenario: Smoke record or self-check fails before publication
- **WHEN** a pushed tag matches `VERSION` and `CHANGELOG.md`, but its smoke record is not valid for the tag or the extracted-archive self-check fails
- **THEN** the release workflow fails, names the reason, and creates no GitHub Release or attestation

### Requirement: Repository release hygiene
For every product release, each Hull repository SHALL provide:
- a Keep-a-Changelog `CHANGELOG.md` section for the released version;
- the uniform MIT copyright holder `Yari Latini Corazzini` in `LICENSE`;
- the family parity table in `docs/network-contract.md`, identical across the repositories;
- concise GitHub Release download guidance in the rendered `README.md`.

#### Scenario: Repository is ready for a product release
- **WHEN** a Hull repository is prepared for the product release `X.Y.Z`
- **THEN** it passes `tools/legacy-names.py`, `tools/render_docs.py --check`, the license and changelog consistency checks and the parity table alignment

#### Scenario: A product joins the family
- **WHEN** a product is prepared for its first public release
- **THEN** it meets the same hygiene as every other Hull repository
- **AND** the parity tables of all repositories list it

### Requirement: Publication uses a verified commit on main
Each Hull repository SHALL require the GitHub Actions CI `verify` status check for merges into `main`. The product release procedure SHALL require a commit reachable from published `main` with successful CI, including the archive and checksum dry-run, before pushing its annotated `vX.Y.Z` tag.

#### Scenario: Failed CI blocks a merge into main
- **WHEN** a pull request targets `main` and the required CI check fails
- **THEN** GitHub blocks the merge under the branch rules

#### Scenario: Product tag is ready for publication
- **WHEN** a maintainer prepares a product tag for a commit reachable from published `main` and CI on that commit has passed, including the dry-run of archive generation and checksum verification
- **THEN** the maintainer may push the annotated product tag and the release workflow runs its verification on the tagged commit before publication

#### Scenario: Product tag candidate has no successful CI run
- **WHEN** the candidate is outside published `main` or its exact commit has a failed, pending, or missing CI run
- **THEN** the publication procedure defers pushing its product tag until both requirements are met

### Requirement: Release payload holds the modules its code imports
The release packager SHALL refuse a payload in which a Python file imports a module that the checkout tracks outside `tests/`, `tools/` and `.github/` while the payload leaves that module out. The error SHALL name the importing file and the missing module's path.

#### Scenario: Imported module left out of the payload
- **WHEN** a payload file `setup/setup.py` imports a module whose only tracked file, `setup/helper.py`, is not in the payload
- **THEN** packaging fails, names `setup/setup.py` and `setup/helper.py`, and writes no archive

#### Scenario: Standard library and test-only imports
- **WHEN** payload files import only standard library modules and modules held by the payload, and a test helper under `tests/` imports a module the payload leaves out
- **THEN** packaging succeeds

### Requirement: Extracted release archives are verified
The release packager SHALL provide an offline self-check of a directory holding `<name>-vX.Y.Z.tar.gz`, `<name>-vX.Y.Z.zip` and `SHA256SUMS`. It SHALL refuse unsafe members before extracting anything, then verify both formats from their extracted trees. It SHALL need no network access, container engine or installation, and SHALL run on Linux and macOS hosts. The CI packaging dry-run and the release workflow SHALL run it after packaging.

#### Scenario: Valid archives pass the self-check
- **WHEN** the self-check runs on the output of a packaging run
- **THEN** both archives match `SHA256SUMS` and extract to identical trees with identical bytes and file modes under one `<name>-vX.Y.Z/` directory
- **AND** every path that the extracted `setup/common.py --manifest` lists exists in the extracted tree
- **AND** `bash ./<name>.sh --hull-version` run from the extracted tree prints `<name> X.Y.Z`, the version in the extracted `VERSION`
- **AND** `bash ./<name>.sh --hull-help` exits 0 and prints the expected help for the host: the extracted `help/main.txt` on a host other than macOS

#### Scenario: Valid archives pass the self-check on a macOS host
- **WHEN** the self-check runs on a macOS host on the output of a packaging run or on downloaded release assets
- **THEN** it makes every check of a host other than macOS, except the help output
- **AND** `bash ./<name>.sh --hull-help` exits 0 and prints the macOS paragraph, a paragraph whose first line starts with `<name> on macOS `, then a blank line, then exactly the extracted `help/main.txt`

#### Scenario: Help output on a macOS host differs
- **WHEN** the self-check runs on a macOS host and `--hull-help` prints no macOS paragraph, a first paragraph that starts otherwise, anything but exactly `help/main.txt` after the blank line, or exits non-zero
- **THEN** the self-check fails naming `--hull-help` and its output

#### Scenario: Unsafe or inconsistent archive
- **WHEN** an archive member is a link, an absolute path, contains `..`, lies outside the `<name>-vX.Y.Z/` directory, or the two formats hold different paths, bytes or modes
- **THEN** the self-check fails naming the archive and the member, and extracts nothing from an archive with an unsafe member

#### Scenario: Extracted product does not start
- **WHEN** a manifest path is missing from the extracted tree, or `--hull-version` or `--hull-help` fails or prints output other than the expected output for the host
- **THEN** the self-check fails naming the check and its output, and the CI job or release workflow that ran it fails before any publication

### Requirement: Product operator smoke record
Each Hull repository SHALL keep a `release-smoke.json`, outside the release payload, in which an operator records per architecture the smoke checks run on a real host with the extracted candidate archive:
- product version, candidate commit, architecture, date, operator and host;
- a result for each required check: `setup`, `version` and `session`.

The record SHALL be valid for tag `vX.Y.Z` only under the rules below.

#### Scenario: Required checks
- **WHEN** an operator smoke-tests a candidate on one architecture
- **THEN** `setup` passes when guided setup from the extracted archive completes, including its sandbox smoke check
- **AND** `version` passes when the managed command prints `<name> X.Y.Z`
- **AND** `session` passes when the managed command opens an offline session with `--hull-shell -c true` that exits 0

#### Scenario: Validity rules
- **WHEN** the release workflow checks the record for tag `vX.Y.Z`
- **THEN** it requires version `X.Y.Z` and, for both `x86_64` and `aarch64`, a run with a date and an operator, a full candidate commit that is an ancestor of the tagged commit and differs from it only in `release-smoke.json`, and a pass for `setup`, `version` and `session`

#### Scenario: Valid record
- **WHEN** the operator records passing checks for `1.2.0` on both architectures at commit C, commits only `release-smoke.json` on top of C, and tags that commit `v1.2.0`
- **THEN** the release workflow accepts the record

#### Scenario: Code changed after smoke
- **WHEN** a commit after the recorded candidate changes any file other than `release-smoke.json`
- **THEN** the record is rejected and no release is published

#### Scenario: Architecture or check missing
- **WHEN** the record has no run for `aarch64`, or the `x86_64` run lacks a pass for `session`
- **THEN** the record is rejected with a reason per architecture and no release is published

#### Scenario: CI reports the record without failing
- **WHEN** CI runs on a commit whose `release-smoke.json` is missing, records another version, or does not confirm the current version
- **THEN** CI prints a note with the reason and its result does not depend on the record

### Requirement: Product verification checks publication privacy
The product CI `verify` job SHALL run the family Git identity and documentation checks on pull requests, pushes to `main` and release verification. It SHALL cover the proposed commit history, the tested tree and, for an annotated release tag, the actual tagger. It SHALL run from a single checkout, offline after checkout and tool setup, with read-only repository access.

#### Scenario: An unsafe commit is followed by a clean tip
- **WHEN** a pull request contains a new commit with a private author address followed by a clean commit
- **THEN** verification fails even if the generated merge commit has safe identities

#### Scenario: A non-packaged document exposes a profile
- **WHEN** the current product tree contains a private profile path in a repository-only validation record
- **THEN** verification fails even though that file would be omitted from both archives

#### Scenario: A tag introduces a private tagger
- **WHEN** release verification runs for an annotated tag whose commit passed on main but whose tagger violates the family rule
- **THEN** verification fails before attestation or publication

### Requirement: Product artifacts are checked before publication
Product packaging dry-runs and tagged releases SHALL check both finished archive formats for forbidden members and identifying documentation. The checks SHALL exclude `docs/validation.md`, `AGENTS.md`, `CLAUDE.md` and `release-smoke.json` from the payload and inspect the final release notes. Any failure SHALL prevent attestation and publication. Verification of previously published assets SHALL retain its existing contract.

#### Scenario: Only one format contains prohibited material
- **WHEN** one archive contains a repository-only record or a rendered help file containing a personal path
- **THEN** the privacy check fails even if the other archive passes and the checksums match

#### Scenario: Notes contain data introduced during rendering
- **WHEN** the generated release notes contain a private address absent from the source changelog
- **THEN** verification reports a redacted failure before the notes are published

#### Scenario: A safe release remains reproducible
- **WHEN** both archives contain only permitted documentation and the notes pass
- **THEN** the checks leave the archive bytes, executable modes, checksum files and commit-pinned documentation links unchanged
