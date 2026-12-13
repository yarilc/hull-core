## ADDED Requirements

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

## MODIFIED Requirements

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
- **THEN** it contains the README, LICENSE, CHANGELOG, VERSION, the build scripts and every recipe, mirror, image or bundle file that the README's operator sections use, and no test, planning or CI tree
- **AND** the README's operator sections can be followed from the extracted directory alone

#### Scenario: Archive links resolve
- **WHEN** an archived Markdown file links to a file that is not in the payload
- **THEN** the archived link points to that file at the tagged commit on GitHub, and packaging fails if a local link has no destination
