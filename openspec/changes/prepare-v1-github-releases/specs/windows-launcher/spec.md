# Spec Delta

## ADDED Requirements

### Requirement: Native Windows --hull-version reporting
The Windows shim `launcher/windows/core.ps1` SHALL handle `--hull-version` locally on Windows by reading `VERSION` and printing `<name> <version>` without invoking `wsl.exe` or starting the Podman Machine.

#### Scenario: Report version on Windows without starting WSL
- **WHEN** the operator runs `.\<name>.ps1 --hull-version` or the installed Windows command `<name> --hull-version`
- **THEN** `core.ps1` prints `<name> <version>` and exits 0 without calling `wsl.exe` or `podman.exe`
