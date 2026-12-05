# Design

## Context

`launcher/core.sh` validates the sandbox limits, selects the enforcement mechanisms, and currently uses one set of Podman arguments and expected values for both containers. `network/agent_budgets.py` supplies equivalent defaults and normalization for setup and qualification. The private engine starts before the agent only when the toolchain library supplies images.

The macOS host entry owns machine provisioning and records its settings in the shared `machine.json`. On Windows, setup runs inside the selected WSL 2 machine under the existing machine session lease. See [the proposal](proposal.md) for the operator-facing changes.

## Goals / Non-Goals

- Derive the engine's limits from the same validated inputs that configure the agent and use the container's own values for verification.
- Explain the difference between the shared VM's CPU and memory capacity and the budget of each sandbox. Task limits belong to the agent and engine containers.
- Keep provisioning for the existing macOS and WSL 2 machine backends inside the wrapper's current setup entry points.

## Decisions

### Compute the limits from normalized sandbox values

Update the fallback values in `launcher/core.sh` and the Python defaults in `network/agent_budgets.py` together. The existing managed launch precedence supplies environment overrides, then saved preferences, then defaults. Existing values enter the calculation regardless of their source. The existing migration path supplies the new defaults when opening preferences that predate budget fields.

When a session needs its private engine, use integer arithmetic on the normalized nano-CPU, byte, and task values. Subtract 2,000,000,000 nano-CPUs and 2,147,483,648 bytes. Compute the task limit as integer division of nine times the sandbox limit by ten. Apply the proposed CPU and memory floors using the smaller of the sandbox limit and the floor, then apply the independent 128-task floor. This keeps fractional CPU settings exact and produces 1843 tasks from 2048. Report each adjusted resource before launch so operators can distinguish the formula result from the selected engine limit.

### Reuse enforcement and verify the two containers independently

Build the engine's flags from its own derived values and the already verified controller delegation. Give the existing budget verification path the expectations for the specific container it inspects. Use the derived engine task limit as the startup argument and the expected soft and hard limits for PID 1 on the rlimit path. The agent's process step uses the full sandbox task limit. Engine startup diagnostics identify missing controllers and distinguish selected limits from ones the host can enforce.

### Compare macOS answers with the live machine configuration

Share the CPU and memory prompts between the basic and advanced branches of `prepare_machine_for_setup`. For an existing machine, obtain the prompt defaults from the machine inspection. For a missing machine, use saved values or the current provisioning defaults. Follow the existing lock discipline by releasing the lifecycle lock during prompts and checking the selected machine again under the lock before applying changes.

On a sizing mismatch, report the inspected and requested values, name the selected machine in the manual stop and removal guidance, explain that guest data will be lost on removal, and exit before guest setup or any mutation of the machine or settings. The operator reruns the same setup command after manual removal and enters the desired values then. Handle a CPU or memory mismatch ahead of the other advanced setup choices so a simultaneous disk or volume change cannot trigger automated recreation.

### Read WSL capacity from the running guest

Reuse the Windows setup path that already runs in the selected guest's namespaces. Report the online logical CPU count and Linux `MemTotal` before the per-sandbox budget questions. These measurements reflect the running system rather than values in a settings file that may require a restart. Handle unreadable values individually and include guidance in either setup mode. Document WSL Settings and the `[wsl2]` section of `%USERPROFILE%\.wslconfig`, including the shared scope and the effect of a shutdown on all running distributions. [Microsoft WSL configuration](https://learn.microsoft.com/en-us/windows/wsl/wsl-config#configuration-settings-for-wslconfig)

## Risks / Trade-offs

- Concurrent workloads can compete for guest memory. The default agent and engine RAM limits total 10 GiB, and the macOS machine default is at most 8 GiB. Show machine capacity with clear units and document how to size the shared VM.
- Hosts with partial delegation can enforce only some derived limits. Report the actual enforcement mechanism and test both cgroup and fallback cases.
- Removing the shared macOS VM also removes its guest-resident releases, images, and data. Include that consequence and the existing recovery guidance when explaining manual replacement.

## Migration Plan

Roll out through the reference wrapper's normal setup and release workflow. The new defaults take effect for unset values, default answers in basic setup, and legacy preferences that lack limit fields. Upgraded installations use any explicitly saved values as inputs to the engine formulas. A later setup can revise those values. Wrapper adoption follows the existing shared-code propagation process.
