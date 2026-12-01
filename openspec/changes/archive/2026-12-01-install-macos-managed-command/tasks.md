# Tasks

## 1. Installed copy and managed command on the Mac

- [x] 1.1 In `launcher/macos/entry.py`, implement design decisions 1 to 7:
  - the fixed Mac installation and command paths;
  - the pre-check of the command path before the guest is contacted;
  - `WRAPPER_MACOS_COMMAND` in the setup request environment only;
  - after a guest exit status of 0, the private copy of the `MANIFEST` bytes read once, the atomic `current` replacement and the managed dispatcher;
  - no new copy when running from the current installed copy;
  - the failure report after guest activation;
  - the installation, `current` link and command in the protected set;
  - the `PATH` guidance for `~/.zshrc`.

  Verify in `test_macos_launcher.py` with a synthetic home containing a space, a stubbed machine and a stubbed transport:
  - a first setup writes the copy (bytes and modes), `current` and the exact dispatcher, and prints the command, plus the guidance only when the directory is not on `PATH`;
  - a guest exit status of 1 or 130 writes nothing;
  - a foreign file, a symlink or a foreign-content command stops setup before the transport is called;
  - a second setup from another checkout moves `current` and keeps the command;
  - setup from the installed copy installs no new copy;
  - a write failure after a successful guest setup returns 1 with the message and keeps the previous copy and command;
  - `WRAPPER_MACOS_COMMAND` appears only in setup requests;
  - a workspace overlapping the installation or the command is refused;
  - the dispatcher runs the installed entry with the exact arguments.

## 2. Setup plan and last step

- [x] 2.1 In `setup/setup.py`, when `WRAPPER_MACOS_COMMAND` is set:
  - print `macOS command: <path> (installed copy in ~/.local/lib/<name>/current, written on the Mac after activation)` in the plan;
  - make the last step `Start sessions with <path> from a shared project directory.`

  Keep the current macOS text without the variable. Verify in `test_setup.py` that the plan line and the last step follow the variable, and that Linux and Windows output is unchanged.

## 3. Documentation

- [x] 3.1 Update the README macOS section, the macOS part of `docs/setup.md` and the macOS line of `AGENTS.md`. They must cover:
  - the managed command and the installed copy;
  - starting sessions by name from a shared project;
  - the `~/.zshrc` line;
  - the guest's own managed command;
  - updating by rerunning setup from a newer checkout;
  - removing the command and copy by hand.

  Check the text against the implemented behavior and the delta spec.

## 4. Working session validation

- [x] 4.1 Run the macOS launcher, setup, setup wrapper, launcher and alignment suites in the working session. Also run `bash tools/shellcheck.sh .`, `git diff --check` and strict validation of this change, and compile `launcher/macos/entry.py` and `setup/setup.py` with Python 3.9.

  In `docs/validation.md`:
  - keep the `sandbox-ref-46` Apple Silicon follow-up results already recorded on `main`;
  - record the working-session checks and the unavailable checks in a new `sandbox-ref-47` section.

  Update the reference row in `docs/network-contract.md`.

## Follow-up after closure

- On the Apple Silicon Mac, run `--container-setup` from the checkout. Record:
  - the plan line and the command and `PATH` messages;
  - a session started by name from a shared project with `~/.local/bin` on `PATH` in a new zsh;
  - a session after the checkout is moved;
  - a second setup from an updated checkout that moves `current`;
  - a refused setup with an unrelated file at the command path.
- After the `sandbox-ref-47` tag, run unit discovery and the `--qualification`, `--setup` and `--setup-runtime` modes on WSL and native Linux.

## Workflow follow-up

- When asked, sync the delta spec, archive the change, commit it on its branch, merge it into `main` and tag the merge `sandbox-ref-47`.
- Propagate the reference tag to the sibling wrappers with `tools/propagate.py` in their own adoption changes.
