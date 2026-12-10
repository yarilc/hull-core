## MODIFIED Requirements

### Requirement: Deterministic release archive packaging

The shared release packager SHALL derive the runtime payload from `setup/common.py --manifest` plus `<name>.ps1`, `launcher/windows/*.ps1`, `LICENSE`, `README.md`, `CHANGELOG.md`, and user-facing `docs/` guides, excluding `tests/`, `openspec/`, `tools/`, and `.github/`, and emit `<name>-vX.Y.Z.tar.gz`, `<name>-vX.Y.Z.zip`, and `SHA256SUMS`.

#### Scenario: Release archives preserve LF line endings and executable bits

- **WHEN** the packager builds release artifacts from a clean checkout at `VERSION` `1.0.0`
- **THEN** `.tar.gz` and `.zip` contain only LF text files, preserve executable permissions on shell scripts, exclude test/planning/CI trees, and match `SHA256SUMS`

#### Scenario: A wrapper README links to a user-facing guide

- **WHEN** the packager builds a reference or wrapper release whose README links to a common or product-specific user guide
- **THEN** both archive formats contain that guide at the documented path and the archived README links to it locally
- **AND** both archive formats carry identical documentation bytes

## ADDED Requirements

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
