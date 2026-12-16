# Tasks

## 1. Prepare the reference tag

- [x] 1.1 Record the clean baseline and the `hull-ref-14` pin in all six wrappers. Confirm the Core candidate contains `58b7c82` and `b64eba9`, check local and published refs for the next tag and the historical `hull-ref-12` inventory, and record the selected name and any remote access limitation.
- [x] 1.2 Run the full commands from `python3 -I tools/select-tests.py --tag hull-ref-14` in `hull-core`. Record the map digest, command-level results, the netlog and packaging evidence and any unavailable checks in the new reference entry in `docs/validation.md`. Resolve failures caused by the candidate before tagging.
- [x] 1.3 Update the Core reference parity cell and commit the reference record. Run `python3 -I tools/propagate.py ../<wrapper> hull-ref-14 <candidate-sha>` against all six clean targets. Verify that every plan covers the four shared changes. Create the annotated `hull-ref-N` tag on that exact commit, verify its object type and peeled commit, then repeat the six dry-runs with the tag.

## 2. Adopt and verify each wrapper

For each task, apply its reviewed plan with `tools/propagate.py --apply`. Verify the manifest and copied hashes, run the printed checklist and the checks for any wrapper-owned edits, and record each result and the checklist digest in that wrapper's `docs/validation.md`. Cite the Core evidence for shared checks and record unavailable checks and host follow-up. Check the rendered guides and uses of OpenSpec against the standalone kit migration.

- [x] 2.1 Adopt Amber. Verify the reference-copy, alignment and profile checks and the setup guidance for the standalone OpenSpec kit.
- [x] 2.2 Adopt Cobalt. Point the authentication link in `docs/setup.md` at `antigravity.md#authentication-and-persistent-state` and verify the link and the adoption checklist.
- [x] 2.3 Adopt Jade. Verify the reference-copy, alignment and Codex profile checks and the rendered guides.
- [x] 2.4 Adopt Opal. Correct the links in `docs/rovo-dev.md`, `docs/setup.md`, `docs/network-contract.md` and the mirror navigation identified in the archive preview. Verify the local Rovo Dev spec and pinned Core spec destinations, the mirror heading and the Opal checklist.
- [x] 2.5 Adopt Quartz. Verify the reference-copy, alignment and Pi profile checks and the rendered guides.
- [x] 2.6 Adopt Slate. Correct the setup link to `#desktop-podman-machine-setup` and verify the anchor and the adoption checklist.

## 3. Verify the family adoption

- [x] 3.1 Commit and merge each verified adoption locally. Synchronize and record the seven parity tables while preserving the original tags and outcomes of earlier runtime checks. Verify that all six final manifests pin the same annotated tag and commit, that their shared files match the tag, that all seven parity tables match and that the repositories are on clean `main` branches.
- [x] 3.2 Run `python3 -I -B .github/scripts/package_release.py --output-dir <dir>` with commit-derived `SOURCE_DATE_EPOCH` from clean checkouts of the Core reference and the six final wrapper commits. Verify `SHA256SUMS`, guide contents, local links in both archives and the pinned destinations of repository-only links. Record the exact commits and results in the workspace adoption evidence, confirm product version files and changelogs match the baselines, and run `git diff --check` and `openspec validate adopt-next-hull-reference --strict` in their respective roots.

## Follow-up after closure

- Run the full reference release modes on native Linux and WSL. Run `bash tools/adoption-run.sh ../<wrapper> hull-ref-14 <new-tag>` for each wrapper on its supported host and record the printed manual platform checks.
- Carry the adopted revisions into product release preparation. Verify the GitHub `verify` job and its packaging step for the exact published candidates before pushing product tags.
