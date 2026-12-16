# Proposal

## Why

The Hull family moved OpenSpec out of its runtime images and removed the automatic host configuration mount. The pre-release review found that current Cobalt and Slate image specifications and Amber state guidance still promise parts of the old behavior.

## What Changes

- Correct Cobalt's image tool inventory and the Antigravity build and update guide. Keep the existing Antigravity version, checksum and maintenance guidance.
- Correct Slate's common tool inventory, image update inputs and HTTPS build scenario to match the OpenCode image shipped today.
- Correct Amber's desktop setup guide and persistent-state scenarios to describe Claude state and the paths declared by a registered toolchain, including read-only sessions.
- Check current guidance across the seven Hull repositories. Describe `openspec-toolchain` as a standalone kit the operator registers when needed. Preserve accurate migration notes, historical records, development workflow references and the checks that guard against bundling the CLI again.

## Capabilities

### New Capabilities

### Modified Capabilities

- `reference-release-adoption` requires the current operator guides and wrapper specifications to agree with the OpenSpec toolchain migration.

## Impact

This workspace change updates the family adoption contract and coordinates documentation and specification corrections in `hull-amber`, `hull-cobalt` and `hull-slate`. It preserves the shipped runtime, toolchain kit, version metadata and reference pins. The release packaging, live traffic log and release version decisions are queued in [tasks.md](tasks.md).
