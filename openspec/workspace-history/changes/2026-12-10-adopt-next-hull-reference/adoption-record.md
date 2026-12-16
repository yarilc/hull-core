# Reference adoption record

## Baseline

All seven repositories started on a clean `main` and report product version `1.0.0`. Both fixes are in the Core candidate. Every wrapper manifest initially pins `hull-ref-14` and its peeled commit `c0888449eae94fa1eeb156a25b47fef3805bf1b2`.

| Repository | Starting commit |
| --- | --- |
| `hull-core` | `b64eba9325c878920e871a63f256f40b013513d4` |
| `hull-amber` | `5f8fafbc51b080eb31978376bedd856ec94c9ffc` |
| `hull-cobalt` | `58e97c8a91e44834b348809497e3bdfb729a84ac` |
| `hull-jade` | `ca2c25b1ce8c2e492b7e5e06c09529505368fea6` |
| `hull-opal` | `3be60704909d48c2261c0237bf94e6cca5f629ef` |
| `hull-quartz` | `bdb9613d0df91f9163eaa4a60af87a3696e4626d` |
| `hull-slate` | `79ffab36fd112d140b6a61b04b2f801b0819cd85` |

The next local reference tag is `hull-ref-15`. The historical inventory tag `hull-ref-12` is annotated and peels locally to `48fa126e3ee389b7012e8659591aa3aa975ce750`. The SSH query of `origin` could not start because `ssh` is unavailable. The unauthenticated HTTPS query returned HTTP 502 at the proxy. The tag number and historical inventory on the remote must be confirmed before publishing refs.

## Reference

Local tag `hull-ref-15` is the annotated object `8b405d619c0eb761663bb2ed1bb1697bc7307113` and peels to `c16ab0d4b013739314ed63e83b72dedc8f7f7211`. All six dry runs against the prepared commit and again against the tag listed the same four shared updates, with no additions, removals or omissions. The dry runs left all targets clean.

## Adoption verification

Each wrapper recorded 61 checklist unit cases with one skip. Reference copy, alignment, profile, legacy-name and rendered-document checks passed. The six manifests name the same tag and peeled commit and cover all 121 shared files. The contents, manifest hashes and executable modes match the reference inventory. All seven parity tables match (SHA-256 `296e6c122b55880d2fc2096c44f7292a12d93020ca546e91e8bbc8fd5ca61b81`). The earlier results retain their original reference tags and outcomes.

In Core, a focused comparison against a clean `hull-ref-14` export found identical launcher and setup failure and error IDs. Netlog, release packaging, propagation and alignment passed on the candidate. The full Core suite stalled without a summary. Five Core and 24 wrapper runner invocations stopped before discovery because the images were absent or the required Podman Unix socket was inaccessible. The reference and wrapper validation records list the individual commands, results and native host follow-up.

## Archive verification

For each clean checkout below, the CI packaging command used `SOURCE_DATE_EPOCH` from the exact commit. Both archives passed `sha256sum -c SHA256SUMS`. Their file lists and contents matched, including the guides linked from each README. Local paths and headings resolved. Commit-pinned evidence and specification links were checked against their local Git objects. All seven `VERSION` and `CHANGELOG.md` files match the baseline.

| Checkout | Tested commit | Files per archive | Markdown files | Result |
| --- | --- | ---: | ---: | --- |
| `hull-core` tag `hull-ref-15` | `c16ab0d4b013739314ed63e83b72dedc8f7f7211` | 87 | 10 | Both formats passed |
| `hull-core/main` after parity | `894c758d0c0e8635574d6acda170f9973197e945` | 87 | 10 | Both formats passed |
| `hull-amber/main` | `064efb83bd29faa676869bc2a9071da2c27dcfa3` | 88 | 11 | Both formats passed |
| `hull-cobalt/main` | `a9ca26f6e0baec33e205227cae8d599a72021ebc` | 89 | 11 | Both formats passed |
| `hull-jade/main` | `de39868a780ab3f5d829c7472cabd08ac4f61484` | 88 | 11 | Both formats passed |
| `hull-opal/main` | `c13ccc8fd574d941b708ea4b3511fea25c21c3da` | 88 | 11 | Both formats passed |
| `hull-quartz/main` | `aba5834e65f07df997b442827290a93ef167f14e` | 89 | 11 | Both formats passed |
| `hull-slate/main` | `fbe42d47c5ac2b7ff5a7d4e2ae8506ddce64541e` | 89 | 12 | Both formats passed |

The seven local `main` branches are clean. Confirmation of the remote tag inventory, publication and native host checks remain follow-up.
