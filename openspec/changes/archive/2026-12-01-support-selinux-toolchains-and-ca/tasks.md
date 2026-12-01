# Tasks

## 1. SELinux handling in the toolchain library

- [x] 1.1 In `setup/toolchains.py`:
  - Add `create=True` to `prepare_library(path, avoid, *, create=True)` and pass `create=False` from `listing()`, `remove()`, and `verify()` so those commands never create an unlabeled missing library directory; update `listing()`, `remove()`, and `verify()` to handle an absent library cleanly (zero engine calls in `listing()`).
  - Add `selinux_enabled()` querying `podman info --format '{{.Host.Security.SELinuxEnabled}}'` (bounded with `timeout=10`, strict `'true\n'` / `'false\n'` check) and `ensure_selinux_library(library, created, env)` following design decision 1:
    - in `add()`, when SELinux is enabled and `add` created the library, label the empty directory with `label_for_containers(library)` before locking or staging (removing the empty directory if labeling fails);
    - in `add()` and `verify()`, when SELinux is enabled and an existing library is not `container_accessible(library)`, stop before any fetch or container operation without relabeling it, printing platform-aware setup and `chcon -R -t container_file_t -l s0` guidance (Linux, macOS `WRAPPER_MACOS_INSTALLATION`, and Windows `WRAPPER_WINDOWS_ENTRY`).
  - Update `README.md` toolchain/security notes for SELinux library handling in `--container-toolchain add`/`verify`.
  - Extend `tests/test_toolchains.py` (`Engine` fake SELinux support + new cases for newly created library labeling, failed `chcon` cleanup, existing unlabeled library refusal in `add` and `verify`, macOS/Windows guidance, existing labeled/fixed-context acceptance, SELinux disabled no-op, invalid `SELinuxEnabled` response, and non-creating `list`/`remove`/`verify`) and verify with `python3 -m unittest discover -s tests -p test_toolchains.py -v`.

## 2. Staged host CA bundle in launcher and setup

- [x] 2.1 In `launcher/core.sh`:
  - Extract `core_selinux_state` from `core_engine_session` so `core_build_image` can query SELinux state only when `build_only == 1` and `ca_bundle` is non-empty.
  - In `core_create_start`, after `$session_dir` is created and labeled on SELinux engines, stage a private `0400` copy of `"$ca_bundle"` at `"$session_dir/ca-bundle.pem"` (via fresh file creation so it inherits `container_file_t:s0`), mount that copy read-only at `"$AGENT_HOME/ca/bundle.pem:ro"`, and pass it as `--ca-bundle` to `setup/engine.py options` in `core_engine_start`; keep passing the original host path `"$ca_bundle"` to `network_inputs`.
  - In `core_build_image`, when `ca_bundle` is non-empty, stage a private `0400` copy in a temporary directory (labeled with `label_new_directory` when `selinux_enabled == 1`), pass `--secret "id=build-ca,src=$build_ca_stage/build-ca.pem"` to `podman build`, and remove `$build_ca_stage` after the build and on error/signal/exit (including failing `chcon` before `podman build`).
  - Update `docs/launcher-contract.md` and `README.md` (host CA trust and SELinux sections) to document staged CA copies for sessions and builds.
  - Update and extend `tests/test_launcher.py` (`test_ca_mount_and_security_policy`, `test_runtime_build_receives_host_ca_only_when_trusted`, plus new SELinux cases verifying staged session CA copy `0400`/bytes/cleanup, staged engine CA copy, staged `build-ca` labeling and cleanup on `--container-build` and on-demand builds, failing `chcon` stopping build before `podman build`, and non-relabeling of the host CA file) and verify with `test_launcher.py` and `test_wrapper.py`.

- [x] 2.2 In `setup/setup.py`:
  - Thread `selinux=False` (keyword-only default) from `main()` through `prepare_artifacts(..., selinux=selinux)` into `build_image(..., selinux=selinux)`.
  - In `build_image()`, when `ca_bundle` is non-empty, stage a private `0400` copy at `<tmp>/build-ca.pem` inside a `tempfile.TemporaryDirectory`, label the empty temporary directory with `label_for_containers(stage)` when `selinux and not container_accessible(stage)`, pass `--secret id=build-ca,src=<staged>` to `podman build`, and let the context manager clean up on success or failure.
  - Update `docs/setup.md` where host CA trust and SELinux setup behavior are documented.
  - Add unit tests in `tests/test_setup.py` covering `build_image` staged `build-ca` secret (mode `0400`, exact bytes, temp cleanup on success and failure, SELinux labeling when `selinux=True`, no label call when `selinux=False`, and `prepare_artifacts` forwarding `selinux`) and verify with `test_setup.py` and `test_setup_wrapper.py`.

## 3. Explicit nested container label setting in session engine

- [x] 3.1 In `launcher/engine/containers.conf`, add `label = false` under `[containers]` with a concise comment explaining why nested SELinux labeling is disabled inside the `label=disable` engine container. Update `tests/test_engine.py` (`configuration_violations` and `test_configuration_keeps_private_namespaces`) to require `label = false` and reject its removal or `label = true`, and update `README.md` / `docs/launcher-contract.md` if needed. Verify with `python3 -m unittest discover -s tests -p test_engine.py -v`.

## 4. Integration verification and validation record

- [x] 4.1 Run the full working-session verification suite across all changed shared modules and contracts:
  - unit tests: `test_toolchains.py`, `test_launcher.py`, `test_wrapper.py`, `test_setup.py`, `test_setup_wrapper.py`, `test_engine.py`, `test_session.py`, `test_qualification.py`, `test_macos_launcher.py`, `test_alignment.py`, `test_image_pins.py`, `test_dependency_mirror.py`, `test_mirror_profiles.py`;
  - static and compatibility checks: `bash tools/shellcheck.sh .` (or `bash -n launcher/core.sh` if the ShellCheck image is unavailable in the session), `git diff --check`, `openspec validate support-selinux-toolchains-and-ca --strict`, and Python 3.9 syntax compilation (`py_compile`) of `setup/toolchains.py` and `setup/setup.py`;
  - record working-session results, unavailable checks, and follow-up checklist in `docs/validation.md` (new `sandbox-ref-48` section) and update the reference row in `docs/network-contract.md`.

## Follow-up after closure

- On the Apple Silicon Podman Machine with SELinux `Enforcing`:
  - rerun `--container-setup` (confirming engine image rebuild with `label = false`) and test with a custom host CA bundle stored under `$HOME` (`default_t`) across setup build, smoke, and an interactive session;
  - run `--container-toolchain add` targeting a new custom `SANDBOX_CONTAINER_TOOLCHAINS_DIR` (confirming automatic labeling of the empty directory) and verify refusal with `chcon` guidance on an existing unlabeled directory;
  - run the ARM64 nested `systemd` check from `docs/setup.md` (Rocky Linux 9 ARM64 init image `sha256:6e04b867...`) to validate `--systemd=always`, `systemctl is-system-running`, `systemd-run`, and `journalctl` under SELinux `Enforcing`;
  - verify ELF binary execution (`execute` + `map`) inside a shared Mac `virtiofs` (`context=nfs_t`) workspace during a confined session.
- After the `sandbox-ref-48` tag, run unit discovery and the `--qualification`, `--setup`, and `--setup-runtime` modes on WSL and native Linux.

## Workflow follow-up

- When asked, sync the delta specs, archive the change, commit it on its branch, merge into `main`, and tag `sandbox-ref-48`.
- Propagate the reference tag to the five sibling wrappers via `tools/propagate.py` together with the upcoming Phase 2 rollout.
