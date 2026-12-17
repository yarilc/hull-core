# Design

## Context

`network/build-guard.sh` mounts the entire source root read-only and the selected output directory read/write into the compiler. Podman keeps the existing labels on these mounts. On the operator's Apple Silicon Podman Machine, `getenforce` returned `Enforcing` and the guest journal recorded `cc1` in `container_t` denied `{ read }` on `guard.c` labeled `default_t` at 01:12:11 on 2026-12-01, with `permissive=0`. The source was on guest-native storage. The workspace share had already passed its checks.

## Goals / Non-Goals

**Goals**

- Keep the shared build compatible with restricted setup and the existing manual packaging command.
- Confine the compiler to the exact build inputs and its own output while preserving the installation's access protections.

**Non-Goals**

- The workspace change is documentation only. Workspace admission and guest transport remain governed by the existing macOS launcher specification.

## Decisions

1. **Stage a minimal build tree.** Create uniquely named, private scratch directories on the same guest-native filesystem as the validated output, using dedicated input and output subdirectories. Copy only `guard.c`, `guard_landlock.h` and `guard_seccomp.h` into the input directory. Bind the input read-only with `ro,Z` and the scratch output read/write with `rw,Z`, using separate container paths. Keep the immutable image ID, compiler flags, `keep-id`, rootless UID/GID, read-only container root and disabled networking. A bind of the managed release would expose unrelated files to the compiler and private relabeling on that bind would change installation metadata. [Podman volume labeling](https://docs.podman.io/en/stable/markdown/podman-run.1.html#volume-v-source-volume-host-dir-container-dir-options)
2. **Publish using the existing output boundary.** Copy the compiled bytes to the packaging script's private temporary artifact in the requested output directory so the artifact uses that directory's host security context. Run the existing version check, publish the executable and write its SHA-256 manifest. Retain the setup-owned container ID file and clean up scratch data and owned compiler resources on success, error and handled interruption. A failed candidate remains subject to setup's existing rollback.
3. **Document same-path shares and Mac permissions separately.** In the README's macOS section, show an initialization example such as `podman machine init --volume /Volumes/<volume>:/Volumes/<volume>`, with one mapping per required workspace root and the checkout included for setup. Explain that each share needs read/write access for the operator and its Mac directory must have group write disabled. For keys, machine configuration and launcher trust state, the launcher also checks the declared and resolved paths and all their ancestors for group or other write access. Use an example path rather than an instruction to change the permissions of an entire existing volume. [Podman Machine volume configuration](https://docs.podman.io/en/stable/markdown/podman-machine-init.1.html#volume-v-source-target-options)

## Risks / Trade-offs

- Podman must be able to relabel the scratch binds on the selected native filesystem. Let the existing setup error and rollback path handle relabeling failures. Exercise cleanup even when the compiler fails before writing an artifact.
- The shared script also runs on Linux systems where SELinux is disabled. Preserve the same rootless invocation and validate the staging and publication contract in the working session.
- The reported host confirms the original failure. A successful build, qualification and launch with the fix on that host are follow-up evidence.

## Migration Plan

Rerun the same macOS setup from a checkout containing the fix. Fresh restricted installs and approved refreshes that compile a guard use the new staging layout. The existing managed release selection remains the rollback point if preparation fails.
