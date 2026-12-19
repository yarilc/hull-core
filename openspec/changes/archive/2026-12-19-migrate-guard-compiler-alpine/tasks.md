# Tasks

## 1. Upstream admission

- [x] 1.1 Recheck the guard compiler Alpine line under the family admission policy and record the result in `docs/validation.md`. Read the Alpine and APK package changes across the migration, confirm the platform index and static compiler dependencies, and record the supported candidate. Verify that the entry contains the sources, timestamps, version or digest, and the decision. When the input is held, defer the pin change until a candidate is admitted.

## 2. Pin update and session verification

- [x] 2.1 Move `network/guard-build.Containerfile` to the admitted multi-architecture index. Refresh the Alpine 3.20 children used by the Windows and runtime smoke fixtures with verified replacement artifacts. Inspect the input diff and confirm that each changed source, version and digest matches the evidence from task 1.1.
- [x] 2.2 Run the selected `test_image_pins`, `test_setup`, and `--guard` modes. Verify both architecture build inputs and record guard artifact identity, runner modes and any unavailable architecture. Run `python3 -I tools/select-tests.py` for the actual changed paths and include its output and map SHA-256 in the validation entry. Verify `git diff --check` and that the dated validation entry records the decision, previous and selected pin, supported checks, and reasons for any unavailable checks.

## Follow-up after closure

- At the reference release, verify production guard runs and the Windows validation fixture on operator hosts, then follow normal wrapper adoption.
- On WSL and on the native Linux host, build the guard toolchain and runtime image from these pins and run the seven selected runner modes, `--guard` in full. Record the toolchain image ID and guard SHA-256 for each architecture, and confirm that the static-PIE guard passes the production filter and Landlock cases.
- On an `x86_64` host, confirm `test_setup`'s `test_recipe_acquisition_preserves_pins_and_build_failure` with the new Alpine index.
