# Proposal

## Why

The ten Hull toolchain kits are in daily use but have never been tagged, carry no `CHANGELOG.md`, and several pin upstream software that already has newer patch or minor releases on the same line (checked 2026-12-11). Releasing every kit as `v1.0.0` from current upstream pins gives operators a stable, auditable baseline before further evolution.

## What Changes

- Refresh upstream pins on the same release line:
  - go-toolchain: Go 1.27.4 -> 1.27.5 (both arch recipes, golang image digests).
  - node-toolchain: Node.js 24.22.3 -> 24.24.0 (URLs and checksums, both arches).
  - openspec-toolchain: embedded Node.js 24.23.0 -> 24.24.0; OpenSpec stays 2.3.0.
  - rust-toolchain: Rust 1.100.0 -> 1.100.1 (rustc, cargo, rust-std gnu/musl, both arches).
  - python-toolchain: python-build-standalone 20261110 -> 20261210 (CPython stays 3.13.18).
  - powershell-toolchain: PSScriptAnalyzer 1.24.0 -> 1.25.0; PowerShell stays on the 7.6 LTS line (7.6.11).
  - jvm-toolchain: Temurin 21.0.13 -> 21.0.13.1 (Adoptium respin `21.0.13.1+2`); Maven 3.9.16 digests already current.
  - al2023-systemd-toolchain: Amazon Linux 2023.12.20261120 -> 2023.12.20261210 (base digest, `releasever`, mirror profile repository GUIDs).
  - rocky9-systemd-toolchain: refreshed `9-ubi-init` per-architecture digests.
  - docgen-toolchain: refreshed `ubuntu:24.04` digest, Ubuntu snapshot 20261125T000000Z -> 20261211T000000Z, Python lock upgraded (cryptography 51.0.1, lxml 6.2.1, pypdf 7.3.1, ruff 0.17.7).
- Add a root `VERSION` file (`1.0.0`) to every kit that lacks one, and a Keep-a-Changelog `CHANGELOG.md` with a `[1.0.0]` section to every kit.
- Rebuild, smoke-test on aarch64 and x86_64, update `/toolchains` documentation strings (Verified on ...), and tag each kit `v1.0.0` on `main`.

## Capabilities

### New Capabilities
- `toolchain-releases`: per-kit versioning, changelog and tag rules for Hull toolchain kits, and the requirement that a release pins the latest upstream patch of its declared release line.

### Modified Capabilities
<!-- none -->

## Impact

- Repositories: all ten `*-toolchain` kits (recipes, Containerfiles, build scripts' pinned checksums, tests that assert versions, README).
- `/toolchains` installation must be refreshed by the operator after the tags (`--hull-toolchain restore`/build).
- hull-core: only this change and the new spec; no launcher code changes.
- Independent from the in-flight workspace change `publish-hull-v1-1-0`; do not interleave tag pushes.
