# Spec Delta

## MODIFIED Requirements

### Requirement: Bounded agent hooks
The core SHALL call agent code only through the documented hooks `agent_validate`, `agent_approval_bypass`, `agent_command_args`, `agent_environment`, `agent_mounts` and `agent_build_args`, each at its documented point. A missing hook SHALL fall back to the core default. The core SHALL refuse a hook output outside its contract and SHALL stop with the hook's name when a hook fails. No hook SHALL run during shutdown or help.

#### Scenario: Agent part without hooks
- **WHEN** `agent/launcher.sh` defines none of the hooks
- **THEN** the session runs with the core's default behavior

#### Scenario: Hooks never see session identity
- **WHEN** the fixture agent part records the variables visible to each hook
- **THEN** none contains the session token or the container ID

#### Scenario: Hook output outside its contract
- **WHEN** a hook returns a writable bind, a mount over `/tmp`, `/run`, the workspace, the home or another mount, a malformed tmpfs size, or a variable name the core sets
- **THEN** the core refuses to start the session and names the hook

#### Scenario: Leftover help hook
- **WHEN** a wrapper's `agent/launcher.sh` still defines `agent_help`
- **THEN** the alignment check fails and names `agent/help.txt` as the place for its text
- **AND** the core never calls the function

## ADDED Requirements

### Requirement: Static agent help text
Each wrapper SHALL keep the help of its agent-specific variables as static text in `agent/help.txt`. That text SHALL appear in `--hull-help` after the common variables on the Linux, macOS and Windows entries, without running agent code.

#### Scenario: Agent help on every platform
- **WHEN** a wrapper's `agent/help.txt` documents its agent-specific variables
- **THEN** the Linux, macOS and Windows entries print that text after the common variables in `--hull-help`

#### Scenario: Wrapper without agent help
- **WHEN** a wrapper's `agent/help.txt` is empty
- **THEN** `--hull-help` prints the common help without an agent part
