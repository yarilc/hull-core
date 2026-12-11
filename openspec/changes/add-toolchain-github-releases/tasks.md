# Tasks

## 2. Shared kit files in hull-core

- [x] 2.1 Add `toolchain-kit/.github/scripts/package_kit.py` (payload, `release.json`, deterministic tar and zip, `SHA256SUMS`, link checks, `--check-version`, `--check-tag`, `--extract-notes`, `--check-smoke`). Verify with new fixture tests in `tests/test_kit_packaging.py` on temporary Git repositories: determinism, exclusions, `include`, executable bits, CRLF refusal, broken links, and smoke records (valid; wrong version; one architecture missing; a required test missing or failed; a non-record file changed after the candidate; a candidate that is not an ancestor).
- [x] 2.2 Add `toolchain-kit/.github/workflows/ci.yml` with the `verify` job (SHA-pinned actions, runner detection, ShellCheck, PSScriptAnalyzer, pwsh tests, packaging dry-run, informational `--check-smoke` report). Verify with `actionlint` in podman and a test that every `uses:` is pinned to a 40-character SHA.
- [x] 2.3 Add `toolchain-kit/.github/workflows/release.yml`: tag check, CI call, a blocking `--check-smoke`, package, attest, `gh release create`. Verify with `actionlint` and the pin test.
- [x] 2.4 Add a "Toolchain kits" section to `docs/propagation.md` (kit-ref-N procedure and release checklist), and run hull-core's unit tests and `tools/render_docs.py --check`.
- [ ] 2.5 Commit in hull-core and create the annotated local tag `kit-ref-1`. Verify with `git cat-file -t kit-ref-1` returning `tag`.

## 3. Adopt in the ten kits

- [ ] 3.1 For each kit, copy `toolchain-kit/.github/` and add `tests/test_reference_copy.py` pinned to `kit-ref-1`. Verify that the test passes and fails on a tampered copy.
- [ ] 3.2 Add `release.json` per kit: required offline smoke tests (systemd smoke for al2023 and rocky9, no mirror tests) and any `include`/`exclude`, such as docgen `image/` and `Makefile`, or openspec `bundle/` and `docs/`. Verify with a packaging dry-run per kit. Each archive must contain every file the README build steps use, and two runs must give the same `SHA256SUMS`.
- [ ] 3.3 Update each README with a "Releases" section (download, `sha256sum -c`, `gh attestation verify`, the operator smoke procedure with `release-smoke.json`, and manual mirror smoke), and note the release workflow in the `[1.0.0]` CHANGELOG section. Verify with `tests/test_release.py` and the packaging dry-run.
- [ ] 3.4 Run every kit's full local suite (unit tests, ShellCheck, PSScriptAnalyzer, pwsh tests) with parallel Haiku sub-agents. All green, with pre-existing host-only failures listed in the commit message.
- [ ] 3.5 Commit each kit on `main` locally.

## 4. Operator smoke confirmation

- [ ] 4.1 The operator runs each kit's required offline smoke tests in Hull sessions on x86_64 and aarch64, including systemd on al2023 and rocky9, and fills in `release-smoke.json`. The implementer prepares the files and procedure; only the operator supplies results. Verify with `package_kit.py --check-smoke v1.0.0` passing locally in each kit.
- [ ] 4.2 Commit only `release-smoke.json` in each kit. Verify that `git diff --name-only <candidate> HEAD` lists only that file.

## 5. Publish (each step needs explicit user approval)

- [ ] 5.1 Push hull-core `main` and `kit-ref-1`, then the ten kit `main` branches. Verify with `git ls-remote` that every remote `main` equals the local SHA.
- [ ] 5.2 Confirm that the kit CI `verify` run passed on each published `main` SHA (Actions API). Fix and repeat until all ten are green.
- [ ] 5.3 Set branch rules requiring `verify` on all ten kit `main` branches. Verify through the API or the user.
- [ ] 5.4 Push annotated `v1.0.0` tags one kit at a time. For each one, check that the release run passed, including `--check-smoke`, and that the Release exists. Keep a kit pending if its smoke record is incomplete.
- [ ] 5.5 For each published release, download the assets, run `sha256sum -c`, compare the `.tar.gz` and `.zip` trees, compare the notes with `--extract-notes 1.0.0`, and verify the attestations with repository, tag, workflow, trigger and commit constraints. Record the results in this change's `release-record.md`.

## Workflow follow-up

- After archive, replace the TBD Purpose in `openspec/specs/toolchain-releases/spec.md` with a real one.
- Reinstall the released kits into `/toolchains` from the published archives.
