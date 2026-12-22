## MODIFIED Requirements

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
