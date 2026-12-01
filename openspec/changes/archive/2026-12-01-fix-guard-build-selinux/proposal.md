# Proposal

## Why

Fresh restricted setup on Apple Silicon reached the compiler inside Podman Machine, where enforcing SELinux denied `cc1` access to `guard.c` mounted from the protected guest release. The same setup also exposed two macOS prerequisites that the README needs to make explicit for external workspace volumes.

## What Changes

- Build the guard with rootless Podman on SELinux-enforcing Linux, including inside Podman Machine on macOS, while keeping the installed release private.
- Limit compiler mounts to disposable build inputs and output. Clean up the staging files on success, failure and interruption.
- Document how to initialize Podman Machine with workspace volumes mounted read/write at the same absolute paths on the Mac and in the guest. Explain that workspace volume directories must deny group write and that the launcher's machine path checks also reject group or other write access on the checked paths and their ancestors.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `container-setup` covers fresh guard compilation under enforcing SELinux and limits the compiler's access to temporary build inputs and output.
- `macos-launcher` specifies the workspace volume initialization and permissions guidance in the README.

## Impact

The shared guard packaging script, focused setup and guard tests, the macOS section of the README and the validation record are affected. Setup continues to use the prepared immutable toolchain, rootless Podman and the existing guard validation and activation flow.
