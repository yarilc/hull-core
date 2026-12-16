# Proposal

## Why

The seven Hull release candidates use a shared base image with Node.js 22.23.5. Node.js 22.24.0 fixes high-severity vulnerabilities and is available for both supported image architectures, so the family can adopt the security release before publishing `v1.1.0`. [Node.js security release](https://nodejs.org/en/blog/vulnerability/december-2026-security-releases)

## What Changes

- Pin the root runtime recipes in Core, Amber, Cobalt, Jade, Opal, Quartz, and Slate to the same Node.js 22.24.0 image index.
- Preserve the existing HTTPS bootstrap, provider CLI pins, helper image pins, and optional OpenSpec toolchain boundary.
- Record the base update in each validation log and in the `1.1.0` release notes. Rebuild under the existing maintenance workflow and renew release evidence for the resulting candidate commits.

## Capabilities

### New Capabilities

### Modified Capabilities

- `shared-runtime-base` — Advance the required family digest, platform verification target, and validation log entry.

## Impact

The change affects the seven Hull root `Containerfile` files, their validation and release notes, and the workspace evidence for `v1.1.0`. Provider CLI upgrades and the optional OpenSpec kit's Node.js update are separate changes. Publication uses the existing exact-commit CI gate.
