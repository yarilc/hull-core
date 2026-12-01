# Tasks

## 1. Staged release files in restricted sessions

- [x] 1.1 In `launcher/core.sh`, create a private stage directory beside the release for each restricted launch, pass it to `agent-args` with `--stage` and remove it at shutdown. In `network/session.py agent-args`, require a fresh private stage directory of that name beside the installation. Stage in it every release file bound into a restricted session, and mount each copy `ro,Z`:
  - the guard, after checking it against the preflight digest, with an executable mode;
  - `resolv.conf`;
  - in mirror and provider modes, `relay.py`, `mux.py` and `revisions.py`;
  - for the qualification probe in mirror and provider modes, `qualification_probe.py` and `qualification_runtime.py`.

  Keep the offline qualification probe's own staging, and pass the stage directory in `tests/provider_session.py`. Verify in `test_session.py`:
  - the staged copies and modes in offline, mirror and provider modes and for the probe;
  - refusal of a guard whose digest changed after preflight;
  - refusal of a stage directory that is not fresh, private or beside the installation;
  - that no installation path is mounted directly;
  - that the copies stay inside the stage directory.

  Verify in `test_launcher.py` that restricted launches create the stage directory beside the release and remove it at shutdown, and that unrestricted launches create none. Update the launcher tests that assert the restricted arguments.

## 2. Launch labeling and checks

- [x] 2.1 In `launcher/core.sh`, read `{{.Host.Security.SELinuxEnabled}}` from the verified engine. When it is true:
  - give the shared container label (`container_file_t`, level `s0`) to each state directory the launch itself creates, before creating its children;
  - then require every mounted state directory (writable or read-only) and the toolchain library to carry that label or lie on a filesystem with a fixed `context=` mount option. Otherwise stop before container creation, naming the directory and suggesting `--container-setup` or the exact `chcon` command.

  Pass the SELinux state to `setup/toolchains.py launch-env`, which labels a library it creates before writing its index. Verify in `test_launcher.py` and `test_toolchains.py` with stub `stat`, `findmnt` and `chcon` commands:
  - labeling of a new state directory;
  - acceptance of labeled and fixed-context directories;
  - refusal of an unlabeled existing directory, without `chcon` or relabel options;
  - a new library labeled before its index;
  - no label query or `chcon` call with SELinux disabled.

## 3. Setup labeling

- [x] 3.1 In `setup/setup.py`, read `selinuxEnabled` from the verified engine. When it is true:
  - list in the plan each planned state directory and the toolchain library that does not exist yet or is not container-accessible, under the existing apply consent;
  - after `prepare_state`, create the library with `prepare_library`;
  - label each listed directory with `chcon -R -t container_file_t -l s0`;
  - record one preparation effect per labeled directory;
  - label the disposable smoke workspace before the smoke check.

  Never list or label operator workspaces. Verify in `test_setup.py`:
  - the plan lines and effects on an SELinux engine;
  - no labeling for already accessible or fixed-context directories, or with SELinux disabled;
  - cancelled consent labeling nothing;
  - a failing `chcon` stopping setup with its error.

## 4. Documentation

- [x] 4.1 Update the README's security policy and toolchain sections, `docs/setup.md`, `docs/launcher-contract.md` and the security section of `AGENTS.md`. They must say that:
  - launches label only the copies and directories they create;
  - setup labels wrapper-owned directories on SELinux hosts with consent;
  - operator workspaces are never relabeled;
  - SELinux and AppArmor enforcement remain untested for the tools in the library.

  Verify the text against the implemented behavior and the delta specs.

## 5. Working session validation

- [x] 5.1 Run the session, launcher, wrapper, toolchains, qualification, setup, setup wrapper, macOS launcher and alignment suites in the working session, along with `bash -n` on `launcher/core.sh`, `git diff --check` and strict validation of this change.
  - Run a real Podman smoke on this SELinux-disabled engine: a container started from staged `ro,Z` copies, and a `label=` option that is accepted and ignored.
  - In `docs/validation.md`, record the results and the unavailable enforcing-SELinux checks in a new `sandbox-ref-44` section, and add the Apple Silicon follow-up result to the `sandbox-ref-43` section.

## Follow-up after closure

- On the Apple Silicon Podman Machine with `getenforce` reporting `Enforcing`, run fresh offline `--container-setup`. Record the plan's labeling lines and effects, the smoke check, release activation and an ordinary session that writes its configuration and uses an added toolchain. Then run `restorecon` on the state directory and confirm that the next launch stops with guidance. Record the stage and AVC evidence for any additional failure.
- Run mirror and provider sessions, and a session with an image toolchain and its container engine, on the same guest.
- After the `sandbox-ref-44` tag, run unit discovery and the `--qualification`, `--setup` and `--setup-runtime` modes on WSL and native Linux.

## Workflow follow-up

- When asked, sync the delta specs, archive the change, commit it on its branch, merge it into `main` and tag the merge `sandbox-ref-44`.
- Propagate the reference tag to the sibling wrappers with `tools/propagate.py` in their own adoption changes.
