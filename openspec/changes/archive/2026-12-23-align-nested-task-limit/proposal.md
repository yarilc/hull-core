# Proposal

## Why

The requirement "Nested engine defaults and PID-namespace-safe reconciliation" of `session-container-engine` says that the engine's `containers.conf` enforces a default nested `pids_limit` of 512. `launcher/engine/containers.conf` sets it, but no nested container gets it. Spike S4 of the archived change `tune-session-engine-capacity` found this, and left the cause and the decision to a separate change ("Nested task limit" in the shared memory's open items).

This change establishes the cause (design, "Spikes"):
- Podman v6.2.1 takes its common configuration from `go.podman.io/common` v0.70.0. There, `Config.PidsLimit()` returns 0 for a rootless engine whose cgroup manager is not `systemd`.
- The server applies that value to every container created without an explicit limit, through the Podman API and through the Docker-compatible API.
- The engine is rootless and uses `cgroupfs`, because it runs no systemd. So the setting is inert, and an explicit `--pids-limit` is the only way to limit one nested container.

On 2026-12-23 the operator chose to align the requirement with the engine's own task budget, instead of applying a per-container limit through another mechanism.

## What Changes

- **Engine configuration:** `launcher/engine/containers.conf` drops `pids_limit = 512`. A comment says why the engine sets no nested default. Nested containers behave as they do today: they have no task limit of their own, and the engine's task budget bounds them all together.
- **Recipe check:** `tests/test_engine.py` refuses a `pids_limit` setting in the engine's `containers.conf`, so the inert default does not come back.
- **Runtime check:** the existing `SessionEngineTests` case `test_engine_cgroup_delegation_in_sessions` also starts a nested container without `--pids-limit`. Where the engine has the `pids` controller, the case checks that the container's `pids.max` reads `max`. A Podman update that starts applying a default then fails the case, and the documentation gets updated with it.
- **Documentation:**
  - the container-tests section of `docs/toolchains.md`, edited through its template, states three things. Nested containers have no default task limit. The engine's task budget bounds them together, so one runaway container can use all of it. `--pids-limit` limits a single container where the engine has the `pids` controller;
  - `CHANGELOG.md` records the correction.
- **Out of scope:**
  - **A per-container default through another mechanism**, such as an OCI hook in the engine image that writes `pids.max`. The operator declined it: it adds an engine component, a startup cost and a failure path to every nested container.
  - **The systemd cgroup manager in the engine:** it would need systemd and a user D-Bus session in the engine container.
  - **A task reserve for the engine's API service:** unchanged since `tune-session-engine-capacity`. Podman has no setting for a default parent cgroup of nested containers.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `session-container-engine`:
  - **"Nested engine defaults and PID-namespace-safe reconciliation":** the engine's `containers.conf` no longer promises a default nested `pids_limit`. It keeps the private namespace defaults, the systemd and network modes, and the reconciliation rules.
  - **New requirement "Nested containers have no default task limit":** a nested container started without `--pids-limit` has no task limit of its own, and the engine's task budget bounds it together with the engine and the other nested containers. The engine's `containers.conf` sets no `pids_limit`. `docs/toolchains.md` states this and how to limit one container. The documentation rule belongs to this requirement, because "Engine documentation" is already close to the 500-character limit.

## Impact

- **Shared code:** `launcher/engine/containers.conf`.
- **Engine identity:** `containers.conf` is an input of the engine image. Setup therefore builds a new engine image, and restricted installations requalify under the existing rule. Nested containers behave the same with the new image.
- **Tests:**
  - `tests/test_engine.py`: `configuration_violations()` refuses `pids_limit`, with a mutation case that adds it back;
  - `tests/test_runtime.py`: one more nested container in `test_engine_cgroup_delegation_in_sessions`, which still runs one nested container at a time;
  - the checks that `python3 -I tools/select-tests.py` prints for these files.
- **Documentation:**
  - `docs/templates/toolchains.md.tmpl`, then `docs/toolchains.md` rendered with `tools/render_docs.py`;
  - `CHANGELOG.md` and the `docs/validation.md` record.
- **Operators:** nothing to do beyond the next setup, which builds the new engine image. No nested container changes behavior.
- **Propagation:** the next reference release and its adoption carry the change to the six wrappers, in a separate change.
  - All six wrappers set the inert `pids_limit = 512` in their `launcher/engine/containers.conf`.
  - Only `hull-opal`'s `session-container-engine` spec holds "Nested engine defaults and PID-namespace-safe reconciliation". Every wrapper receives the new requirement.
- **Shared memory:** the "Nested task limit" candidate in `open-items.md` closes with this change's record.
