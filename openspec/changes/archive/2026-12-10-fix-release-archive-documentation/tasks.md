# Tasks

## 1. Shared packager

- [x] 1.1 Extend the documentation payload in `.github/scripts/package_release.py` with the user-facing guides linked by the rendered README. Retain the common guides and explicit repository-only classification. Add a synthetic product guide and a linked maintainer document to `tests/test_release_packaging.py`. Assert that both archives contain the guide and preserve the existing exclusions.
- [x] 1.2 Render archived Markdown with relative payload links and commit-pinned HTTPS links to approved repository-only destinations. Add tests for file and directory source URLs, queries and fragments, GitHub source identity, a missing source target and unchanged source files. Verify the tests run offline and a checkout without Git can still package documentation that needs no source link conversion.
- [x] 1.3 Validate local destinations by reading the actual `.tar.gz` and `.zip` before the packager reports success. Exercise a dangling path, a missing heading and an archive-root escape. Assert that the packaging command fails and names the referring document and invalid destination. Verify that inline code and fenced examples are left alone.
- [x] 1.4 Extend the reproducibility test to compare the archived Markdown bytes across both formats and retain the existing checks for `SHA256SUMS`, LF, executable bits and payload exclusions. Run `tests.test_release_packaging` and `tests.test_alignment`.

## 2. Dry-run and adoption evidence

- [x] 2.1 Update the publication procedure in `docs/propagation.md` to describe the archive link gate. Correct stale local destinations found in the reference checkout. Run the same `package_release.py --output-dir` command as CI with the current `VERSION`, inspect both archives and verify `SHA256SUMS`. Check that the tag path uses the same verification.
- [x] 2.2 Preview the candidate on isolated copies of the six wrapper checkouts. Include corrections for the known Cobalt authentication and Slate desktop anchors and for Opal's setup, mirror, network and validation links. Reconcile any stale parity-table validation destinations without changing their evidence. Record the per-wrapper changes and verify that all seven dry-runs pass for both archive formats. Confirm the five wrapper guides are present, links into the source repository resolve to the intended revision, and the runtime payload is unchanged.
- [x] 2.3 Run the checks selected by `tools/select-tests.py` for the working tree and `openspec validate fix-release-archive-documentation --strict`. Record the selected checks, archive results and any environment limits in `docs/validation.md`.

## Follow-up after closure

- Carry the packager and shared tests through a new reference tag and the normal six-wrapper adoption. Apply the wrapper-owned source corrections identified in the preview and verify each reference-copy manifest.
- Confirm each adopted checkout passes the GitHub `verify` job, including the archive link and checksum dry-run, before relying on its artifacts for a product release.
- Re-run `test_launcher` and `test_setup` on a supported host. The working-session limits and baseline comparisons are recorded in `docs/validation.md`.
