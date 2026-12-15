# Spec Delta

## MODIFIED Requirements

### Requirement: Windows management command help
The Windows entry SHALL print the detailed help of `--hull-toolchain`, `--hull-mirror`, `--hull-acl`, `--hull-netlog` and `--hull-cache` from its checkout or installed copy when the only argument after the command is `help` or `--help`. It SHALL do so with status 0, without running `wsl.exe`, querying or starting a machine, or creating state.

#### Scenario: Toolchain help with the machine stopped
- **WHEN** the user runs `<name>.ps1 --hull-toolchain help` while the dedicated machine is stopped
- **THEN** the toolchain help is printed, the machine stays stopped and the status is 0

#### Scenario: Cache help with the machine stopped
- **WHEN** the user runs `<name>.ps1 --hull-cache help` or `<name>.ps1 --hull-cache --help` while the dedicated machine is absent or stopped
- **THEN** the cache help is printed, no `wsl.exe` or `podman.exe` command runs, the machine stays untouched, and the status is 0

#### Scenario: Help form with extra arguments
- **WHEN** the user runs `<name>.ps1 --hull-mirror help npm`
- **THEN** the entry does not print local help and handles the arguments as an ordinary management command invocation
