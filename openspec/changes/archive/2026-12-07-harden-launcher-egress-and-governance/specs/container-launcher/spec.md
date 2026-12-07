# container-launcher Spec Delta

## ADDED Requirements

### Requirement: Safe temporary staging directories
Temporary staging directories created by the launcher or setup (`session_dir`, `build_ca_stage`) SHALL NOT contain option-delimiter characters (`:`, `,`, CR, LF) and SHALL NOT overlap the workspace mount or agent-writable state directories. An unsafe `TMPDIR` SHALL fail before staging files or creating containers.

#### Scenario: TMPDIR overlaps workspace
- **WHEN** `TMPDIR` resolves inside the workspace mount or an agent-writable state directory
- **THEN** the launcher refuses the launch before writing `agent.args`, `engine.args`, or CA staging files

#### Scenario: TMPDIR contains volume or secret delimiters
- **WHEN** `TMPDIR` contains `:` or `,`
- **THEN** the launcher or setup refuses the operation before invoking `podman create`, `podman run`, or `podman build --secret`
