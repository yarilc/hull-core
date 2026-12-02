# Spec Delta

## MODIFIED Requirements

### Requirement: Untested security modules are documented
Documentation SHALL state that on SELinux hosts setup gives the toolchain library the shared container label, that the tools in the library were not tested with SELinux or AppArmor enforcement, and that tools must be profiled by the operator on such hosts.

#### Scenario: Operator reads the toolchain documentation
- **WHEN** an operator reads `docs/toolchains.md` or `docs/security.md` (linked from `README.md`)
- **THEN** it states that setup labels the library on SELinux hosts and that SELinux and AppArmor enforcement remain untested for the tools the library holds

### Requirement: Windows library location is documented
Documentation SHALL state that on Windows the toolchain library lives inside the Podman machine's distribution, is shared by the wrappers that run in that machine, and is lost when the machine is recreated, after which the operator adds the toolchains again.

#### Scenario: Operator reads the Windows documentation
- **WHEN** an operator reads `docs/windows.md` (linked from `README.md`)
- **THEN** it states where the library lives and that recreating the machine removes it
