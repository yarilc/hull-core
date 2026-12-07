# macos-launcher Spec Delta

## MODIFIED Requirements

### Requirement: Bounded environment forwarding
The macOS entry SHALL forward only wrapper settings, profile `native.forwarded_env` entries, and contract-permitted names, blocking shell, loader, temp-dir, and Podman control variables (`SHELLOPTS`, `BASHOPTS`, `PS4`, `CDPATH`, `GLOBIGNORE`, `CONTAINERS_*`, `PODMAN_*`, `TMPDIR`, `LD_*`, `DYLD_*`) on both host and guest sides. Credentials SHALL travel privately without appearing in command arguments, workspace files, or diagnostics.

#### Scenario: Approved variables and reserved names
- **WHEN** the operator configures a supported credential, a variable matching `native.forwarded_env`, or an explicitly listed variable alongside guest transport variables
- **THEN** the guest wrapper receives only eligible overrides and continues to apply the selected mode's credential rules
- **AND** the session receives no SSH agent forwarding, connection identity material or host Podman control socket

#### Scenario: Shell and Podman hijack variables blocked
- **WHEN** `<P>_ENV_VARS` lists `SHELLOPTS`, `PS4`, `CONTAINERS_CONF`, or `TMPDIR` on macOS
- **THEN** neither the macOS entry nor the guest launcher forwards those variables into the guest shell or `podman` environment
