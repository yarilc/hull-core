# Design

## Context

See [proposal.md](proposal.md). The common Bash entry sources a Linux launcher that uses GNU host tools, a verified rootless engine, and guest-native filesystem and process identity. Windows already enters the Podman Machine guest and runs protected setup and launch there. The macOS entry can use the same release layout and Linux engine contract.

The working session is Linux x86_64 on Windows Podman Machine. The macOS transport constraints below come from the Podman documentation and upstream code. Real macOS and Linux aarch64 enforcement remain unmeasured. [Machine inspection](https://docs.podman.io/en/stable/markdown/podman-machine-inspect.1.html) · [Podman SSH implementation](https://github.com/containers/podman/blob/main/pkg/machine/ssh.go#L146-L175)

## Goals / Non-Goals

**Goals**

- Keep Linux engine calls, setup and qualification inside the guest, using the existing release lifecycle and local rootless service.
- Preserve the native shell contract on macOS, with equivalent protection for the launcher path and machine control files.
- Keep one guard policy across x86_64 and aarch64, with distinct native binary and filter identities.

**Non-Goals**

- Mac Intel support, emulation as a qualified execution path, and machine provisioning or lifecycle management.
- Agent-specific rollout and updates to independent systemd toolchain repositories. Codex is the first planned adoption after the reference.

## Decisions

### Dispatch before loading the Linux launcher

Keep the existing thin Bash entry as the user-facing command. Dispatch on Darwin before invoking GNU tools or sourcing `launcher/core.sh`. Keep the Mac-side path compatible with the host's standard shell and document any explicit transport or metadata parsing dependencies. Put shared host and guest helpers under `launcher/macos/`, using `agent/profile.json` for names and the shared forwarding contract. Implement help before any machine inspection.

Run `podman machine inspect` for the default machine or a validated operator-selected name. Require an exact match to the running machine and obtain its configured non-root guest user, loopback transport and identity. Ordinary launches use its managed guest release. First setup uses the operator checkout only as an input to the existing protected release preparation and activation. Check the actual guest and engine, and contain all launch service handling inside the guest. The standard macOS remote Podman client leaves the Linux host checks and engine on opposite sides of the VM boundary. [Podman Machine inspection](https://docs.podman.io/en/stable/markdown/podman-machine-inspect.1.html)

### Make terminal mode and control data explicit

Use the machine's inspected loopback SSH transport with explicit interactive and pipe modes. Bind trust to the selected local machine, protect the host identity and machine-specific host-key state, and surface a reset or key change before sending launch inputs. Disable ambient forwarding and SSH configuration that can redirect the connection. Podman's command form of `machine ssh` relies on different terminal allocation behavior than its interactive shell, so the wrapper must control the mode. [Podman machine ssh](https://docs.podman.io/en/stable/markdown/podman-machine-ssh.1.html) · [Upstream SSH transport](https://github.com/containers/podman/blob/main/pkg/machine/ssh.go#L146-L191)

Keep setup and session stdin separate from control data. Send bounded, structured launch inputs over a private control operation and pass the guest bootstrap only an opaque request reference. A request belongs to one guest user and launch, lives on private guest runtime storage, and is consumed once and cleaned on failure. The bootstrap reconstructs argument and environment arrays, sets the validated working directory and execs the managed command. Preserve separate standard streams in pipe mode and validate session lifetime, resize, signal delivery and cleanup across disconnection. Encode only paths, arguments and permitted environment values in the control message. Credentials are excluded from remote command strings and diagnostics.

### Use a narrow same-path workspace contract

Forward the canonical macOS working path only when the corresponding absolute guest path is inside a verified, writable, preconfigured Podman Machine share. Apply the same check to the effective parent with `--git-worktree`, preserving Git's absolute metadata paths. Evaluate protected paths against all effective writable binds. Reuse the managed launcher's overlap checks and account for symlink aliases and case-insensitive macOS shares at the Mac boundary. Reject writable access to the Mac entry and its aliases, machine config and connection files, and guest release and policy inputs. Document the operator-controlled location for the Mac entry and the existing narrow share prerequisite so setup can be rerun safely. Native guest storage supplies actual Linux ownership, mode and Unix socket semantics for private state, runtime, egress and toolchain libraries. [Podman Machine share options](https://docs.podman.io/en/stable/markdown/podman-machine-init.1.html#volume-v-source-target-options)

### Qualify the actual guest architecture

Use verified engine metadata and the guest's native architecture to select the pinned compiler, guard and matching images. Normalize Podman's `arm64` and Linux's `aarch64` names to one value. Extend the existing guard source for the native aarch64 syscall ABI and architecture-specific seccomp identity, retaining the existing Landlock ABI floor, static ELF checks, OCI seccomp and active LSM policies. Validate the ELF machine, digest and filter identity before launch. Keep the compatibility rules for the two native ABIs explicit and fail closed for unrecognized ABIs, guard identities and inputs.

Feed the verified identity through setup, control manifests, proxy readiness and qualification. Include new guest bootstrap code in the appropriate protected release and qualification inputs. Bind reports to the current guest boot, Linux engine and security state, code, guard, images, hardening, mode and policy. Extend the controlled checks for the VM host-facing boundary, including the guest path toward the Mac and alternate socket families such as AF_VSOCK where exposed. Evidence must demonstrate the required denials under the active guard. Record `libkrun` and versions as measured evidence only when the real checks run.

### Keep the core build and catalog pins native

Audit the actual OCI manifests behind the runtime, proxy, guard-build and engine pins. Use reviewed pinned multi-architecture indexes or architecture-specific pinned inputs. Provide an early diagnostic when a required input cannot run natively. Keep current x86_64 pins for every unaffected input. For reviewed toolchain catalog recipes, audit the Go, Java, Maven, Node, Python and Rust inputs. Reuse multi-architecture sources where verified and publish any architecture variants with their own pinned checksums. Recipes without a reviewed aarch64 variant can remain unavailable with a clear catalog indication. Preserve existing operator recipe semantics and named mirror guidance. Use one pinned native systemd image intended for the nested-engine acceptance check. Verify architecture-specific package repository paths before using RPM mirror examples on ARM64.

## Risks / Trade-offs

- Podman Machine filesystem sharing can change ownership, alias resolution and case behavior. Check the same-path project mapping and workspace overlap before launch, and exercise both normal Git operations and worktrees on real macOS.
- An SSH invocation can allocate a terminal differently or mask an exit/disconnect status. Test both I/O modes, including separate streams, interrupts and disconnect cleanup, and record the real Podman, guest and launcher versions.
- A guest may expose a new host-facing transport or be subject to a different kernel policy. The per-installation gate must fail when required enforcement cannot be demonstrated. Build and synthetic tests alone cannot establish release evidence.
- Nested systemd depends on the guest's rootless cgroup delegation and a native systemd image. Run the existing engine eligibility and containment checks and record the outcome before describing the target as measured.

## Migration Plan

1. Add the Apple Silicon path to the reference, with a staged guest release and the existing activation and rollback rules. Document the prestarted rootless `libkrun` machine and project share needed for setup.
2. Run the available working-session tests, record unavailable evidence and tag the reference at closure. Run the real Apple Silicon checklist as follow-up and update the release evidence with the observed results.
3. Propagate by the reference adoption workflow. Validate Codex with a provider API smoke in its separate adoption. For a failed guest update or incompatible guest change, keep the last working release active and requalify it against the current guest before starting a restricted session.
