# container-setup Spec Delta

## MODIFIED Requirements

### Requirement: Preferences without budgets are migrated
Setup SHALL migrate saved preferences from earlier schemas lacking budget/lifetime fields and SHALL gracefully reset removed or obsolete `auth` methods (or `yolo=true` when the profile declares no `approval_bypass_env`) to valid profile defaults with a notice when loading for setup. New installations SHALL be saved with the current schema. Unknown fields, unsupported schema versions, and strict non-setup launches SHALL still be rejected.

#### Scenario: Rerun from an earlier installation
- **WHEN** setup is rerun over an installation whose preferences use the previous schema
- **THEN** setup proposes the default budgets and lifetime and saves the activated release with the current schema

#### Scenario: Rerun after a wrapper removes an authentication method
- **WHEN** setup reruns over saved installation or host preferences whose `auth` value is no longer declared in `agent/profile.json`
- **THEN** setup prints a migration notice, resets `auth` to a valid default for the current profile, and proceeds with the interactive setup instead of aborting before questions

#### Scenario: Unsupported schema
- **WHEN** preferences declare an unknown schema version or contain an unknown field
- **THEN** setup and the launcher fail before image operations, as before
