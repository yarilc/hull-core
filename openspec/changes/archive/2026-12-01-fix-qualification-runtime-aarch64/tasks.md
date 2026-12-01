# Tasks

## 1. Native syscall numbers in the guarded runtime checks

- [x] 1.1 In `network/qualification_runtime.py`, call the truncation check through the native `socket` syscall mapping instead of the x86_64 number 41. Add a static test in `test_qualification.py` that inspects every raw `libc.syscall` and `syscall_denied` call in the runtime program. A literal number must be one shared by x86_64 and aarch64 (`io_uring_setup`, `io_uring_enter`, `io_uring_register`, `pidfd_getfd`); any other number must come from the per-architecture `socket` mapping. Verify that the test passes and that it fails with the old literal 41 restored.

## 2. Working session validation

- [x] 2.1 Run the qualification, session, launcher, wrapper, setup, setup wrapper, macOS launcher and alignment suites, `git diff --check` and strict validation of this change in the working session. Compile the changed program with Python 3.9. Record the results and the unavailable installed gate checks under `sandbox-ref-43` in `docs/validation.md`, and record the `sandbox-ref-42` Apple Silicon follow-up result in its section.

## Follow-up after closure

- On the Apple Silicon Podman Machine, verify `getenforce` reports `Enforcing` and run fresh offline `--container-setup`. Record the guarded evidence in both state layouts, report publication, the ordinary setup smoke and release activation. Record the stage and AVC evidence for any additional failure.
- After the `sandbox-ref-43` tag, run unit discovery and the `--qualification`, `--setup` and `--setup-runtime` modes on WSL and native Linux.

## Workflow follow-up

- When asked, archive the change, commit it on its branch, merge it into `main` and tag the merge `sandbox-ref-43`.
- Propagate the reference tag to the sibling wrappers with `tools/propagate.py` in their own adoption changes.
