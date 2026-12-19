# Proposal

## Why

The Alpine 3.20 line used by the static guard compiler has lost upstream support. Alpine 3.25 has stable images for both supported architectures.

## What Changes

- Move the guard compiler Alpine line from Alpine 3.20 at `d9e853e87e55`, out of support since 2026-04-01 to Alpine 3.25, starting with 3.25.1 at `deacde40308b` after admission, subject to the update admission policy.
- Move `network/guard-build.Containerfile` to the admitted multi-architecture index. Refresh the Alpine 3.20 children used by the Windows and runtime smoke fixtures with verified replacement artifacts.
- Accept the self-relocating static-PIE guard that the Alpine 3.25 compiler emits for the unchanged `-static` flags: `verify_guard_elf` in `network/control.py` admits one `PT_DYNAMIC` segment in an `ET_DYN` executable marked `DF_1_PIE` that carries only self-relocation tags. It still rejects `PT_INTERP`, a non-PIE dynamic segment and every external loading tag.
- Document the Alpine 3.25 build-time repository host (`cdn.alpinelinux.org`) in `docs/setup.md` and the new toolchain identity in `network/README.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change: a static-PIE guard is still the native static guard of "Architecture-bound guard identity", with no interpreter and no external library.

## Impact

- Affected repository — `hull-core`. The build image compiles the static native bootstrap. Its identity is a setup input, and setup and fixture tests contain Alpine digest expectations.
- The startup check of the guard binary in the shared `network/control.py` changes, so every wrapper receives the relaxed check with the guard built by the new compiler at its next adoption.
- At the reference release, verify production guard runs and the Windows validation fixture on operator hosts, then follow normal wrapper adoption.
