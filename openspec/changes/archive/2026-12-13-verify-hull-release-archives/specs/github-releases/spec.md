## ADDED Requirements

### Requirement: Release payload holds the modules its code imports
The release packager SHALL refuse a payload in which a Python file imports a module that the checkout tracks outside `tests/`, `tools/` and `.github/` while the payload leaves that module out. The error SHALL name the importing file and the missing module's path.

#### Scenario: Imported module left out of the payload
- **WHEN** a payload file `setup/setup.py` imports a module whose only tracked file, `setup/helper.py`, is not in the payload
- **THEN** packaging fails, names `setup/setup.py` and `setup/helper.py`, and writes no archive

#### Scenario: Standard library and test-only imports
- **WHEN** payload files import only standard library modules and modules held by the payload, and a test helper under `tests/` imports a module the payload leaves out
- **THEN** packaging succeeds

### Requirement: Extracted release archives are verified
The release packager SHALL provide an offline self-check of a directory holding `<name>-vX.Y.Z.tar.gz`, `<name>-vX.Y.Z.zip` and `SHA256SUMS`. It SHALL refuse unsafe members before extracting anything, then verify both formats from their extracted trees. It SHALL need no network access, container engine or installation, and the CI packaging dry-run and the release workflow SHALL run it after packaging.

#### Scenario: Valid archives pass the self-check
- **WHEN** the self-check runs on the output of a packaging run
- **THEN** both archives match `SHA256SUMS` and extract to identical trees with identical bytes and file modes under one `<name>-vX.Y.Z/` directory
- **AND** every path that the extracted `setup/common.py --manifest` lists exists in the extracted tree
- **AND** `bash ./<name>.sh --hull-version` run from the extracted tree prints `<name> X.Y.Z`, the version in the extracted `VERSION`
- **AND** `bash ./<name>.sh --hull-help` exits 0 and prints the extracted `help/main.txt`

#### Scenario: Unsafe or inconsistent archive
- **WHEN** an archive member is a link, an absolute path, contains `..`, lies outside the `<name>-vX.Y.Z/` directory, or the two formats hold different paths, bytes or modes
- **THEN** the self-check fails naming the archive and the member, and extracts nothing from an archive with an unsafe member

#### Scenario: Extracted product does not start
- **WHEN** a manifest path is missing from the extracted tree, or `--hull-version` or `--hull-help` fails or prints other output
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

## MODIFIED Requirements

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
