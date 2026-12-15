# Spec Delta

## MODIFIED Requirements

### Requirement: Grouped common help
`--hull-help` SHALL list every `--hull-*` option the core accepts, grouped under session options, installation, management commands and information. Each management command (`--hull-toolchain`, `--hull-mirror`, `--hull-acl`, `--hull-netlog`, `--hull-cache`) SHALL have a one-line purpose and a pointer to its detailed help. The environment section, setup guidance and security notes SHALL follow the option groups.

#### Scenario: Operator looks for management commands
- **WHEN** the operator runs `--hull-help`
- **THEN** the output has a management commands group stating once that these commands must be the first argument
- **AND** it lists `--hull-toolchain`, `--hull-mirror`, `--hull-acl`, `--hull-netlog` and `--hull-cache`, each with its purpose and the line `details: --hull-<command> help`

#### Scenario: Every option is listed
- **WHEN** the core accepts a `--hull-*` option for operators
- **THEN** `--hull-help` lists it in exactly one group

#### Scenario: Existing content is kept
- **WHEN** the operator runs `--hull-help`
- **THEN** the output still lists the common environment variables with their defaults, the agent-specific help after them, the setup guidance and the security notes

### Requirement: Management command help
`--hull-toolchain`, `--hull-mirror`, `--hull-acl`, `--hull-netlog` and `--hull-cache` SHALL print their detailed help and exit with status 0 when the only argument after them is `help` or `--help`. The detailed help SHALL state the command's purpose, the files or directories it reads or writes, every subcommand or option with its arguments, at least one example and the related guide.

#### Scenario: Toolchain help
- **WHEN** the operator runs `--hull-toolchain help`
- **THEN** the output describes `add <recipe.json>`, `list`, `remove <name>`, `verify [<name>]`, `restore [<name>]` and `help`, names the toolchain library location and `<P>_TOOLCHAINS_DIR`, gives examples and points to `docs/toolchains.md`
- **AND** the status is 0

#### Scenario: Equivalent forms
- **WHEN** the operator runs `--hull-mirror --help`
- **THEN** the output is the same as for `--hull-mirror help`

#### Scenario: Help of every management command
- **WHEN** the operator runs `help` after `--hull-mirror`, `--hull-acl`, `--hull-netlog` or `--hull-cache`
- **THEN** the output describes, respectively, the mirror subcommands and the mirror guide, the ACL subcommands with the accepted rule forms and the project they act on, the `--follow`, `--session <n>` and `--json` options with the retained logs, and the `list`/`prune` subcommands with explicit targets, `--older-than`, `--dry-run`, `--json`, and managed guest storage locations

#### Scenario: Help with extra arguments
- **WHEN** the operator runs `--hull-acl help list`
- **THEN** the command fails with its usage message and prints no detailed help

#### Scenario: Usage errors point to help
- **WHEN** a management command receives an unknown subcommand or a wrong number of arguments
- **THEN** its usage message mentions `help`
