# Tasks

## 1. Record the release baseline

- [x] 1.1 Record the clean starting commit, current version, product tags and harness pins in each of the seven repositories. Check that the six wrapper manifests pin `hull-ref-15` at `c16ab0d4b013739314ed63e83b72dedc8f7f7211` and that no local `v1.1.0` tag conflicts with the preparation. Record the approved `v1.1.0` plan and Opal's first public release in the workspace release record.

## 2. Prepare product metadata and notes

For each product, write `1.1.0` to `VERSION` with LF and add a nonempty `## [1.1.0]` entry. Check the real shell entry with `--hull-version` and run the packager's `--check-tag v1.1.0` and `--extract-notes 1.1.0`. Review the extracted notes against the adopted behavior and verify that the history remains accurate.

- [x] 2.1 Update Core's metadata and move the relevant `Unreleased` entries into `1.1.0`. Verify that the extracted notes cover the OpenSpec migration, the wrapper-author help hook change, project ACLs, the netlog shutdown fix and archive documentation verification.
- [x] 2.2 Update Amber, Cobalt and Jade. Verify that each product's extracted notes explain the OpenSpec upgrade and manual state copy, summarize its adopted changes and use its own guide destinations. Check Cobalt's authentication documentation link.
- [x] 2.3 Update Quartz and Slate. Verify that Quartz's unreleased notes are carried forward and that its Pi `.version` matches the baseline. Check the OpenSpec migration in both extracted notes and Slate's desktop setup link.
- [x] 2.4 Update Opal. Verify that its extracted notes describe the supported Rovo Dev capabilities and optional OpenSpec kit for the first public release at `1.1.0`. If the `1.0.0` entry is retained, verify that it is identified as an unpublished preparation baseline.

## 3. Verify and record the candidates

- [x] 3.1 Run the applicable checks printed by `python3 -I -B tools/select-tests.py` in `hull-core`. Exercise the shared macOS and PowerShell version paths where supported, and record the results and any environment limits with the selector digest. Run `git diff --check` in all seven repositories and confirm that edits are limited to product version and release notes.
- [x] 3.2 Create a local metadata commit on a release preparation branch for each product. Record the full commit IDs and verify clean checkouts and matching `v1.1.0` metadata. Confirm the shared manifests, packager, CI files and harness pins match the baseline.
- [x] 3.3 In each clean candidate checkout run `python3 -I -B .github/scripts/package_release.py --output-dir <ci-dir>` and `python3 -I -B .github/scripts/package_release.py --tag v1.1.0 --output-dir <release-dir>` with commit-derived `SOURCE_DATE_EPOCH`. Verify `SHA256SUMS`, matching outputs, archived `VERSION` and changelog, README-linked guides, local links and commit-pinned source destinations in both archive formats. Record the results against each SHA in the workspace release record.
- [x] 3.4 Verify that the family release record lists all seven `v1.1.0` candidates, archive results and pending remote or production CI checks. Run `openspec validate prepare-next-hull-product-release --strict` from the workspace.

## Follow-up after closure

- Confirm the `hull-ref-15` and historical `hull-ref-12` refs and product tag availability on the published repositories. Publish the reference and integrate the release candidates through the existing GitHub workflow when authorized.
- Confirm that each exact product release commit is reachable from published `main` and its `verify` job passed, including the archive and checksum dry-run. Repeat verification on the final SHA if integration changed it. Then create and push the annotated product tags and verify the resulting release notes, assets, checksums and provenance attestations.
- Complete the outstanding native Linux and WSL reference and wrapper checks from the `hull-ref-15` adoption record.
