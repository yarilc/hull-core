# Proposal

## Why

All six wrappers now adopt `hull-ref-15`, including the traffic-log follow and release documentation fixes. Each product still reports `1.0.0`, so the coordinated `v1.1.0` release needs product metadata, operator notes and archive evidence for its exact candidates.

## What Changes

- Prepare `v1.1.0` in Core, Amber, Cobalt, Jade, Opal, Quartz and Slate. Present it as Opal's first public release.
- Document the adopted changes and their impact on operators. **BREAKING:** the adopted reference moves OpenSpec out of the runtime image, removes its automatic host configuration mount and requires manual migration of existing configuration into standalone toolchain state.
- Verify the version command, extracted release notes, both release archives and their checksums for each exact candidate commit. Record the candidates and their outstanding publication checks together.

## Capabilities

### New Capabilities

- `family-product-release` defines coordinated product release metadata, upgrade notes and evidence across the Hull family.

### Modified Capabilities

## Impact

- The workspace coordinates release metadata in the seven product repositories. The existing per-repository packager and tag workflow in the `github-releases` contract serve each product.
- The release preparation uses the adopted reference `hull-ref-15` and the current harness pins. Its deliverables are the seven local release candidates and their validation record. Publishing Git refs, creating release tags and confirming production CI are separate release steps.
