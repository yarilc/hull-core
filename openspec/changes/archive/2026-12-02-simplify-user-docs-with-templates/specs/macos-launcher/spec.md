# Spec Delta

## MODIFIED Requirements

### Requirement: macOS validation instructions
`README.md` (Quick Start) and the linked `docs/macos.md` guide SHALL describe Apple Silicon rootless Podman Machine (`libkrun`) prerequisites, Homebrew installation, pre-`init` `containers.conf` volume mapping, preliminary `~/.local/bin` PATH setup in `~/.zshrc`, protected guest installation, the managed Mac command, network modes, and validation checks, stating that mount root directories must deny group write.

#### Scenario: Working session has no Apple Silicon machine
- **WHEN** synthetic launcher tests and Linux or Windows regressions run without the target macOS host
- **THEN** the validation record distinguishes that evidence from pending real terminal, shared filesystem, restricted mode, mirror and nested systemd checks

#### Scenario: Homebrew installation and default machine volumes
- **WHEN** an operator follows the macOS Quick Start in `README.md` or `docs/macos.md`
- **THEN** the instructions recommend installing Podman with `brew update && brew install podman` rather than the desktop/app installer
- **AND** they show configuring `~/.config/containers/containers.conf` with `[machine]` `volumes = ["/Users:/Users", "/Volumes:/Volumes"]` before `podman machine init` and `podman machine start`, plus adding `~/.local/bin` to `~/.zshrc` before running `--container-setup`

#### Scenario: Workspace on an external Mac volume
- **WHEN** an operator prepares a Podman Machine for a checkout or projects on an external volume or narrower mount set
- **THEN** `docs/macos.md` shows both the default `containers.conf` volume list and narrower `containers.conf` or `podman machine init --volume` shares with matching absolute host and guest paths
- **AND** it distinguishes a read/write share for the operator from group write permissions on the Mac
- **AND** it explains that machine control paths and their ancestors are rejected if writable by the group or by others

#### Scenario: Operator reads how to start sessions on the Mac
- **WHEN** an operator reads the macOS Quick Start in `README.md` and `docs/macos.md`
- **THEN** they show sessions started with the managed command from a shared project, how to add `~/.local/bin` to `~/.zshrc`, where the installed copy lives, and how to remove the command and copy by hand
