# Spec Delta

## MODIFIED Requirements

### Requirement: Thin wrapper entry script
Each wrapper's `<wrapper>-container.sh` SHALL only set the shell options, keep the invoked path, locate its directory with GNU `readlink -f` or, when readlink is missing, with the invoked path's directory, and source the core with the wrapper's `agent/launcher.sh` and its arguments. A missing readlink SHALL be reported by the core in the same order as other host-tool prerequisites, so help and setup guidance still work without it.

#### Scenario: Comparing two wrappers
- **WHEN** the entry scripts of two wrappers are compared after replacing the wrapper name
- **THEN** they are identical

#### Scenario: Help without readlink
- **WHEN** `--hull-help` runs on a host without readlink, Podman or timeout
- **THEN** the help is printed and the exit status is 0

### Requirement: Common launcher interface
Every wrapper SHALL accept the same `--hull-*` options and `<P>_*` variables with the same meaning and defaults, as defined by the core, where `<P>` is the profile's variable prefix. The default network mode SHALL be `provider` for a profile with authentication methods and `offline` otherwise. A profile whose command is a shell SHALL always run in shell mode. Agent-specific variables SHALL be read only by agent hooks and SHALL appear in `--hull-help` after the common ones.

#### Scenario: Agent profile without a mode
- **WHEN** a wrapper whose profile has authentication methods starts without `<P>_NETWORK` and without provider settings
- **THEN** it selects `provider`, stops with setup guidance, and performs no engine or state operation

#### Scenario: Shell profile
- **WHEN** the reference starts with or without `--hull-shell`
- **THEN** it runs `/bin/bash` with the arguments in both cases

## ADDED Requirements

### Requirement: Harness metadata in the agent profile

The agent profile SHALL accept an optional `harness` object with the harness's full product `name` and its `vendor`. A profile that declares authentication methods SHALL declare it. Only documentation rendering SHALL read it.

#### Scenario: Wrapper profile without harness metadata

- **WHEN** a profile declares authentication methods and no `harness` object
- **THEN** profile validation fails naming the field

#### Scenario: Reference profile

- **WHEN** the reference profile declares no authentication method and no `harness` object
- **THEN** it validates, and its rendered documentation carries no non-affiliation notice

### Requirement: Shared variables stay outside product prefixes

Shared files SHALL name the variables they define with the `HULL_` prefix. No shared variable SHALL start with the environment prefix of this checkout's profile or of a sibling profile.

#### Scenario: Shared variable inside a product prefix

- **WHEN** a shared file names a variable that starts with `HULL_CORE_` or with a sibling product's prefix
- **THEN** the shared identifier scan reports the file and line
