# Tasks

Scratch for this change goes under `.scratch/share-common-runtime-tests/`
in the workspace root (below, `<scratch>`), with `scripts/`, `logs/` and one
private (`0700`) directory per run. Tests that need native storage use
`/hull-scratch/share-common-runtime-tests/` (below, `<native>`). Both are
removed once their results are in the record.

The Runner changes only `hull-core`, and only the files these tasks name.
In the planning artifacts it only checks boxes in `tasks.md`: it does not
edit `proposal.md`, `design.md` or the delta spec. It does not archive,
merge into `main`, update the shared memory, delete branches or push. Those
steps are listed under "Workflow follow-up" for the Coordinator. No wrapper
repository is edited: wrapper clones under `<scratch>` are disposable.

The branch privacy check below is
`python3 -I .github/scripts/privacy.py check --ref
refs/heads/share-common-runtime-tests`, run from the `hull-core` root. Every
commit ends with the co-author trailer.

## 1. Preparation

- [x] 1.1 Check the starting state (design Context):
  - `hull-core` is on `main` at `4951b49`, and `git status --short` lists
    only `openspec/changes/share-common-runtime-tests/`;
  - `hull-amber` `a10c33b`, `hull-cobalt` `ae3ae82`, `hull-jade` `857e4a2`,
    `hull-opal` `d11c68e`, `hull-quartz` `29ef2c3` and `hull-slate`
    `d52a0f6` are clean on `main`.

  If any `main` differs, stop and report it. Otherwise create the branch
  `share-common-runtime-tests` from `main` in `hull-core`, and create
  `<scratch>` and `<native>` with their subdirectories, with mode `0700`.

  Verify that `git branch --show-current` prints the new branch in
  `hull-core` and `main` in the six wrappers.
- [x] 1.2 Commit the planning artifacts as "Propose
  share-common-runtime-tests".

  Verify that `git show --stat --format= HEAD` lists only `.openspec.yaml`,
  `proposal.md`, `design.md`, `tasks.md` and
  `specs/reference-propagation/spec.md` of the change, and that
  `git status --short` is empty.

## 2. Comparison of the wrapper cases

- [x] 2.1 Write `<scratch>/scripts/inventory.py`. With `ast`, it lists the
  `RuntimeTests` cases of the seven `tests/test_runtime.py` at the heads of
  1.1, read with `git show <head>:tests/test_runtime.py`. It prints each
  name with its repositories, line and length.

  Verify in `<scratch>/logs/inventory.log` that it lists the 74 names of
  design D5, with the counts per repository of design Context.
- [x] 2.2 Write `<scratch>/scripts/compare.py`. For each `dropped` or
  `split` row of design D5, it prints the wrapper case beside its shared
  case or cases. It replaces the product names first: the wrapper, the
  variable prefix, the label namespace, the configuration variable and the
  configuration home. It then prints a unified diff of the
  `ast.unparse()` text. Run it with the log
  `<scratch>/logs/compare.log`.

  Verify that the log holds one section per row, and write
  `<scratch>/logs/outcomes.md`. It gives each difference an outcome under
  the three rules of design D6, and names the repositories. Every D4 fold
  appears there. A difference that needs a profile value that `Profile`
  does not expose is kept in the wrapper, with that reason.

## 3. Shared module and reference test module

- [x] 3.1 Write `tests/common_runtime_cases.py` with `CommonRuntimeTests`,
  following design D1 to D4:
  - the reads and the harness of D2;
  - the 19 moved cases with the rules of D3;
  - the six new cases;
  - every `folded in` outcome of 2.2.

  It imports `engine_budgets` and `start_crowd` from `engine_runtime_cases`
  and defines neither. It names no agent identifier, and no `HULL_CORE_`
  literal.

  Verify:
  - `git grep -nE "HULL_CORE_|hull-core|claude"` on
    `tests/common_runtime_cases.py` prints nothing;
  - `python3 -I tools/legacy-names.py` passes;
  - with a `0700` `HULL_TEST_TMPDIR` under `<scratch>`,
    `python3 -B -m unittest tests.test_runtime` imports the module and
    skips every class.
- [x] 3.2 In `tests/test_runtime.py`, import `CommonRuntimeTests` on its own
  line (design D1). Remove the 19 moved cases and the helpers that only they
  used. Keep the three `image` cases of design D4 and their helpers, and the
  `SessionEngineTests` import. Drop the `engine_budgets` and `start_crowd`
  import if nothing uses it.

  Verify:
  - an `ast` listing of `RuntimeTests` prints exactly the three cases;
  - an `ast` listing of `CommonRuntimeTests` prints the 25 cases of design
    D4;
  - `tests/image-smoke.sh` still asserts that `claude` and `openspec` are
    absent;
  - the module still skips without `HULL_RUNTIME_TESTS`.
- [x] 3.3 In `tests/test_alignment.py`:
  - add `tests/common_runtime_cases.py` to `SHARED_TESTS` and to
    `REAL_READERS`;
  - generalize `engine_runtime_case_problems()` into one helper for a module
    and a class (design D7), keeping the engine messages;
  - apply it to `common_runtime_cases` and `CommonRuntimeTests`;
  - add the checkout test and its two mutation cases.

  Verify, with `TMPDIR` and a new `0700` `HULL_TEST_TMPDIR` under
  `<scratch>`, that `python3 -B tools/parallel_tests.py test_alignment`
  passes. Log: `<scratch>/logs/alignment.log`.
- [x] 3.4 Commit `tests/common_runtime_cases.py`, `tests/test_runtime.py` and
  `tests/test_alignment.py` as "Share the common runtime cases".

  Verify that `git show --stat --format= HEAD` lists only those three files
  and `git diff --check HEAD~1 HEAD` passes.

- [x] 3.5 Run the D7 mutations of design D11 in a disposable clone of the
  branch at the commit of 3.4, at `<scratch>/mutation/hull-core`.
  Apply each alone, run `test_alignment` with the environment of 3.3, and
  reset the clone before the next one. If Git in a clone on `virtiofs`
  reports a missing configuration, list `<clone>/.git` and run it again
  (shared memory, "Git clone on `virtiofs`").

  Verify in `<scratch>/logs/mutations-alignment.log` that each mutation
  fails a named test, and that the clone passes after each reset. If a
  mutation passes, fix the test on the branch in a new commit and run the
  mutations again.

## 4. Plan line and test selection

- [x] 4.1 In `tools/propagate.py` `migration_notes()`, add the line of
  design D8 with the rule of D7. In `tests/test_propagate.py`, add the
  agreement test and the three plan tests of D8.

  Verify that `python3 -B tools/parallel_tests.py test_propagate` passes,
  with the environment of 3.3. Log: `<scratch>/logs/propagate.log`.
- [x] 4.2 In `tools/test-areas.json`, add the `common-runtime-cases` area of
  design D9. Add the two selection tests of D9:
  `test_shared_common_runtime_cases_change_selects_the_full_default_mode` to
  `tests/test_propagate.py`, and `test_shared_common_runtime_cases_change`
  to `tests/test_areas.py`.

  Verify that `python3 -B tools/parallel_tests.py test_areas test_propagate`
  passes, and that `python3 -I tools/select-tests.py main` on the branch
  prints the default mode for `tests/common_runtime_cases.py`. Log:
  `<scratch>/logs/areas.log`.
- [x] 4.3 Commit `tools/propagate.py`, `tools/test-areas.json`,
  `tests/test_propagate.py` and `tests/test_areas.py` as "Name the common
  runtime case migration in the plan".

  Verify that `git show --stat --format= HEAD` lists only those four files
  and `git diff --check HEAD~1 HEAD` passes.

- [x] 4.4 Run the other mutations of design D11 in the mutation clone of 3.5,
  reset to the commit of 4.3: the migration rule
  without the import test, then without the class test, and the area
  without its mode. Apply each alone, run `test_propagate` and `test_areas`,
  and reset the clone before the next one.

  Verify in `<scratch>/logs/mutations-plan.log` that each mutation fails a
  named test, and that the clone passes after each reset.

## 5. Documents

- [x] 5.1 Rewrite "Runtime cases" in `docs/launcher-test-map.md` as design
  D10 states, from the outcomes of 2.2. Each row of D5 gives its outcome and
  its shared case, and the lists name every difference with its
  repositories.

  Verify that a script lists the 74 names of 2.1 in the table, each once,
  and that each `Shared case` name is a method of `CommonRuntimeTests`, or
  `none`.
- [x] 5.2 Add "First adoption with the shared runtime cases" to
  `docs/propagation.md`, after "First adoption with the shared engine cases",
  with the content of design D8. In `AGENTS.md`, name
  `tests/common_runtime_cases.py` beside `tests/engine_runtime_cases.py`, as
  design D12 states.

  Verify that the migration line of 4.1 names the new section's exact
  title, and that `python3 -I tools/parity.py check block section` passes.
- [x] 5.3 Commit `docs/launcher-test-map.md`, `docs/propagation.md` and
  `AGENTS.md` as "Document the shared runtime cases".

  Verify that `git show --stat --format= HEAD` lists only those three files
  and `git diff --check HEAD~1 HEAD` passes.

## 6. Integration and record

- [x] 6.1 Run `python3 -I tools/select-tests.py main` and save its output and
  `map sha256` in `<scratch>/logs/select.log`.

  Verify that it prints the default runtime mode, the unit modules and the
  checks of design Context, with `tests/common_runtime_cases.py` among the
  Python 3.9 files. Run every item it prints in 6.2 to 6.6. If it prints
  more, run that too, and note why in the record.
- [x] 6.2 Prepare one script per group, each with its own log under
  `<scratch>/logs/`, a `PATH` without `/usr/local/bin`, `timeout 590` and a
  new `0700` `HULL_TEST_TMPDIR` under `<scratch>`. Each runs
  `python3 -B tools/parallel_tests.py` with its modules:
  - `test_alignment`, with `TMPDIR` under `<scratch>`;
  - `test_propagate`, `test_areas` and `test_parity`, with `TMPDIR` under
    `<native>`;
  - `test_adoption_run`, `test_release_run`, `test_runtime` and
    `test_update_check`, with `TMPDIR` under `<native>`.

  The scripts may run in parallel, through subagents on a cheaper, faster
  model, each given only its own script. Check every report against its log.

  Verify in each log that every module passes. If a case fails, run the
  same script on `main` (`4951b49`) in a `git worktree` under `<native>`.
  Record a failure that both commits share as caused by the session, with
  both results. Fix a failure that only the branch has.
- [x] 6.3 Compile every changed Python file in memory with
  `compile(source, path, 'exec')`:
  - with the host `python3 -I`;
  - in the cached Rocky Linux 9 image `459155a169a0` (Python 3.9), with
    `podman run --rm --network=none --read-only` and each file mounted
    read-only at its host absolute path. No other container runs at that
    time.

  Verify that both runs print `COMPILE_OK <count>` with the count of
  changed Python files and exit 0. If the image is absent, record the Python
  3.9 compilation as unavailable with that reason.
- [x] 6.4 Make one disposable clone of each wrapper under
  `<scratch>/clones/`, and edit each as design D11 states. Write
  `<scratch>/scripts/resolve.py`, which imports `common_runtime_cases` from
  a clone's `tests/` with `python3 -B -I` and prints what it resolves. Run
  it in each clone.

  Verify, with one log per wrapper in `<scratch>/logs/`:
  - `python3 -I -m unittest tests.test_runtime` imports and skips;
  - the resolved entry, variable names, image, configuration paths,
    temporary storage choice and cache and scratch directories equal the
    wrapper's profile and the constants of its own `tests/test_runtime.py`;
  - `tests.test_alignment`'s checkout tests pass in the migrated clone. In
    a second, unedited clone they fail with the engine and the common
    messages.
- [x] 6.5 Run `python3 -I tools/propagate.py ../hull-<w> hull-ref-22 HEAD`
  for the six wrappers, with one log each.

  Verify that each prints the migration line of design D8, that the
  `requirement work` lines equal design D11's, and that no wrapper checkout
  changes (`git status --short` empty).
- [x] 6.6 Run the real engine checks of design D11. If the Runner's session
  can build `localhost/hull-core:latest`, build it as "Runner modes" in the
  shared memory's `session-environment.md` describes. Then run
  `-k CommonRuntimeTests` and `-k RuntimeTests` through a scratch copy of
  `tests/run-runtime.sh` with `--user 1000:1000` and `project_root` set to
  the checkout, with no other container running. Log:
  `<scratch>/logs/runtime.log`.

  Verify that every case that ran passes. Each case that skips or needs
  more than two running containers or a Unix launch service is listed by
  name, with its reason. `SessionEngineTests` stay unavailable. If the image
  cannot be built, record the mode as unavailable, with the reason.
- [x] 6.7 Run the remaining checks: `git diff --check main HEAD`,
  `python3 -I tools/render_docs.py --check`, `python3 -I
  tools/legacy-names.py`, `python3 -I tools/parity.py check block section`,
  `python3 -I tools/update-check.py inventory` and `openspec validate
  share-common-runtime-tests --strict`.

  Verify that each exits 0, with the logs in `<scratch>/logs/`.
- [x] 6.8 Add the record of design D12 at the top of `docs/validation.md`,
  with every result taken from the logs of groups 2 to 6. Check the boxes of
  groups 1 to 6.8 in `tasks.md`. Commit `docs/validation.md` and `tasks.md`
  as "Record the share-common-runtime-tests change".

  Verify that the record names the commits of 3.4, 4.3 and 5.3, the selector
  output and `map sha256`, the comparison outcomes and every unavailable
  check with its reason, and that `git status --short` is empty.
- [x] 6.9 Check the contents of `<scratch>` and `<native>`: every result
  that the record cites must be in the record. Then remove every
  `git worktree` and clone of this change, and both directories.

  Verify that neither directory exists, that `git worktree list` shows only
  the main checkout in `hull-core`, and that the six wrapper checkouts are
  clean on the `main` commits of 1.1.
- [x] 6.10 Check the boxes of 6.9 and 6.10 in `tasks.md`, and commit it
  alone as "Check off share-common-runtime-tests tasks". Then run the branch
  privacy check.

  Verify that it passes and that `git status --short` is empty. Then stop
  and report to the Coordinator.

## Workflow follow-up

- The Coordinator verifies the change with `openspec-verify-change`.
- Merge `share-common-runtime-tests` into the local `main` of `hull-core`
  with `--no-ff` and "Merge share-common-runtime-tests". Then run
  `privacy.py check --ref refs/heads/main`.
- Archive the change, which syncs the `reference-propagation` delta into the
  main spec. Merge the archive branch into `main` with `--no-ff`.
- Update the shared memory in `hull-core`:
  - in `open-items.md`, close the candidate "Shared `RuntimeTests` cases";
  - add the step to each `hull-ref-23` adoption: import
    `CommonRuntimeTests` and remove the dropped cases;
  - record the merge in `status.md`, and update the `Updated:` lines and the
    index in the memory `README.md`.
- Delete the merged branch on request, with `git branch -d`.
- Push only when the user asks.

## Follow-up after closure

- At each wrapper's `hull-ref-23` adoption, its checklist runs the full
  default mode against the wrapper's own image, through
  `tools/adoption-run.sh` on WSL or the macOS Podman Machine. The shared
  cases, and the wrapper's kept `image` and `agent` cases, must pass. Record
  their results in the wrapper's and the `hull-core` records.
- The cases that were unavailable in the session run in full with the host
  runner modes of the next product release: `CommonRuntimeTests`,
  `RuntimeTests` and `SessionEngineTests` in the default mode.
- After the user pushes, check hosted CI in `hull-core`. The new checkout
  check runs there.
