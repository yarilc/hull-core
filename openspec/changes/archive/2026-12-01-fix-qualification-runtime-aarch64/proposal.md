# Proposal

## Why

On the Apple Silicon Podman Machine, `sandbox-ref-42` passed the Unix positive controls. The guarded probe then failed in `network/qualification_runtime.py` with errno 14 (`EFAULT`). The check for kernel argument truncation calls raw syscall 41, which is `socket` only on x86_64. On aarch64, 41 is `pivot_root`, so the check fails before it reaches the guard filter. The file already maps `socket` per architecture (41 on x86_64, 198 on aarch64), but this check was written before aarch64 support and never used the mapping.

## What Changes

- Use the native `socket` syscall number in the truncation check. Behavior on x86_64 is unchanged, because the mapped number is 41 there.
- Add a static regression test. Every raw syscall in the guarded runtime checks must use either a number shared by x86_64 and aarch64 or the per-architecture mapping.
- Record the working-session checks for closure as `sandbox-ref-43`, and the Apple Silicon setup as follow-up after closure.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The `network-egress` requirements already require a native aarch64 guard to pass local qualification ("Architecture-bound guard identity", "Credential-free local enforcement qualification"). This change restores that behavior without changing a requirement, so the change declares `skip_specs: true`.

## Impact

The change affects the protected guarded-probe program `network/qualification_runtime.py`, the qualification tests and the validation record. The guard, its filter, the gate and the launcher are not changed. Changing qualification code invalidates existing reports through the code fingerprint, so installations requalify after the update.
