# Proposal

## Why

All seven runtime images use Node.js 22, whose security support ends on 2027-04-30. Node.js 24 provides a supported LTS line with a Bookworm image for both supported architectures.

## What Changes

- Move the shared Hull runtime Node.js line from `node:22-bookworm-slim` with Node.js 22.24.0, supported until 2027-04-30 to an admitted digest of `node:24-bookworm-slim`, initially the Node.js 24.24.0 build, subject to the update admission policy.
- Move all seven root `Containerfile` `FROM` lines and current image-pin expectations together, and update the shared runtime specification and current maintenance guidance, including the Node line named in the durable spec's Purpose when the delta is applied.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `shared-runtime-base` — Move the common pinned Bookworm runtime from Node.js 22 to Node.js 24 LTS.

## Impact

- Affected repository — `hull-core`. Each runtime image owns its root Containerfile. The shared runtime capability requires all seven to resolve the same multi-architecture base and keeps toolchain verification bound to the runtime image identity.
- Validate builds, setup, rollback and supported wrapper launch modes on x86_64 and aarch64 after closure, as part of the next release.
