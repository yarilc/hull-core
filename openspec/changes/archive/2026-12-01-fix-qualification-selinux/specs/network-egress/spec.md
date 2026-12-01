# Spec Delta

## ADDED Requirements

### Requirement: Offline qualification with enforcing SELinux
Offline qualification SHALL run its full credential-free gate on eligible rootless engines with SELinux enforcing. The gate SHALL confine any relabeling to disposable gate-owned or launch-owned inputs and preserve the permissions and labels of the managed release, real workspace and persistent state.

#### Scenario: Offline qualification with enforcing SELinux
- **WHEN** an eligible rootless engine has SELinux in enforcing mode and offline qualification starts with a prepared runtime and native guard
- **THEN** the peer, positive controls and production guarded probes run with SELinux confinement active
- **AND** the gate verifies all existing required controls in both shared and isolated qualification state layouts and publishes a report only after the required evidence and cleanup succeed

#### Scenario: Qualification with SELinux disabled
- **WHEN** the gate runs on an eligible engine with SELinux disabled
- **THEN** the gate applies the same checks and report criteria

#### Scenario: Peer exits before readiness
- **WHEN** the controlled peer exits or fails to report readiness within the gate deadline
- **THEN** qualification reports the failed peer stage and, when available, a bounded and sanitized diagnostic from the peer
- **AND** the gate cleans up only its own resources and issues no successful report
