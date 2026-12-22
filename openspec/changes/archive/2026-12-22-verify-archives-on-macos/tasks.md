# Tasks

Session scratch goes under `.scratch/verify-archives-on-macos/` in the workspace root, with one directory and one log per subagent run. `HULL_TEST_TMPDIR` points at a new directory there. Host unit checks run in parallel Claude Haiku subagents, each with a prepared script. Every report is checked against its log. At most two containers run at once.

## 1. Help rule in the shared packager

- [x] 1.1 On a branch `verify-archives-on-macos` from `hull-core` `main`, add the D3 cases to `tests/test_release_packaging.py` (`ArchiveSelfCheckTests`), calling `packager.verify_archives(directory, platform=...)` with the fixture profile only:
  - the product's own entry with `[[ $(/usr/bin/uname -s) == Darwin ]]` replaced by `true`, asserted to occur once: it passes with `platform='darwin'` and fails with `platform='linux'`;
  - synthetic entries on `darwin`: the paragraph followed by exactly `help/main.txt` passes; other help, no common help, a different first paragraph, extra output, a non-zero exit, and `help/main.txt` with no paragraph each fail with `--hull-help did not print help/main.txt`.

  Verify that the new cases fail against the current packager, and that the existing cases still pass.
- [x] 1.2 In `.github/scripts/package_release.py`, apply D1 and D2: `verify_archives` takes a keyword `platform` defaulting to `sys.platform` and passes it to `verify_product_tree`. On `darwin` the help check splits stdout at its first `\n\n`, requires a first part that starts with `<name> on macOS ` and a remainder equal to `help/main.txt`, and keeps the existing message. Other platforms keep the exact comparison.

  Verify:
  - `python3 -B tools/parallel_tests.py test_release_packaging` passes;
  - `python3 -I -B .github/scripts/package_release.py --help` prints the same text as on `main`;
  - three mutations, each run once and reverted, make the expected case fail: the paragraph accepted on every platform (the `linux` case of the real entry), any first paragraph accepted (the different-paragraph case), the paragraph optional on `darwin` (the no-paragraph case).
- [x] 1.3 Commit the packager and its test with the co-author trailer, without the change directory. Verify that `git diff --check` passes and that `CHANGELOG.md` is unchanged.

## 2. Workaround removal in the verification tool

- [x] 2.1 In `tools/verify-published-release.py`, apply D3: remove `allow_macos_help`, the `platform` argument of `load_packager` and its `darwin` branch, and the docstring sentence on the macOS allowance. In `tests/test_verify_published_release.py`, remove the `self_check` helper and the two macOS tests that group 1 moved.

  Verify:
  - `grep -n "allow_macos_help\|darwin\|on macOS" tools/verify-published-release.py tests/test_verify_published_release.py` finds nothing;
  - `python3 -B tools/parallel_tests.py test_verify_published_release` passes, including `test_failed_self_check`;
  - `python3 -I tools/verify-published-release.py --help` prints the same text as on `main`.
- [x] 2.2 In `docs/propagation.md`:
  - in "Smoke-test the candidate on real hosts", replace "Run it on Linux: …" with the D2 rule: on macOS `--hull-help` must print the macOS paragraph, a blank line, then exactly `help/main.txt`;
  - in "Verify the published release", remove the sentence on the tool's macOS allowance, keeping that the tool runs the same `--verify-archives` self-check.

  Commit both groups' edits with the co-author trailer. Verify that `grep -n "Run it on Linux\|allows the paragraph" docs/propagation.md` finds nothing, and that `python3 -I tools/render_docs.py --check` and `python3 -I tools/legacy-names.py` pass.

## 3. Verification and records

- [x] 3.1 Run `python3 -I tools/select-tests.py` for the branch's changes, and run everything it prints, unit modules through `tools/parallel_tests.py` in Haiku subagents. Expected from the planning trial: `test_alignment`, `test_launcher`, `test_macos_launcher`, `test_release_packaging`, `test_setup`, `test_update_check` and `test_verify_published_release`, the Python 3.9 compile in the Rocky 9 image, `git diff --check`, `render_docs.py --check`, `legacy-names.py` and `openspec validate verify-archives-on-macos --strict`. Keep the output and its `map sha256`.

  Also run the CI-equivalent packaging dry-run at the branch commit (`SOURCE_DATE_EPOCH` from the commit, `--source-repository yarilc/hull-core`, `--source-revision <commit>`, `sha256sum -c SHA256SUMS`, `--verify-archives`). Verify that every check passes, or is kept for the record as unavailable in the session with its reason, and that `python3 -I .github/scripts/privacy.py check --ref refs/heads/verify-archives-on-macos` passes.
- [x] 3.2 In `docs/validation.md`, add "Change `verify-archives-on-macos` (<date>)":
  - the defect, the rule per platform and the moved tests;
  - the selector output with its `map sha256`, the results and the mutation results;
  - the packaging dry-run;
  - the real Mac run, unavailable in the session, and the six wrappers, which keep the old packager until they adopt the next `hull-ref-*`;
  - the pending follow-up.

  In "Published-release check on macOS (2026-12-21)", point the "Packager unchanged" bullet to the new record. Commit. Verify that `git diff --check`, `legacy-names.py` and `privacy.py staged` pass.
- [x] 3.3 Update the shared memory on the same branch:
  - `open-items.md`: replace the "Packager on macOS" bullet of "Product release v1.2.0 follow-up" with the pending inclusion in the next `hull-ref-*` and the Mac run, pointing to the new record;
  - `README.md`: the `Updated:` lines of the file and the index.

  Commit, then merge the branch into `main` with `--no-ff`. Verify that the entry names its record, and that `privacy.py check --ref refs/heads/main` passes.
- [x] 3.4 Check the contents of `.scratch/verify-archives-on-macos/`, then remove it. Verify that the directory no longer exists, that `git worktree list` shows only the main checkout, and that `git status` is clean in `hull-core`.

## Workflow follow-up

- Archive `verify-archives-on-macos`, syncing `github-releases`, on a branch merged into `main` with `--no-ff`, when the user asks.
- Delete the merged branch on request, with `git branch -d`.

## Follow-up after closure

- The user pushes `hull-core` `main`. Then check hosted CI on the exact commit.
- On the Mac, from `hull-core` `main`: the candidate packaging and `--verify-archives` of `docs/propagation.md`, and `python3 -I tools/verify-published-release.py v1.2.0` for the seven products. Both pass with no allowance in the tool. Record the result in the new record.
- The next `hull-ref-*` carries the packager and its shared test to the six wrappers. Tagging it and the adoptions wait for the user's request; each adoption checklist runs `test_release_packaging`.
