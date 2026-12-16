# Hull v1.1.0 release preparation

The approved product tag is `v1.1.0` for all seven repositories. Opal will use it for its first public release.

## Starting state

All repositories started on a clean local `main` with `VERSION` set to `1.0.0`. All six wrappers pin annotated `hull-ref-15` at `c16ab0d4b013739314ed63e83b72dedc8f7f7211`. The name `v1.1.0` is unused in every local checkout.

| Product | Starting commit | Existing local product tags | Harness pin |
| --- | --- | --- | --- |
| `hull-core` | `37f1ebb9d7e777170f3fce099bf614ffed3a540e` | `v1.0.0` | Reference shell |
| `hull-amber` | `064efb83bd29faa676869bc2a9071da2c27dcfa3` | `v1.0.0` | CLAUDE_CODE_VERSION 2.1.335 |
| `hull-cobalt` | `a9ca26f6e0baec33e205227cae8d599a72021ebc` | `v1.0.0` | AGY_VERSION 1.5.25 |
| `hull-jade` | `de39868a780ab3f5d829c7472cabd08ac4f61484` | `v1.0.0` | CODEX_VERSION 0.173.0 |
| `hull-opal` | `c13ccc8fd574d941b708ea4b3511fea25c21c3da` | None | ACLI_VERSION 1.3.42-stable |
| `hull-quartz` | `aba5834e65f07df997b442827290a93ef167f14e` | `v1.0.0`, `v0.2.0`, `v0.1.0` | Pi 1.8.0 |
| `hull-slate` | `fbe42d47c5ac2b7ff5a7d4e2ae8506ddce64541e` | `v1.0.0` | OPENCODE_VERSION 2.4.4 |

## Metadata verification

The seven Bash entries, the seven macOS entry logic probes run under Python on Linux, and the seven PowerShell shim probes all reported their product name and `1.1.0`. The PowerShell probes ran in cached `localhost/powershell:1.0.0` with networking disabled and a read-only workspace. The shared PowerShell shim suite passed all 78 cases.

All seven changelogs passed `--check-tag v1.1.0` and `--extract-notes 1.1.0`. Local note destinations and headings resolved. The six previously published changelog sections match their starting revisions. Opal's `1.1.0` notes describe its first public release and its `1.0.0` section is marked as an unpublished preparation baseline. `git diff --check` passed in every repository.

Core selector (`python3 -I -B tools/select-tests.py`):

```text
2 changed paths since HEAD (working tree), tier default
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_launcher test_macos_launcher test_release_packaging test_setup
Checks:
  git diff --check
map sha256 1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4
```

The selected Core suite ran 362 tests. Alignment, macOS launcher and release packaging passed. Launcher and setup recorded 40 failures, 9 errors and 34 skips. The same failure and error IDs and statuses reproduced in the clean pre-metadata Core archive at `37f1ebb9d7e777170f3fce099bf614ffed3a540e`, across its 283 launcher and setup tests. The diagnostics include the session's architecture mismatch for restricted fixtures, unavailable Unix sockets, SELinux expectations and file replacement errors. Native runtime follow-up remains in the `hull-ref-15` adoption record.

## Local release candidates

Each clean `release/v1.1.0` branch contains one metadata commit above the recorded `main` baseline. Comparing its tree with that baseline shows only `VERSION` and `CHANGELOG.md` changes. Shared manifests, packaging workflows and harness pins match the baseline.

| Product | Candidate commit | Proposed tag | Publication verification |
| --- | --- | --- | --- |
| `hull-core` | `29c8425efc75f260454b80ab4d6cda04ca094872` | `v1.1.0` | Pending |
| `hull-amber` | `a6c3488e5bed87537a5aa53135c78b01add183f8` | `v1.1.0` | Pending |
| `hull-cobalt` | `5ee5551d8873bf39943eeb684260a3bf7c55deb7` | `v1.1.0` | Pending |
| `hull-jade` | `3e67f15a689a9de5eb024581a4d0fab889aa045d` | `v1.1.0` | Pending |
| `hull-opal` | `0d801852e5f1f10224000fb1e4bb8161a1889af2` | `v1.1.0` | Pending |
| `hull-quartz` | `834280a405a84fc6bb0510dcfea345acad88d8bb` | `v1.1.0` | Pending |
| `hull-slate` | `4bf9c3ec1b361ebb6ad9e001c9d008322f0d6040` | `v1.1.0` | Pending |

## Archive verification

Each exact candidate passed the CI packaging dry-run and the `--tag v1.1.0` packaging simulation using `SOURCE_DATE_EPOCH` from its commit. The resulting `.tar.gz`, `.zip` and `SHA256SUMS` matched byte for byte between the two runs, and both checksum manifests passed `sha256sum -c`. The two archive formats contained matching file lists and bytes, including `VERSION` at `1.1.0`, the matching changelog entry and all README-linked guides. The packager checked local paths and headings, and revision-pinned destinations were verified against local Git objects.

| Product | Tested commit | Files per archive | Markdown files | README guides | SHA-256 of `SHA256SUMS` |
| --- | --- | ---: | ---: | ---: | --- |
| `hull-core` | `29c8425efc75f260454b80ab4d6cda04ca094872` | 87 | 10 | 8 | `899fc371ba1f4584c47114016211803e10a1e3d4241ef2544c905929d77c7433` |
| `hull-amber` | `a6c3488e5bed87537a5aa53135c78b01add183f8` | 88 | 11 | 9 | `3d3134a7e7b81eb1dc69b77276ba60bb62ee5ebfdf2a128214460bfd9ee7578d` |
| `hull-cobalt` | `5ee5551d8873bf39943eeb684260a3bf7c55deb7` | 89 | 11 | 9 | `50ab5f8485bc7ada77f56f449006ab0c8dfb6f1dd5303d37e7df815dc2d237b4` |
| `hull-jade` | `3e67f15a689a9de5eb024581a4d0fab889aa045d` | 88 | 11 | 9 | `336226c3c47388d09ce3f6a16ed2b477d640b81f7a48ba4c3e140a1606f71903` |
| `hull-opal` | `0d801852e5f1f10224000fb1e4bb8161a1889af2` | 88 | 11 | 9 | `3d6b2661e4208a7e6a61cd6c2765c503f27cfbe31178df1e07e72bc6cfee69b5` |
| `hull-quartz` | `834280a405a84fc6bb0510dcfea345acad88d8bb` | 89 | 11 | 9 | `920e39a1bbc3f7345fb5bf431439aa7b0af35fc27f10717f4bdb25b18585681c` |
| `hull-slate` | `4bf9c3ec1b361ebb6ad9e001c9d008322f0d6040` | 89 | 12 | 9 | `b755981a5c5e0b0edb1adb75527adad3269609cbfc43c77df62decc8b8556fa9` |

## Local integration

All seven local `main` branches advanced by fast-forward to the verified commits in the tables above. The archive verification still applies to those exact SHAs. Every checkout was clean and `--check-tag v1.1.0` passed on each local `main`.

## Publication follow-up

Remote confirmation of `hull-ref-15`, the historical `hull-ref-12` and product tag availability is pending. The Core `origin` query could not run because SSH is unavailable. The unauthenticated HTTPS query returned HTTP 502 at the proxy. The candidates are on local `main`. Integration into published `main`, the `verify` job for each final SHA and release tag publication remain pending.

Before publishing a product tag, verify the exact final commit and its archive-and-checksum step through the GitHub gate. Recheck release metadata and archives if integration changes the commit. The native Linux and WSL reference and wrapper checks remain pending in the adoption validation records.
