# Tasks

Spikes S1 and S2 of `design.md` run on a host with the engine image, and their
results are written in `design.md` before task 5.3 records them. The
development session cannot nest an engine, so on 2026-12-20 the user chose to
implement first, with the D3 skeleton. If S1 fails, the body of the task 2.1
function changes to the D3 fallback before the change closes.

## 1. Engine in Every Session

- [x] 1.1 Add `ENGINE` to `SUFFIXES` in `network/agent_profile.py` and to the settings loop of `launcher/core.sh`. Parse `engine_enabled=$(boolean "${P}_ENGINE" "${cfg_ENGINE:-1}")` next to `toolchains_enabled`, before any engine query (design D1). Verify with `tests/test_alignment.py` (`test_core_reads_every_profile_setting`), and with a `tests/test_launcher.py` case: `FIXTURE_SHELL_ENGINE=maybe` exits with status 1, names the variable and its accepted values, and logs no engine call.
- [x] 1.2 Make the store argument of `container_options()` in `setup/engine.py` optional. Without it, add neither the `/var/lib/shared` mount nor the `hull-engine.store` label (design D2). Verify with `tests/test_engine.py` cases: the options without a store mount only the storage volume, the workspace and the CA bundle, and carry no store label; the options with a store are unchanged.
- [x] 1.3 In `launcher/core.sh`, check the engine image in phase 5 and start the engine in phase 6 whenever `engine_enabled` is 1. Pass the store only when `engine_store` is set. Make `CONTAINER_HOST`, `DOCKER_HOST` and the qualification check's `--engine` follow `engine_enabled` (design D1, D2). In the same task, set `FIXTURE_SHELL_ENGINE=0` and `FIXTURE_AGENT_ENGINE=0` as defaults of the shared launcher test harness, and remove them in the engine cases (design D8). Verify with `python3 -B tools/parallel_tests.py test_launcher`, with new or rewritten `LauncherEngineTests` cases for:
  - a library without images: an engine on the store, and both variables set;
  - `FIXTURE_SHELL_TOOLCHAINS=0`: an engine without a store mount or store label;
  - `FIXTURE_SHELL_ENGINE=0` with a library that holds images: no engine run, both variables unset, and a restricted check without `--engine`;
  - an old-format store: an engine without the store, and the warning saying the engine runs without library images.
- [x] 1.4 Poll the engine's readiness every 0.25 s within the existing 30-second budget (design D6). Verify with the engine readiness and timeout cases of `tests/test_launcher.py`, `bash -n launcher/core.sh` and `bash tools/shellcheck.sh .`.
- [x] 1.5 Document the engine in every session and the opt-out:
  - list `<P>_ENGINE` in `docs/templates/help/main.txt.tmpl`;
  - in `docs/templates/toolchains.md.tmpl`, rewrite the container tests section (engine by default, what `<P>_ENGINE=0` removes, the engine without the store under `<P>_TOOLCHAINS=0`), the "Live updates" line and the old-store sentence of "Upgrading Hull";
  - in the security guide template, the "No host Podman socket" item and the host `/sys` note;
  - in the Windows guide template, the delegation item;
  - in `docs/launcher-contract.md`, the session container engine paragraph.

  Run `python3 -I tools/render_docs.py`. Verify with `python3 -I tools/render_docs.py --check`, with `tests/test_alignment.py` (`test_help_documents_every_operator_setting`), and by checking that the rendered `help/main.txt` and `docs/toolchains.md` state the default, the opt-out and what a session without an engine lacks.

## 2. Empty Image Store at Launch

- [x] 2.1 Add the store initialization function to `setup/engine.py` (design D3). It creates the two overlay directories (`0700`) and their lock files (`0600`) with `O_NOFOLLOW`, creates only what is missing, never truncates, and refuses `.images` or `.images/storage` when it is a symbolic link or belongs to another user. Replace the inline skeleton of `engine_case()` in `network/qualify.py` with it. Verify with `tests/test_engine.py` cases for creation, a second run that changes nothing, a lock file whose content is kept, a symbolic link and a foreign owner (mocked `os.stat`). Verify the qualification engine case with `python3 -B tools/parallel_tests.py test_qualification`.
- [x] 2.2 Make `launch-env` in `setup/toolchains.py` initialize the store and print the `store` line whenever the store is not old-format, whether or not toolchains list images. Reword its old-format warning: the session's engine runs without library images. Verify with `tests/test_toolchains.py` launch-env cases:
  - a new library prints the `store` line and holds the skeleton;
  - a store directory without lock files is initialized;
  - a store with images keeps every file unchanged;
  - a `.images` symbolic link fails, naming the path;
  - an old-format store prints no `store` line and prints the new warning.
- [x] 2.3 Rewrite the engine paragraph of the generated `toolchains.md` (`GUIDE` in `setup/toolchains.py`): every session has an engine unless the operator started it without one, in which case `CONTAINER_HOST` is unset, and images added during a session are available at once. Verify with the `tests/test_toolchains.py` render case for an image toolchain.

## 3. Removal and Guidance Messages

- [x] 3.1 Reword the refusal of `deletable()` in `setup/toolchains.py` as in design D4, and update the removal bullet of `docs/templates/toolchains.md.tmpl`, then rerun `python3 -I tools/render_docs.py`. Verify with `tests/test_toolchains.py`: `test_image_removal_waits_for_idle_engines` checks the new message and the unchanged library, and a new case shows that engines without a store label do not block removal. Also run `python3 -I tools/render_docs.py --check`.
- [x] 3.2 Name `<P>_ENGINE=0` in the launcher's engine errors (missing image, start or readiness failure, budget and delegation states) and in `require_engine()` of `network/qualify.py`. Reword the `<P>_PODMAN=1` refusal (design D5). Verify with `tests/test_launcher.py` engine failure cases asserting `FIXTURE_SHELL_ENGINE=0` in each message, the `<P>_PODMAN=1` case, and a `tests/test_qualification.py` case for the `require_engine()` guidance.
- [x] 3.3 Drop `<P>_ENGINE` from the environment that `runtime_environment(..., overrides=False)` in `setup/common.py` gives to setup and smoke (design D7). Verify with a `tests/test_setup.py` case: a host `<P>_ENGINE=0` does not reach the smoke environment, while managed launches still inherit it.

## 4. Platform Forwarding and Runtime Checks

- [x] 4.1 Verify that the macOS and Windows entries forward `<P>_ENGINE=0` unchanged, with a `tests/test_macos_launcher.py` case and a `tests/windows/shim_tests.ps1` case, run with `python3 -B tools/parallel_tests.py test_macos_launcher` and `bash tools/powershell.sh .`.
- [x] 4.2 Set `HULL_CORE_ENGINE=0` as the runtime harness default in `tests/test_runtime.py`, and remove it in the engine cases (design D8). Replace `test_no_engine_without_library_images` with cases for:
  - an engine without library images;
  - the first image added during a session, then run in it without a restart;
  - an engine under `HULL_CORE_TOOLCHAINS=0`;
  - no engine under `HULL_CORE_ENGINE=0`.

  Run `bash tests/run-runtime.sh` and record the result in `docs/validation.md`. If the session cannot run the mode, or a case needs more containers than the session allows, record it as unavailable with the reason.

## 5. Integration Verification

- [x] 5.1 Add the `CHANGELOG.md` entries under `## [Unreleased]`: `Changed` for the engine in every session and for `<P>_TOOLCHAINS=0`, which now keeps the engine, and `Added` for `<P>_ENGINE`. Verify that `CHANGELOG.md` names the variable and the changed meaning of `<P>_TOOLCHAINS=0`.
- [x] 5.2 Add a follow-up entry to `openspec/workspace-history/memory/open-items.md` for a finer removal rule: refuse only while an engine has containers of the image. Update the file's `Updated:` line and its line in the memory index. Verify that the entry names this change.
- [x] 5.3 Run what `python3 -I tools/select-tests.py` prints for the changed files, with independent checks in parallel Haiku subagents. Give each one a prepared script, its own scratch directory and its own log under `.scratch/always-start-session-engine/`. Also run `git diff --check`, `python3 -I tools/legacy-names.py .`, `bash tools/shellcheck.sh .` and `openspec validate always-start-session-engine --strict`. Check each report against its log, then record in `docs/validation.md` the selection output with its `map sha256`, the S1 and S2 results, and every result or unavailable check. Confirm that no failure is caused by the change.

## Workflow follow-up

- Archive the change in `hull-core` once implemented and verified.
- Tag a new `hull-ref-*` release and propagate the shared files to `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz` and `hull-slate` with `tools/propagate.py` (dry run first, then `--apply`). Each adoption carries the changelog entries for its wrapper, and sets `<P>_ENGINE=0` as the default of its own `tests/test_wrapper.py`, `tests/test_runtime.py` and `tests/test_network_runtime.py` harnesses (design D8), as `hull-core` does; its engine cases opt in.

## Follow-up after closure

- Runner modes on WSL and on the native Linux host, including the default mode, `--network`, `--setup-runtime` and `--qualification`, at the product release that carries the new reference tag.
- Operator check on the macOS host: with a new library, open a session, add the first image toolchain from another shell, and run it in that session without a restart.
- Operator check on a Windows host (PowerShell 5.1): a session without an engine through `$env:<P>_ENGINE='0'`, and a default session with an engine.
- Startup time of a default session and of one with `<P>_ENGINE=0`, unrestricted and offline, on the native Linux host, on WSL and on the macOS host once a release carries this change, recorded next to the S2 results.
