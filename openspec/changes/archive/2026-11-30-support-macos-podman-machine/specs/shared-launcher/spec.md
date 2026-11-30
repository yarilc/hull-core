# Shared launcher delta

## ADDED Requirements

### Requirement: Agent-neutral macOS launcher
The shared launcher SHALL include a macOS entry path and guest bootstrap sourced from the reference. Wrapper identity and forwarding rules SHALL come from the agent profile and shared contracts. Setup SHALL package every guest-side file required by the bootstrap in the protected release.

#### Scenario: Comparing reference and wrapper launchers
- **WHEN** a sibling adopts the macOS launcher from a reference tag
- **THEN** the shared files match the tag byte for byte and contain no agent identifiers
- **AND** the adoption checklist names the thin entry update and the macOS validation steps

#### Scenario: Subsequent launch from another project
- **WHEN** a managed macOS session launches from a different project after setup
- **THEN** the guest bootstrap and Linux launcher are loaded from the protected release

### Requirement: Shared macOS entry tests
Shared tests SHALL exercise macOS dispatch and the guest bootstrap with synthetic machine metadata and a fake transport on Linux. Tests SHALL distinguish transport behavior they simulate from observations on a real macOS host.

#### Scenario: Transport regression
- **WHEN** the macOS entry drops an empty argument, accepts an ineligible machine, forwards a reserved variable, alters piped data or accepts a writable overlap
- **THEN** a shared test detects the regression without access to a Mac

#### Scenario: Linux and Windows invocation
- **WHEN** the existing Linux or Windows entry launches a session
- **THEN** its invocation continues through the corresponding launcher path
