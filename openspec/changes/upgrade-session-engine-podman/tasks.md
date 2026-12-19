# Tasks

## 1. Upstream admission

- [ ] 1.1 Recheck the Podman session engine under the family admission policy and record the result in `docs/validation.md`. Verify the immutable index, its architecture children and Quay publication time. Check Podman release notes and advisories affecting rootless nested engines. Verify that the entry contains the sources, timestamps, version or digest, and the decision. When the input is held, defer the pin change until a candidate is admitted.

## 2. Pin update and session verification

- [ ] 2.1 Update the `FROM` tag and digest together in `launcher/engine/Containerfile` and refresh any expected version derived by its tests. Inspect the input diff and confirm that each changed source, version and digest matches the evidence from task 1.1.
- [ ] 2.2 Run the selector, `test_engine`, `test_toolchains`, the available nested systemd and qualification modes, and confirm the candidate image reports Podman 6.2.1. Record failures or unavailable modes in `docs/validation.md`. Run `python3 -I tools/select-tests.py` for the actual changed paths and include its output and map SHA-256 in the validation entry. Verify `git diff --check` and that the dated validation entry records the decision, previous and selected pin, supported checks, and reasons for any unavailable checks.

## Follow-up after closure

- Use the normal reference release and wrapper adoption path for the shared engine file. Repeat the engine modes during the host release runs.
