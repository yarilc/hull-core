# Proposal

## Why

All six Hull wrappers still pin `hull-ref-14`. The current `hull-core` candidate can deliver the final traffic records across session shutdown and verify release documentation in both archive formats. The wrappers need one common reference that carries both fixes before their next product releases.

## What Changes

- Prepare and validate one new annotated reference tag in `hull-core` that includes `fix-netlog-follow-session-tail` and `fix-release-archive-documentation`.
- Adopt the same tag and peeled commit in Amber, Cobalt, Jade, Opal, Quartz and Slate, with matching shared files and manifest hashes.
- Apply the wrapper-owned documentation corrections identified by the archive preview, including the Cobalt, Slate and Opal link fixes. Verify the release archives from the final adopted commits.
- Synchronize the seven repositories' parity tables and record shared, wrapper-specific and pending host verification.

## Capabilities

### New Capabilities

### Modified Capabilities

- `reference-release-adoption` specifies the archive evidence required when an adoption changes the shared release packager or wrapper release guides.

## Impact

- This workspace change coordinates `hull-core` and all six wrapper repositories. The shared `egress-traffic-log` and `github-releases` contracts live in `hull-core`.
- The rollout touches the reference release record, the four changed shared files, wrapper guides, reference-copy manifests, parity tables and per-wrapper validation records.
- Product version selection, product changelogs, product tags and publication of Git refs belong to subsequent release preparation.
