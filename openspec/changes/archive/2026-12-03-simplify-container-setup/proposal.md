# Proposal

## Why

Routine setup asks people to make decisions that usually have useful defaults. On Windows and macOS, several of the paths and the Podman endpoint belong to the Linux machine, where they are unfamiliar to someone running the command from the host.

## What Changes

- **BREAKING** Make `--container-setup` the short interactive workflow for memory, CPU, process limits and optional CA trust. Automatically refresh prepared artifacts and apply the displayed setup plan. Enable YOLO for profiles that support it.
- Add `--container-advanced-setup` on Linux, Windows and macOS for the choices and explicit maintenance review offered by the current questionnaire.
- Select `provider` in basic setup for profiles with provider support and `mirror` for the other profiles. Record explicit acknowledgement once per mode in the protected installation and share it between the two setup commands. If the required service is unavailable, basic setup stops with guidance.
- Resolve machine-local paths automatically in basic setup. Explain the machine filesystem when asking for a CA bundle or offering advanced path overrides. Windows `--container-install` uses basic setup.

## Capabilities

### New Capabilities

### Modified Capabilities

- `container-setup` — Basic and advanced questionnaires, mode defaults and acknowledgement, service behavior, resource and CA prompts, and setup-scoped maintenance.
- `macos-launcher` — Dispatch both setup commands into the selected guest and update the managed Mac command after successful setup.
- `windows-launcher` — Dispatch both setup commands into the selected WSL machine and describe them in help.
- `windows-installation` — Run basic setup on install and expose both setup commands through the installed copy.

## Impact

The reference implementation affects `setup/`, Linux argument dispatch, the macOS transport, the Windows shim, setup guides and setup tests. The reference release supplies the shared changes to the agent wrappers through the normal propagation process.
