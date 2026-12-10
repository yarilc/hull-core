# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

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
