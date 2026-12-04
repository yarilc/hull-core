# Spec Delta

## ADDED Requirements

### Requirement: Shared Windows machine start and stop across sessions
The Windows entry SHALL coordinate dedicated Podman Machine startup and shutdown across all sandbox wrappers using kernel-released exclusive per-session file locks under `%LOCALAPPDATA%\sandboxes`. The first active wrapper SHALL start the dedicated machine via `podman.exe`, concurrent sessions across any wrapper SHALL share it, and the last active wrapper to exit SHALL stop it via `podman.exe`.

#### Scenario: Concurrent sessions across wrappers share one running machine
- **WHEN** two sandbox wrapper sessions run concurrently on Windows and the first session exits
- **THEN** the second session shares the running dedicated machine without restarting it
- **AND** the first exit releases its lock and leaves the machine running until the second session exits

#### Scenario: Last exiting wrapper stops the dedicated machine
- **WHEN** the last running sandbox wrapper session on Windows exits
- **THEN** it releases its session lock, observes no remaining active locks, and stops the dedicated Podman Machine via `podman.exe`

#### Scenario: Terminated console window releases its session lock
- **WHEN** a wrapper's PowerShell process is terminated abruptly while another wrapper session is active
- **THEN** Windows closes and releases the terminated process's exclusive lock handle automatically
- **AND** when the remaining wrapper exits, it detects no active locks and stops the dedicated machine

## MODIFIED Requirements

### Requirement: Machine distribution and user selection
The entry SHALL target the shared dedicated `sandboxes` Podman Machine by default (overrideable via `<P>_WINDOWS_MACHINE`), require both `podman.exe` and `wsl.exe`, and resolve the machine's WSL distribution name and non-root user via `podman machine inspect`. `<P>_WSL_DISTRO` MAY override the WSL distribution name and `<P>_WSL_USER` overrides the user account. It SHALL refuse any machine, distribution, or user name outside letters, digits, `.`, `_` and `-`. On an ordinary launch, a missing machine, distribution, or user SHALL stop with status 1 and guidance to run `--container-setup` (or check `<P>_WSL_USER`).

#### Scenario: Default machine
- **WHEN** neither `<P>_WINDOWS_MACHINE` nor `<P>_WSL_DISTRO` nor `<P>_WSL_USER` is set
- **THEN** the entry targets the dedicated `sandboxes` Podman Machine and resolves its WSL distribution and non-root user from `podman.exe` metadata

#### Scenario: Missing distribution
- **WHEN** the selected dedicated machine is not initialized or its WSL distribution is not registered during an ordinary launch
- **THEN** the entry exits with status 1 naming the machine and `--container-setup` before running anything in WSL, without initializing a machine

#### Scenario: Missing user
- **WHEN** the selected user does not exist in the distribution
- **THEN** the entry exits with status 1 naming the user and the distribution

#### Scenario: Invalid name
- **WHEN** `<P>_WINDOWS_MACHINE`, `<P>_WSL_DISTRO`, or `<P>_WSL_USER` contains a space or a quote
- **THEN** the entry exits with status 1 before running `podman.exe` or `wsl.exe`

#### Scenario: Missing podman executable
- **WHEN** `podman.exe` is not available on `PATH`
- **THEN** setup, install, and ordinary launches exit with status 1 naming `podman.exe` before running WSL

### Requirement: Machine started by Podman
Setup, install, and ordinary launches SHALL run only in a WSL distribution started by Podman and SHALL refuse to proceed when another Podman Machine (such as `podman-machine-default`) is already running. When the selected dedicated machine exists and is stopped, the entry SHALL acquire a session lock, start it with `podman.exe`, and stop it when the last active wrapper exits. When the distribution runs without the user's runtime directory `/run/user/<uid>`, as after a start by `wsl.exe` alone, setup and the bootstrap SHALL exit with status 1 before any Podman command inside WSL.

#### Scenario: Stopped machine
- **WHEN** the dedicated machine exists and is stopped during an ordinary launch
- **THEN** the entry acquires a session lock, starts the machine with `podman.exe`, runs the session, and stops the machine when no other wrapper session holds a lock

#### Scenario: Another Podman Machine is running
- **WHEN** another Podman Machine such as `podman-machine-default` is already running during setup, install, or an ordinary launch
- **THEN** the entry exits with status 1 naming the running machine and asking the operator to stop it
- **AND** it leaves the conflicting machine running and unchanged

#### Scenario: Distribution started by WSL alone
- **WHEN** the distribution was started by `wsl.exe` and `/run/user/<uid>` is missing or not writable
- **THEN** setup and the launch exit with status 1 before any Podman command inside WSL, asking to run `wsl --terminate <distro>` and retry

#### Scenario: Help with a stopped machine
- **WHEN** `--container-help` runs while the machine is absent or stopped
- **THEN** the entry prints the Windows part and the machine guidance, exits with status 0, and neither initializes nor starts the machine

### Requirement: Setup from the Windows checkout
The Windows entry SHALL run basic or advanced setup in the selected dedicated machine's WSL distribution from the checkout or installed copy it was invoked from. Before starting the machine for setup, the entry SHALL initialize the dedicated machine if absent, collect the host CA trust choice to configure `--import-native-ca` on the machine, persist shared machine settings in `%USERPROFILE%\.config\sandboxes\machine.json`, and leave WSL CPU, memory, volumes, and `.wslconfig` unchanged. Each setup option SHALL be used alone and SHALL run interactively. Invalid combinations SHALL fail before `podman.exe` or WSL runs. On success the entry SHALL show how to start sessions from a Windows project directory and stop the machine when no other wrapper session is active.

#### Scenario: First setup on Windows
- **WHEN** the dedicated `sandboxes` machine does not exist and the user runs `<name>.ps1 --container-setup` in an interactive terminal
- **THEN** the entry collects the host CA trust choice, initializes the rootless `sandboxes` machine (with `--import-native-ca` when opted in), saves `%USERPROFILE%\.config\sandboxes\machine.json`, starts the machine, forwards basic setup into its WSL distribution, and stops the machine on exit if no other wrapper session is active

#### Scenario: Advanced setup on Windows
- **WHEN** the user runs `<name>.ps1 --container-advanced-setup` in an interactive terminal
- **THEN** the entry applies any host CA import choice to the dedicated machine (refusing mutation while another wrapper session is active), leaves WSL VM CPU, memory, and volume mounts untouched, forwards advanced setup, and identifies configurable machine paths as paths inside the distribution

#### Scenario: Setup with other arguments
- **WHEN** either setup option is combined with the other setup option or a session argument without a help request
- **THEN** the entry exits with status 1 and usage guidance without running `podman.exe` or WSL

#### Scenario: Setup from the installed copy
- **WHEN** the user runs either setup option through the installed command
- **THEN** setup copies its inputs from `%LOCALAPPDATA%\Programs\<name>`

### Requirement: Windows entry help
`--container-help` SHALL take precedence over every other argument. The entry SHALL print the Windows variables `<P>_WINDOWS_MACHINE`, `<P>_WSL_DISTRO`, `<P>_WSL_USER` and `<P>_WSL_INSTALLATION`, the supported modes, both setup options and the install and uninstall options, then the checkout's wrapper help from the distribution when it is already running. Help SHALL create no state, query no engine, and never initialize or start a machine. When the distribution is not running or unavailable, it SHALL print the Windows part and the machine guidance and exit with status 0.

#### Scenario: Help with a machine
- **WHEN** the user runs `<name>.ps1 --container-help` while the machine is already running
- **THEN** the output contains the Windows variables (including `<P>_WINDOWS_MACHINE`), `--container-install` and `--container-uninstall`, followed by the wrapper help, and the status is 0

#### Scenario: Help without a machine
- **WHEN** the dedicated machine is not initialized or `podman.exe` or `wsl.exe` is unavailable
- **THEN** the Windows part, both setup options and the machine guidance are printed, no machine is initialized or started, and the status is 0

### Requirement: Environment forwarded by name to the distribution
The entry SHALL forward to the launcher in the distribution, with unchanged values: validly named `<P>_*` variables except `<P>_WSL_*` and `<P>_WINDOWS_*`; the profile's configuration-directory variable holding a distribution path; its approval-bypass and credential variables; and the names in `<P>_ENV_VARS`. It SHALL forward no other Windows variable, ignore the user's `WSLENV`, never forward a name the distribution environment depends on, and leave the PowerShell session's environment as it was.

#### Scenario: Launch settings from PowerShell
- **WHEN** `$env:<P>_MEMORY_LIMIT='2g'` is set in PowerShell
- **THEN** the launcher in the distribution receives `<P>_MEMORY_LIMIT=2g`

#### Scenario: Listed variable
- **WHEN** `<P>_ENV_VARS` is `GH_TOKEN` and `GH_TOKEN` is set in PowerShell
- **THEN** the session receives `GH_TOKEN` by name under the launcher's forwarding rules

#### Scenario: Name reserved by the distribution
- **WHEN** `<P>_ENV_VARS` lists `PATH`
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

### Requirement: Entry directory stays outside writable mounts
A launch through the entry SHALL be refused with status 1, before any engine query, when the workspace mount, after worktree parent selection from the argument or the saved preference, or another writable mount contains or lies inside the entry's directory, `%USERPROFILE%\.config\sandboxes`, or `%LOCALAPPDATA%\sandboxes`. Paths on drive mounts SHALL be compared case-insensitively.

#### Scenario: Launch from the checkout
- **WHEN** the user launches the entry from its own checkout directory or a subdirectory
- **THEN** the launch is refused naming the entry's directory

#### Scenario: Saved worktree scope
- **WHEN** setup saved the worktree scope and the checkout is a sibling of the current project
- **THEN** the launch is refused, because the mounted parent contains the checkout

#### Scenario: Sibling without worktree scope
- **WHEN** the checkout is a sibling of the current project and worktree scope is off
- **THEN** the launch proceeds

#### Scenario: Different letter case
- **WHEN** the location is `c:\WORK\Sandbox-Container` and the checkout is `C:\Work\sandbox-container`
- **THEN** the launch is refused

#### Scenario: Writable mount reaches shared machine configuration
- **WHEN** the workspace or its worktree parent overlaps `%USERPROFILE%\.config\sandboxes` or `%LOCALAPPDATA%\sandboxes`
- **THEN** the launch is refused before any engine query
