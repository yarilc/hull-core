## 1. Pin refresh

- [x] 1.1 go-toolchain: Go 1.27.5, golang image digests for aarch64 and x86_64, update tests/README
- [x] 1.2 node-toolchain: Node.js 24.24.0 URLs and SHA-256 for both arches, update tests/README
- [x] 1.3 openspec-toolchain: embedded Node.js 24.24.0 URLs and SHA-256; confirm OpenSpec 2.3.0 is latest
- [x] 1.4 rust-toolchain: Rust 1.100.1 rustc, cargo, rust-std (gnu, musl) URLs and SHA-256 for both arches
- [x] 1.5 python-toolchain: PBS 20261210 CPython 3.13.18 URLs and SHA-256 for both arches
- [x] 1.6 powershell-toolchain: PSScriptAnalyzer 1.25.0 and hash; confirm 7.6.11 is latest LTS; refresh runtime-deps digest
- [x] 1.7 jvm-toolchain: re-resolve Temurin 21.0.13 and Maven 3.9.16 image digests
- [x] 1.8 al2023-systemd-toolchain and rocky9-systemd-toolchain: re-resolve base image digests
- [x] 1.9 docgen-toolchain: re-resolve Ubuntu base digest; decide SNAPSHOT advance and regenerate lock if advanced

## 2. Release scaffolding

- [x] 2.1 Add `VERSION` (`1.0.0`) to the eight kits lacking it; align embedded `1.0.0` in al2023, rocky9, powershell with `VERSION`
- [x] 2.2 Add Keep-a-Changelog `CHANGELOG.md` with a `[1.0.0]` section listing pinned components to all ten kits
- [x] 2.3 Add or update a test in each kit asserting `VERSION` format and the `[1.0.0]` changelog section

## 3. Verification

- [x] 3.1 Build and run each kit's smoke tests on aarch64 (parallel Haiku sub-agents)
- [x] 3.2 Build and run each kit's smoke tests on x86_64; record the host used (done 2026-12-11/13: Windows 11 x86_64 Podman machine, recorded in each kit's `release-smoke.json`)
- [x] 3.3 Reinstall kits into `/toolchains` and check `toolchains.md` versions and "Verified on" lines (done 2026-12-13: tested while preparing hull v1.1.0, which supersedes it)

## 4. Release

- [x] 4.1 Merge each kit's branch into `main` and push (done: kit `main` branches pushed)
- [x] 4.2 Create annotated `v1.0.0` tags on all ten kits and push them (after `publish-hull-v1-1-0` tag pushes are done) (done 2026-12-13: `v1.0.0` on all ten kits, see `archive/2026-12-13-add-toolchain-github-releases/release-record.md`)
- [x] 4.3 Sync `toolchain-releases` spec and archive this change (done 2026-12-11: `toolchain-releases` spec synced, change archived)
