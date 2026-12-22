# Proposal

## Why

The session engine caps two kinds of parallel container tests. The archived change `use-native-overlay-in-session-engine` left both limits to a separate change:
- **Task cliff.** At about six parallel systemd targets, the engine API stopped answering when the engine reached its 921-task budget.
- **CPU budget.** The engine gets the sandbox CPU limit minus 2 CPUs: 2 CPUs by default, while the agent gets 4. In the macOS benchmark ("macOS upgrade with hull-core as the canary" in `docs/validation.md`), the CPU-bound write step went from 0.43 s at two targets to 0.89 s at four.

A spike in this session's engine on 2026-12-22 (design, "Spikes") showed that the task cliff does not come from the targets themselves:
- an idle systemd target uses about 6 tasks;
- every `podman exec` sent through the engine API leaves two `conmon` processes for 300 s after it ends. This is Podman's default `exit_command_delay`, which keeps an exec session readable as Docker does.

So the engine's tasks run out at a sustained rate of about 1.5 execs per second, whatever the number of targets. Ansible's Podman connection sends one exec for each task step, so a parallel Molecule run reaches that rate.

## What Changes

- **Exec cleanup delay:** the engine's `containers.conf` sets `exit_command_delay` to 15 seconds instead of Podman's 300. A finished exec session releases its two `conmon` tasks after 15 s. Clients still read its exit status, because they read it as soon as the exec ends. The task budget formula does not change: the default stays 921 tasks.
- **Engine CPU budget:** the engine gets the session's CPU limit, like the agent, instead of that limit minus 2 CPUs. The default engine budget becomes 4 CPUs, 4 GiB and 921 tasks.
  - A cgroup CPU limit caps a container but reserves nothing for others. When the agent and the engine are both busy, the kernel splits the CPU between them by their equal weights. So the agent still gets its share, as it does now.
  - The engine's CPU minimum and its CPU adjustment warning go away: the engine's CPU budget can no longer be smaller than the session's. The memory and task formulas, their minima and their warnings do not change.
- **Documentation:**
  - the container-tests section of `docs/toolchains.md`, edited through its template, states the new CPU rule, the defaults and the exec cleanup delay with its task cost;
  - `CHANGELOG.md` records both changes;
  - `docs/launcher-test-map.md` names the new runtime case.
- **Out of scope:**
  - **Higher task budget:** the operator chose to keep the formula. With a 15 s delay, the same 921 tasks hold about 28 sustained execs per second.
  - **Engine memory budget:** it stays the session limit minus 2 GiB.
  - **Nested `pids_limit` default:** the spike found that the engine's `pids_limit = 512` does not reach nested containers. Their cgroups report `pids.max` `max`, and `podman inspect` reports `PidsLimit` 0, while an explicit `--pids-limit=512` applies. This conflicts with the requirement "Nested engine defaults and PID-namespace-safe reconciliation". A separate change decides how to restore that default, or how to correct the requirement.
  - **Protecting the API service:** a nested workload that forks until the engine budget runs out can still starve the engine's API service. Podman places nested containers next to the service's cgroup and has no setting for a default parent cgroup, so this change cannot give the service a reserve.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `session-container-engine`:
  - **Engine budgets:** the CPU budget equals the session's CPU limit. Without a CPU minimum, there is no CPU adjustment warning.
  - **New requirement "Prompt cleanup of finished exec sessions":** the engine cleans up finished API exec sessions after 15 seconds, and `docs/toolchains.md` states the delay and its task cost. The documentation rule sits in the new requirement because "Engine documentation" is already close to the 500-character limit.

## Impact

- **Shared code:**
  - `launcher/core.sh`: `core_engine_start()` sets the engine CPU budget to the session's, with no CPU floor or CPU warning;
  - `launcher/engine/containers.conf`: `exit_command_delay = 15` under `[engine]`.
- **Engine identity:** `containers.conf` is an input of the engine image. Setup therefore builds a new engine image, and restricted installations requalify under the existing rule.
- **Tests:**
  - `tests/test_launcher.py`: the engine budget cases, with the CPU expectations and warnings changed;
  - `tests/test_engine.py`: a check of the cleanup delay in `containers.conf`;
  - `tests/test_runtime.py`: a new `SessionEngineTests` case. It checks that the exec status still reaches the client, and that the exec `conmon` processes leave the engine within the delay.
  - The runtime modes and checks that `tools/select-tests.py` prints for these files.
- **Documentation:**
  - `docs/templates/toolchains.md.tmpl`, then `docs/toolchains.md` rendered with `tools/render_docs.py`;
  - `docs/launcher-test-map.md` and `CHANGELOG.md`;
  - the `docs/validation.md` record.
- **Operators:**
  - Nothing to do beyond the next setup, which builds the new engine image.
  - On the Windows Podman Machine, the `cgroupfs` manager leaves CPU budgets unenforced, so only the exec delay changes there.
- **Propagation:** the shared files reach the six wrappers through the next reference release and its adoption, a separate change.
