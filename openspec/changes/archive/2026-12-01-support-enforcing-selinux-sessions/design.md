# Design

## Context

Ordinary sessions bind several kinds of host input. See proposal.md for the failure.

- **Release files**, bound read-only by `network/session.py agent-args`:
  - the guard, which executes;
  - `resolv.conf`;
  - in mirror and provider modes, `relay.py`, `mux.py` and `revisions.py`.
- **State directories**, bound by `launcher/core.sh`:
  - in shared mode, the private configuration directory and the profile's shared directories;
  - in isolated mode, the isolated home;
  - in read-only state mode, the same directories, read-only.
- **The toolchain library**, which `setup/toolchains.py launch-env` creates on first use; it is bound read-only at `/toolchains`.
- **The operator's workspace.**

Offline qualification already stages its fixed inputs with private labels (`sandbox-ref-41`). With SELinux enabled the qualification report is never reusable, so the gate also runs before every launch.

### Evidence from the Apple Silicon guest

The environment for both runs was the Apple Silicon Podman Machine guest: Fedora CoreOS, SELinux `Enforcing`, rootless Podman 6.2.1, operator shell in `unconfined_t`. The image was the abandoned `sandbox-ref-43` runtime candidate.

**Smoke failure (2026-12-01).**
- **Command:** `journalctl`, `coredumpctl` and `podman events` after a failed `--container-setup`.
- **Result:**
  - one AVC: `container_t` denied `map` on `/opt/sandbox-egress/guard` with `default_t`;
  - the session container `workspace-0` exited 139;
  - no core dump was recorded.

**Spike: which host locations can a confined container use, and which labels does the policy expect?**
- **Command:** `~/label-spike.sh`, run by the operator. It compares `matchpathcon` with the actual labels, then runs four containers with `--read-only --userns=keep-id --cap-drop=all --security-opt=no-new-privileges`.
- **Result:**

| Check | Result |
| --- | --- |
| Policy label for `/var/home/core`, `.config`, `.cache` and `.local/lib` | `default_t`, the same as the actual labels |
| Binary from the home, mounted without relabeling | Exit 139; `map` denied on `default_t` |
| Same binary, staged copy mounted `ro,Z` | Exit 0 |
| Write to a home directory mounted `rw` without relabeling | `write` denied on `default_t` |
| Write to the shared volume `/Volumes/<volume>/Workspace` (`virtiofs`, `context=nfs_t`) without relabeling | Passed |

## Goals / Non-Goals

**Goals:**

- Ordinary sessions on SELinux hosts run the installed guard and use the wrapper's state and toolchain library with confinement active.
- Launches never change the label of a pre-existing host directory. Persistent labels change only in setup, with consent.

**Non-Goals:**

- Labeling or checking operator workspaces.
- Full mirror and provider acceptance under enforcing SELinux, and the session container engine with image toolchains on such hosts. They share the new code paths but need their own validation.
- Hosts where the operator's own SELinux user cannot relabel its files.

## Decisions

1. **Stage the release files for every restricted launch, beside the release.**
   - For each restricted launch, the launcher creates a private stage directory `.<name>-session.XXXXXXXXXXXX` in the directory that holds the release. It passes the directory to `agent-args` with `--stage` and removes it at shutdown, with the session directory.
   - `agent-args` requires a fresh private directory of that name beside the installation. It copies each bound release file into it and mounts the copy `ro,Z`. The files are:
     - the guard and `resolv.conf`;
     - in mirror and provider modes, `relay.py`, `mux.py` and `revisions.py`;
     - for the qualification probe in mirror and provider modes, `qualification_probe.py` and `qualification_runtime.py`.
   - Before copying, it checks the guard against the digest verified in preflight. Each copy gets the mode it needs: `0500` for the guard, `0400` for the others.
   - The offline qualification probe keeps its own staging.
   - **Why beside the release:** the session directory is in `$TMPDIR` for offline sessions and in the runtime directory for mirror and provider sessions. A rootless bind mount keeps the source filesystem's `noexec`, so a guard copied there could not run on a host whose `/tmp` is `noexec`. The guard probe on the host has just run from the release's own filesystem. Offline qualification stages the same way.
   - A launch killed with `SIGKILL` leaves its stage directory behind, as qualification does with its scratch directory.
   - *Alternatives:*
     - Relabeling the release (`ro,z`) would change the labels of protected installed code, and every consumer would share them.
     - Running only the guard from a copy would leave the other release files unreadable on hosts that label them as user home files.
     - Staging in the session directory would need a refusal on `noexec` storage, where launches work today.
2. **Use the shared container label.** That is type `container_file_t` at level `s0`, the label Podman's shared `z` option applies.
   - Successive and concurrent sessions, the toolchain verifier and the session engine all use the same state and library. A private label (`Z`) belongs to one container.
   - Setup applies the label with `chcon -R -t container_file_t -l s0`. It is explicit, needs no image, and covers trees partly labeled before.
   - *Alternative:* a throwaway Podman container with `:z` would need an image, and could skip subtrees whose top already matches.
3. **Define a container-accessible directory.** It either carries `container_file_t` at `s0`, or lies on a filesystem mounted with a fixed `context=` option, such as the Mac shared volume.
   - A fixed context cannot be changed. If the policy denies it, the engine reports the denial as today.
   - The launcher checks in Bash, because unrestricted launches may lack host Python. It uses `stat -c %C` and `findmnt -n -o OPTIONS -T`. Without `findmnt`, only the label counts.
   - Setup checks the same rule in Python, through the `security.selinux` extended attribute and `/proc/self/mountinfo`.
4. **Labeling in setup.**
   - When the verified engine reports `selinuxEnabled`, the plan lists each planned state directory and the toolchain library that does not exist yet or is not container-accessible.
   - The existing "Apply this installation" consent covers the listed labeling.
   - After `prepare_state`, setup creates the library with `prepare_library`, labels each listed directory and records `Labeled for container use (SELinux): <path>` among the preparation effects.
   - Setup also labels its disposable smoke workspace, which it creates and removes. This is not a persistent effect.
5. **Labeling and checking in the launcher.** These apply only when the engine reports SELinux enabled (`{{.Host.Security.SELinuxEnabled}}`).
   - **New state directories.** When the launch itself creates a state directory, because the path did not exist before `create_private_directory`, it labels the new empty directory before creating children in it.
   - **New toolchain library.** `launch-env` receives the engine's SELinux state, and labels a library it creates before writing its index.
   - **Check.** Every state directory the launch mounts, writable or read-only, and the toolchain library must then be container-accessible. Otherwise the launch stops before creating the container. It names the directory and suggests `--container-setup`, or the exact `chcon` command for an operator-chosen directory.
6. **Documentation.** The README security and toolchain sections, `docs/setup.md`, `docs/launcher-contract.md` and the security section of `AGENTS.md` describe the same rule:
   - launches label only what they create;
   - setup labels wrapper-owned directories with consent;
   - workspaces are never relabeled.

## Risks / Trade-offs

- [The shared label makes `~/.config/openspec`, which the host OpenSpec also uses, accessible to any container that mounts it] → only the wrapper's sessions mount it; host processes in `unconfined_t` are unaffected; setup lists the change before consent.
- [`restorecon` or an operating-system relabel resets the labels] → the launch check stops with guidance to rerun setup, instead of a crash inside the session.
- [A policy without `container_file_t`, or a confined operator who cannot relabel] → `chcon` fails and setup stops with the command's error; the launch check stays closed.
- [The `findmnt` option output differs between util-linux versions] → only the `context=` option is matched; any other result falls back to the label check.
- [Agent wrappers keep credentials in state directories] → the label adds no new mount; credentials stay visible only to the sessions that already mount them.
- [Mirror, provider and the session engine have not run under enforcing SELinux] → follow-up after closure on the Apple Silicon guest.

## Migration Plan

On SELinux hosts, rerun `--container-setup` to apply the labels. Until then, a launch from a previous installation either crashes as before or, once updated, stops with that guidance. Hosts without SELinux see only the staged release copies. The change closes as `sandbox-ref-44`, and the wrappers adopt it through `tools/propagate.py`. Their profile state directories get the same setup labeling.
