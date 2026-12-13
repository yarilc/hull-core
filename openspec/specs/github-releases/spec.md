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
Each repository SHALL ship a shared `.github/workflows/release.yml` triggered on `v*.*.*` tag pushes that verifies the tag matches `v<VERSION>` and a matching `CHANGELOG.md` section, runs the CI gate, packages archives, emits `actions/attest-build-provenance` attestations for public repositories, and publishes the GitHub Release via `gh release create`.

#### Scenario: Matching version tag publishes verified GitHub Release
- **WHEN** an annotated tag `v1.0.0` matching `VERSION` and `CHANGELOG.md` is pushed to a public Hull repository
- **THEN** the workflow publishes the GitHub Release with `.tar.gz`, `.zip`, `SHA256SUMS`, build provenance attestations, and release notes

#### Scenario: Mismatched tag and VERSION fails before publication
- **WHEN** a pushed tag `v1.0.1` does not match `VERSION` (`1.0.0`) or lacks a `CHANGELOG.md` entry
- **THEN** the release workflow fails during validation and creates no GitHub Release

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
