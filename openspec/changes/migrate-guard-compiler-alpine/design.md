# Design

## Context

The build image compiles the static native bootstrap. Its identity is a setup input, and setup and fixture tests contain Alpine digest expectations. See `proposal.md` for the affected input.

## Goals / Non-Goals

**Goals**

- Select and verify an admitted release of the guard compiler Alpine line.
- Preserve the existing acceptance contracts that the updated input serves.

**Non-Goals**

- Unrelated pin changes or publication outside the existing release procedure.

## Decisions

1. **Admission and evidence.** Use the family update admission policy in `hull-core/docs/propagation.md` before editing the pin. The December 19 availability check is a baseline for review. Record the check time, source publication times, any exclusions, package and advisory findings, and the decision in the owning repository's `docs/validation.md`. Read the Alpine and APK package changes across the migration, confirm the platform index and static compiler dependencies, and record the supported candidate.
2. **Update scope.** Use an Alpine 3.25 pinned index for the compiler and architecture-appropriate source digests for fixture paths. Preserve compile flags, runtime guard ABI, enforcement profiles and staging logic. Because Alpine 3.25 GCC 15 (`--enable-default-pie`) emits self-relocating static-PIE binaries (`ET_DYN` with a `PT_DYNAMIC` segment carrying `DF_1_PIE` and zero `PT_INTERP` or external library tags), extend `verify_guard_elf` in `network/control.py` (and `tests/test_guard.py` / `tests/test_platform.py`) to admit pure self-relocating static-PIE binaries while continuing to reject `PT_INTERP`, non-PIE `PT_DYNAMIC`, and any external dynamic-loading tag. Update `docs/setup.md` for Alpine 3.25's changed build-time repository host (`cdn.alpinelinux.org`).
3. **Integration and rollout.** Use `tools/select-tests.py` for the actual files and record the selected checks with the map SHA-256. Shared copies move through the relevant reference or kit-reference release and adoption procedures.

## Risks / Trade-offs

- Changes in musl, headers or GCC can affect the static output → inspect ELF linkage and exercise the real guard, including the SELinux-capable path where available.

## Migration Plan

1. Verify the source and artifact identity before selecting the candidate.
2. Stage the scoped changes and run the applicable session checks before treating the candidate as usable.
3. If validation finds a regression, retain the previous pin and record the failure. If a candidate image or kit was already installed for a smoke run, revert to the last verified installation through its existing rollback or registration procedure.

## Upstream Sources

- [Alpine release branches](https://www.alpinelinux.org/releases/) and [Alpine 3.25.1 notes](https://alpinelinux.org/posts/alpine-3.25.1-released/)
