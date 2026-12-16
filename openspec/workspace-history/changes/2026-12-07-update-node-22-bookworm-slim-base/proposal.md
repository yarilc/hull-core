# Proposal

## Why

The Hull reference image (`hull-core`) and all five agent wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`) are currently pinned to `docker.io/library/node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da` (Node.js 22.23.4, built 2026-10-28). Upstream published a newer multi-architecture digest (`sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb`, Node.js 22.23.5, built 2026-11-24) with refreshed Debian Bookworm security packages and Node.js patch updates; moving the entire family in lockstep keeps shared runtime layers, default toolchain compatibility, and security patches aligned across all six repositories.

## What Changes

- Update the digest-pinned `FROM docker.io/library/node:22-bookworm-slim@sha256:...` base image line in all six Hull `Containerfile` recipes (`hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`) from `sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da` (Node.js 22.23.4) to `sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb` (Node.js 22.23.5).
- Keep all other pinned inputs unchanged in this change: `@fission-ai/openspec` (`2.3.0`), every agent CLI version (`CLAUDE_CODE_VERSION`, `AGY_VERSION`, `CODEX_VERSION`, `hull-quartz/.version`, `OPENCODE_VERSION`), helper images (`network/Containerfile`, `network/guard-build.Containerfile`, `launcher/engine/Containerfile`), and all standalone `*-toolchain` repositories.
- Verify unit, alignment, and image-pin test suites across all six repositories, and follow the documented maintenance procedure (`<PREFIX>_MAINTENANCE=1` image rebuild, runtime verification / qualification where reachable, and dated entries in each repository's `docs/validation.md`).

## Capabilities

### New Capabilities

- `shared-runtime-base`: Family-wide contract governing the shared digest-pinned `docker.io/library/node:22-bookworm-slim` base image across `hull-core` and every agent wrapper, lockstep base-digest alignment, multi-architecture manifest requirements, and maintenance-gated rebuild/validation expectations.

### Modified Capabilities

<!-- None in the workspace root specs (`product-naming` and `provider-mode-guidance` are unaffected). Each repository's existing local `runtime-image` spec already requires digest pinning and lockstep alignment with the wrapper family without needing requirement changes. -->

## Impact

- **Affected repositories (6):** `hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate` — specifically each repository's root `Containerfile` and `docs/validation.md`.
- **Shared reference files (`hull-core` propagation):** No shared launcher, setup, network, or documentation template files change, so no new `hull-ref-*` reference tag or `tools/propagate.py` sync is required.
- **Operational impact:** Changing `Containerfile` changes each image's `build-inputs-hash` label; existing local installations will refuse stale images until rebuilt under explicit maintenance consent (`<PREFIX>_MAINTENANCE=1`) and requalified for restricted network modes.
- **Out of scope:** Updating agent CLI versions (`agy`, `pi`, `claude-code`, `codex`, `opencode`), `@fission-ai/openspec`, helper container bases, or standalone `*-toolchain` repositories.
