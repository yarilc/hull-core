# Spec Delta

## ADDED Requirements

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
