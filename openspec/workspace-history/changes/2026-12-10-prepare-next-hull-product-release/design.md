# Design

## Context

The seven local `main` branches are clean. The six wrapper manifests pin `hull-ref-15` at `c16ab0d4b013739314ed63e83b72dedc8f7f7211`. The [adoption record](../2026-12-10-adopt-next-hull-reference/adoption-record.md) verifies the adopted archive inputs and lists the host follow-up. Every product has `VERSION` set to `1.0.0`. Six products have a local `v1.0.0` tag. Opal has a prepared `[1.0.0]` changelog entry and no local product tag. Core and Quartz have `Unreleased` sections to carry into the new notes.

## Goals / Non-Goals

**Goals**

- Produce seven traceable local candidates with the approved `1.1.0` metadata and publishable release notes.
- Preserve the evidence that each candidate was checked on its exact commit and record unresolved publication checks.

**Non-Goals**

- Product tag creation, pushes and GitHub release publication belong to the subsequent authorized release workflow.
- Runtime code changes, image upgrades and reference adoption are covered by their own changes. The metadata preparation uses the current adopted behavior.

## Decisions

### Keep the seven candidate changes focused on product metadata

Update each root `VERSION` to `1.1.0` with LF and add a release entry to each `CHANGELOG.md`. Use an undated heading while the publication date is unknown. Move relevant entries from Core and Quartz's `Unreleased` sections and preserve the history of the six published products. Compose Opal's first release notes from its prepared baseline and its subsequent adopted features, including its current Rovo Dev options. Clearly identify the previous `1.0.0` entry as an unpublished preparation baseline if retained. The wrapper's harness version inputs, including Quartz's `.version`, keep their own versioning.

Base the notes on the adoption and product history. Mention schema 3 toolchain state, the project egress ACL and traffic log commands, the shutdown tail fix and packaged guide navigation in the products that ship them. Preserve product-specific details, including Core's wrapper-author help hook change, and carry the documented Cobalt, Slate and Opal navigation corrections. Identify the OpenSpec CLI and automatic mount removals as breaking for operators upgrading from a bundled release. Include kit registration and the manual copy destination `<area>/openspec/.config/openspec/` with the native Linux and desktop storage guidance. Describe the standalone kit as optional in Opal's first public notes. Keep the migration action understandable in the extracted GitHub notes as well as in the repository guides.

### Validate immutable local candidates

Use a local release preparation branch and a metadata commit in each repository so archive links resolve against the exact candidate. Check the real shell entry's `--hull-version` and use the existing version-focused macOS and PowerShell coverage where supported. Follow the Core test selector for the metadata changes and record environment limits according to the existing validation workflow.

Use the shared packager with `--check-tag v1.1.0`, `--extract-notes 1.1.0`, and the CI dry-run and `--tag v1.1.0` packaging paths. Take `SOURCE_DATE_EPOCH` from the exact candidate commit. Build in temporary output directories, then verify archive names, version metadata, included guides, local links and source-revision destinations, and `SHA256SUMS`. The workspace release record captures the version, reference, candidate SHA and results for each product.

### Use the existing publication gate

The reference and historical inventory tags still need remote verification. The last session could not query `origin` over SSH and the HTTPS fallback received HTTP 502. Continue local candidate preparation and carry published tag checks and production CI as pending. The [publication procedure](../../../../hull-core/docs/propagation.md#publication-checks-on-github) requires a reachable published `main` commit with a successful `verify` job for that exact SHA. If integrating the release branch changes the candidate SHA, repeat the gate for the actual release commit. Native host follow-up stays documented in the reference adoption record.

## Risks / Trade-offs

- A version mismatch or empty changelog entry prevents packaging. Check every candidate with the same tag and version inputs as release automation.
- A metadata edit can change the revision in packaged source links. Run archive verification on clean candidate commits and record the revisions alongside the results.
- Operators upgrading from a bundled release can lose access to their prior OpenSpec configuration until they register the kit and copy their state. Make the migration visible in every affected release note.
