# Spec Delta

## MODIFIED Requirements

### Requirement: Protected managed installation in the guest
The macOS entry SHALL run guided setup and every subsequent managed launch as the guest's non-root user. The active release, managed preferences, private state, credentials and egress control assets SHALL reside on protected native guest storage. The Linux launcher SHALL operate on the guest-local verified Podman engine. Setup guidance that the Linux launcher gives for a launch from the macOS entry SHALL name the macOS entry's setup, not a path inside the guest.

#### Scenario: First setup and ordinary launch
- **WHEN** an eligible machine has no managed release and the operator runs `--container-setup` from the reference checkout
- **THEN** the entry reaches guided setup and the accepted release is installed in guest storage
- **AND** ordinary invocation uses that release from other projects and reports setup guidance if the release is missing

#### Scenario: Interrupted update or declined setup
- **WHEN** a refresh fails, is cancelled or is declined before activation
- **THEN** a previously working release stays selectable and the launcher reports the result

#### Scenario: Guest service unavailable
- **WHEN** the saved restricted mode cannot use a verified guest-local rootless Unix service
- **THEN** ordinary launch fails with setup guidance and starts no session
- **AND** no host Podman socket or forwarded engine endpoint reaches the session

#### Scenario: Setup guidance names the macOS entry
- **WHEN** a launch from the macOS entry stops with setup guidance, for example because a restricted mode has no protected installation or a state directory has no container label on an SELinux guest
- **THEN** the guidance names the wrapper's `--container-setup` from its checkout on the Mac
- **AND** it names neither the release path in the guest nor the guest's managed launcher
- **AND** a label refusal says to run its `chcon` command inside the machine
