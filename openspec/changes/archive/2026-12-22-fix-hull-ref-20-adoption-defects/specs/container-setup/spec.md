# Spec Delta

## ADDED Requirements

### Requirement: State mode explanation names the shared directories
Before advanced setup asks for the state mode, it SHALL explain that shared state exposes the selected host configuration and each directory in the profile's `native.shared_dirs`, named in profile order. When the profile declares no shared directory, the explanation SHALL say that no other directory is shared. It SHALL also explain that isolated state starts a fresh private home and copies nothing.

#### Scenario: Profile with shared directories
- **WHEN** advanced setup reaches the state question for a profile that declares `.local/share/opencode` and `.local/state/opencode` in `native.shared_dirs`
- **THEN** the explanation names `.local/share/opencode, .local/state/opencode` as the shared directories

#### Scenario: Profile without shared directories
- **WHEN** advanced setup reaches the state question for a profile whose `native.shared_dirs` is empty
- **THEN** the explanation says that shared state exposes no other directory
- **AND** it names no directory
