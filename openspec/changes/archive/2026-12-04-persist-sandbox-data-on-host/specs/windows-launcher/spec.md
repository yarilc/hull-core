## ADDED Requirements

### Requirement: Host-verified Windows NTFS sandbox data directory
Before setup or launch enters WSL, the Windows entry SHALL ensure `%USERPROFILE%\.config\sandboxes` has no reparse-point ancestors, is not a reparse point, is owned by the current user or `Administrators`, and uses an NTFS DACL with inheritance disabled granting access only to the current user SID, `SYSTEM`, and `Administrators`. Only after passing this check SHALL it forward the trusted host sandbox root into WSL for `drvfs` admission.

#### Scenario: New Windows sandbox root created with user-only NTFS ACL
- **WHEN** `%USERPROFILE%\.config\sandboxes` does not yet exist and the operator runs `--container-setup` or `--container-install` on Windows
- **THEN** the Windows entry creates the directory with inheritance disabled and an explicit NTFS DACL permitting only the current user SID, `SYSTEM`, and `Administrators`
- **AND** it forwards the trusted host sandbox root into WSL so wrapper config, state, shared directories, mirror profiles, preferences, and toolchain recipes persist on the Windows host

#### Scenario: Existing Windows sandbox root with foreign principal or inherited ACL refused
- **WHEN** `%USERPROFILE%\.config\sandboxes` already exists on Windows with inherited permissions or an access rule granting access to a principal outside the current user SID, `SYSTEM`, and `Administrators` (such as `Users`, `Authenticated Users`, or `Everyone`)
- **THEN** the Windows entry exits with status 1 naming the directory and an explicit repair command before running WSL
- **AND** it does not silently alter existing ACLs on an unsafe directory

#### Scenario: Reparse point in Windows sandbox root path refused
- **WHEN** `%USERPROFILE%\.config\sandboxes` or one of its existing ancestors is a NTFS junction or symbolic link (reparse point)
- **THEN** the Windows entry exits with status 1 naming the link before running WSL

#### Scenario: Trusted host sandbox root forwarded into WSL for setup and ordinary launches
- **WHEN** the Windows sandbox root passes host NTFS ACL and reparse-point checks during setup, install, or ordinary launch
- **THEN** the Windows entry forwards the reserved host-verified sandbox markers into WSL (stripping any caller-supplied `WRAPPER_WINDOWS_*` or `WRAPPER_HOST_*` variables)
- **AND** the WSL side translates the path via `wslpath` and admits `drvfs` privacy only for paths strictly inside that root on a confirmed `drvfs`/`9p` mount

## MODIFIED Requirements

### Requirement: Setup from the Windows checkout
The Windows entry SHALL run basic or advanced setup in the selected dedicated machine's WSL distribution from the checkout or installed copy it was invoked from. Before starting the machine for setup, the entry SHALL prepare and verify `%USERPROFILE%\.config\sandboxes` with strict user-only Windows NTFS ACLs, initialize the dedicated machine if absent, collect the host CA trust choice to configure `--import-native-ca` on the machine, persist shared machine settings in `%USERPROFILE%\.config\sandboxes\machine.json`, forward the host-verified sandbox root into WSL setup, and leave WSL CPU, memory, volumes, and `.wslconfig` unchanged. Each setup option SHALL be used alone and SHALL run interactively. Invalid combinations SHALL fail before `podman.exe` or WSL runs. On success the entry SHALL show how to start sessions from a Windows project directory and stop the machine when no other wrapper session is active.

#### Scenario: First setup on Windows
- **WHEN** the dedicated `sandboxes` machine does not exist and the user runs `<name>.ps1 --container-setup` in an interactive terminal
- **THEN** the entry prepares `%USERPROFILE%\.config\sandboxes` with user-only NTFS ACLs, collects the host CA trust choice, initializes the rootless `sandboxes` machine (with `--import-native-ca` when opted in), saves `%USERPROFILE%\.config\sandboxes\machine.json`, starts the machine, forwards basic setup and the verified sandbox root into its WSL distribution, and stops the machine on exit if no other wrapper session is active

#### Scenario: Advanced setup on Windows
- **WHEN** the user runs `<name>.ps1 --container-advanced-setup` in an interactive terminal
- **THEN** the entry verifies `%USERPROFILE%\.config\sandboxes`, applies any host CA import choice to the dedicated machine (refusing mutation while another wrapper session is active), leaves WSL VM CPU, memory, and volume mounts untouched, forwards advanced setup and the verified sandbox root, and identifies configurable machine paths as paths inside the distribution

#### Scenario: Setup with other arguments
- **WHEN** either setup option is combined with the other setup option or a session argument without a help request
- **THEN** the entry exits with status 1 and usage guidance without running `podman.exe` or WSL

#### Scenario: Setup from the installed copy
- **WHEN** the user runs either setup option through the installed command
- **THEN** setup copies its inputs from `%LOCALAPPDATA%\Programs\<name>`

### Requirement: Entry directory stays outside writable mounts
A launch through the entry SHALL be refused with status 1, before any engine query, when the workspace mount, after worktree parent selection from the argument or the saved preference, contains or lies inside the entry's directory, `%USERPROFILE%\.config\sandboxes`, or `%LOCALAPPDATA%\sandboxes`, or when any writable state mount overlaps the entry's directory, `%LOCALAPPDATA%\sandboxes`, `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, or another wrapper's subtree under `%USERPROFILE%\.config\sandboxes`. Paths on drive mounts SHALL be compared case-insensitively.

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

#### Scenario: Wrapper state mount reaches control or sibling paths under %USERPROFILE%\.config\sandboxes
- **WHEN** a state mount targets `%USERPROFILE%\.config\sandboxes`, `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, or another wrapper's directory (in any letter case)
- **THEN** the launch is refused before any engine query
