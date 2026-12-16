# Design

## Context

The `v1.1.0` preparation record identifies seven locally verified commits with the Node.js 22.23.5 base. Core and the six wrappers own their root `Containerfile` files separately. The wrappers' `hull-ref-15` manifests pin copied shared files. The root recipes are per-product inputs and are outside those manifests.

## Goals / Non-Goals

**Goals**

- Ship the same verified Node.js 22.24.0 image index in all seven products.
- Exercise the existing maintenance and release verification paths with the updated build inputs.

**Non-Goals**

- Provider CLI upgrades, optional toolchain kit updates, helper base refreshes, and product publication.

## Decisions

1. Keep the existing `docker.io/library/node:22-bookworm-slim` tag spelling with the exact image index digest `sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070`. The digest fixes the content across both supported architectures. The versioned tag identifies the source for registry verification. [Docker Hub image index](https://hub.docker.com/v2/repositories/library/node/tags/22.24.0-bookworm-slim)
2. Limit runtime edits to the root `FROM` pin in each repository. The per-product recipes can move in lockstep while the shared files, `hull-ref-15` adoption, Debian HTTPS bootstrap, CLI arguments and checksums, and helper image pins retain their existing contracts.
3. Use the launcher maintenance entry point so the rebuilt image receives the new `build-inputs-hash`. Exercise the normal stale-image rejection and supported restricted modes through the existing harness on capable hosts. Record the platform and actual check results in each validation log.
4. Record the new candidate SHAs and archive checks in a release record for this change, linked to the prior preparation record. Build both archive formats from clean checkouts of those commits. The earlier archive checks remain evidence for their recorded SHAs. The publication workflow checks `main` reachability and a successful `verify` run on each exact released SHA.

## Risks / Trade-offs

- A new base can affect Debian bootstrap or runtime startup even when downstream pins stay fixed. Run the existing image-pin and alignment suites and exercise a maintenance rebuild and smoke run. Track unavailable native checks against the affected product, platform and candidate.
- An image built from the preceding pin has a different build-input hash. Refresh through the normal maintenance path and requalify restricted modes where supported.
- A changed `Containerfile` or release note changes the identity of the packaged commit. Rebuild and compare the offline CI dry-run and tagged archive simulation for each new candidate.

## Migration Plan

Apply the seven pins and update the `1.1.0` notes and validation logs before recording the new candidates. Use the new release record for downstream publication. If the base fails verification, hold publication and correct the cause. If the candidate must be withdrawn, revert its family-wide recipe and documentation changes together and record the withdrawn SHAs.
