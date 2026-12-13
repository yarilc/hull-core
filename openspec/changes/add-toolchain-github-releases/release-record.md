# Release record: v1.0.0

Verified on 2026-12-13 from the published GitHub Releases. The operator downloaded the assets and ran `gh attestation verify` with `gh`. The remaining checks ran offline against those downloads and the local kit checkouts.

## Checks per kit

- **Release:** tag `v1.0.0`, not a draft, not a prerelease.
- **Checksums:** every file in `SHA256SUMS` matches its asset (`.tar.gz` and `.zip`).
- **Archives:** the `.tar.gz` and `.zip` contain the same files with the same contents.
- **Notes:** the release body equals `package_kit.py --extract-notes 1.0.0` at the tagged commit.
- **Attestations:** `gh attestation verify` passed for both archives with `--signer-workflow <repo>/.github/workflows/release.yml`, `--source-ref refs/tags/v1.0.0` and `--source-digest <tagged commit>`. The decoded provenance also shows:
  - the subject digest matching the asset;
  - workflow `.github/workflows/release.yml` at `refs/tags/v1.0.0` in the kit repository;
  - trigger `push`;
  - a source commit equal to the tagged commit.

## Results

| Kit | Tagged commit | Files | `.tar.gz` sha256 | Result |
|---|---|---|---|---|
| al2023-systemd-toolchain | `e7f022877768` | 11 | `e08269eb44f59393…` | pass |
| docgen-toolchain | `d92bf9b7399e` | 27 | `ad829bceddab0840…` | pass |
| go-toolchain | `a5ade017bb1c` | 9 | `26ffa25c05a8a99e…` | pass |
| jvm-toolchain | `6c92bc5bcec1` | 11 | `7144975508a287c2…` | pass |
| node-toolchain | `3ab5f7d42c0c` | 9 | `346f9394e2004bca…` | pass |
| openspec-toolchain | `3256f6d4682f` | 12 | `13faa93e79947ef2…` | pass |
| powershell-toolchain | `a97c3aa841ad` | 9 | `24c875d8264a838b…` | pass |
| python-toolchain | `c4f95da7064b` | 9 | `02209e88c74ce432…` | pass |
| rocky9-systemd-toolchain | `987a02e79bca` | 10 | `4cf9dd2042dd8e0f…` | pass |
| rust-toolchain | `b1b61024f80b` | 9 | `48bc0f20441ca125…` | pass |

## Branch rules

Every kit's `main` has a repository ruleset with these rules:
- the `verify` status check is required;
- deletion of the branch is blocked;
- non-fast-forward pushes are blocked.

Checked on 2026-12-13 through `GET /repos/{owner}/{repo}/rules/branches/main`. That endpoint does not report bypass actors. The maintainer configured an admin bypass so that direct pushes to `main` stay possible.
