# Tasks

## 1. macOS setup guidance

- [x] 1.1 In `launcher/core.sh`, when `WRAPPER_MACOS_INSTALLATION` is not empty and the Windows entry is not in use, set the setup step to `run <AGENT_WRAPPER> --container-setup from its checkout on the Mac`. Make the state and toolchain label refusal say to run its `chcon` command inside the machine (`podman machine ssh`). Keep the Windows and Linux text unchanged. In `docs/launcher-contract.md`, document the macOS step in the core's setup guidance paragraph and in the SELinux rule.

  Verify in `test_launcher.py`, with the macOS variable set:
  - a restricted launch without a protected installation names `fixture-shell.sh --container-setup` from its checkout on the Mac, and names neither the wrapper path, `bash ` nor the managed launcher;
  - a label refusal, with the stub SELinux tools, names the same step and the machine;
  - an empty variable keeps the Linux step.

  Run `test_launcher` and `test_wrapper`.

## 2. Documentation

- [x] 2.1 In the README's "Standard security policies" section and in `docs/setup.md`, state that:
  - a plain `restorecon` keeps the customizable `container_file_t` label;
  - `restorecon -F` or a forced relabel resets it, after which the next launch stops with the setup guidance.

  In the README, move the sentences on internal sandbox failures, `bwrap --version` and the validation link back to the end of the security policy paragraph. Check the text against the recorded follow-up output, and run `git diff --check`.

## 3. Working session validation

- [x] 3.1 Run the launcher, wrapper, macOS launcher and alignment suites in the working session, along with `bash tools/shellcheck.sh .`, `bash -n launcher/core.sh`, `git diff --check` and strict validation of this change. Then update the records:
  - In the `sandbox-ref-44` section of `docs/validation.md`, add the Apple Silicon follow-up results:
    - setup labels and smoke check;
    - a session that wrote its configuration and read `/toolchains`;
    - `node24` added and run;
    - a plain `restorecon` that kept the labels;
    - the refusal after `restorecon -F`, which named the guest release path.
  - Record the working-session checks in a new `sandbox-ref-45` section.
  - Update the reference row in `docs/network-contract.md`.

## Follow-up after closure

- On the Apple Silicon Podman Machine, update the installation with `--container-setup` from the checkout. Reset the configuration directory's label with `restorecon -F -R`. Confirm that a launch from the Mac stops with the Mac setup step and the machine hint for `chcon`. Then restore the label with the suggested command and confirm that the next launch starts.
- Carried from `sandbox-ref-44`: on the same guest, a mirror session and a session with an image toolchain and its container engine; provider sessions through an agent wrapper after its adoption.
- After the `sandbox-ref-45` tag, run unit discovery and the `--qualification`, `--setup` and `--setup-runtime` modes on WSL and native Linux.

## Workflow follow-up

- When asked, sync the delta spec, archive the change, commit it on its branch, merge it into `main` and tag the merge `sandbox-ref-45`.
- Propagate the reference tag to the sibling wrappers with `tools/propagate.py` in their own adoption changes.
