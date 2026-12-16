# Tasks

## 1. Reconcile local and published state

- [x] 1.1 Start this change's `release-record.md` from the archived Node.js update record. Verify the clean candidates, `VERSION`, and `package_release.py --check-tag v1.1.0` for Core, Amber, Cobalt, Jade, Opal, Quartz, and Slate. Record the full local candidate SHAs and archive evidence.
- [x] 1.2 Query the live GitHub `main` ref, `v1.1.0` tag and release state for each repository. Confirm access to the relevant Git transport, Actions results, and release assets. Check Opal's public release history. Record which candidates are already reachable, which require integration, and any access, branch-policy, or tag conflicts.
- [x] 1.3 Check the Core `hull-ref-12` and `hull-ref-15` refs and their peeled commits against the design. Verify that every wrapper pins the same `hull-ref-15` commit. If the historical inventory ref is missing, verify the local tag and use the existing propagation procedure before relying on Core CI. Record the observed ref objects and peeled SHAs.

## 2. Integrate and verify the source revisions

- [x] 2.1 Reconcile the Core candidate with GitHub `main` through the repository's existing branch policy. When the verified `hull-ref-15` tag is missing, publish it once its commit is reachable from published Core `main`. Fetch and confirm that the remote tag is annotated and peels to the SHA all six wrappers adopted.
- [x] 2.2 Reconcile Amber, Cobalt, Jade, Opal, Quartz, and Slate with GitHub `main` through their existing branch policies. For each product, fetch `main`, record its live tip, and check the intended candidate's reachability. If an integration changes the proposed candidate SHA, review the resulting tree and repeat the version, release notes, and archive and checksum checks with the new commit's `SOURCE_DATE_EPOCH`. Record the final SHA and its local verification.
- [x] 2.3 In each repository confirm a successful `verify` job on published `main` for the exact final candidate SHA, including the `Release packaging dry-run` and checksum verification step. Record the SHA, run URL and conclusion for each product. Keep any candidate without a passing exact-SHA run pending.

## 3. Publish and verify the seven releases

- [x] 3.1 For every eligible product, recheck reachability and tag availability, validate `v1.1.0` against its final SHA, and push an annotated tag on that SHA. Reuse an existing matching annotated tag and preserve conflicting refs. Fetch the published tag and record its object ID and peeled commit.
- [x] 3.2 Follow each tag-triggered Release workflow through its `verify` and `release` jobs. Confirm the run uses the recorded tag and commit. Record the run and public release URLs and compare the title and notes with the tagged product metadata and `package_release.py --extract-notes 1.1.0` output.
- [x] 3.3 Download the `.tar.gz`, `.zip`, and `SHA256SUMS` assets for each release. Run `sha256sum -c SHA256SUMS`, compare files and contents across the formats, and verify `VERSION`, the runtime base pin, and archive-local links against the tested candidate. Verify the provenance of each asset with repository, signer workflow, source tag and commit constraints. Record the resulting digests and verification outcomes. [GitHub CLI attestation verification](https://cli.github.com/manual/gh_attestation_verify)
- [x] 3.4 Confirm the release record lists seven completed `v1.1.0` releases, including Opal's first public release, with links to the recorded CI and Release runs, tagged SHAs, notes and asset checks. Keep incomplete products pending and document the point from which each can resume. Run `openspec validate publish-hull-v1-1-0 --strict`.
