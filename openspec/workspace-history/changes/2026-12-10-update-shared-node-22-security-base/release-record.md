# Hull v1.1.0 Node.js 22.24.0 release preparation

This record follows the [original v1.1.0 preparation](../2026-12-10-prepare-next-hull-product-release/release-record.md), which verified the candidates using Node.js 22.23.5.

## Base image verification

On 2026-12-10 the Docker Registry returned index `sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070` for `docker.io/library/node:22.24.0-bookworm-slim`. The SHA-256 of each response body matched the expected index, manifest, or config digest. Both image configs report `NODE_VERSION=22.24.0`.

| Platform | Child manifest | Image config |
| --- | --- | --- |
| `linux/amd64` | `sha256:7d44e1134e45410e9d513b5b0ca605e0d5b2140eee40fcf77e85f3dded87e4ce` | `sha256:7dfa97071740a6730106eca79b14d317ab14856f0f1e0ada9e911f50f1ddfaa9` |
| `linux/arm64` | `sha256:f4e1c2b3f87c1fb0b5f1799f6b59dab1a847c6ad300d9476b2ccf2b7ae3b4313` | `sha256:8fd061cb6711ba5835fe43acc7b9b51a8bd32e24d3eed947b7b4320a4b341931` |

## Local release candidates

The six wrappers adopt `hull-ref-15` at `c16ab0d4b013739314ed63e83b72dedc8f7f7211`. Core provides that reference. The new candidates each add one commit on a local `update-shared-node-22-security-base` branch. They supersede the tested revisions below for release preparation. Opal retains `v1.1.0` as its first public release.

| Product | Previous tested commit | New candidate commit | Proposed tag |
| --- | --- | --- | --- |
| `hull-core` | `29c8425efc75f260454b80ab4d6cda04ca094872` | `4bd34bc0363d838789ef2e5e8507f41f6633cbfa` | `v1.1.0` |
| `hull-amber` | `a6c3488e5bed87537a5aa53135c78b01add183f8` | `fe5491ba72b03d81c5680408f7fe2627f187d3e0` | `v1.1.0` |
| `hull-cobalt` | `5ee5551d8873bf39943eeb684260a3bf7c55deb7` | `3e8fc1a8534c26ae1ac0aa58d1768718c3625b7e` | `v1.1.0` |
| `hull-jade` | `3e67f15a689a9de5eb024581a4d0fab889aa045d` | `dbf24ee866a8e77d5ab00bacaaa36a7ba8a7242c` | `v1.1.0` |
| `hull-opal` | `0d801852e5f1f10224000fb1e4bb8161a1889af2` | `d38eea8c6b70cfd4055856eda5d905376abdf80e` | `v1.1.0` |
| `hull-quartz` | `834280a405a84fc6bb0510dcfea345acad88d8bb` | `b6cc9a4ba3d1edec882952a4b69e707cd646ac1b` | `v1.1.0` |
| `hull-slate` | `4bf9c3ec1b361ebb6ad9e001c9d008322f0d6040` | `c0b2afdd84e67f27e4ddbd49fea508db99ab9d38` | `v1.1.0` |

## Local release archive verification

Each clean candidate passed the offline CI packaging command and the `--tag v1.1.0` simulation with `SOURCE_DATE_EPOCH` derived from that commit. Both runs produced byte-identical `.tar.gz`, `.zip`, and `SHA256SUMS` files, and both checksum checks passed. The two formats contained matching paths and bytes, including `VERSION` at `1.1.0`, the release notes, and the updated root `Containerfile` pin. The packager checked local documentation paths and headings in both formats and validated repository-only destinations against the source commit.

| Product | Tested commit | Source date epoch | Files per archive | SHA-256 of `SHA256SUMS` | Published `verify` |
| --- | --- | ---: | ---: | --- | --- |
| `hull-core` | `4bd34bc0363d838789ef2e5e8507f41f6633cbfa` | 1796942969 | 87 | `bb4d64ea845a8c3a56063799b0acea6347d0a3e588de1038a269a38f1daf9f52` | Pending |
| `hull-amber` | `fe5491ba72b03d81c5680408f7fe2627f187d3e0` | 1796942802 | 88 | `8ab9d197c948084b50d06c7c1f64d421f8cfa769eed6e4e94e8d88d424a847b6` | Pending |
| `hull-cobalt` | `3e8fc1a8534c26ae1ac0aa58d1768718c3625b7e` | 1796942803 | 89 | `ba5143f40e113232c1835feb765490e0091626ac6cbcfea1cc9b9402b66e8102` | Pending |
| `hull-jade` | `dbf24ee866a8e77d5ab00bacaaa36a7ba8a7242c` | 1796942804 | 88 | `7c2920adc3f65de23d68fed30e2520b1b9e1f8884b144a8fd75635219460a326` | Pending |
| `hull-opal` | `d38eea8c6b70cfd4055856eda5d905376abdf80e` | 1796942804 | 88 | `c4763d302c26db16f396cc3a68a0d34037f6b39de4d7aed5290db23e98f6578e` | Pending |
| `hull-quartz` | `b6cc9a4ba3d1edec882952a4b69e707cd646ac1b` | 1796942805 | 89 | `b744117666bd2a8dea54b39b980402e80aabf7fb1a7d6d7591003e54eb91f722` | Pending |
| `hull-slate` | `c0b2afdd84e67f27e4ddbd49fea508db99ab9d38` | 1796942806 | 89 | `74cc7eb8cc7af8cca2b193eca7587b433a7847097649e8ed167e3fe179fa194c` | Pending |

## Runtime follow-up

The seven product suites passed all 296 image pin, alignment, and reference copy tests. Each product passed the synthetic stale-image case. The Core macOS launcher and release packaging suites passed all 49 cases.

The Core launcher and setup suites reproduced the same failing cases on the pre-update commit and the new candidate. The launcher suite ran 160 tests with 39 failures and one skip on each revision. The setup suite ran 123 tests with one failure and eight errors on each revision. Diagnostics included restricted-platform and FIFO checks and fixtures reporting an amd64 engine on the arm64 session. Both comparisons used separate executable staging directories on the workspace mount.

Every maintenance rebuild stopped at the launcher preflight because the session's Podman service uses TCP. Real rebuilds, image smoke checks, Node.js version checks inside the rebuilt image, and restricted-mode qualification remain pending on a supported rootless Podman host. Each product records the commands and session limitation in `docs/validation.md`.

Publication requires the existing GitHub reachability and exact-SHA checks. If integration changes a candidate SHA, repeat the archive checks and verify the corresponding published `main` CI run before tagging.

## Local integration

On 2026-12-10, the seven local `main` branches were fast-forwarded to the candidate commits in this record. Each clean checkout has the same SHA as its tested archives. Remote reachability and GitHub CI verification remain pending for publication.
