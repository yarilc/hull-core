# windows-launcher Spec Delta

## MODIFIED Requirements

### Requirement: Machine distribution and user selection
The entry SHALL target the dedicated `hull` Podman Machine by default (overrideable via `<P>_WINDOWS_MACHINE`), require `podman.exe` and `wsl.exe`, and resolve the WSL distribution and non-root user via `podman machine inspect`, with `<P>_WSL_DISTRO` and `<P>_WSL_USER` overrides. It SHALL refuse any machine, distro, or user name that does not start with an alphanumeric character, contains `..`, or uses characters outside ASCII letters, digits, `.`, `_`, and `-`.

#### Scenario: Default machine
- **WHEN** neither `<P>_WINDOWS_MACHINE` nor `<P>_WSL_DISTRO` nor `<P>_WSL_USER` is set
- **THEN** the entry targets the dedicated `hull` Podman Machine and resolves its WSL distribution and non-root user from `podman.exe` metadata

#### Scenario: Missing distribution
- **WHEN** the selected dedicated machine is not initialized or its WSL distribution is not registered during an ordinary launch
- **THEN** the entry exits with status 1 naming the machine and `--hull-setup` before running anything in WSL, without initializing a machine

#### Scenario: Missing user
- **WHEN** the selected user does not exist in the distribution
- **THEN** the entry exits with status 1 naming the user and the distribution

#### Scenario: Invalid name
- **WHEN** `<P>_WINDOWS_MACHINE`, `<P>_WSL_DISTRO`, or `<P>_WSL_USER` contains a space, a quote, a leading `-`, or `..`
- **THEN** the entry exits with status 1 before running `podman.exe` or `wsl.exe`

#### Scenario: Missing podman executable
- **WHEN** `podman.exe` is not available on `PATH`
- **THEN** setup, install, and ordinary launches exit with status 1 naming `podman.exe` before running WSL

### Requirement: Installation location and missing installation
The entry SHALL locate the installation at `.local/lib/<name>` under the selected user's home or at a validated native Linux distribution path in `<P>_WSL_INSTALLATION` (refusing `..` segments, `/mnt/...` drive paths, and non-native or untrusted directories before executing `bootstrap.sh`). When the installation or its current release is missing, the entry SHALL exit with status 1 naming `<name>.ps1 --hull-setup`, without running setup.

#### Scenario: Machine reset
- **WHEN** the machine was recreated after setup and the user launches the entry
- **THEN** it exits with status 1 asking to rerun `<name>.ps1 --hull-setup`

#### Scenario: Custom installation directory
- **WHEN** setup installed into `/home/user/sandbox` and `<P>_WSL_INSTALLATION=/home/user/sandbox` is set
- **THEN** the launch uses that installation

#### Scenario: Untrusted or drive-backed installation path refused
- **WHEN** `<P>_WSL_INSTALLATION` contains `..`, starts with `/mnt/`, or resolves to a non-native or group/other-writable directory in WSL
- **THEN** the entry exits with status 1 without executing `bootstrap.sh`

### Requirement: Environment forwarded by name to the distribution
The entry SHALL forward to the launcher in the distribution, with unchanged values: valid `<P>_*` variables except `<P>_WSL_*` and `<P>_WINDOWS_*`; the profile's configuration-directory variable holding a distribution path; its approval-bypass and credential variables; and `<P>_ENV_VARS`. It SHALL forward no other Windows variable, ignore `WSLENV`, block distribution/Podman control names (including `CONTAINERS_*` and `PODMAN_*`), and restore the PowerShell environment afterward.

#### Scenario: Launch settings from PowerShell
- **WHEN** `$env:<P>_MEMORY_LIMIT='2g'` is set in PowerShell
- **THEN** the launcher in the distribution receives `<P>_MEMORY_LIMIT=2g`

#### Scenario: Listed variable
- **WHEN** `<P>_ENV_VARS` is `GH_TOKEN` and `GH_TOKEN` is set in PowerShell
- **THEN** the session receives `GH_TOKEN` by name under the launcher's forwarding rules

#### Scenario: Name reserved by the distribution
- **WHEN** `<P>_ENV_VARS` lists `PATH`, `CONTAINERS_CONF`, or `PODMAN_CONNECTIONS_CONF`
- **THEN** the entry does not forward it and prints one notice naming it

#### Scenario: Credential variable of an authentication method
- **WHEN** the profile's API method declares `credential_env` `<KEY>`, `<KEY>` is set in PowerShell, and the user launches a provider session that uses that method
- **THEN** the launcher in the distribution receives `<KEY>` with its value, and the session receives it as on Linux

#### Scenario: Credential variable not set
- **WHEN** `<KEY>` is unset or empty in PowerShell
- **THEN** the entry does not forward it

#### Scenario: Unrelated Windows variable
- **WHEN** `USERPROFILE` is set and not listed
- **THEN** the distribution does not receive it

#### Scenario: Session environment restored
- **WHEN** the launch ends, successfully or not
- **THEN** `WSLENV` and every variable the entry set have their previous values in the PowerShell session

#### Scenario: Name that would split WSLENV
- **WHEN** a Windows variable named `<P>_X:BASH_ENV/u` is set
- **THEN** the entry does not forward it, prints a notice naming it, and `BASH_ENV` does not reach the distribution

#### Scenario: Windows path in the configuration-directory variable
- **WHEN** the profile's configuration-directory variable holds a Windows path, such as one set for the native agent
- **THEN** the entry does not forward it and prints a notice, so the configuration directory saved by setup applies
