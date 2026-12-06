## ADDED Requirements

### Requirement: Machine lease contract on Windows
The Windows machine lease SHALL be a published contract that host tools may join. Its folder SHALL be `%LOCALAPPDATA%\hull\machines\<machine>\`: start and stop transitions hold `lifecycle.lock` open without sharing, and each user of the machine holds its own file in `sessions\` open without sharing, deleted on close, for as long as it uses the machine. Wrappers SHALL treat every such held file as a live user, whichever program holds it.

#### Scenario: Host tool lease keeps the machine running
- **WHEN** a host tool holds its own file in `sessions\` open and the last wrapper session exits
- **THEN** the wrapper releases its own session lock and leaves the dedicated machine running

#### Scenario: Host tool console closed abruptly
- **WHEN** the console of a host tool holding a session lock is closed abruptly, and a wrapper session later exits
- **THEN** the operating system has released the tool's file, and the wrapper stops the dedicated machine when no other session lock is held

#### Scenario: Host tool lease blocks in-place machine changes
- **WHEN** a host tool holds a session lock and advanced setup would toggle the dedicated machine's host CA import
- **THEN** setup refuses as it does for another wrapper session and leaves the machine unchanged

### Requirement: Machine lease documented for host tools on Windows
The Windows guide SHALL document the machine lease for host tools: the folder, the lock files and how they are opened, the steps to join (lifecycle lock, refusal of another running machine, own session lock, start with `podman.exe` when stopped, lifecycle lock released) and to leave (lifecycle lock, own session lock released, stop when no session lock is held), and that `podman.exe machine` commands run with standard input closed.

#### Scenario: Kit author reads the Windows guide
- **WHEN** the author of a toolchain kit that builds a local image reads `docs/windows.md`
- **THEN** it names the lease folder and lock files, the join and leave steps, and the refusals for another running machine and for a missing dedicated machine
- **AND** it states that a lease held by the tool keeps the machine running for the wrappers, and that the last user to leave stops it
