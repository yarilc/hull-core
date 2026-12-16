# Tasks

## 1. Confirm the runtime base

- [x] 1.1 Resolve the exact Node.js 22.24.0 digest from the spec delta in Docker Hub. Record the index and its `linux/amd64` and `linux/arm64` child digests, and verify Node.js 22.24.0 in both image configs.

## 2. Update and verify the seven Hulls

- [x] 2.1 Update the root `FROM` pin in Core, Amber, Cobalt, Jade, Opal, Quartz, and Slate. Check that the seven root recipes use the same new digest and that the recipe diff in each repository changes only the `FROM` line. Run `tests.test_image_pins` and `tests.test_alignment` in all seven repositories and `tests.test_reference_copy` in each wrapper to verify the existing `hull-ref-15` copies. Record the results in each `docs/validation.md`.
- [x] 2.2 Verify stale-image rejection, rebuild through `<PREFIX>_MAINTENANCE=1` and `--hull-build`, and run the existing image smoke and applicable restricted-mode qualification checks on capable hosts. Verify the rebuilt runtime reports Node.js 22.24.0. In each validation log, identify the new digest, platform, successful checks, and any commands deferred with their host requirements.
- [x] 2.3 Add the base update to each `1.1.0` changelog entry and retain the approved product version, including Opal's first public release. Verify `--hull-version`, `package_release.py --check-tag v1.1.0`, `package_release.py --extract-notes 1.1.0`, and `git diff --check` in every repository.

## 3. Renew the v1.1.0 release evidence

- [x] 3.1 Record the seven clean candidate SHAs and their adopted reference in this change's `release-record.md`. Link the previous release preparation record and identify the new candidates as the successors to its tested revisions.
- [x] 3.2 Run the existing release packaging dry-run and the `--tag v1.1.0` simulation in each clean candidate checkout with `SOURCE_DATE_EPOCH` derived from the exact commit. Verify `SHA256SUMS`, matching dry-run and simulated assets, metadata and local documentation links across both archive formats. Record the tested SHA, archive results and pending remote checks per repository. Run `openspec validate update-shared-node-22-security-base --strict`.

## Workflow follow-up

- Sync the `shared-runtime-base` delta and archive the completed change.
- Carry the renewed release record into `publish-hull-v1-1-0`. Verify reachability from published `main` and a successful `verify` run, including the archive and checksum dry-run, for each exact candidate before publishing any product tag.
