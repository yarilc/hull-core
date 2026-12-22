# Design

## Context

See `proposal.md` for the motivation. The current state is as follows.

- **Engine budgets:** `core_engine_start()` in `launcher/core.sh` derives the engine's three budgets from the session's normalized limits:
  - CPU: `cpu_nano - 2000000000`, raised to 1 CPU, or to the session limit if that is lower, with a `WARNING` when raised;
  - memory: the session limit minus 2 GiB, with a minimum of 512 MiB;
  - tasks: 90% of the session limit, with a minimum of 128.

  `container_budget_args` builds the engine's flags and `budgets_applied` checks them, as for the agent. The defaults of 4 CPUs, 6 GiB and 1024 tasks give the engine 2 CPUs, 4 GiB and 921 tasks.
- **Engine configuration:** `launcher/engine/containers.conf` replaces the base image's file. Its `[engine]` table sets `cgroup_manager = "cgroupfs"`, `events_logger = "file"` and `runtime = "crun"`, and sets no `exit_command_delay`. Podman's default is 300 seconds.
- **Engine processes:** `start.sh` moves the engine's own processes into the leaf cgroup `/engine` when it delegates the subtree. catatonit is PID 1, and it runs the two `podman system service` processes. Podman puts each nested container in a cgroup directly under the engine's root, next to `/engine`, and puts the `conmon` processes in `/conmon`. All of them count against the engine's single task budget.

### Spikes

All spikes ran on 2026-12-22 in this session, a wrapper session on the operator's Mac:
- **Machine:** Podman Machine kernel `7.2.11-300.fc45.aarch64`, 4 CPUs, 7.7 GiB.
- **Engine:** the session engine, rootless Podman 6.2.1 on kernel overlay, with 2 CPUs, 4 GiB and 921 tasks. The session's client is Podman 4.3.1.
- **How they ran:** helper scripts lived under `.scratch/engine-performance/`. A nested helper started with `--cgroupns=host` read the engine's cgroup tree, and one started with `--pid=host` read its processes. The target image was `localhost/al2023-systemd:1.1.0`.
- **Limits:** no spike ran more than two containers at once. At the end, `podman ps -a` listed none of the spike's containers.

- **S1. Where do the engine's tasks go?** A helper walked the engine's cgroups and printed `pids.current`, the process count and the thread count of each one.
  - The idle engine held 41 tasks:
    - `/engine` held 39 tasks in 6 processes, mostly threads of the two API services;
    - `/conmon` held 1;
    - the helper held 1.
  - Nested containers sat directly under the engine's root.
- **S2. How many tasks does a systemd target use?** One target started detached and reached `running`.
  - Its cgroup held 6 tasks: init 1, journald 1, resolved 1, logind 1 and dbus-broker 2.
  - The engine's total rose to 52.
- **S3. What does `podman exec` cost?** Against the running target, in order:
  - 10 and then 20 concurrent `podman exec … python3 -c 'import json'`;
  - one exec that read every file under `/usr` (539 MB);
  - 10 serial execs.

  A probe sampled the counts every 10 ms.
  - **Peaks:** 153 tasks in the engine. The API services rose to 63 tasks, and stayed at 55 afterwards. `/conmon` reached 92 tasks.
  - **After every exec had ended:** `/conmon` still held 90 sleeping processes. Half had catatonit as parent, and each of the other half was a child of one of those. Every command line read `conmon … --exec-attach … --exit-command /usr/bin/podman …`. These are two processes per exec.
  - **Ages:** read from `/proc/<pid>/stat`.
    - At 259 s every exec `conmon` was still there.
    - At 340 s after the burst, only 28 `conmon` processes were left. All were younger than 300 s, except the target's own monitor.
    - Each exec's pair lived about 300 s: Podman's default `exit_command_delay`.
  - **Rate limit:** about 60 tasks go to the services and the targets. The rest of the 921 tasks run out at about 860 / (2 × 300) ≈ 1.4 sustained execs per second. With a 15 s delay, the same budget holds about 860 / (2 × 15) ≈ 28 per second.
- **S4. Does the engine's nested `pids_limit = 512` apply?**
  - `podman create` without `--pids-limit` gave `{{.HostConfig.PidsLimit}}` 0. A nested container's `/sys/fs/cgroup/pids.max` read `max`.
  - With `--pids-limit=512`, `pids.max` read 512.
  - The likely cause is the containers/common rule that gives no default `pids_limit` to a rootless engine without the systemd cgroup manager. The spike did not establish the cause. The proposal leaves the finding to a separate change.

## Goals / Non-Goals

**Goals:**
- Exec-heavy parallel tests, such as Molecule on several systemd targets, stay within the engine's task budget at any realistic exec rate.
- Nested containers can use as much CPU as the agent, so CPU-bound steps on four targets no longer share two CPUs on a 4-CPU machine.

**Non-Goals:**
- Changing the task or memory formulas, or any minimum other than the CPU one.
- Reserving tasks for the engine's API service, or limiting each nested container by default.
- Measuring Docker-compatible clients, such as Testcontainers, in the session. No Docker client is installed there.

## Decisions

### D1. A 15-second exec cleanup delay in the engine image

`launcher/engine/containers.conf` gains, in its `[engine]` table:

```toml
# Clean up finished API exec sessions after 15 s instead of Podman's 300 s:
# each one keeps two conmon processes, which count against the engine's tasks
# until then (tune-session-engine-capacity, design D1).
exit_command_delay = 15
```

- **Why the engine's file:** the API's exec handler reads the delay from the server's configuration. Every exec of a session reaches the engine through its API, whether it comes from the Podman remote client or from the Docker-compatible endpoint. So the engine image is the one place to set it.
- **Why not 0:** the exit command removes the exec session. A client reads the exit status from the session after the exec's stream ends, so without a delay the removal races that read. Podman keeps a delay for this reason.
- **Why 15 s:**
  - Each exec holds two tasks for the delay, so the cost is 2 × exec rate × delay. S3 puts the sustained limit near 28 execs per second at 15 s, against 1.4 at 300 s.
  - A client normally reads the status within milliseconds. 15 s still covers a client delayed by a CPU-saturated machine.
  - 60 s would keep only a quarter of the gain. 5 s would leave little margin for a client delayed by a CPU-saturated machine, and gain little more.
- **Alternatives:**
  - **A higher task budget:** the operator chose to keep the formula. The leak would then still grow with time and rate.
  - **A launcher-side reaper of exec sessions:** it would reimplement Podman's cleanup, and it would need an engine call for every exec.

### D2. The engine CPU budget equals the session's

In `core_engine_start()`, `engine_cpu` becomes `cpu_nano`. The `derived_cpu` value, the CPU floor and the CPU `warn_engine_budget` call go away. `format_cpu_budget`, `container_budget_args` and `budgets_applied` stay as they are, and the launch line still reports the selected CPU budget.

- **Why:**
  - A cgroup CPU limit (`cpu.max`) is a ceiling; it reserves nothing for the agent. With the current rule, the agent can use 4 CPUs while it mostly waits on a model, and the tests in the engine get 2.
  - When both containers are busy, the kernel splits the CPU between siblings by `cpu.weight`. Neither container sets a weight, so each keeps at least half of what the two compete for. The agent therefore loses no responsiveness that the old ceiling guaranteed.
- **Why the floor goes away:** the floor raised a low formula result to 1 CPU, capped at the session limit. Once the engine's budget equals the session's, the floor never changes it, so neither the floor nor its warning can be reached.
- **Memory keeps its subtraction:** memory cannot be reclaimed like CPU time. Two full memory limits could exhaust the machine, and the OOM killer would then pick a process in either container.
- **Alternatives:**
  - **The limit minus 1 CPU:** this halves the loss but keeps a ceiling that protects nothing.
  - **A separate engine CPU setting:** it adds a setup question, a preference, a managed-launcher variable and tests, for a value that one rule serves.
  - **A lower weight for the engine:** it favors the agent under contention, but adds a budget to apply and verify, for a case that equal weights already handle.

### D3. Tests

- **`tests/test_launcher.py`:**
  - The default case expects `--cpus=4` and `selected budgets are 4 CPUs, 4294967296 bytes of memory and 921 tasks`.
  - `test_engine_budgets_scale_with_the_sandbox_and_warn_when_adjusted` expects an engine CPU equal to the sandbox's in every case: `8`, `3.250`, `3`, `2.500` and `0.500`. Only the memory and PID warnings remain.
  - A case checks that no CPU warning appears at the lowest CPU values.
- **`tests/test_engine.py`:** `configuration_violations()` requires `exit_command_delay = 15` inside the `[engine]` table. The parser reads tables as well as keys, so the same key in another table does not pass. It uses no `tomllib`, because the tests must also compile with Python 3.9.
- **`tests/test_runtime.py`:** a new `SessionEngineTests` case, `test_exec_sessions_release_their_engine_tasks`. In one session:
  - it starts `localhost/hull-test-sample:1` detached with a long `sleep`;
  - it counts the engine's `conmon` processes through a nested `--pid=host` helper, which reads `/proc/*/comm`. This works on every engine, delegated or not;
  - it checks that `podman exec <c> sh -c 'exit 3'` exits with 3;
  - it runs 40 execs, then polls for up to 30 s until the `conmon` count is back to its first value;
  - it removes its containers.

  The case fails before the change, because the pairs stay for 300 s. Its run shows the failure first.
- **Container limit:** the case holds at most two nested containers at once.

### D4. Documentation

- **`docs/templates/toolchains.md.tmpl`**, rendered with `python3 -I tools/render_docs.py`:
  - **Budgets bullet:** the engine gets the session's CPU limit, which it shares with the agent by equal weights when both are busy, and the session's memory limit minus 2 GiB. The bullet then states the task rule and the memory and task minima.
  - **Defaults paragraph:** 4 CPUs, 4 GiB and 921 tasks by default; 8 CPUs, 10 GiB and 1843 tasks for a session of 8 CPUs, 12 GiB and 2048 tasks.
  - **New "Exec sessions" bullet:** the engine cleans up a finished exec session after 15 s. Until then each exec holds two engine tasks, so a sustained rate of N execs per second holds about 30 × N tasks.
- **`docs/launcher-test-map.md`:** the `SessionEngineTests` row adds "Prompt cleanup of finished exec sessions".
- **`CHANGELOG.md`:** two `[Unreleased]` "Changed" entries, one for the engine CPU budget and one for the exec cleanup delay.

### D5. Validation in the session

- **Which checks:** the change runs what `python3 -I tools/select-tests.py` prints for its files. The record keeps that output with its `map sha256`.
- **Unit and static checks:** they run in Haiku subagents in parallel. Each subagent gets a prepared script, its own log and its own scratch directory under `.scratch/tune-session-engine-capacity/`, and each report is checked against its log.
- **Runtime checks:**
  - On this `aarch64` host, the runtime and engine images build as the "Release `hull-ref-20`" record describes. The runner then runs as a scratch copy with `--user 1000:1000`.
  - The new case and the engine-budget cases run as `-k` selections that fit two containers. Full modes that need three containers are recorded as unavailable.
- **Host follow-up:**
  - The canary benchmark on the macOS host, with one, two and four targets. The write step at four targets should stay near its two-target time.
  - An exec-rate run of six or more systemd targets, which must keep the engine API answering.
  - The runner modes on WSL and on the native Linux host.

## Risks / Trade-offs

- **A client reads an exec's status more than 15 s after the exec ends**, for example a detached exec polled rarely, or a suspended client. It then gets "no such exec session". → The delay counts from the end of the exec process. Ansible's Podman connection and the Podman client read at once. `docs/toolchains.md` states the delay.
- **A Podman update changes the meaning of `exit_command_delay`.** → The runtime case of D3 checks the behavior, not only the setting, and an update runs it.
- **One session can now use up to twice its CPU limit**, its agent and its engine together, so it competes harder with other sessions on the same machine. → The kernel shares the CPU by equal weights. Operators who run several sessions can lower the session CPU limit. On the Windows Podman Machine, CPU budgets are unenforced, and nothing changes there.
- **The task budget is still finite.** A nested workload that forks until it runs out can still starve the API service, and no nested container has a default task limit (S4). → Out of scope (proposal). The spike finding is recorded for a separate change.
- **The services' threads grow under load:** they went from 39 to 63 tasks in S3. → The estimate of D1 counts about 60 tasks for the services and targets.

## Migration Plan

1. Implement in `hull-core` on a branch and validate (D5).
2. **Setup:** the next setup builds the new engine image, because `containers.conf` is one of its inputs. Restricted installations requalify under the existing rule. Operators do nothing else.
3. **Rollback:** select the previous release, as `docs/setup.md` describes. Its engine goes back to the 300 s delay and to the old CPU rule. Neither the store nor the preferences change format.
4. **Propagation:** the next reference release carries `launcher/core.sh` and `launcher/engine/containers.conf` to the six wrappers through its adoption, which is a separate change.
