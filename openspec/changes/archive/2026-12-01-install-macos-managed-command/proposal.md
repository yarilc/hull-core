# Proposal

## Why

On Linux and WSL, guided setup installs a managed command in `~/.local/bin`, and the Windows entry installs its own copy and puts it on the user `PATH`. On macOS, sessions start only from the checkout's `sandbox-container.sh`, invoked by its absolute path. The `~/.local/bin` command that setup writes lives inside the Podman Machine, where only the macOS guest bootstrap uses it.

The operator wants the same experience on the Mac: run the wrapper by name from any shared project. The command should keep working when the checkout moves or changes, as on the other platforms.

## What Changes

- **Installed copy on the Mac.** After setup from the macOS entry has activated the guest release, the entry installs a private copy of the setup inputs on the Mac, in `~/.local/lib/<name>/releases/<id>`. It then points `~/.local/lib/<name>/current` at that copy. A rerun from a newer checkout installs a new copy and moves `current` atomically. A rerun from the installed copy keeps it.
- **Managed command.** The entry writes `~/.local/bin/<name>`, a small script marked as managed by setup that runs the installed copy's entry. An unrelated file at that path stops setup before the guest is contacted.
- **Consent and messages.** The guest's setup plan lists the macOS command, and the existing apply consent covers it. Setup's last step names the command instead of the checkout entry. When `~/.local/bin` is not on the Mac `PATH`, the entry prints the `export` line and asks the operator to add it to `~/.zshrc`. Setup never edits shell startup files.
- **Failures.** A failed, declined or cancelled guest setup changes nothing on the Mac. If the Mac installation fails after the guest release was activated, the entry reports it, exits non-zero and leaves the previous command and copy in place.
- **Protection.** The installed copy and the command join the macOS entry's protected paths, so no session can mount them writable.
- **Documentation and validation:**
  - Update the README macOS section, `docs/setup.md` and `AGENTS.md`.
  - Commit the `sandbox-ref-46` Apple Silicon follow-up results, still uncommitted on `main`.
  - Record the working-session checks as `sandbox-ref-47`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `macos-launcher`: a new requirement for the managed command and installed copy on the Mac. The README requirement gains the command and the `PATH` guidance.

## Impact

Affected areas:

- **macOS entry:** setup handling, installation and protected paths in `launcher/macos/entry.py`.
- **Setup:** the plan line and last step on macOS in `setup/setup.py`.
- **Tests:** `tests/test_macos_launcher.py` and `tests/test_setup.py`.
- **Documentation:** README, `docs/setup.md`, `AGENTS.md` and `docs/validation.md`.

Unchanged:
- the guest installation, the guest's managed command and its questionnaire question;
- the guest launch request format;
- Linux, WSL and Windows.

The files are shared, so the sibling wrappers adopt the change through `tools/propagate.py`. Their macOS command is named after their profile.
