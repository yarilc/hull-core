# Tasks

Session scratch goes under `.scratch/host-runs-on-wsl-and-macos/` in the workspace root, with one directory and one log per subagent or runner run. Runner modes run one at a time, with at most two containers at once. Host unit checks run in parallel subagents on a cheaper, faster model, to spend fewer tokens. Each subagent gets a prepared script that sets the working directory, a `PATH` without `/usr/local/bin`, a new `HULL_TEST_TMPDIR` under its scratch directory and `timeout 590`. `test_launcher` and `test_wrapper` also get a `TMPDIR` under `/hull-scratch/host-runs-on-wsl-and-macos/` (shared memory, "Test storage on the macOS `virtiofs` workspace"). Every report is checked against its log.

## 1. Baseline in `hull-core`

- [x] 1.1 On the branch `host-runs-on-wsl-and-macos`, before any code edit, run `python3 -B tools/parallel_tests.py test_setup test_session test_image_pins test_update_check test_propagate test_release_run test_adoption_run test_guard test_mirror_validate test_areas` in subagents on a cheaper, faster model. Also run `python3 -I tools/update-check.py inventory --input rocky-sample` and `--input guard-alpine`.

  Verify that the scratch notes list:
  - each failing test ID with its reason;
  - the IDs that fail because of the `amd64` fixtures on this `aarch64` session, which the records describe;
  - the IDs that fail for other session reasons, such as SELinux labels, undelegated `pids` or `EBADF`;
  - the inventory output, which reports no gap and no differing copy.
- [x] 1.2 Probe what the session can run:
  - `podman info`: the architecture, the SELinux state, rootless mode and the socket;
  - whether `localhost/hull-core:latest`, the guard toolchain, the engine base, the `arm64` Alpine sample `b5ac4df5…` and the `arm64` Rocky Linux sample `583f3198…` are present;
  - whether a pull by digest works.

  Verify that a scratch note marks each image as present, buildable or unavailable, with the reason. Groups 2, 3 and 6 use it to choose which runner modes to run and which to record as unavailable.

## 2. Shared tests in `hull-core` (D4, D8)

- [x] 2.1 Apply D8:
  - in `tests/test_setup.py`, the fake engine of `FAKE_PODMAN_TEMPLATE` reports the host's architecture, and the default image platform follows it;
  - in `tests/test_session.py`, the platform record takes the host's architecture, and the expected filter comes from `GUARD_FILTERS`.

  Verify that:
  - every 1.1 ID that failed because of the `amd64` fixtures now passes;
  - the other 1.1 IDs fail as they did, for the same reasons;
  - cases that set `SETUP_TEST_IMAGE_PLATFORM` keep their values.
- [x] 2.2 Apply D4 to `tests/guard_runtime_fixture.py`:
  - a table of native `socket` numbers, used for every former literal 41;
  - the `int 0x80` step only on `x86_64`;
  - `arch` and `compat_abi` in the printed JSON.

  Verify that:
  - the file compiles with `python3 -I -m py_compile`;
  - the selector's Python 3.9 check passes, when 1.2 shows the Rocky image;
  - `test_guard` passes its source checks;
  - a scratch script that runs the fixture without the guard in this session stops at an assertion naming 198, not `(41, 14)`;
  - `bash tests/run-runtime.sh --guard -k test_production_filter_and_landlock_on_real_rootless_kernel` passes when 1.2 shows the guard toolchain and the runtime image. Otherwise it is kept for the record as unavailable, with its reason.

## 3. Harness of `hull-core` (D3, D5, D6, D7)

- [x] 3.1 Apply the recipe part of D3:
  - with `git mv`, rename `tests/systemd-sample.Containerfile` to `tests/systemd-sample.x86_64.Containerfile`, and add `tests/systemd-sample.aarch64.Containerfile` from `583f3198…`;
  - choose the recipe by architecture in `systemd_sample()` of `tests/test_runtime.py`;
  - in `tests/test_image_pins.py`, check both recipes, add a case that fails when the recipes differ in anything other than the digest, and add its mutations.

  Verify that:
  - `test_image_pins` passes, including the new mutation cases;
  - `test_runtime` imports and skips as before;
  - `test_areas` passes, and `tools/select-tests.py` maps both recipes.
- [x] 3.2 Apply the RPM runner and Molecule part of D3:
  - `ROCKY_IMAGES` in `tests/mirror_rpm_runtime.py`;
  - the `rocky_images` map and the `uname -m` lookup in `targets.yml`.

  Verify that:
  - `tests/mirror_rpm_runtime.py` compiles, and passes the Python 3.9 check when 1.2 allows it;
  - `targets.yml` parses as YAML, with a Python YAML parser from the session or from an image that 1.2 found. Without a parser, it is kept for the record as unavailable;
  - `test_mirror_validate` passes.
- [x] 3.3 Apply the inventory and guide part of D3:
  - the `rocky-sample` locations in `tools/update-inputs.json`: the three `amd64` ones with their new paths and patterns, and three `arm64` ones;
  - `PINNED_HELPERS` in `tests/test_update_check.py`;
  - in `docs/setup.md`, the ARM64 nested systemd check and the RPM runner and Molecule text;
  - a `### Changed` entry under `## [Unreleased]` in `CHANGELOG.md` for the `docs/setup.md` check.

  Verify that:
  - `update-check.py inventory --input rocky-sample` lists six locations, with `amd64` `0e02ee0d…` and `arm64` `583f3198…`, no gap and no differing copy;
  - `test_update_check` passes;
  - the guide's command block names the `arm64` digest and no override.
- [x] 3.4 Apply D5 and D6 to `tests/run-runtime.sh`. Verify that:
  - `bash -n tests/run-runtime.sh` passes;
  - `bash tools/shellcheck.sh .` passes, or is kept for the record as unavailable when 1.2 shows no ShellCheck image;
  - a scratch run with a stub `podman` on `PATH`, which logs every `podman run` argument list, shows:
    - with SELinux reported `true`: `--security-opt label=disable` on the runner container only;
    - with `false`: no `label` option;
    - with both `HULL_TEST_*_SAMPLE` variables set: one `--env` for each;
    - with them unset: none.
- [x] 3.5 Apply D7 to `tests/test_setup_runtime.py`, with the helper used by every byte comparison of a qualification report. Verify that:
  - the module compiles;
  - a scratch check of the helper, with synthetic reports, gives these results:
    - a reusable report with different bytes fails;
    - a report that is not reusable and differs only in `measured_at` and `engine_cgroup` passes;
    - one whose identity differs fails;
  - `bash tests/run-runtime.sh --setup-runtime` passes when 1.2 shows its images. Otherwise it is kept for the record as unavailable.

## 4. Texts of `hull-core` (D1, D2)

- [x] 4.1 Change the host rule in:
  - `AGENTS.md`: "Shared and agent-specific files" and the "After closure" bullet of "Change workflow and validation environments";
  - `docs/release-cycles.md`, "Host runs and patch releases";
  - the header of `tools/release-run.sh`.

  Verify that:
  - `grep -n "native Linux host"` finds nothing in these files or in `tools/propagate.py`;
  - `bash -n tools/release-run.sh` passes;
  - `test_release_run` passes.
- [x] 4.2 In `docs/propagation.md`:
  - in "Releases", name WSL and the macOS Podman Machine, with one pending line for each;
  - add the D2 steps for the macOS Podman Machine: clone location, the `podman machine ssh hull` and `systemd-run --user` command, the images to pull by digest (the bases of the built images and the `arm64` samples), and the copy of the archive to the Mac;
  - name the new hosts in the checklist description and in steps 3 and 5.

  Verify that:
  - every command block of the new steps passes `bash -n` from a scratch copy;
  - the steps match D2;
  - the smoke host list and the dependency mirror validators, which name native Linux for their own reasons, are unchanged.
- [x] 4.3 Change the follow-up line of `tools/propagate.py` to `on WSL or the macOS Podman Machine, from hull-core: …`, and the two expectations in `tests/test_propagate.py`. Verify that:
  - `test_propagate` passes;
  - a dry run of `python3 -I tools/propagate.py ../hull-jade hull-ref-21 hull-ref-21` (the tag that `hull-jade` has adopted, at both ends) prints the new line under "Follow-up after closure:", and `git -C ../hull-jade status --short` stays empty.
- [x] 4.4 Change the Purpose lines of `openspec/specs/release-runner/spec.md` and `openspec/specs/adoption-runner/spec.md` to name WSL and the macOS Podman Machine (D1). Verify that `openspec validate release-runner --strict` and `openspec validate adoption-runner --strict` give the same results as on `main`.

## 5. `hull-core` checks and commit

- [x] 5.1 Run `python3 -I tools/select-tests.py` for the branch's changes, and keep its output and `map sha256` for the record. Run everything it prints:
  - unit modules through `tools/parallel_tests.py`, in subagents on a cheaper, faster model, with `test_launcher` alone;
  - lint, and the checks: `git diff --check`, `python3 -I tools/render_docs.py --check`, `python3 -I tools/legacy-names.py`, and `openspec validate host-runs-on-wsl-and-macos --strict`;
  - runner modes one at a time, as 1.2 allows.

  Verify that each printed check does one of these:
  - passes;
  - fails with the same IDs and session reasons as in 1.1;
  - is kept for the record as unavailable, with its reason.
- [ ] 5.2 Commit the `hull-core` edits with the co-author trailer. Verify that `python3 -I .github/scripts/privacy.py check --ref refs/heads/host-runs-on-wsl-and-macos` passes, and that the working tree is clean.

## 6. Wrapper harnesses (D5, D6, D7, D9)

- [ ] 6.1 In `hull-amber` and `hull-opal`, which have the `hull-core` form of the runner, create a branch `host-runs-on-wsl-and-macos` from `main`, then apply:
  - D5 to `tests/run-runtime.sh`, and D6 for `HULL_TEST_ENGINE_SAMPLE` in `hull-amber` only;
  - D7 to `tests/test_setup_runtime.py`;
  - D9 to `hull-amber`'s `tests/test_runtime.py`.

  Verify, in each wrapper:
  - `bash -n tests/run-runtime.sh`, and `py_compile` of the changed modules;
  - the 3.4 stub check, adapted to its runner: the `label` option only under SELinux, and the overrides of the D6 table only when set;
  - `grep -n c64c687c tests/` finds nothing.
- [ ] 6.2 Apply the same in `hull-jade` and `hull-slate`, whose runners resolve the socket through `podman --remote`. The SELinux query goes through the same remote client. D6 covers `HULL_TEST_ENGINE_SAMPLE` in `hull-jade` and both overrides in `hull-slate`. Verify as in 6.1.
- [ ] 6.3 Apply the same in `hull-cobalt` and `hull-quartz`, whose runners use their own runner image:
  - D6 covers `HULL_TEST_ENGINE_SAMPLE` in `hull-cobalt`. `hull-quartz` already passes both overrides on, so it keeps them;
  - `hull-quartz`'s replacement of the fake engine's architecture stays until its next adoption (D8).

  Verify as in 6.1.
- [ ] 6.4 Run the branch checks of each wrapper in subagents on a cheaper, faster model, and commit with the co-author trailer:
  - the checklist's unit command, `python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile tests.test_image_pins tests.test_setup_wrapper`, with `HULL_TEST_TMPDIR` on a private directory;
  - `bash ../hull-core/tools/shellcheck.sh .`, when 1.2 allows it;
  - `python3 -I ../hull-core/tools/legacy-names.py .` and `git diff --check`;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/host-runs-on-wsl-and-macos`;
  - the CI-equivalent packaging dry-run at the commit, with `--source-repository yarilc/<wrapper>`, `--source-revision <commit>`, `sha256sum -c SHA256SUMS` and `--verify-archives`;
  - `--setup-runtime` and the default mode, when 1.2 shows the wrapper's images.

  Verify that every check passes, or fails exactly as on `main` for a recorded session reason, or is kept as unavailable. The known `hull-cobalt` setup case on `aarch64` is such a failure.
- [ ] 6.5 In each wrapper's `docs/validation.md`, add "Change: host-runs-on-wsl-and-macos (<date>)":
  - the edits;
  - the D9 sample and its admission record;
  - each check with its result;
  - the checks unavailable in the session, with their reasons;
  - the pending follow-up.

  Merge into `main` with `--no-ff`. Verify that each working tree is clean and that `privacy.py check --ref refs/heads/main` passes.

## 7. Integration in `hull-core`

- [ ] 7.1 Add the Alpine sample lines of the five wrappers to the `guard-alpine` input of `tools/update-inputs.json`: three `owner: false` locations per wrapper, in the `amd64` and `arm64` forms. Verify that:
  - `update-check.py inventory --input guard-alpine` lists them with the `hull-core` pins, no gap and no differing copy;
  - `test_update_check` passes.

  Commit with the co-author trailer.
- [ ] 7.2 In `docs/validation.md`, add "Change `host-runs-on-wsl-and-macos` (<date>)":
  - the decision and spike S1;
  - the selector output with its `map sha256`;
  - the 1.1 and 5.1 results, side by side;
  - the stub runner checks;
  - the checks unavailable in the session;
  - pointers to the six wrapper records and their merge commits;
  - the migration note: the pending native Linux entries of earlier records resolve to the next product release's runs on WSL and on the macOS Podman Machine;
  - the pending follow-up.

  Verify that `git diff --check`, `legacy-names.py` and `privacy.py staged` pass.
- [ ] 7.3 Update the shared memory on the branch:
  - `open-items.md`: remove the candidate "Host runs on WSL and macOS". In the host-run item, drop the native Linux host, name the new procedure and the Rocky recipe rename, and point the `hull-cobalt` item to the next adoption;
  - `status.md`: the operator hosts line;
  - `README.md`: the `Updated:` lines of the index.

  Verify that each entry names its record.
- [ ] 7.4 Merge the branch into `main` with `--no-ff`. Then run `python3 -I tools/parity.py sync` and `python3 -I tools/parity.py check`, and commit "Synchronize family parity" on `main` in each wrapper that `sync` wrote. Verify that:
  - `check` prints `table: aligned`, `block: aligned` and `section: aligned`;
  - `privacy.py check --ref refs/heads/main` passes in the seven repositories.
- [ ] 7.5 Check the contents of `.scratch/host-runs-on-wsl-and-macos/` and `/hull-scratch/host-runs-on-wsl-and-macos/`, then remove them. Remove the test images that this change built, unless the record says why they stay. Verify that:
  - both directories are gone;
  - `git worktree list` shows only the main checkout in the seven repositories;
  - `git status` is clean in each of them.

## Workflow follow-up

- Archive `host-runs-on-wsl-and-macos`, syncing `release-cycles`, `reference-propagation` and `change-validation`, on a branch merged into `main` with `--no-ff`, when the user asks.
- Delete the merged branches on request, with `git branch -d`.

## Follow-up after closure

- The user pushes `main` of `hull-core` and of the six wrappers. Then check hosted CI on each exact commit.
- The next `hull-ref-*` carries the shared test fixes (`tests/guard_runtime_fixture.py`, `tests/test_setup.py`, `tests/test_session.py`) to the wrappers. In that adoption, `hull-quartz` removes its replacement of the fake engine's architecture, and `hull-cobalt`'s setup case passes on `aarch64`.
- At the next product release, run `bash tools/release-run.sh <reference tag>` on WSL and on the macOS Podman Machine, all modes in full, by the new procedure. On the Mac, the first run also confirms:
  - the machine's tools: Git, Python 3.11 or later, GNU tar;
  - the unit entry from a shared clone;
  - `--guard` with the `aarch64` fixture under the production guard;
  - the runner container under SELinux;
  - `--setup-runtime` with reports that are not reusable.
- Run `bash tools/adoption-run.sh` for each wrapper, on WSL or on the macOS Podman Machine, from the previous product release's reference.
