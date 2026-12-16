# Hull v1.1.0 publication record

The [Node.js update release record](../archive/2026-12-10-update-shared-node-22-security-base/release-record.md) contains the original archive checks. Each clean local main checkout matched the archived candidate. The seven VERSION files contained 1.1.0 and each packager accepted the v1.1.0 tag.

## Local candidates and archive evidence

| Product | Validated candidate SHA | Source date epoch | Files per archive | Local SHA-256 of SHA256SUMS |
| --- | --- | ---: | ---: | --- |
| `hull-core` | `4bd34bc0363d838789ef2e5e8507f41f6633cbfa` | 1796942969 | 87 | `bb4d64ea845a8c3a56063799b0acea6347d0a3e588de1038a269a38f1daf9f52` |
| `hull-amber` | `fe5491ba72b03d81c5680408f7fe2627f187d3e0` | 1796942802 | 88 | `8ab9d197c948084b50d06c7c1f64d421f8cfa769eed6e4e94e8d88d424a847b6` |
| `hull-cobalt` | `3e8fc1a8534c26ae1ac0aa58d1768718c3625b7e` | 1796942803 | 89 | `ba5143f40e113232c1835feb765490e0091626ac6cbcfea1cc9b9402b66e8102` |
| `hull-jade` | `dbf24ee866a8e77d5ab00bacaaa36a7ba8a7242c` | 1796942804 | 88 | `7c2920adc3f65de23d68fed30e2520b1b9e1f8884b144a8fd75635219460a326` |
| `hull-opal` | `d38eea8c6b70cfd4055856eda5d905376abdf80e` | 1796942804 | 88 | `c4763d302c26db16f396cc3a68a0d34037f6b39de4d7aed5290db23e98f6578e` |
| `hull-quartz` | `b6cc9a4ba3d1edec882952a4b69e707cd646ac1b` | 1796942805 | 89 | `b744117666bd2a8dea54b39b980402e80aabf7fb1a7d6d7591003e54eb91f722` |
| `hull-slate` | `c0b2afdd84e67f27e4ddbd49fea508db99ab9d38` | 1796942806 | 89 | `74cc7eb8cc7af8cca2b193eca7587b433a7847097649e8ed167e3fe179fa194c` |

## Published candidates and exact-commit CI

The live GitHub HTTPS read checks and GitHub Actions API queries on 2026-12-10 confirmed the following publication state. Each published main tip was fetched and matches the locally verified candidate. Each linked main push run checked the exact candidate SHA and passed both the verify job and its Release packaging dry-run, which includes the checksum check. The release API returned HTTP 404 for the proposed tag in each product. Opal's public releases list was empty.

| Product | Published main and final candidate SHA | Remote v1.1.0 tag | Public v1.1.0 release | Passing main CI |
| --- | --- | --- | --- | --- |
| `hull-core` | `4bd34bc0363d838789ef2e5e8507f41f6633cbfa` | Available | Absent | [CI run](https://github.com/yarilc/hull-core/actions/runs/48671604299) · [verify job](https://github.com/yarilc/hull-core/actions/runs/48671604299/job/149598818913) |
| `hull-amber` | `fe5491ba72b03d81c5680408f7fe2627f187d3e0` | Available | Absent | [CI run](https://github.com/yarilc/hull-amber/actions/runs/48671582793) · [verify job](https://github.com/yarilc/hull-amber/actions/runs/48671582793/job/149598741708) |
| `hull-cobalt` | `3e8fc1a8534c26ae1ac0aa58d1768718c3625b7e` | Available | Absent | [CI run](https://github.com/yarilc/hull-cobalt/actions/runs/48671593489) · [verify job](https://github.com/yarilc/hull-cobalt/actions/runs/48671593489/job/149598779888) |
| `hull-jade` | `dbf24ee866a8e77d5ab00bacaaa36a7ba8a7242c` | Available | Absent | [CI run](https://github.com/yarilc/hull-jade/actions/runs/48671616880) · [verify job](https://github.com/yarilc/hull-jade/actions/runs/48671616880/job/149598864673) |
| `hull-opal` | `d38eea8c6b70cfd4055856eda5d905376abdf80e` | Available | Absent | [CI run](https://github.com/yarilc/hull-opal/actions/runs/48671628634) · [verify job](https://github.com/yarilc/hull-opal/actions/runs/48671628634/job/149598905372) |
| `hull-quartz` | `b6cc9a4ba3d1edec882952a4b69e707cd646ac1b` | Available | Absent | [CI run](https://github.com/yarilc/hull-quartz/actions/runs/48671638942) · [verify job](https://github.com/yarilc/hull-quartz/actions/runs/48671638942/job/149598940875) |
| `hull-slate` | `c0b2afdd84e67f27e4ddbd49fea508db99ab9d38` | Available | Absent | [CI run](https://github.com/yarilc/hull-slate/actions/runs/48671649225) · [verify job](https://github.com/yarilc/hull-slate/actions/runs/48671649225/job/149598976730) |

## Core reference verification

The Core reference tags returned by GitHub match the trusted commits:

| Reference | Published annotated tag object | Peeled commit |
| --- | --- | --- |
| hull-ref-12 | `f4e45cfe43641d01c86f2c01771b1529b7c3eee8` | `48fa126e3ee389b7012e8659591aa3aa975ce750` |
| hull-ref-15 | `8b405d619c0eb761663bb2ed1bb1697bc7307113` | `c16ab0d4b013739314ed63e83b72dedc8f7f7211` |

The fetched hull-ref-15 object is an annotated tag. It peels to the reference commit pinned by all six wrapper manifests, and that commit is reachable from Core's published main.

## Publication access

The seven candidates are already integrated on published main. The public HTTPS Git transport supports reads, and the Actions and Releases API read checks responded. The write preflight on Core failed before writing any ref: the configured SSH origin has no SSH client in this session, and the HTTPS push dry-run requires GitHub credentials. The maintainer pushed the seven tags from a host with write access on 2026-12-11.

## Local annotated product tags

After rechecking published main and tag availability, each product has an annotated local v1.1.0 tag on the verified SHA. Recheck the live refs before pushing.

| Product | Local tag object | Peeled commit | Push |
| --- | --- | --- | --- |
| `hull-core` | `032bd76d094870f97c65ab9133ff666ae2c1c6a1` | `4bd34bc0363d838789ef2e5e8507f41f6633cbfa` | Published, remote tag object and peeled commit match |
| `hull-amber` | `804eb0571f5b98ca9f3a3d0da265027215f90d56` | `fe5491ba72b03d81c5680408f7fe2627f187d3e0` | Published, remote tag object and peeled commit match |
| `hull-cobalt` | `0707783ebfaa22f7978a7bb4a928dc6450ae8784` | `3e8fc1a8534c26ae1ac0aa58d1768718c3625b7e` | Published, remote tag object and peeled commit match |
| `hull-jade` | `63707e3326cf6907894b6ed54ff6aa2bc3c79ac3` | `dbf24ee866a8e77d5ab00bacaaa36a7ba8a7242c` | Published, remote tag object and peeled commit match |
| `hull-opal` | `0ba003e25a28c01992ca6626cc2060ed36600f6d` | `d38eea8c6b70cfd4055856eda5d905376abdf80e` | Published, remote tag object and peeled commit match |
| `hull-quartz` | `c3f61c1bdb5d0fd9761629c0cd585705f2ff96df` | `b6cc9a4ba3d1edec882952a4b69e707cd646ac1b` | Published, remote tag object and peeled commit match |
| `hull-slate` | `c72b99a82494f85829be0e19cf154fe582062e98` | `c0b2afdd84e67f27e4ddbd49fea508db99ab9d38` | Published, remote tag object and peeled commit match |

## Published tags

On 2026-12-11 `git ls-remote` over public HTTPS returned, for every product, a `v1.1.0` tag object equal to the local annotated tag object above and a peeled commit equal to the verified candidate SHA.

## Release workflow runs

Each tag push started one Release workflow run on the tagged commit. Every run concluded `success`, so its `verify` job passed before the `release` job published. Job-level results were read for Core, Amber, Cobalt and Jade. The unauthenticated API rate limit stopped the job queries for Opal, Quartz and Slate, so their evidence is the run conclusion and the published release.

| Product | Run commit | Release run | Jobs | Public release |
| --- | --- | --- | --- | --- |
| `hull-core` | `4bd34bc` | [48677224973](https://github.com/yarilc/hull-core/actions/runs/48677224973) | verify success, release success | [v1.1.0](https://github.com/yarilc/hull-core/releases/tag/v1.1.0) |
| `hull-amber` | `fe5491b` | [48677386703](https://github.com/yarilc/hull-amber/actions/runs/48677386703) | verify success, release success | [v1.1.0](https://github.com/yarilc/hull-amber/releases/tag/v1.1.0) |
| `hull-cobalt` | `3e8fc1a` | [48677218576](https://github.com/yarilc/hull-cobalt/actions/runs/48677218576) | verify success, release success | [v1.1.0](https://github.com/yarilc/hull-cobalt/releases/tag/v1.1.0) |
| `hull-jade` | `dbf24ee` | [48677238798](https://github.com/yarilc/hull-jade/actions/runs/48677238798) | verify success, release success | [v1.1.0](https://github.com/yarilc/hull-jade/releases/tag/v1.1.0) |
| `hull-opal` | `d38eea8` | [48677261721](https://github.com/yarilc/hull-opal/actions/runs/48677261721) | run success | [v1.1.0](https://github.com/yarilc/hull-opal/releases/tag/v1.1.0) (first public release) |
| `hull-quartz` | `b6cc9a4` | [48677272124](https://github.com/yarilc/hull-quartz/actions/runs/48677272124) | run success | [v1.1.0](https://github.com/yarilc/hull-quartz/releases/tag/v1.1.0) |
| `hull-slate` | `c0b2afd` | [48677283354](https://github.com/yarilc/hull-slate/actions/runs/48677283354) | run success | [v1.1.0](https://github.com/yarilc/hull-slate/releases/tag/v1.1.0) |

Each release title is `<product> v1.1.0` and its notes equal the output of `package_release.py --extract-notes 1.1.0` in the tagged repository.

## Asset verification

The `.tar.gz`, `.zip` and `SHA256SUMS` assets of every release were downloaded and checked:

- `sha256sum -c SHA256SUMS` passed for both archives.
- The SHA-256 of each published `SHA256SUMS` equals the local value in the candidate table, so the published archives are byte-identical to the local reproducible build.
- The extracted `.tar.gz` and `.zip` trees are identical, with 87 to 89 files each, and `VERSION` contains `1.1.0`.
- Each asset has one GitHub attestation. `sigstore verify github` (sigstore-python, in a `python:3.12-slim` container) accepted every bundle with these constraints: repository `yarilc/<product>`, ref `refs/tags/v1.1.0`, signer identity `https://github.com/yarilc/<product>/.github/workflows/release.yml@refs/tags/v1.1.0`, trigger `push`, and the tagged commit SHA. Each SLSA provenance statement names the Release run above.

| Product | `.tar.gz` SHA-256 | `.zip` SHA-256 |
| --- | --- | --- |
| `hull-core` | `92780678bb085a8b32550cc8929c186b4f901fbf527af82d9e37c192ba88f7f9` | `26fa9db0dc46f013736763394eeb9e062ddfd19924009045d776643a72ff7026` |
| `hull-amber` | `e33a24dbe084b007866cb72799b5b6fab01607ae3208e097e3497446ebd3f1a2` | `3e6cb4ebd6b346ae7184914f2689d223884341a244bb7ccb47161730c7b51b9a` |
| `hull-cobalt` | `2431dbb83f0c2435801b320fa09d05205d388eae02b27311bf5d757dffb5d8b5` | `616bd643d9ef19824fb689fa2a803e133aa47d54f47a63bae0cbfbab8bb346ba` |
| `hull-jade` | `d4ba70d87f90f26931d95813b3b229fed355110f1e533695b937d08711bc850f` | `d65a09d97d50163423fa8e849c6a089de75c3380cf5fe40cd4359e0355d54faa` |
| `hull-opal` | `d4e1092ed82d201b3c1f9360890ae94a4e5d59808dd81a8973eaa13030bad45e` | `c37d10f7831c54d8bf5f7c3ca32549e3fa07932c9166fbdd5ed562d31b1de4af` |
| `hull-quartz` | `e2918f7eda2918143225bf80a672f255b18b31ebc1e3dec25ab8419bd21b8d4a` | `6772136cafdc96373eb5ce632ec01b059c2a327bbc84a4e14327953a1c98a1d4` |
| `hull-slate` | `6d58415258c75874382b35aee4d081c023efdde131a025396b32925745e11e4e` | `39684ee5f8eef37974c5ad87413a9e1dfd22d8a324bdb5d12dd8c0ec8eeee8ef` |

## Outcome

All seven products have a completed, verified `v1.1.0` GitHub Release, including Opal's first public release.
