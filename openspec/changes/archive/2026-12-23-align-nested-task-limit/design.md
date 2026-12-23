# Design

## Context

See `proposal.md` for the motivation. The current state is as follows.

- **Engine configuration:** `launcher/engine/containers.conf` replaces the base image's file. Its `[containers]` table sets `log_driver = "k8s-file"`, `label = false` and `pids_limit = 512`. Its `[engine]` table sets `cgroup_manager = "cgroupfs"`, because the engine container runs no systemd. `setup/engine.py` lists the file among the engine image's inputs.
- **Engine budgets:** the engine gets 90% of the session's task limit, with a minimum of 128 tasks: 921 tasks by default. Where it is enforced, that budget bounds the engine's own processes and every nested container together ("Engine budgets").
- **Explicit nested limits:** on an eligible engine with the `pids` controller, `--pids-limit=<n>` sets the nested container's `pids.max` ("Explicit limits for nested containers"). `test_engine_cgroup_delegation_in_sessions` checks it with `--memory=64m --pids-limit=32`.
- **Recipe check:** `configuration_violations()` in `tests/test_engine.py` reads the engine's `containers.conf` by table and key. It requires the log driver, the label setting, the runtime and the exec cleanup delay. It refuses settings that would replace the rootless namespace defaults.
- **Documentation:** the container-tests section of `docs/toolchains.md` describes the engine's task budget and explicit nested limits. It says nothing about a default limit for each nested container.

### Spikes

They ran on 2026-12-23 in this session, a wrapper session on the operator's Mac. The machine is the same as in the spikes of `tune-session-engine-capacity`: a Podman Machine on kernel `7.2.11-300.fc45.aarch64`. The session's engine is rootless Podman 6.2.1, and the session's client is Podman 4.3.1. The source files came from `raw.githubusercontent.com` at the `v6.2.1` tag of `containers/podman` and the `common/v0.70.0` tag of `containers/container-libs`. They were kept under `.scratch/nested-pids-limit/` in the workspace root and were read only, not built or run. The proxy refused the full source archive (`502`), so the search covers the files named below, not the whole tree.

- **S1. Why does the engine's `pids_limit = 512` not apply?** Source reading.
  - Podman v6.2.1's `go.mod` requires `go.podman.io/common v0.70.0`. In its `pkg/config/default.go`, `Config.PidsLimit()` returns 0 when `unshare.IsRootless()` holds and `Engine.CgroupManager` is not `systemd`. Otherwise it returns `Containers.PidsLimit`, which is 2048 (`DefaultPidsLimit`) when the configuration sets none.
  - On the server, `CompleteSpec` (`pkg/specgen/generate/container.go`) calls `InitResourceLimits` (`pkg/specgen/resources_linux.go`) for every container it creates. When the request has no pids limit and cgroups are not disabled, `InitResourceLimits` takes `rtc.PidsLimit()` and adds a limit only when that value is not 0.
  - The remote client sends a limit only when `--pids-limit` is given (`cmd/podman/containers/create.go`). Its flag default is -1 for a remote client (`cmd/podman/common/create_opts.go`). The Docker-compatible handler (`pkg/api/handlers/compat/containers_create.go`) passes `HostConfig.PidsLimit` through, so a Docker client without a limit reaches the same server default.
  - **Result:** the engine is rootless and uses `cgroupfs`, so `PidsLimit()` returns 0. Neither API gives a nested container a default, whatever `containers.conf` sets. This confirms the likely cause that S4 of `tune-session-engine-capacity` suggested.
- **S2. Is there another configuration-only default?** Source reading, in the same files and in `libpod/runtime_ctr.go`, `libpod/options.go`, `libpod/container_internal_linux.go`, `libpod/container_internal_common.go`, `libpod/oci_conmon_linux.go`, `pkg/specgen/generate/oci_linux.go` and `pkg/specgenutil/specgen.go`.
  - `containers.conf` also has `cgroup_conf`, a list of cgroup file writes. The client's `--cgroup-conf` flag defaults to an empty list (`cmd/podman/common/create.go`). None of the files read applies `Containers.CgroupConf`.
  - The server applies only these `containers.conf` defaults there: annotations, the cgroups mode, the log driver, path and tag, devices and the pids limit.
  - **Result:** in the files read, no other setting gives nested containers a default task limit.
- **S3. Do the engine's settings match the rule, and does the behavior still hold?** On the session's engine:
  - `podman info --format '{{.Version.Version}} rootless={{.Host.Security.Rootless}} manager={{.Host.CgroupManager}} controllers={{.Host.CgroupControllers}} cgroup={{.Host.CgroupsVersion}}'` printed `6.2.1 rootless=true manager=cgroupfs controllers=[cpu io memory pids] cgroup=v2`.
  - `podman run --rm --network=none --entrypoint /bin/sh localhost/al2023-systemd:1.1.0 -c 'cat /sys/fs/cgroup/pids.max'` printed `max`.
  - The same command with `--pids-limit=512` printed `512`.
  - `podman create` without a limit, then `podman inspect --format '{{.HostConfig.PidsLimit}}'`, printed `0`.
  - One container ran at a time, and `podman ps -a` listed none afterwards.

## Goals / Non-Goals

**Goals:**
- The spec, the engine's configuration and the documentation say the same thing about nested task limits, and match what the engine does.
- A Podman update that starts applying a nested default fails a check, so that the documentation and this decision are reviewed.

**Non-Goals:**
- Changing how many tasks the engine gets, or protecting the engine's API service from a runaway nested container.
- Changing explicit nested limits or the requirement "Explicit limits for nested containers".

## Decisions

### D1. Remove the inert default and say why

`launcher/engine/containers.conf` drops `pids_limit = 512` from `[containers]`. In its place, a comment:

```toml
# No pids_limit: rootless Podman on the cgroupfs manager gives nested containers
# no default task limit, whatever this file sets. The engine's task budget bounds
# them together (align-nested-task-limit, design D1).
```

- **Why remove it:** S1 shows that the line has no effect on this engine. Keeping it suggests a protection that does not exist, which is how the requirement came to promise it.
- **Why not keep it as a dormant default:** if Podman changed its rule, nested containers would get a limit without a review of what it costs. A systemd target, a build or a test that forks would hit it, and on an engine without the `pids` controller the run could fail.
- **Why not enforce the default another way:** the operator declined an engine-side mechanism, such as an OCI hook that writes `pids.max` (proposal, "Out of scope"). S2 found no other configuration-only setting.
- **Cost:** `containers.conf` is an input of the engine image, so the next setup builds a new engine image and restricted installations requalify. Nested containers behave the same.

### D2. Spec: one requirement for the rule, one kept for the rest

- **MODIFIED "Nested engine defaults and PID-namespace-safe reconciliation":** only the clause about the default nested `pids_limit` goes. The namespace defaults, the systemd and network modes, the reconciliation rule and both scenarios stay as they are. The name stays too, so that the wrapper that holds this requirement (`hull-opal`) gets a plain MODIFIED block at adoption.
- **ADDED "Nested containers have no default task limit":** the rule, the configuration and the documentation, with one scenario each. The documentation rule sits here, because "Engine documentation" is already close to the 500-character limit, as in `tune-session-engine-capacity`.
- **Alternative:** extend "Engine budgets". Its text is close to the limit, and its scenarios cover the launcher's budget calculation, not nested containers.

### D3. Checks

- **`tests/test_engine.py`:** `configuration_violations()` reports `pids_limit must stay unset: rootless Podman on cgroupfs ignores it` when any table sets `pids_limit`. A new case adds `pids_limit = 512` to `[containers]` and another adds it to `[engine]`. Each must report exactly that violation. The current configuration must report none.
- **`tests/test_runtime.py`:** `test_engine_cgroup_delegation_in_sessions` gains one nested run without a limit, after the explicit-limits run:

  ```sh
  podman run --rm --network=none localhost/hull-test-sample:1 \
    sh -c 'if [ -e /sys/fs/cgroup/pids.max ]; then echo "NESTED_DEFAULT_PIDS $(cat /sys/fs/cgroup/pids.max)"; else echo "NESTED_DEFAULT_PIDS absent"; fi'
  ```

  The case expects `NESTED_DEFAULT_PIDS max` when `pids` is among the controllers that `engine_budgets()` reports, and `NESTED_DEFAULT_PIDS absent` otherwise. It still runs one nested container at a time.
  - **Why the existing case:** it already starts a session on an eligible engine and knows its controllers. A new case would start a second session for one line.
  - **Why `absent`:** without the `pids` controller, a nested cgroup has no `pids.max`. The existing case expects explicit limits to be refused there for the same reason.
- **`docs/launcher-test-map.md`:** the `SessionEngineTests` row adds "Nested containers have no default task limit".

### D4. Documentation

- **`docs/templates/toolchains.md.tmpl`**, rendered with `python3 -I tools/render_docs.py`: a new "Nested task limits" bullet after "Exec sessions", in the container-tests list:

  > - **Nested task limits:** nested containers have no task limit of their own. The engine's task limit bounds them together, so one container that keeps forking can use all of it, and the engine's API can then stop answering. To limit one container, start it with `--pids-limit=<n>`, which works where the engine has the `pids` controller (see "Explicit nested limits" below).

- **`CHANGELOG.md`:** an `[Unreleased]` "Fixed" entry. The engine's `containers.conf` no longer sets the `pids_limit` that the engine ignored. `docs/toolchains.md` states that nested containers have no default task limit, and how to limit one of them.

### D5. Validation in the session

- **Which checks:** the change runs what `python3 -I tools/select-tests.py main HEAD` prints for its files. The record keeps that output with its `map sha256`. The areas map assigns `test_engine`, `test_image_pins` and `test_update_check`, the engine image preparation, `-k SessionEngineTests` and the `--network` engine case to `launcher/engine/containers.conf`. It assigns the render and legacy-name checks, `test_render_docs` and `test_propagate` to the documentation, and the release modules to `CHANGELOG.md`.
- **Unit and static checks:** they run in parallel on a cheaper, faster model. Each subagent gets a prepared script, its own log and its own scratch directory under `.scratch/align-nested-task-limit/`. Each report is checked against its log.
- **Runtime checks on this host:** the runtime modes start a wrapper session, whose engine starts inside the session's engine. On this `aarch64` host that nested engine stops at `newuidmap` ("Release `hull-ref-21`"). So `SessionEngineTests` and the `--network` engine case are recorded as unavailable, with that reason.
  - S3 is the session's evidence for the nested behavior on the current engine.
  - Building the engine image needs its pinned base, which the session's empty image store may not hold. If the pull is refused, that check is recorded as unavailable too.
- **Host follow-up:** the runner modes of the next product release on WSL and on the macOS Podman Machine run the changed case.

## Risks / Trade-offs

- **A runaway nested container can use the engine's whole task budget**, and the engine's API can stop answering until the container stops or the session ends. → This is the engine's current behavior (S3, and S4 of `tune-session-engine-capacity`). The documentation now says so and names `--pids-limit`. The agent and the host stay protected by their own budgets.
- **A Podman update changes the rootless rule.** Nested containers would then get Podman's built-in default of 2048 tasks, which is more than the engine's default budget of 921. → The runtime check of D3 fails, and the update admission runs the runtime modes. A later change then decides on the limit and the documentation.
- **S1 and S2 read a subset of Podman's sources.** → S3 measured the behavior on the engine itself, and the runtime check of D3 keeps measuring it on every host run.
- **The engine image changes for a line with no effect**, so operators rebuild and requalify. → This is the existing rule for every engine input. The rebuild comes with the next setup, together with the other changes of the release.

## Migration Plan

1. Implement in `hull-core` on a branch and validate (D5).
2. **Setup:** the next setup builds the new engine image, because `containers.conf` is one of its inputs. Restricted installations requalify under the existing rule. Operators do nothing else.
3. **Rollback:** select the previous release, as `docs/setup.md` describes. Its engine sets the inert `pids_limit` again, and nested containers behave the same.
4. **Propagation:** the next reference release carries `launcher/engine/containers.conf` and the shared tests to the six wrappers through its adoption, a separate change. The adoption applies the MODIFIED block to `hull-opal`'s spec only, and the ADDED requirement to every wrapper.
