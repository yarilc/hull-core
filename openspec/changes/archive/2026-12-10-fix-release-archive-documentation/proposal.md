# Proposal

## Why

The shared packager omits five wrapper guides linked from their READMEs. It also ships documentation with relative links to files excluded from the payload, so both release archives can pass checksum verification and still contain broken links.

## What Changes

- Ship the user-facing guides linked by each wrapper README in both release archive formats.
- Keep links between packaged documents usable after extraction. Link repository-only material to the source revision used for the build, and correct source links to missing or moved destinations.
- Make the packaging dry-run and tagged release fail with an actionable diagnostic when an archive contains an unresolved local documentation link.
- Verify the shared packager in Hull core and carry the change to the six wrappers through reference adoption.

## Capabilities

### New Capabilities

### Modified Capabilities

- `github-releases` defines which guides ship, how repository-only references resolve, and which documentation checks the release archives must pass.

## Impact

The shared packager, packaging tests and publication guidance in Hull core gain documentation coverage. Wrapper adoption brings the shared changes and any necessary wrapper-owned link corrections. Product version decisions and release publication belong to the separate release preparation change.
