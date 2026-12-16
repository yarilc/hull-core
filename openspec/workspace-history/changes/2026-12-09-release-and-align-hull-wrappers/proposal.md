# Proposal

## Why

All six Hull wrappers still pin `hull-ref-12`. The reference `main` contains shared changes for project egress ACLs and traffic logs, rendered help, toolchain state and ephemeral home behavior, but propagation stops when its inventory reader encounters the generated help fixture paths. Opal already carries the tagged shared files and needs to join the family release inventory.

## What Changes

- Restore the propagation dry run against the reference release candidate and validate the candidate against every wrapper before creating the next annotated `hull-ref-N` tag in `hull-core`.
- Adopt that single tag in Amber, Cobalt, Jade, Opal, Quartz and Slate. Carry the launcher, setup, network and shared test updates, plus the required wrapper-specific help, image, runner and OpenSpec migrations.
- **BREAKING** Move OpenSpec out of the wrapper images to the existing `openspec-toolchain` kit. Document registration and persistent state, including Amber's overlapping `.config/openspec` mount and schema 3 compatibility during the rollout.
- Include Opal in the family specifications, adoption inventory and reserved-path table. Add its missing operator contract and setup references while preserving its existing Rovo Dev behavior.
- Record reference and per-wrapper validation, then synchronize the family parity table and verify that all six manifests resolve to the same annotated tag and commit.

## Capabilities

### New Capabilities

- `reference-release-adoption` — The family-wide contract for coordinated adoption, parity reporting and validation evidence across wrapper repositories.

### Modified Capabilities

- `product-naming` — Include `hull-opal`, the Rovo Dev wrapper, and its `HULL_OPAL` identifiers in the family inventory.
- `shared-runtime-base` — Include Opal in base digest alignment and family-wide pin checks.

## Impact

- The workspace change coordinates `hull-core` and all six wrapper repositories. Reference-specific propagation and wrapper-specific behavior remain documented in their owning OpenSpec roots.
- Affected surfaces include reference propagation and validation, launcher and image packaging, generated help and guides, the reserved-path and parity tables, and wrapper-specific test runners. The shared runtime base digest and pinned agent CLI versions stay at their current values.
- The existing OpenSpec and PowerShell toolchain kits supply the operator CLI and the reference validation image. GitHub artifact releases, product `VERSION` bumps and publishing the Git refs are outside this local rollout.
