# Shared Runtime Base Delta

## MODIFIED Requirements

### Requirement: Hull repositories share one digest-pinned runtime base

`hull-core` and every Hull agent wrapper (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, `hull-slate`) SHALL pin their root `Containerfile` `FROM` line to the same registry digest of `docker.io/library/node:22-bookworm-slim`. Floating tags without a `@sha256:` digest SHALL NOT be used.

#### Scenario: Family-wide base digest alignment

- **WHEN** an operator inspects the root `Containerfile` in `hull-core` and in all six agent wrappers
- **THEN** every root `Containerfile` declares `FROM docker.io/library/node:22-bookworm-slim@sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb`
- **AND** no repository in the family retains the previous digest `sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da`

#### Scenario: Unpinned base image rejected

- **WHEN** a root `Containerfile` references `docker.io/library/node:22-bookworm-slim` without a `@sha256:` digest
- **THEN** that repository's image-pin unit test suite fails

### Requirement: Base image updates preserve verified HTTPS bootstrap and unrelated pins

Updating the shared `node:22-bookworm-slim` digest SHALL preserve verified HTTPS Debian package bootstrapping (using Node.js built-in root certificates plus optional `build-ca` secret, with no plaintext HTTP and no persisted bootstrap residue) and SHALL NOT alter unrelated pinned CLI versions, OpenSpec versions, or helper image digests.

#### Scenario: Static image-pin and transport checks pass after base update

- **WHEN** each repository's credential-free image-pin and alignment test suites run after updating the base digest
- **THEN** all seven repositories pass without relaxing HTTPS transport, `WORKDIR`, or package-pinning assertions
- **AND** the OpenSpec toolchain and every agent CLI version remain at their prior pinned values
