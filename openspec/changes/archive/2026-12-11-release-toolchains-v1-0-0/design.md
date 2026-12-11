# Design

## Context

Upstream check on 2026-12-11 (pinned -> latest on the same line):

| Kit | Component | Pinned | Target |
|---|---|---|---|
| go | Go | 1.27.4 | 1.27.5 |
| node | Node.js 24 | 24.22.3 | 24.24.0 |
| openspec | OpenSpec / Node.js | 2.3.0 / 24.23.0 | 2.3.0 / 24.24.0 |
| rust | Rust | 1.100.0 | 1.100.1 |
| python | CPython 3.13 (PBS) | 3.13.18+20261110 | 3.13.18+20261210 |
| powershell | PowerShell / PSScriptAnalyzer | 7.6.11 / 1.24.0 | 7.6.11 / 1.25.0 |
| jvm | Temurin 21 / Maven 3.9 | 21.0.13 / 3.9.16 | 21.0.13.1 / 3.9.16 (digest unchanged) |
| al2023-systemd | Amazon Linux 2023 | 2023.12.20261120 | 2023.12.20261210 |
| rocky9-systemd, docgen | base images, Ubuntu snapshot, Python lock | digests, 20261125T000000Z | refreshed digests, 20261211T000000Z, `lock.sh --upgrade` |

No kit has a git tag, `CHANGELOG.md`, or CI workflow. Only docgen and powershell have `VERSION`; al2023 and rocky9 carry `1.0.0` inside build script / recipe.

## Goals / Non-Goals

- Goals: same-line upstream refresh, uniform `VERSION`/`CHANGELOG.md`, `v1.0.0` tags on all ten kits.
- Non-Goals: major/minor line jumps (Node 26, Java 25, Python 3.14, PowerShell 7.7), GitHub Actions release workflows for kits, launcher changes.

## Decisions

- **Kit version vs recipe version**: recipes keep upstream versions; `VERSION` is the kit version. Where a kit already embeds `1.0.0` (al2023 build.sh, rocky9 recipe, powershell `KIT_VERSION`), read it from `VERSION` when practical, otherwise keep it in sync by test.
- **Digests**: resolve multi-arch image digests per architecture with `skopeo inspect`/`podman manifest inspect`; record per-arch digests as today.
- **Checksums**: take SHA-256 from upstream `SHASUMS256.txt` (Node), `.sha256` files (Rust), PBS `SHA256SUMS`, PSGallery package hash; never compute from an unverified download only.
- **Docgen Ubuntu snapshot**: advance `SNAPSHOT` to a release-day timestamp and regenerate `requirements.lock` only if the pinned versions still resolve; otherwise keep 20261125.
- **Order**: one kit at a time, commit on a branch, smoke test both arches, merge, then tag all kits after every kit is green.

- **Historical validation logs** (for example openspec-toolchain `docs/validation.md`) keep the versions that were actually verified; only current-state docs, recipes, specs and tests are bumped.
- **Digest kind** follows each kit's existing convention (index digest or per-platform manifest).

## Risks / Trade-offs

- Newer PBS build may change install layout → smoke test catches it.
- PSScriptAnalyzer 1.25.0 may raise new warnings on the kits' own `.ps1` files → fix or suppress with justification.
- x86_64 smoke tests need an x86_64 host or emulation; record where each arch was verified.
