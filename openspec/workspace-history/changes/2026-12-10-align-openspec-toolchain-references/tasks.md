# Tasks

## 1. Wrapper guidance and specifications

- [x] 1.1 In `hull-cobalt`, reconcile `openspec/specs/runtime-image/spec.md` and `docs/antigravity.md` with the adopted image. Check that the update procedure names the recorded `agy` inputs, uses the existing maintenance flow and agrees with the image-pin checks for bundled tools. Validate `runtime-image` with OpenSpec.
- [x] 1.2 In `hull-slate`, reconcile the common tool inventory, update inputs and HTTPS build scenario in `openspec/specs/runtime-image/spec.md` with the OpenCode Containerfile and image-pin tests. Check that the image inventory and both build scenarios agree, then validate `runtime-image` with OpenSpec.
- [x] 1.3 In `hull-amber`, update `docs/setup.md` and the accessibility and read-only scenarios in `openspec/specs/persistent-state/spec.md`. Check the Linux and desktop paths and the behavior of shared, isolated and read-only state against the launcher and toolchain guide. Validate `persistent-state` with OpenSpec.

## 2. Family verification

- [x] 2.1 Review tracked current documentation, templates, help, image recipes and active specifications across all seven repositories for `open[ _-]?spec|opsx` case-insensitively. Compare remaining product claims with the recipes and profiles. Check that the optional kit, migration history, project workflow and regression assertions still read correctly. Use `hull-core/tools/render_docs.py --check` for the reference and six wrappers against their adopted tag.
- [x] 2.2 Verify the workspace delta with `openspec validate align-openspec-toolchain-references --strict`. Run `git diff --check` in the affected repositories and review the diff for current guide/spec corrections. Confirm that deployment inputs, version metadata and the adopted reference pins match the starting revisions.

## Queued changes

2. **`fix-release-archive-documentation`**. Package the wrapper guides linked by the README and resolve references to repository-only documents. Verify link targets in both archive formats and extend the packaging dry-run to detect broken local links.
3. **`fix-netlog-follow-session-tail`**. Deliver the final records from the same session when its traffic log moves to retention between polls. Capture the shutdown race in a regression test that checks for missing or duplicate records.
4. **`prepare-next-hull-product-release`**. Decide the product version against the documented `v1.0.0` compatibility contract, including the bundled CLI and state migration. Decide how to handle Opal's first release, update per-product changelogs and version files, and verify tag metadata and release packaging.
