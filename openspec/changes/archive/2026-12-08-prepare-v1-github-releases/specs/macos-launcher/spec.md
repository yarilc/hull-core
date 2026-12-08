# Spec Delta

## ADDED Requirements

### Requirement: Native macOS --hull-version reporting
The macOS entry `launcher/macos/entry.py` SHALL handle `--hull-version` locally on macOS by reading `VERSION` and printing `<name> <version>` without initializing, starting, or querying the Podman Machine.

#### Scenario: Report version on macOS without a running Podman Machine
- **WHEN** the operator runs `<name>.sh --hull-version` or `~/.local/bin/<name> --hull-version` on macOS
- **THEN** `entry.py` prints `<name> <version>` and exits 0 without invoking `podman` or starting the `hull` machine
