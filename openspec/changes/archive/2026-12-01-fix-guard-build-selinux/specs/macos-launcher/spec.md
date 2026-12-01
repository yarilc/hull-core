# Spec Delta

## MODIFIED Requirements

### Requirement: macOS validation instructions
Documentation SHALL describe the Apple Silicon and rootless Podman Machine prerequisites, supported workspace mapping, protected installation, network modes and validation evidence for the initial `libkrun` target. The README SHALL explain how to initialize Podman Machine with the intended workspace volumes at identical absolute paths and state that the Mac directories used as the roots of these mounts must deny group write.

#### Scenario: Working session has no Apple Silicon machine
- **WHEN** synthetic launcher tests and Linux or Windows regressions run without the target macOS host
- **THEN** the validation record distinguishes that evidence from pending real terminal, shared filesystem, restricted mode, mirror and nested systemd checks

#### Scenario: Workspace on an external Mac volume
- **WHEN** an operator prepares a Podman Machine for a checkout or projects on an external volume
- **THEN** the README shows how to configure a read/write workspace share with `podman machine init --volume` and matching absolute host and guest paths
- **AND** it distinguishes a read/write share for the operator from group write permissions on the Mac
- **AND** it explains that machine control paths and their ancestors are rejected if writable by the group or by others
