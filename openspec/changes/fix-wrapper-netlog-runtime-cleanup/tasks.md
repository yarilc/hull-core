# Tasks

Scratch for this change goes under
`.scratch/fix-wrapper-netlog-runtime-cleanup/` in the workspace root (below,
`<scratch>`), with `scripts/`, `logs/` and one private (`0700`) directory per
run. It is removed once its results are in the records. The design records the
planning spike; its command is not kept as a script.

The Runner changes only the files these tasks name. In the planning artifacts
it only checks boxes in `tasks.md`: it does not edit `proposal.md` or
`design.md`. It does not archive, merge into any `main`, update the shared
memory, delete branches or push. Those steps are listed under "Workflow
follow-up" for the Coordinator.

The branch privacy check below is
`python3 -I .github/scripts/privacy.py check --ref <ref>`, run from the
repository root with `<ref>` set to
`refs/heads/fix-wrapper-netlog-runtime-cleanup`.

## 1. Preparation

- [ ] 1.1 Check the starting state, then create the branches (design D7):
  - `hull-core` is on `main` at `9c7fb93`, and `git status --short` lists only
    `openspec/changes/fix-wrapper-netlog-runtime-cleanup/`;
  - `hull-amber` `e5c4a67`, `hull-cobalt` `f96a17f`, `hull-jade` `9124c58`,
    `hull-quartz` `3979ef8`, `hull-slate` `fd752ec` and `hull-opal` `d11c68e`
    are clean on `main`.

  If any `main` differs, stop and report it. Otherwise create the branch
  `fix-wrapper-netlog-runtime-cleanup` from `main` in `hull-core` and in the
  five wrappers, but not in `hull-opal`. Create `<scratch>` and its
  subdirectories with mode `0700`.

  Verify that `git branch --show-current` prints the new branch in the six
  repositories and `main` in `hull-opal`.
- [ ] 1.2 In `hull-core`, commit the planning artifacts as
  "Propose fix-wrapper-netlog-runtime-cleanup", with the co-author trailer.

  Verify that `git show --stat --format= HEAD` lists only `.openspec.yaml`,
  `proposal.md`, `design.md` and `tasks.md` of the change, and that
  `git status --short` is empty.

## 2. Check scripts and the base control

- [ ] 2.1 Write the source check of design D3 as
  `<scratch>/scripts/source_check.py`. It uses only the standard library, runs
  with `python3 -I`, never imports the files it reads, and exits non-zero on any
  mismatch. For each file it prints:
  - the counts of `self.runtime.iterdir()` calls outside and inside
    `sessions()`, and of `self.sessions()` calls, across the whole module;
  - the methods that hold the calls;
  - with `--parity <file>`, whether `ast.dump()` of `sessions()` equals that
    of the given file's `NetworkRuntime.sessions()`.

  Run it on the base commit's file of the six wrappers, through
  `git show <base>:tests/test_network_runtime.py`, and on `hull-core` `main`,
  with the log in `<scratch>/logs/source-base.log`.

  Verify against the log:
  - `hull-amber`, `hull-cobalt` and `hull-jade` have 3 calls outside
    `sessions()`, and `hull-quartz` and `hull-slate` have 1, in the methods
    that design Context lists;
  - `hull-opal` has none;
  - `hull-core` has none outside `sessions()` and one inside it.
- [ ] 2.2 Write the behavior check of design D4 as
  `<scratch>/scripts/sessions_check.py`. It takes a wrapper's `tests/`
  directory and a new `0700` directory under `<scratch>`. It imports
  `test_network_runtime` from there with `python3 -B -I`, creates
  `NetworkRuntime()` without `setUp()`, sets its `runtime`, and runs the six
  cases of D4. It prints one line per case and exits non-zero on any mismatch.

  Verify that a run on one wrapper before the edit of 3.1 exits non-zero with
  an error that names the missing `sessions` attribute, with the log in
  `<scratch>/logs/sessions-base.log`.

## 3. Wrapper fix and its checks

- [ ] 3.1 In `tests/test_network_runtime.py` of `hull-amber`, `hull-cobalt`,
  `hull-jade`, `hull-quartz` and `hull-slate`, on their branches:
  - add `sessions()` right after `assert_success()`, with the name, docstring
    and body of `hull-core`'s (design D1);
  - at the 11 sites that design Context lists, replace
    `list(self.runtime.iterdir())` with `list(self.sessions())`, and keep the
    assertion method and its message unchanged (design D2).

  Leave `hull-opal` unchanged. Verify:
  - `git diff --name-only` lists only `tests/test_network_runtime.py` in each
    of the five wrappers;
  - `source_check.py` on the five branch files, with `--parity` against
    `hull-core`'s `tests/test_network_runtime.py`, prints for each wrapper:
    - no call outside `sessions()` and one inside it;
    - 3, 3, 3, 1 and 1 `self.sessions()` calls, in the methods of 2.1;
    - parity `True`.

    It still finds no call in `hull-opal`. Log:
    `<scratch>/logs/source-branch.log`.
  - `git grep -nF "runtime.iterdir()" -- tests/test_network_runtime.py`
    prints one line, inside `sessions()`, in each of the five, and nothing in
    `hull-opal`;
  - `sessions_check.py` passes its six cases for each of the five wrappers,
    with one log per wrapper in `<scratch>/logs/`.
- [ ] 3.2 Compile the five edited files in memory with
  `compile(source, path, 'exec')`, so that nothing is written under a
  repository (design D5):
  - with the host `python3 -I`;
  - in the cached Rocky Linux 9 image `459155a169a0` (Python 3.9), with
    `podman run --rm --network=none --read-only` and each file mounted
    read-only at its host absolute path. No other container runs at that
    time.

  Verify that both runs print `COMPILE_OK 5` and exit 0, with their logs in
  `<scratch>/logs/`. If the image is absent, record the Python 3.9 compilation
  as unavailable with that reason.
- [ ] 3.3 Prepare one script per wrapper,
  `<scratch>/scripts/units-<wrapper>.sh`. Each script:
  - sets the working directory to the wrapper's checkout;
  - sets a `PATH` without `/usr/local/bin`;
  - sets `HULL_TEST_TMPDIR` to a new `0700` directory
    `<scratch>/u-<wrapper>`;
  - writes one log, `<scratch>/logs/units-<wrapper>.log`;
  - runs each command under `timeout 590`.

  The commands are:
  - `python3 -B -m unittest` with `tests.test_reference_copy`,
    `tests.test_alignment` and `tests.test_agent_profile`;
  - `python3 -B -m unittest -v tests.test_network_runtime`.

  The scripts may run in parallel, through subagents on a cheaper, faster
  model, each given only its own script. Check every report against its log.

  Verify in each log that:
  - the three modules pass;
  - `test_checkout_installation_holds_every_qualified_file` passes;
  - every `NetworkRuntime` case is skipped with "requires real rootless
    engine".

  If a case fails, run the same command on the base commit in a
  `git worktree` under `<scratch>`. Record a failure that both commits share as
  caused by the session. Fix a failure that only the branch has.
- [ ] 3.4 In each of the five wrappers, commit `tests/test_network_runtime.py`
  alone as "Ignore retained traffic logs in network cleanup checks", with the
  co-author trailer.

  Verify in each:
  - `python3 -I ../hull-core/tools/legacy-names.py .` passes;
  - `git diff --check <base> HEAD` passes;
  - `git log --oneline <base>..HEAD` shows one commit;
  - `git status --short` is empty.

## 4. Records

- [ ] 4.1 In each of the five wrappers, add the record
  ``## Change: `fix-wrapper-netlog-runtime-cleanup` (<date>)`` at the top of
  `docs/validation.md`, with the contents that design D7 lists. Use the date
  of the run. The record:
  - names the commit of 3.4;
  - takes its results from the logs of groups 2 and 3;
  - names the wrapper's affected cases as unavailable in the session, with
    the reason of design D6;
  - lists their run in the full `--network` host mode as pending.

  In `hull-quartz`, extend the last pending bullet of "Change:
  `fix-quartz-fd-warning` (2026-12-24)": `fix-wrapper-netlog-runtime-cleanup`
  updated the assertion, and the rerun stays pending. Commit
  `docs/validation.md` alone as "Record the fix-wrapper-netlog-runtime-cleanup
  change", with the co-author trailer.

  Verify in each:
  - `git diff --name-only <base> HEAD` lists only
    `tests/test_network_runtime.py` and `docs/validation.md`;
  - `git diff --check <base> HEAD` and `legacy-names.py` pass;
  - the new record has blank lines around its headings, lists and tables;
  - the branch privacy check passes;
  - `git status --short` is empty.
- [ ] 4.2 In `hull-core`, add the record
  ``## Change `fix-wrapper-netlog-runtime-cleanup` (<date>)`` at the top of
  `docs/validation.md`, with the contents that design D7 lists. With the
  record in the working tree, run `python3 -I tools/select-tests.py main` and
  every check it prints. Put its output and `map sha256` in the record. Check
  the boxes of groups 1 to 4.2 in `tasks.md`. Commit `docs/validation.md` and
  `tasks.md` as "Record the fix-wrapper-netlog-runtime-cleanup change", with
  the co-author trailer.

  Verify:
  - every printed check passes, including
    `openspec validate fix-wrapper-netlog-runtime-cleanup --strict`;
  - the record names the five fix and record commits, and `hull-opal`'s scan
    with no edit;
  - `git status --short` is empty.
- [ ] 4.3 Check the contents of `<scratch>`: every result that a record cites
  must be in that record. Then remove any `git worktree` of 3.3 and the
  directory.

  Verify that `<scratch>` no longer exists and that `git worktree list` shows
  only the main checkout in `hull-core` and the six wrappers.
- [ ] 4.4 Check the boxes of 4.3 and 4.4 in `tasks.md`, and commit it alone as
  "Check off fix-wrapper-netlog-runtime-cleanup tasks", with the co-author
  trailer.

  Then run the branch privacy check in `hull-core` and the five wrappers.
  Verify that:
  - all six checks pass;
  - `git status --short` is empty in the seven repositories;
  - `hull-opal` is still on `main` at `d11c68e`.

  Then stop and report to the Coordinator.

## Workflow follow-up

- The Coordinator verifies the change with `openspec-verify-change`.
- Merge `fix-wrapper-netlog-runtime-cleanup` into the local `main` of the five
  wrappers and `hull-core`, with `--no-ff` and "Merge
  fix-wrapper-netlog-runtime-cleanup". Then run `privacy.py check --ref
  refs/heads/main` in each.
- Archive the change in `hull-core`. It declares `skip_specs: true`, so no
  main spec changes. Merge the archive branch into `main` with `--no-ff`.
- Update the shared memory in `hull-core`. In `open-items.md`, replace the
  "`hull-quartz` `netlog` cleanup test" item with the pending host rerun of the
  eight affected cases. Record the local merges in `status.md`, and update the
  `Updated:` lines and the index in the memory `README.md`.
- Delete the merged branches on request, with `git branch -d`.
- Push only when the user asks.

## Follow-up after closure

- The full `bash tests/run-runtime.sh --network` mode, through
  `tools/adoption-run.sh` on WSL or the macOS Podman Machine at the next
  product release. These cases must pass:
  - `hull-amber`: `test_provider_uses_real_proxy_and_cleans_resources` and
    `test_cli_permission_modes_and_optional_controls_both_state_modes`;
  - `hull-cobalt`: `test_provider_uses_real_proxy_and_cleans_resources` and
    `test_cli_credentials_and_optional_controls_both_state_modes`;
  - `hull-jade`: `test_provider_uses_real_proxy_and_cleans_resources` and
    `test_cli_permission_modes_api_key_and_optional_controls_both_state_modes`;
  - `hull-quartz`:
    `test_cli_credentials_and_optional_controls_both_state_modes`;
  - `hull-slate`:
    `test_cli_credentials_permission_and_optional_controls_both_state_modes`.

  Record their results in each wrapper's record and in the `hull-core`
  record.
- After the user pushes, check hosted CI in `hull-core` and the five wrappers.
  The "Host unit tests" step must still pass.
