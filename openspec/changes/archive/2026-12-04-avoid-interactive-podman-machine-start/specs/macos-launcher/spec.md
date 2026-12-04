## MODIFIED Requirements

### Requirement: Shared macOS machine start and stop across sessions
The macOS entry SHALL coordinate dedicated Podman Machine startup and shutdown across all sandbox wrappers using kernel-released per-session host locks. The first active wrapper SHALL start the dedicated machine when stopped, concurrent sessions across any wrapper SHALL share the running machine without restarting it, and the last active wrapper to exit SHALL stop the dedicated machine. Host-side Podman Machine commands SHALL run without reading launcher stdin.

#### Scenario: First wrapper starts a stopped dedicated machine
- **WHEN** the dedicated `sandboxes` machine exists and is stopped and an operator launches any sandbox wrapper
- **THEN** the entry acquires a session lock, starts the dedicated machine, runs the guest session, releases its lock on exit, and stops the machine when no other wrapper lock remains

#### Scenario: Terminal launch with a different default Podman connection
- **WHEN** an operator starts setup or a session from a terminal with `sandboxes` stopped, no conflicting machine running and another Podman connection set as the default
- **THEN** the entry starts `sandboxes` without waiting for a Podman connection-selection response
- **AND** the existing default Podman connection stays selected and terminal input is available to guest setup or the session

#### Scenario: Concurrent sessions across wrappers share one running machine
- **WHEN** two sandbox wrapper sessions run concurrently against the dedicated machine and the first session exits
- **THEN** the second session shares the running machine without restarting it
- **AND** the first exit releases its lock and leaves the machine running until the second session exits

#### Scenario: Crashed session does not block shutdown
- **WHEN** a wrapper process terminates abruptly while another wrapper session is active
- **THEN** the operating system releases the crashed process's lock automatically
- **AND** when the remaining wrapper exits, it detects no live session locks and stops the dedicated machine
