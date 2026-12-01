# Spec Delta

## ADDED Requirements

### Requirement: Managed command on the Mac
After setup from the macOS entry activates the guest release, the entry SHALL install a private copy of the setup inputs on the Mac and a managed command `~/.local/bin/<name>` that runs it. The setup plan SHALL list the command under the apply consent. An unrelated file at that path SHALL stop setup before the guest is contacted. Shell startup files SHALL stay unchanged, and a failed setup SHALL keep the previous command and copy.

#### Scenario: First setup on a Mac
- **WHEN** the operator runs `--container-setup` from a checkout and the guest setup completes
- **THEN** the Mac has `~/.local/lib/<name>/current` pointing at a private copy of the setup inputs, and an executable `~/.local/bin/<name>` marked as managed by setup
- **AND** the setup plan listed the command before consent, and the last step names it
- **AND** running the command from a shared project starts a session through the installed copy, also after the checkout is moved or removed

#### Scenario: Command directory not on PATH
- **WHEN** setup completes and `~/.local/bin` is not on the Mac `PATH`
- **THEN** the entry prints the `export PATH="$HOME/.local/bin:$PATH"` line and says to add it to `~/.zshrc`
- **AND** it changes no shell startup file

#### Scenario: Unrelated file at the command path
- **WHEN** `~/.local/bin/<name>` exists, or is a symlink, and is not the managed command
- **THEN** setup stops before contacting the guest, names the path and changes nothing

#### Scenario: Setup fails, is declined or is interrupted
- **WHEN** the guest setup exits with a failure, the operator declines consent or interrupts setup
- **THEN** no copy, `current` link or command changes on the Mac

#### Scenario: Update from a newer checkout
- **WHEN** setup runs again from a newer checkout and completes
- **THEN** a new private copy is installed and `current` moves to it atomically, while the command stays the same
- **AND** setup run from the installed copy keeps the current copy

#### Scenario: Mac installation fails after guest activation
- **WHEN** the guest release was activated but the Mac copy or command cannot be written
- **THEN** the entry exits non-zero, says that the guest is updated but the macOS command is not, and keeps the previous command and copy

#### Scenario: Installed copy and command are protected
- **WHEN** a launch would make the installed copy, its `current` link or the command reachable through a writable bind
- **THEN** the entry refuses the launch, as for the checkout entry

## MODIFIED Requirements

### Requirement: macOS validation instructions
Documentation SHALL describe the Apple Silicon and rootless Podman Machine prerequisites, supported workspace mapping, protected installation, the managed Mac command, network modes and validation evidence for the initial `libkrun` target. The README SHALL explain how to initialize Podman Machine with the intended workspace volumes at identical absolute paths and state that the Mac directories used as the roots of these mounts must deny group write.

#### Scenario: Working session has no Apple Silicon machine
- **WHEN** synthetic launcher tests and Linux or Windows regressions run without the target macOS host
- **THEN** the validation record distinguishes that evidence from pending real terminal, shared filesystem, restricted mode, mirror and nested systemd checks

#### Scenario: Workspace on an external Mac volume
- **WHEN** an operator prepares a Podman Machine for a checkout or projects on an external volume
- **THEN** the README shows how to configure a read/write workspace share with `podman machine init --volume` and matching absolute host and guest paths
- **AND** it distinguishes a read/write share for the operator from group write permissions on the Mac
- **AND** it explains that machine control paths and their ancestors are rejected if writable by the group or by others

#### Scenario: Operator reads how to start sessions on the Mac
- **WHEN** an operator reads the README macOS section after setup
- **THEN** it shows sessions started with the managed command from a shared project, where the installed copy lives, how to add `~/.local/bin` to `~/.zshrc`, and how to remove the command and copy by hand
