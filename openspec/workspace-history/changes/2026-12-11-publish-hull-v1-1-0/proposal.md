# Proposal

## Why

The seven local Hull candidates include the shared Node.js 22.24.0 base and have verified release archives. Publishing the coordinated `v1.1.0` release requires GitHub evidence for the exact commits, including the first public release of Opal.

## What Changes

- Confirm the published Core reference and integrate the prepared candidates into GitHub `main` through each repository's existing branch policy.
- Confirm each product's candidate is reachable from published `main` and that the `verify` job passed for that exact SHA, including the release packaging and checksum step.
- Push annotated `v1.1.0` product tags and use the existing GitHub Release workflow to publish notes and assets.
- Record the final commits, annotated tags, successful workflow runs, release URLs, and verification of published assets and provenance for all seven products.

## Capabilities

### New Capabilities

### Modified Capabilities

- `family-product-release` — Extend local readiness evidence with publication eligibility and verification of published releases.

## Impact

The release covers Core, Amber, Cobalt, Jade, Opal, Quartz, and Slate. It uses their existing CI and Release workflows and the archived evidence from the Node.js base update. The output is seven GitHub releases and a family publication record.
