# Proposal

## Why

The `sandbox-ref-44` follow-up on the Apple Silicon Podman Machine, with SELinux `Enforcing`, found two defects:

- **Setup guidance points into the guest.** After `restorecon -F` on the configuration directory, a launch from the macOS entry stopped before container creation, as intended. The guidance it gave was `run bash /var/home/core/.local/lib/sandbox-container/releases/<id>/sandbox-container.sh --container-setup and use the managed launcher`. That is the release path inside the guest, which a Mac user does not run. The launcher builds this step from the wrapper path it was invoked with, and has a special case only for the Windows entry. Every "setup required" refusal on macOS has the same defect, which predates `sandbox-ref-44`.
- **The documentation overstates `restorecon`.** A plain `restorecon -R` left the labels in place, reporting `not reset as customized by admin`, because `container_file_t` is a customizable type in the targeted policy. Only `restorecon -F` or a forced relabel resets it. README and `docs/setup.md` say that any `restorecon` makes the next launch stop.

## What Changes

- **macOS setup guidance.** When the launcher runs for the macOS entry, the setup step in its refusals names `<wrapper>.sh --container-setup` from the wrapper's checkout on the Mac. This covers the "setup required" refusals and the state and toolchain label refusal. The label refusal also says to run its `chcon` command inside the machine (`podman machine ssh`). Linux and Windows guidance stays as it is.
- **Documentation:**
  - README and `docs/setup.md` state that a plain `restorecon` keeps the customizable `container_file_t` label, and that `restorecon -F` or a forced relabel resets it;
  - the README sentences on internal sandbox failures return to the security policy paragraph they belong to (`sandbox-ref-44` moved them below the SELinux text);
  - `docs/launcher-contract.md` documents the macOS step next to the Windows one.
- **Validation.** Record the `sandbox-ref-44` follow-up results in its section of `docs/validation.md`, and the working-session checks for closure as `sandbox-ref-45`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `macos-launcher`: the managed installation requirement gains a scenario: setup guidance from a macOS launch names the macOS entry's setup and the machine for label commands.

## Impact

Affected areas:

- **Launcher:** the setup step in `launcher/core.sh`, which uses the `WRAPPER_MACOS_INSTALLATION` value that the macOS guest already passes to the wrapper. Tests are in `tests/test_launcher.py`.
- **Documentation:** README, `docs/setup.md`, `docs/launcher-contract.md` and `docs/validation.md`.

Unchanged: the label checks and labeling, the macOS entry and guest handoff, and the guidance on Linux and Windows. `launcher/core.sh` is shared, so the sibling wrappers adopt the change through `tools/propagate.py`.
