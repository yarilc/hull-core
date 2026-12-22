# Tasks

Session scratch goes under `.scratch/fix-hull-ref-20-adoption-defects/` in the workspace root, with one directory and one log per subagent or runner run. Runner modes run one at a time, with at most two containers at once. Host unit checks run in parallel Claude Haiku subagents, each with a prepared script. Every report is checked against its log.

## 1. Shared setup fix in `hull-core`

- [x] 1.1 On a branch `fix-hull-ref-20-adoption-defects` from `main` `1eb7b33`, add the D1 case to `tests/test_setup.py`: `questionnaire_output()` with `setup.PROFILE.shared_dirs` patched to `()` and to two directories, asserting the exact state explanation each time. Verify that `python3 -B tools/parallel_tests.py -k <new case> test_setup` fails on the current line, and shows the comma-separated characters.
- [x] 1.2 In `setup/setup.py`, change the fallback to `('no other',)`. Add a `### Fixed` entry under `## [Unreleased]` in `CHANGELOG.md`, after `### Changed`, for the state explanation of profiles without shared directories. Verify that the new case passes, and that `grep -rn "('no other')" setup/` finds nothing.
- [x] 1.3 Run `python3 -I tools/select-tests.py` for the branch's changes, and run everything it prints, unit modules through `tools/parallel_tests.py`. Keep the output and its `map sha256` for the record. Commit without the change directory.

  Verify:
  - every printed check passes, or is kept for the record as unavailable in the session, with its reason;
  - `git diff --check` and `python3 -I tools/legacy-names.py .` exit 0;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/fix-hull-ref-20-adoption-defects` passes.

## 2. `hull-opal` runtime tests

- [x] 2.1 At `main` `826193d`, build `localhost/hull-opal:latest` by the method of the adoption record (`podman build --format docker` with the launcher's `build-inputs-hash` label), and prepare a scratch copy of `tests/run-runtime.sh` for the session engine. In a container from that image with no network and an empty home, run `acli --version`, `acli rovodev --version` and `acli rovodev --help`, and keep their exit status and first output line. Then run the default mode, `--network` and `--setup-runtime -k test_unrestricted_fresh_setup_and_shell` at `main` as the baseline.

  Verify:
  - `acli rovodev --version` stops at the login gate (design D2);
  - the baseline failures match those of "Adoption of `hull-ref-20`";
  - the `--help` result decides the D2 fallback for the `--help` call.
- [x] 2.2 On a branch `fix-hull-ref-20-adoption-defects` from `main`, apply D3 to `tests/test_runtime.py` and `tests/test_network_runtime.py`, and D4 to `test_owned_cleanup_leaves_no_session`. Verify that both modules compile, and that a default-mode run with the same image no longer stops at `statfs /hull-home/.rovodev`, and passes the cleanup case.
- [x] 2.3 Apply D2 to `tests/test_runtime.py`, `tests/test_setup_runtime.py` and `tests/test_network_runtime.py`, with the gate text defined once per module. Add the D6 sentence to `docs/rovo-dev.md` ("Command dispatch and state") and a `### Changed` entry under `## [Unreleased]` in `CHANGELOG.md`. Commit with the co-author trailer.

  Verify, with the image of 2.1:
  - the default mode passes its 8 `RuntimeTests` cases;
  - `--network` passes its 2 cases;
  - `--setup-runtime -k test_unrestricted_fresh_setup_and_shell` passes;
  - the provider `--version` edit compiles. Its case needs three containers, so it is kept for the record as unavailable in the session.
- [x] 2.4 Run the branch checks through Haiku subagents. Verify that each passes:
  - `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile`;
  - `python3 -I ../hull-core/tools/legacy-names.py .` and `git diff --check`;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/fix-hull-ref-20-adoption-defects`;
  - the CI-equivalent packaging dry-run at the fix commit (`--source-repository yarilc/hull-opal`, `--source-revision <commit>`, `sha256sum -c SHA256SUMS`, `--verify-archives`).
- [x] 2.5 In `docs/validation.md`, add "Change: fix-hull-ref-20-adoption-defects (<date>)":
  - the session and the image IDs;
  - the gate probe;
  - each case's result at `main` and at the branch;
  - the checks unavailable in the session, with their reasons;
  - the pending follow-up.

  In "Adoption of `hull-ref-20`", point the pending follow-up line for the fix to the new record. Merge into `main` with `--no-ff`. Verify that the working tree is clean and `privacy.py check --ref refs/heads/main` passes.

## 3. `hull-quartz` runtime tests

- [x] 3.1 At `main` `f3adae1`, build `localhost/hull-quartz:latest` by the method of its adoption record, and prepare a scratch runner copy that binds the session engine's Unix socket. Run as the baseline:
  - `--setup-runtime -k test_unrestricted_fresh_setup_and_shell -k test_wrapper_built_runtime_passes_the_staleness_check`;
  - the default mode `-k test_build_context_excludes_sensitive_and_unknown_inputs`.

  Verify that the three cases fail as "Adoption of `hull-ref-20`" records: the sign-in prompt times out, and the relay pipeline fails.
- [x] 3.2 On a branch `fix-hull-ref-20-adoption-defects` from `main`, apply D5 to `tests/test_setup_runtime.py` and `tests/test_runtime.py`, keeping the relay group inside the `&&` chain. Commit with the co-author trailer.

  Verify, with the same image:
  - the three cases of 3.1 pass;
  - the build context case still fails when `relay.py` is missing from the context, a mutation run once and then reverted.
- [x] 3.3 Run the 2.4 branch checks for `hull-quartz`, with `--source-repository yarilc/hull-quartz`, and verify that each passes.
- [x] 3.4 Add the `hull-quartz` record of the same form as 2.5, and point its pending follow-up line in "Adoption of `hull-ref-20`" to it. Merge into `main` with `--no-ff`. Verify that the working tree is clean and `privacy.py check --ref refs/heads/main` passes.

## 4. Records in `hull-core`

- [x] 4.1 In `docs/validation.md`, on the branch of group 1, add "Change `fix-hull-ref-20-adoption-defects` (<date>)":
  - the defect, the fix and the new case, with its result before and after the fix;
  - the selector output with its `map sha256`, and the results;
  - the products that print the wrong text until they adopt the next tag;
  - pointers to the two wrapper records and their merge commits;
  - the checks unavailable in the session;
  - the pending follow-up.

  In "Release `hull-ref-20`", point the sentence on the setup defect to the new record. Verify that `git diff --check`, `legacy-names.py` and `privacy.py staged` pass.
- [x] 4.2 Update the shared memory on the same branch:
  - `open-items.md`: remove the "`hull-ref-20` adoption defects" item, and add the setup fix to the list of the next `hull-ref-*`;
  - `status.md`: the wrapper line that cites the adoption defects;
  - `README.md`: the `Updated:` lines of the index.

  Merge the branch into `main` with `--no-ff`. Verify that each entry names its record, and that `privacy.py check --ref refs/heads/main` passes.
- [x] 4.3 Check the contents of `.scratch/fix-hull-ref-20-adoption-defects/`, then remove it. Remove the test images that this change built, unless the record says why they stay. Verify that:
  - the directory no longer exists;
  - `git worktree list` shows only the main checkout in the three repositories;
  - `git status` is clean in each of them.

## Workflow follow-up

- Archive `fix-hull-ref-20-adoption-defects`, syncing `container-setup`, on a branch merged into `main` with `--no-ff`, when the user asks.
- Delete the merged branches on request, with `git branch -d`.

## Follow-up after closure

- The user pushes `main` of `hull-core`, `hull-opal` and `hull-quartz`. Then check hosted CI on each exact commit.
- The next `hull-ref-*` carries the `setup/setup.py` fix and its test to the six wrappers. The adoption checklist and the setup output show the corrected sentence in `hull-amber`, `hull-cobalt`, `hull-jade` and `hull-quartz`.
- On WSL or the native Linux host, the host runs in the "Product release v1.2.0 follow-up" of the shared memory cover the cases that need more than two containers. That includes the provider setup case of `hull-opal` with its new gate check.
