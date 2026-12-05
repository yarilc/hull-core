# Proposal

## Why

The private Podman engine runs container-based tests with the same limits as the agent, even though several test containers can share that engine. Operators also need to see the capacity of the shared Podman Machine when choosing the limits of an individual sandbox.

## What Changes

- Raise the sandbox defaults to 4 CPUs, 6 GiB of RAM, and 1024 tasks. Keep the existing precedence of explicit launch overrides and saved settings.
- Derive the private engine's budget at launch from the effective sandbox settings. Subtract 2 CPUs and 2 GiB and round 90% of the task budget down. Warn when an engine minimum changes a calculated limit. Use a minimum of 128 tasks and propose CPU and memory minima of 1 CPU and 512 MiB, capped by the corresponding sandbox limit.
- **BREAKING** For an existing macOS Podman Machine, a CPU or memory change ends either setup with instructions for manual removal and another setup run. Both setup modes ask for CPU and memory when provisioning the machine and offer the inspected values when it already exists.
- Show the CPU count and memory visible to the Windows Podman Machine in both setup modes. Explain how the operator can change the global WSL 2 settings.

## Capabilities

### New Capabilities

### Modified Capabilities

- `container-isolation` updates the sandbox's default CPU, memory, and task limits.
- `container-setup` updates the budget defaults in the interactive questionnaires.
- `session-container-engine` derives, reports, applies, and verifies the private engine's own budgets.
- `macos-launcher` collects machine CPU and memory in both setup modes and requires manual replacement for a sizing change.
- `windows-launcher` reports the active WSL 2 machine capacity and explains how to configure it.

## Impact

- The reference wrapper's shared launcher, engine startup and budget verification, and setup defaults.
- The macOS machine questionnaire and lifecycle, the Windows setup display, platform documentation, and budget regression coverage.
- Wrapper adoption follows the existing propagation workflow for shared code in the reference repository.
