# Tasks

Session scratch goes under `.scratch/add-update-check-tool/` in the workspace
root, with one directory and one log per subagent run. A run that needs
native storage uses a new `0700` directory under
`/hull-scratch/add-update-check-tool/`. Unit checks run in parallel Claude
Haiku subagents. Each runs from a prepared script that:
- sets the working directory, a `PATH` without `/usr/local/bin` and its own
  `HULL_TEST_TMPDIR`;
- runs under `timeout 590`.

At most two containers run at once. Every report is checked against its
log. No file of the 16 sibling checkouts changes: the tool only reads them.

## 1. Inventory command

- [x] 1.1 Create the branch `add-update-check-tool` from `hull-core` `main` (`370a822` when planned; record the actual commit). Its only uncommitted files must be this change's planning artifacts, and its first commit adds them. Write the inventory cases of `tests/test_update_check.py` (design D10). Each case builds a fixture workspace of Git repositories under `test_setting('TEST_TMPDIR')`, with a synthetic inventory. It runs `python3 -I tools/update-check.py inventory --workspace <fixture> --inventory <file>` as a subprocess. Cover each scenario of these requirements of the `upstream-update-check` spec:
  - "One inventory of pinned inputs": seven locations with one owner; the index, `amd64` and `arm64` forms of one input; a kit copy of a `toolchain-kit` workflow;
  - "Support windows are declared": a dated entry with a page, and an undated entry with a reason; an entry with neither is refused with exit 2;
  - "Current pins are read offline": the printed inputs, groups, pins and locations; `--group products` with the kit checkouts absent;
  - "The inventory covers the repositories": a new digest in a test file (repository, file and line printed, exit 1), a stale location (exit 1), a skipped `docs/validation.md`, and an untracked file that is never a gap;
  - "Copies that differ are reported": a wrapper copy with an older pin, listed with both pins, and no failure of the coverage;
  - "Runs can be narrowed": `--repo`, `--group` and `--input`, alone and together; an unknown name exits 2;
  - the exits with code 2 of design D8: an unreadable inventory, a missing checkout that the scope needs, a pattern that matches twice, and Git missing from `PATH`.

  Verify that the module fails before the tool exists. Run it with `HULL_TEST_TMPDIR` set to a new `0700` directory under the scratch directory.
- [x] 1.2 Write `tools/update-check.py`, with the inventory part only, following design D1, D2, D6 and D8:
  - Python 3.9-compatible, standard library only;
  - a docstring with the usage, the scopes and the exit codes;
  - the inventory schema checked before any checkout is read;
  - `git ls-files -z` for the scan.

  Verify that `python3 -B tools/parallel_tests.py test_update_check` passes the cases of 1.1.

## 2. The family inventory

- [ ] 2.1 Write `tools/update-inputs.json` for the 17 checkouts, as design D1 and D2 describe. Include every input that the records "Family update check for product release v1.2.0 (2026-12-20)" and "Kit update check (2026-12-21)" list. Add each input that the scan finds beyond them, such as PowerShell 7.6.11 in `tools/powershell.sh`. Give each input its sources, line or channel, notes URLs and `table`. Give each skip its reason. Verify:
  - `python3 -I tools/update-check.py inventory`, run from `hull-core` on the workspace, exits 0. Its output is saved under the scratch directory;
  - a list compared by hand shows every input of the two records in the inventory, and the record of task 5.3 names the inputs added beyond them;
  - `git status --porcelain` is empty in the 16 sibling checkouts.
- [ ] 2.2 Fill each input's `support` entry from its vendor's lifecycle page, with `end`, `page` and `read`. Use `end: null` with a reason only for a line that has no dated end. Read the pages with direct network access. If the session has none, stop and ask the user to enable unrestricted access for the session. Verify that every dated entry names a vendor page, not an aggregator, and that `inventory` still exits 0.
- [ ] 2.3 Add the guard cases of design D10 to `tests/test_update_check.py`. They cover the real inventory's schema, its repository lists against `setup/family-paths.json` and `KITS` of `tools/parity.py`, a `pin` group in every pattern, and the coverage of this checkout with `--repo hull-core`. Verify:
  - `python3 -B tools/parallel_tests.py test_update_check` passes;
  - with a temporary digest line added to a scratch copy of `tests/test_runtime.py` in a disposable worktree under the scratch directory, the coverage case fails and names the file and the line. The worktree is then removed.

## 3. Check command

- [ ] 3.1 Write the check cases of `tests/test_update_check.py`. Each case loads the module with `importlib`, calls its entry point with `--now` and a fake transport, and reads synthetic answers from `tests/fixtures/update-check/`. The fake fails the case on any URL it does not know. The fixtures hold no copied registry metadata, no names and no email addresses. Cover:
  - every source kind of design D3, with one answer each, and a GitHub release list paged until the pin;
  - each scenario of these requirements: "The check queries each source", "Mechanical conditions are applied", "Signals for the review are marked", "The tool never admits", "Support windows are reported", "The draft follows the record format", "Failed queries are never guessed" and "Requests carry no personal data";
  - the "Gap found by a check" scenario;
  - the version schemes `semver`, `date` and `final_suffix`, a version line of image tags, a burst, a manifest rollback, an `http-download` whose `latest` differs, and a lock input with sub-rows;
  - the four "Decision" texts of design D5;
  - an unchanged fixture workspace after every case (hashes of all files compared before and after).

  Verify that the new cases fail before 3.2.
- [ ] 3.2 Add the request layer of design D7:
  - the transport interface;
  - the per-run cache;
  - the host list and the redirect handler that checks every hop;
  - the 30-second timeout and the 128 MiB limit;
  - the generic user agent;
  - `GITHUB_TOKEN` only for `api.github.com`, dropped on redirects.

  Verify that the request, privacy and failed-query cases pass.
- [ ] 3.3 Add the source adapters and the merge of observations (design D3). Verify that the per-source cases pass, and that the later time counts with both times kept.
- [ ] 3.4 Add the conditions and the signals of design D4. Verify that the condition, signal, decision and support-window cases pass.
- [ ] 3.5 Add the Markdown draft and the JSON of design D5, and run the coverage scan before the queries. Verify that the draft and JSON cases pass, and that `python3 -B tools/parallel_tests.py test_update_check` passes as a whole.

## 4. Test selection and guidance

- [ ] 4.1 In `tools/test-areas.json`, add an `update-check` area. It maps `tools/update-check.py`, `tools/update-inputs.json` and `tests/fixtures/update-check/` to the `test_update_check` unit. Add `test_update_check` to each area whose paths hold a `hull-core` location of the inventory, so that a pin edit there runs the coverage guard. Verify:
  - `python3 -B tools/parallel_tests.py test_areas` passes;
  - `python3 -I tools/select-tests.py`, on a scratch edit of `network/Containerfile` reverted afterwards, prints `test_update_check`.
- [ ] 4.2 Update `docs/propagation.md` as design D9 describes. "Running a check" starts every check from the tool's draft and keeps the manual fallback. "Recording a check" adds the inventory SHA-256, the tool's check time and the agent's completion of the review columns. A new paragraph says that a change that adds or moves a pin updates the inventory. In `docs/release-cycles.md`, point product release step 1 and "Pin batches" to the tool. Verify:
  - every offline command in the new text runs as written, with the stated exit codes;
  - `python3 -I tools/render_docs.py --check` passes;
  - `python3 -I tools/legacy-names.py .` passes.

## 5. Verification and record

- [ ] 5.1 If the session has direct network access, run a trial `check --group products` and a trial `check --group kits`, each also with `--json`, and keep the outputs under the scratch directory. Compare their pins, candidates and pending times with the latest records and with the pins on `main`. Fix the tool or the inventory for any wrong answer that the comparison shows, with a test case. Verify that each input is either answered or unavailable with a reason that is not a defect of the tool. Without direct network access, record the trial as unavailable in the session and list it in the follow-up.
- [ ] 5.2 Run `python3 -I tools/select-tests.py main HEAD` and every check it prints. Add a `py_compile` of `tools/update-check.py` and `tests/test_update_check.py` under Python 3.9, in `localhost/al2023-systemd:1.1.0` (Python 3.9.25). Verify that every printed check passes, or is recorded as unavailable in the session with its reason.
- [ ] 5.3 In `docs/validation.md`, add "Change `add-update-check-tool` (<date>)" with these contents:
  - the base commit;
  - the selector output and its `map sha256`;
  - the red and green results of 1.1, 1.2 and 3.1 to 3.5;
  - the `inventory` output summary and the inventory SHA-256;
  - the inputs added beyond the earlier records;
  - the results of 2.3 to 5.2;
  - the trial run of 5.1, stated as not an update check that admits nothing, or as unavailable;
  - the checks unavailable in the session;
  - the follow-up below, as pending.

  Update the shared memory: in `open-items.md`, the "Two-cycle process follow-up" names the tool as merged and awaiting the push. Add a `status.md` line, and update both `Updated:` lines and the README index. Verify that `git diff --check`, `python3 -I tools/legacy-names.py .`, `python3 -I .github/scripts/privacy.py staged` and `openspec validate add-update-check-tool --strict` pass.
- [ ] 5.4 Commit the records, then merge the branch into `main` with `--no-ff`, using `Merge add-update-check-tool`. Verify:
  - `python3 -B tools/parallel_tests.py test_update_check test_areas` passes on `main`;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/main` passes;
  - the working tree is clean.
- [ ] 5.5 Check the contents of `.scratch/add-update-check-tool/` and of `/hull-scratch/add-update-check-tool/`, then remove both. Verify that neither directory exists, and that `git worktree list` in `hull-core` shows only the main checkout.

## Workflow follow-up

- Archive `add-update-check-tool`, syncing `upstream-update-check` (new), on a branch merged into `main` with `--no-ff`, when the user asks.
- Delete the merged branches on request, with `git branch -d`.

## Follow-up after closure

- The user pushes `hull-core` `main`. Then check hosted CI on the exact commit, `test_update_check` and `test_areas` included.
- If task 5.1 was unavailable in the session, run the trial `check` for both groups in a session with direct network access, and record the comparison.
- The first real use is the next family update check, for a product release or for the kits, when the user asks for it. Its record starts from the tool's draft.
