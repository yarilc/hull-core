# Tasks

Scratch for this change goes under
`.scratch/polish-align-wrapper-specs-followups/` in the workspace root
(below, `<scratch>`), with `scripts/`, `logs/` and one private (`0700`)
directory per run. Tests that need native storage use
`/hull-scratch/polish-align-wrapper-specs-followups/` (below,
`<native>`). Both are removed once their results are in the records.

The Runner changes only the files these tasks name. In the planning
artifacts it only checks boxes in `tasks.md`: it does not edit `proposal.md`
or `design.md`. It does not archive, merge into any `main`, update the shared
memory, delete branches or push. Those steps are listed under "Workflow
follow-up" for the Coordinator.

The branch privacy check below is
`python3 -I .github/scripts/privacy.py check --ref <ref>`, run from the
repository root with `<ref>` set to
`refs/heads/polish-align-wrapper-specs-followups`. Every commit ends with the
co-author trailer.

## 1. Preparation

- [x] 1.1 Check the starting state, then create the branches (design D8):
  - `hull-core` is on `main` at `8b04148`, and `git status --short` lists
    only `openspec/changes/polish-align-wrapper-specs-followups/`;
  - `hull-cobalt` `d7e80ab`, `hull-jade` `27292a0` and `hull-slate`
    `229fe14` are clean on `main`;
  - `hull-amber` `a10c33b`, `hull-opal` `d11c68e` and `hull-quartz`
    `29ef2c3` are clean on `main`.

  If any `main` differs, stop and report it. Otherwise create the branch
  `polish-align-wrapper-specs-followups` from `main` in `hull-core`,
  `hull-cobalt`, `hull-jade` and `hull-slate`. Create `<scratch>` and
  `<native>` with their subdirectories, with mode `0700`.

  Verify that `git branch --show-current` prints the new branch in the four
  repositories and `main` in the other three.
- [x] 1.2 In `hull-core`, commit the planning artifacts as "Propose
  polish-align-wrapper-specs-followups".

  Verify that `git show --stat --format= HEAD` lists only `.openspec.yaml`,
  `proposal.md`, `design.md` and `tasks.md` of the change, and that
  `git status --short` is empty.
- [x] 1.3 Read the Coordinator's decision on the `--wrapper` runner mode
  (design D7) in the assignment. If it names an unrestricted session, check
  that the session reaches the network before group 5. If it names none,
  plan to record the mode as unavailable.

  Verify that the decision and the session's network state are noted in
  `<scratch>/logs/wrapper-mode.log`.

## 2. Security guide

- [x] 2.1 In `docs/templates/security.md.tmpl`, replace the tool paragraph of
  "Included Tools & Image Pinning" with the text of design D1, on one source
  line. Then run `python3 -I tools/render_docs.py` to re-render `hull-core`'s
  documents.

  Verify:
  - `git diff --name-only` lists only the template and `docs/security.md`;
  - `git diff -- docs/security.md` changes only that paragraph;
  - `python3 -I tools/render_docs.py --check` passes;
  - `git grep -n "no npm package" -- docs/templates docs/security.md` prints
    nothing.
- [x] 2.2 In `tests/test_render_docs.py`, add
  `test_security_tool_sentence_holds_for_every_image` to the reference-only
  tests, with the three checks of design D2 and one subtest per checkout.
  Add no import that the module lacks, other than from the standard library.

  Verify, with `TMPDIR` and a new `0700` `HULL_TEST_TMPDIR` under
  `<scratch>`:
  - `python3 -B -m unittest -v tests.test_render_docs` passes, and the log
    in `<scratch>/logs/render-docs.log` shows seven subtests of the new case:
    `hull-core` and the six wrappers;
  - with the siblings hidden, in a disposable clone of the branch at
    `<scratch>/alone/hull-core` with no checkout beside it, the case runs
    only the `hull-core` subtest and passes.
- [x] 2.3 Run mutations 1 to 4 of design D7 in a disposable clone of the
  branch with the edits of 2.1 and 2.2, at `<scratch>/mutation/hull-core`,
  with symbolic links beside it to the six wrapper checkouts. Apply each
  mutation alone, run
  `python3 -B -m unittest tests.test_render_docs` with the environment of
  2.2, and reset the clone before the next one.

  Verify in `<scratch>/logs/mutations-docs.log` that each mutation fails
  the new case as design D7 states, and that the clone passes again after
  each reset. If Git in a clone on `virtiofs` reports a missing
  configuration, list `<clone>/.git` and run it again (shared memory, "Git
  clone on `virtiofs`").
- [x] 2.4 In `CHANGELOG.md`, add the entry of design D8 under
  `[Unreleased]` `### Fixed`, after the existing entries. Commit the
  template, `docs/security.md`, `tests/test_render_docs.py` and
  `CHANGELOG.md` as "Make the security guide's tool list true for every
  image".

  Verify that `git show --stat --format= HEAD` lists only those four files,
  that `git diff --check HEAD~1 HEAD` passes, and that
  `git status --short` is empty.

## 3. Ownership label test

- [x] 3.1 In `tests/fake_podman.py`, add `FAKE_NAME_LABELS` as design D6
  states. Parse it with string methods only, because the fake imports only
  `os`, `sys` and `time` at start. Read the key from the format argument
  `{{index .Config.Labels "<key>"}}`. Place the branch after the
  `FAKE_RELEASED=inspect` check of the generic `inspect` branch. Document
  the setting where the other collision settings are documented.

  Verify that `git diff` adds only the new branch and its comment, and
  that `python3 -B tools/parallel_tests.py -k LauncherCreation
  test_launcher`, with the environment of 3.2, still passes before 3.2.
  Log: `<scratch>/logs/fake-labels.log`.
- [x] 3.2 In `tests/test_launcher.py` `LauncherCreationTests`, add
  `test_container_under_a_pre_rename_prefix_is_left_untouched` after
  `test_existing_names_and_collision_retry`, with the two subtests and the
  label assertion of design D6. Use `created_names()`, `calls()` and the
  create call whose `--name` is `my-project-1`.

  Verify, with `TMPDIR` under `<native>` and a new `0700`
  `HULL_TEST_TMPDIR` under `<scratch>`, that
  `python3 -B tools/parallel_tests.py -k LauncherCreation test_launcher`
  passes. Log: `<scratch>/logs/launcher-creation.log`.
- [x] 3.3 Run mutations 5 to 7 of design D7 in the mutation clone of 2.3,
  reset to the branch with the edits of 3.1 and 3.2. Apply each mutation
  alone, run the command of 3.2, and reset the clone before the next one.

  Verify in `<scratch>/logs/mutations-launcher.log` that each mutation
  fails the subtests that design D7 names, and that the clone passes again
  after each reset.
- [x] 3.4 In `docs/launcher-contract.md`, add the new case to the phase 6
  "Covering tests" paragraph, after the released-name cases (design D6).
  Commit `tests/fake_podman.py`, `tests/test_launcher.py` and
  `docs/launcher-contract.md` as "Test a container under a pre-rename
  prefix".

  Verify that `git show --stat --format= HEAD` lists only those three files,
  that `git diff --check HEAD~1 HEAD` and `python3 -I tools/legacy-names.py`
  pass, and that `git status --short` is empty.

## 4. Wrapper spec wording

- [x] 4.1 In `hull-cobalt` and `hull-jade`, on their branches, change only
  the title line of `openspec/specs/container-session/spec.md` line 9 to the
  title of design D3. Commit the file alone as "Name the agent flag in the
  YOLO requirement title".

  Verify in each:
  - `git diff <base> HEAD` changes one line;
  - `openspec validate --specs` passes 24 specs in `hull-cobalt` and 23 in
    `hull-jade`;
  - `openspec validate container-session --type spec --strict` passes;
  - `git grep -n "Case-insensitive YOLO environment values" -- openspec`
    prints nothing.
- [x] 4.2 In `hull-slate`, on its branch, change only lines 29 and 114 of
  `openspec/specs/container-session/spec.md` as design D4 states. Commit the
  file alone as "Remove delegation remnants from container-session".

  Verify:
  - `git diff <base> HEAD` changes those two lines;
  - `openspec validate --specs` passes 23 specs;
  - `openspec validate container-session --type spec --strict` reports only
    the `requirements[0]` warning of design Context;
  - `grep -n -i "service socket\|delegation"
    openspec/specs/container-session/spec.md` prints nothing.
- [x] 4.3 Prepare one script per wrapper,
  `<scratch>/scripts/units-<wrapper>.sh`. Each script:
  - sets the working directory to the wrapper's checkout;
  - sets a `PATH` without `/usr/local/bin`;
  - sets `TMPDIR` and `HULL_TEST_TMPDIR` to new `0700` directories under
    `<scratch>/u-<wrapper>/`;
  - runs `python3 -B -m unittest -v tests.test_alignment` under
    `timeout 590`;
  - writes one log, `<scratch>/logs/units-<wrapper>.log`.

  The three scripts may run in parallel, through subagents on a cheaper,
  faster model, each given only its own script. Check every report against
  its log.

  Verify in each log that the module passes. If a case fails, run the same
  command on the base commit in a `git worktree` under `<scratch>`. Record a
  failure that both commits share as caused by the session. Fix a failure
  that only the branch has.
- [x] 4.4 In each of the three wrappers, add the record of design D8 at the
  top of `docs/validation.md`, with the date of the run, naming the commit
  of 4.1 or 4.2 and the results of 4.1 to 4.3. Commit `docs/validation.md`
  alone as "Record the polish-align-wrapper-specs-followups change".

  Verify in each:
  - `git diff --name-only <base> HEAD` lists only
    `openspec/specs/container-session/spec.md` and `docs/validation.md`;
  - `git diff --check <base> HEAD` and
    `python3 -I ../hull-core/tools/legacy-names.py .` pass;
  - the new record has blank lines around its headings, lists and tables;
  - the branch privacy check passes;
  - `git status --short` is empty.

## 5. `hull-core` integration and record

- [x] 5.1 In `hull-core`, run `python3 -I tools/select-tests.py main` and
  save its output and `map sha256` in `<scratch>/logs/select.log`.

  Verify that it prints the modules, the `--wrapper` mode, the checks and
  the three Python 3.9 files of design Context. Run every item it prints in
  5.2 to 5.4. If it prints more, run that too, and note why in the record.
- [x] 5.2 Prepare one script per group, each with its own log under
  `<scratch>/logs/`, a `PATH` without `/usr/local/bin`, `timeout 590` and a
  new `0700` `HULL_TEST_TMPDIR` under `<scratch>`. Each script runs
  `python3 -B tools/parallel_tests.py` with its modules:
  - `test_launcher` alone, with `TMPDIR` under `<native>`;
  - `test_wrapper`, with `TMPDIR` under `<native>`;
  - `test_render_docs` and `test_alignment`, with `TMPDIR` under
    `<scratch>`;
  - `test_macos_launcher`, `test_propagate`, `test_release_packaging`,
    `test_setup`, `test_update_check` and `test_verify_published_release`,
    with `TMPDIR` under `<native>`.

  The scripts may run in parallel, through subagents on a cheaper, faster
  model, each given only its own script. Check every report against its log.

  Verify in each log that every module passes. If a case fails, run the
  same script on `main` (`8b04148`) in a `git worktree` under `<native>`.
  Record a failure that both commits share as caused by the session, with
  both results. Fix a failure that only the branch has.
- [x] 5.3 Run the `--wrapper` mode as 1.3 decided:
  - in an unrestricted session, build `localhost/hull-core:latest` as
    "Runner modes" in the shared memory's `session-environment.md`
    describes, then run `bash tests/run-runtime.sh --wrapper`, with no other
    container running, and log it in `<scratch>/logs/wrapper-mode.log`;
  - otherwise, record the mode as unavailable in the session, with the
    reason of design D7.

  Verify that the log shows the result, or that the reason is noted.
- [x] 5.4 Run the other checks of design D7:
  - compile `tests/fake_podman.py`, `tests/test_launcher.py` and
    `tests/test_render_docs.py` in memory with
    `compile(source, path, 'exec')`, with the host `python3 -I` and in the
    cached Rocky Linux 9 image `459155a169a0` (Python 3.9), with
    `podman run --rm --network=none --read-only` and each file mounted
    read-only at its host absolute path. No other container runs at that
    time. If the image is absent, record the Python 3.9 compilation as
    unavailable with that reason;
  - `python3 -I tools/render_docs.py --check`,
    `python3 -I tools/legacy-names.py` and `git diff --check main HEAD`;
  - `openspec validate polish-align-wrapper-specs-followups --strict`;
  - the six dry runs of design D5, with the logs in `<scratch>/logs/`.

  Verify that both compilations print `COMPILE_OK 3` and exit 0, that every
  check passes, and that the dry runs print the `requirement work` and
  `rendered docs` lines that design D5 states.
- [x] 5.5 Add the record of design D8 at the top of `docs/validation.md`,
  and the pointer line in "Change `align-wrapper-specs` (2026-12-23)",
  section "Archive (2026-12-24)". Take every result from the logs of groups
  2 to 5. Check the boxes of groups 1 to 5.5 in `tasks.md`. Commit
  `docs/validation.md` and `tasks.md` as "Record the
  polish-align-wrapper-specs-followups change".

  Verify:
  - the record names the commits of 2.4, 3.4, 4.1, 4.2 and 4.4, the
    selector output and `map sha256`, the seven mutations, and every
    unavailable check with its reason;
  - `python3 -I tools/render_docs.py --check` and `git diff --check main
    HEAD` still pass;
  - `git status --short` is empty.
- [ ] 5.6 Check the contents of `<scratch>` and `<native>`: every result
  that a record cites must be in that record. Then remove any
  `git worktree` and clone of this change, and both directories.

  Verify that neither directory exists and that `git worktree list` shows
  only the main checkout in `hull-core` and the three wrappers.
- [ ] 5.7 Check the boxes of 5.6 and 5.7 in `tasks.md`, and commit it alone
  as "Check off polish-align-wrapper-specs-followups tasks".

  Then run the branch privacy check in `hull-core` and the three wrappers.
  Verify that:
  - all four checks pass;
  - `git status --short` is empty in the seven repositories;
  - `hull-amber`, `hull-opal` and `hull-quartz` are still on `main` at the
    commits of 1.1.

  Then stop and report to the Coordinator.

## Workflow follow-up

- The Coordinator verifies the change with `openspec-verify-change`.
- Merge `polish-align-wrapper-specs-followups` into the local `main` of
  `hull-cobalt`, `hull-jade`, `hull-slate` and `hull-core`, with `--no-ff`
  and "Merge polish-align-wrapper-specs-followups". Then run
  `privacy.py check --ref refs/heads/main` in each.
- Archive the change in `hull-core`. It declares `skip_specs: true`, so no
  main spec changes. Merge the archive branch into `main` with `--no-ff`.
- Update the shared memory in `hull-core`. Record the local merges in
  `status.md`. In `open-items.md`, note that the next `hull-ref-23` adoption
  renders the new security guide in every wrapper, and add the out-of-scope
  items of the proposal as candidates. Update the `Updated:` lines and the
  index in the memory `README.md`.
- Delete the merged branches on request, with `git branch -d`.
- Push only when the user asks.

## Follow-up after closure

- At each wrapper's `hull-ref-23` adoption, its checklist re-renders
  `docs/security.md`. The adoption record states that the tool paragraph
  matches the reference text, and the wrapper's `CHANGELOG.md` gets its own
  entry for the corrected guide.
- If the `--wrapper` mode was unavailable in the session, it runs in full on
  WSL and on the macOS Podman Machine at the next product release, as
  `docs/release-cycles.md` describes. Record its result in the `hull-core`
  record.
- After the user pushes, check hosted CI in `hull-core` and the three
  wrappers. The new `test_render_docs` case runs there with the reference
  subtest only.
