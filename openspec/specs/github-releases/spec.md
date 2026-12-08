# github-releases Specification

## Purpose

Defines per-repository product versioning, deterministic release archive packaging, SHA-pinned GitHub Actions CI and release workflows with build provenance attestations, and coordinated release hygiene across the six Hull repositories.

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

### Requirement: Hardened continuous integration workflow
Each repository SHALL ship a shared `.github/workflows/ci.yml` triggered on pushes to `main` and pull requests, with all external GitHub Actions pinned to full 40-character commit SHAs and least-privilege permissions, running static checks, LF checks, ShellCheck, PSScriptAnalyzer, and host unit tests.

#### Scenario: Pull request triggers shared CI gate
- **WHEN** a pull request or push to `main` runs `.github/workflows/ci.yml`
- **THEN** static checks, linters, and host unit suites run using SHA-pinned actions without requiring container runtime execution or sibling checkouts

### Requirement: Release gate, attestation, and publication workflow
Each repository SHALL ship a shared `.github/workflows/release.yml` triggered on `v*.*.*` tag pushes that verifies the tag matches `v<VERSION>` and a matching `CHANGELOG.md` section, runs the CI gate, packages archives, emits `actions/attest-build-provenance` attestations for public repositories, and publishes the GitHub Release via `gh release create`.

#### Scenario: Matching version tag publishes verified GitHub Release
- **WHEN** an annotated tag `v1.0.0` matching `VERSION` and `CHANGELOG.md` is pushed to a public Hull repository
- **THEN** the workflow publishes the GitHub Release with `.tar.gz`, `.zip`, `SHA256SUMS`, build provenance attestations, and release notes

#### Scenario: Mismatched tag and VERSION fails before publication
- **WHEN** a pushed tag `v1.0.1` does not match `VERSION` (`1.0.0`) or lacks a `CHANGELOG.md` entry
- **THEN** the release workflow fails during validation and creates no GitHub Release

### Requirement: Coordinated v1.0.0 repository hygiene
For the `1.0.0` release across all six Hull repositories, each repository SHALL provide a Keep-a-Changelog `CHANGELOG.md` with a `[1.0.0]` section, the uniform MIT copyright holder `Yari Latini Corazzini` in `LICENSE`, synchronized `docs/network-contract.md` parity tables, and concise GitHub Release download guidance in rendered `README.md`.

#### Scenario: All six repositories meet v1.0.0 release readiness
- **WHEN** `hull-core` and all five wrapper repositories are prepared for `v1.0.0`
- **THEN** every repository passes `tools/legacy-names.py`, `tools/render_docs.py --check`, license/changelog consistency checks, and parity table alignment
