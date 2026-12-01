# Spec Delta

## MODIFIED Requirements

### Requirement: Untested security modules are documented
Documentation SHALL state that on SELinux hosts setup gives the toolchain library the shared container label, that the tools in the library were not tested with SELinux or AppArmor enforcement, and that tools must be profiled by the operator on such hosts.

#### Scenario: Operator reads the toolchain documentation
- **WHEN** an operator reads the README toolchain section
- **THEN** it states that setup labels the library on SELinux hosts and that SELinux and AppArmor enforcement remain untested for the tools the library holds
