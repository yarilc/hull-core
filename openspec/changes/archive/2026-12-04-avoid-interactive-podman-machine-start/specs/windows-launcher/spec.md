## MODIFIED Requirements

### Requirement: Shared Windows machine start and stop across sessions
The Windows entry SHALL coordinate dedicated Podman Machine startup and shutdown across all sandbox wrappers using kernel-released exclusive per-session file locks under `%LOCALAPPDATA%\sandboxes`. The first active wrapper SHALL start the dedicated machine via `podman.exe`, concurrent sessions across any wrapper SHALL share it, and the last active wrapper to exit SHALL stop it via `podman.exe`. Host-side Podman Machine commands SHALL run without reading launcher stdin.

#### Scenario: Terminal launch with a different default Podman connection
- **WHEN** an operator invokes `--container-setup`, `--container-advanced-setup`, `--container-install` or an ordinary launch from a terminal with `sandboxes` stopped, no conflicting machine running and another Podman connection set as the default
- **THEN** the entry starts `sandboxes` without waiting for a Podman connection-selection response
- **AND** the existing default Podman connection stays selected and caller input is available to the setup questionnaire or WSL session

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
