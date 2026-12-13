# Release record: openspec-toolchain v1.0.1

Verified on 2026-12-13 from the published GitHub Release. The operator downloaded the assets and ran `gh attestation verify` with `gh`. The remaining checks ran offline. The method is the one recorded for v1.0.0 in `archive/2026-12-13-add-toolchain-github-releases/release-record.md`.

| Kit | Tagged commit | Files | `.tar.gz` sha256 | Result |
|---|---|---|---|---|
| openspec-toolchain | `67b4886d7018` | 13 | `55d21024d0ba5f9a…` | pass |

- **Release:** tag `v1.0.1`, not a draft, not a prerelease.
- **Checksums:** `SHA256SUMS` matches both archives.
- **Archives:** `.tar.gz` and `.zip` hold identical files, now including `tools/bundle.py`.
- **Notes:** the release body equals `--extract-notes 1.0.1`.
- **Attestations:** verified for repository, workflow `release.yml`, `refs/tags/v1.0.1`, trigger `push` and the tagged commit.
- **Smoke:** operator runs on x86_64 (Windows 11, Podman machine) and aarch64 (macOS Apple Silicon, Podman machine) at `46e1542`.
- **Install:** the operator built and registered openspec from the extracted v1.0.1 archive on macOS. `build.sh` and `--hull-toolchain add` succeeded.
