# Design

## Context

Each qualification phase runs a control client, then the guarded probe through the production launcher. Today the gate process binds `external.sock`, `seq.sock` and `dgram.sock` in the phase's synthetic project. It adds `alias.sock` (symlink) and `hardlink.sock`, and binds `late.sock` after the guarded probe writes `guard-ready`. The control client must exchange bytes over the three bound sockets. The guarded probe only checks that every path exists and that the guard refuses `socket(AF_UNIX, ...)` with `EPERM`, so it never connects. The gate process runs on the host as the operator, which is `unconfined_t` on the Apple Silicon guest. See proposal.md for the failure.

### Spike: which listener can a confined container reach?

- **Question:** can a confined container connect and send to Unix sockets under enforcing SELinux, and with which listener placement and label?
- **Environment:** Apple Silicon Podman Machine guest, SELinux `Enforcing`, rootless Podman 6.2.1. The operator shell was `unconfined_u:unconfined_r:unconfined_t:s0-s0:c0.c1023`. The image was the abandoned `sandbox-ref-41` runtime candidate.
- **Command:** `~/unix-spike.sh`, run by the operator on 2026-12-01. It runs a fixed listener (stream, seqpacket, datagram) and client in four placements. Both containers use `--read-only --userns=keep-id --cap-drop=all --security-opt=no-new-privileges`. Each process prints `/proc/self/attr/current`, and the script ends by collecting AVC records from the journal.
- **Result:**

| Placement | Labels | Outcome |
| --- | --- | --- |
| Host listener, as the gate does today | `unconfined_t` listener, `container_t:s0:c98,c112` client | Denied: `connectto` on `unix_stream_socket` for stream and seqpacket, `sendto` on `unix_dgram_socket`, `permissive=0` |
| Container listener, default labels | `s0:c546,c561` and `s0:c757,c947` | All three exchanges passed |
| Container listener with `--security-opt label=level:s0` | `s0` and `s0:c760,c887` | All three exchanges passed |
| Client joins the listener's IPC namespace | both `s0:c549,c643` | All three exchanges passed |

- **Follow-up spike in the working session:** WSL2 6.6.87.2 with rootless Podman 6.2.0, SELinux and AppArmor disabled. A listener at `label=level:s0` and one with default labels both completed the three exchanges on a disposable named volume. Podman kept `label=level:s0` in `SecurityOpt` and applied no process or mount label.

## Goals / Non-Goals

**Goals:**

- Run the Unix positive controls confined under SELinux. The flow stays the same with SELinux disabled and in every mode.
- Keep the guarded probe, its fixtures and its denial evidence unchanged.

**Non-Goals:**

- Full acceptance of mirror and provider qualification with SELinux enforcing (see proposal.md).
- Testing a host process's Unix sockets from a confined container. SELinux itself refuses that path, and the guard's denial does not depend on the endpoint owner.

## Decisions

1. **Serve the connected Unix endpoints from a fixture container at level `s0`.** Every container's level dominates `s0`, so the endpoint stays reachable even under a policy that applies MCS constraints to Unix sockets. The listener is also the least privileged level available: it cannot reach any private category, only the shared synthetic project. Alternatives considered:
   - default labels worked in the spike, but depend on the policy not constraining connections across categories;
   - joining the listener's IPC namespace would make the control client differ from the guarded launch, which uses a private IPC namespace;
   - a host socket created with a container socket context would need writes to `/proc/thread-self/attr/sockcreate` and policy type names;
   - `label=disable` or `spc_t` for the control would disable policy, which the requirement forbids.
2. **Add a fixed `unix` operation to the existing peer program.** The listener binds the three connected endpoints under `/workspace` and prints a fixed readiness line. For each endpoint that receives the exact positive payload it prints one fixed line naming it. It ignores other payloads and has no forwarding. Keeping it in `qualification_peer.py` adds no file to the protected release. The gate stages a separate copy for each phase and mounts it `ro,Z`. The TCP/UDP peer keeps its own copy, so two consumers never share one private label.
3. **Use one project mount mode.** The listener mounts the phase project `rw,z`. This is the only relabel of the shared subtree, so the sockets it creates inherit the shared label. The control client and the guarded launch mount the project `rw` in every mode. The listener runs with no network, a read-only root, no capabilities, `no-new-privileges`, the operator's identity and the gate's ownership label.
4. **Keep the host-created aliases and late socket.** After readiness, the gate checks that the three bound paths are sockets owned by the caller. It then creates `alias.sock` and `hardlink.sock`. It still binds `late.sock` itself after `guard-ready`. Only the gate connects to it, from the host, as the live check after the guarded probe, and SELinux allows that host-to-host connection.
5. **Take evidence from the fixture's bounded output.** After the control exits, the gate reads a bounded tail of the listener's output and requires the three exact lines within a short deadline. This replaces the set filled by the host server threads. Readiness uses the peer's wait logic with the fixture's own stage name: a deadline, an early-exit check, and a bounded diagnostic stripped of control characters.
6. **Match the listener's lifetime to the endpoints'.** The listener starts before the host aliases and stays up through the guarded probe, as the host endpoints do today. The gate removes it with a bounded budget at the end of the phase, including after a failure. The gate's owned cleanup also covers it after cancellation.

## Risks / Trade-offs

- [A host policy could refuse even `container_t` to `container_t` Unix connections at `s0`] → the gate fails closed at the Unix control, reporting the fixture stage. A different design would then need a new spike.
- [The guarded phase has never run on the guest with SELinux `Enforcing`] → after closure, the Apple Silicon follow-up records the stage and AVC evidence for any further failure. A new defect opens a new change.
- [A listener at `s0` can access any shared-label content] → it mounts only the gate-owned project and runs the fixed program with no network or capabilities.
- [The control client's output could imitate the evidence lines] → the gate reads only the listener container's output, which the control client cannot write to.
- [A datagram can arrive after the control client exits] → keep the short bounded wait the gate already uses for host evidence.

## Migration Plan

Rerun offline setup from a checkout carrying the fix, or rerun `--container-qualify` on an updated managed installation. The qualification code fingerprint invalidates existing reports, and a failed gate leaves the prior active release in place. The change closes as `sandbox-ref-42`, and the wrappers receive it through `tools/propagate.py`.
