# Spec Delta

## MODIFIED Requirements

### Requirement: Hull repositories share one digest-pinned runtime base

`hull-core` and every Hull agent wrapper (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, `hull-slate`) SHALL pin their root `Containerfile` `FROM` line to the same registry digest of `docker.io/library/node:22-bookworm-slim`. Floating tags without a `@sha256:` digest SHALL NOT be used.

#### Scenario: Family-wide base digest alignment

- **WHEN** an operator inspects the root `Containerfile` in `hull-core` and in all six agent wrappers
- **THEN** every root `Containerfile` declares `FROM docker.io/library/node:22-bookworm-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070`
- **AND** no repository in the family retains the previous digest `sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb` in its root `Containerfile`

#### Scenario: Unpinned base image rejected

- **WHEN** a root `Containerfile` references `docker.io/library/node:22-bookworm-slim` without a `@sha256:` digest
- **THEN** that repository's image-pin unit test suite fails

### Requirement: Pinned base digest resolves to a multi-architecture manifest index

The pinned `docker.io/library/node:22-bookworm-slim` digest SHALL reference an OCI image index or Docker manifest list that provides both `linux/amd64` and `linux/arm64` platform manifests, so builds succeed on both x86_64 and Apple Silicon / ARM64 hosts.

#### Scenario: Both supported architectures are present in the manifest index

- **WHEN** the pinned digest `sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070` is resolved against `registry-1.docker.io`
- **THEN** the manifest index contains valid platform manifests for both `linux/amd64` and `linux/arm64`
- **AND** the image for each platform contains Node.js 22.24.0

### Requirement: Base image updates follow explicit maintenance and validation recording

Each repository whose `Containerfile` base digest changes SHALL record the update outcome in its `docs/validation.md`, and any local image rebuild or restricted-mode requalification SHALL require explicit maintenance consent (`<PREFIX>_MAINTENANCE=1`).

#### Scenario: Stale image refused until maintenance rebuild

- **WHEN** an operator launches a wrapper whose local image was built from the previous base digest without running a maintenance rebuild
- **THEN** the launcher rejects the stale image based on `build-inputs-hash` and instructs the operator to rebuild under `<PREFIX>_MAINTENANCE=1`

#### Scenario: Validation log records the base digest update

- **WHEN** the base digest update is applied to each repository
- **THEN** each repository's `docs/validation.md` includes a dated entry naming the new digest `sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070`, the checks executed, and any runtime/rebuild verification deferred to a host with full build/runtime capability
