# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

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
