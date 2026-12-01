# Tasks

## 1. Session directory label

- [x] 1.1 In `launcher/core.sh core_create_start`, call `label_new_directory` on the new session directory right after `mktemp -d`, before anything is written into it, when the engine reports SELinux enabled. This covers offline, mirror and provider launches and qualification probes. In `docs/launcher-contract.md`, add the session directory to the SELinux rule and to the private session directory row.

  Verify in `test_launcher.py`, with the stub SELinux tools:
  - offline and mirror launches label the empty session directory once, before `mirror.json` or any other session file exists;
  - a qualification probe labels its session directory and still checks no state directory;
  - a failing `chcon` stops the launch before any container call and removes the session directory;
  - no label call happens with SELinux disabled.

  Run `test_launcher` and `test_wrapper`.

## 2. Gate and proxy start

- [x] 2.1 In `network/qualify.py qualify`, when `identity['platform']['selinux']` is true, give the new scratch directory the shared label with `chcon -t container_file_t -l s0` before writing into it. A failure is a gate error with `chcon`'s message.

  Verify in `test_qualification.py`, with a `chcon` stub:
  - the scratch directory is labeled once while empty, with SELinux enabled;
  - nothing is labeled with SELinux disabled;
  - a failing label stops the gate before any engine call, and cleanup removes the scratch directory.
- [x] 2.2 In `network/session.py start`, mount the TLS fixture's `qualification_proxy.py` from a staged copy in the session directory (`staged_mounts`, mode `0400`, `ro,Z`) instead of from the installation.

  Add the readiness diagnostics of design decision 4:
  - while waiting, a bounded state query at most every 0.5 seconds;
  - on an exited proxy, stop at once with `egress proxy exited before readiness (status N); last output: ...`, from a bounded, sanitized `podman logs --tail 20`;
  - a failed state query does not end the wait;
  - a proxy still running at the deadline gets the existing deadline report.

  Update `network/README.md`. Verify in `test_session.py` with the fake engine:
  - the staged fixture copy and that no installation path is mounted;
  - an exiting proxy reported within a second, with its status and sanitized tail (control characters, escape sequences, a long line and more than 20 lines);
  - an unchanged call sequence when readiness appears at once;
  - the deadline report for a running proxy;
  - a failing state query.

## 3. Documentation

- [x] 3.1 In the README's "Standard security policies" section, state the following:
  - on SELinux engines every launch labels the session directory it creates, and the gate labels its own scratch directory;
  - mirror and provider proxies, the agent's transport and the session engine's `hosts` file depend on these labels;
  - provider mode uses the same paths;
  - confined containers can neither read nor write unlabeled home files.

  Check the text against the implemented behavior and the delta specs, and run `git diff --check`.

## 4. Working session validation

- [x] 4.1 Run the session, launcher, wrapper, qualification, setup, setup wrapper, toolchains, macOS launcher and alignment suites in the working session. Also run `bash tools/shellcheck.sh .`, `bash -n launcher/core.sh`, `git diff --check` and strict validation of this change, and compile the changed host modules with Python 3.9. In `docs/validation.md`:
  - in the `sandbox-ref-45` section, keep the Apple Silicon follow-up results already recorded on `main`, and add the mirror setup failure with its AVC and event evidence;
  - record the working-session checks and unavailable checks in a new `sandbox-ref-46` section;
  - update the reference row in `docs/network-contract.md`.

## Follow-up after closure

- On the Apple Silicon Podman Machine with SELinux `Enforcing`, run fresh `--container-setup` in mirror mode and record:
  - the shared, isolated and TLS qualification phases;
  - a mirror session with an approved read and a denied request;
  - an exiting proxy report, if any.

  Record the stage and AVC evidence for any additional failure.
- On the same guest, run a session with an image toolchain and its container engine.
- Provider mode: run `tests/run-runtime.sh --network` in the guest, which has never run there. Or run a provider setup and session through a sibling wrapper after it adopts `sandbox-ref-46`.
- After the `sandbox-ref-46` tag, run unit discovery and the `--qualification`, `--setup` and `--setup-runtime` modes on WSL and native Linux.

## Workflow follow-up

- When asked, sync the delta specs, archive the change, commit it on its branch, merge it into `main` and tag the merge `sandbox-ref-46`.
- Propagate the reference tag to the sibling wrappers with `tools/propagate.py` in their own adoption changes.
