## ADDED Requirements

### Requirement: Machine lease contract on macOS
The macOS machine lease SHALL be a published contract that host tools may join. Its directory SHALL be `~/.local/state/hull/machines/<machine>/`: start and stop transitions hold an exclusive `flock` on `lifecycle.lock`, and each user of the machine holds an exclusive `flock` on its own private file in `sessions/` for as long as it uses the machine. Wrappers SHALL treat every held session lock as a live user, whichever program holds it.

#### Scenario: Host tool lease keeps the machine running
- **WHEN** a host tool holds an exclusive `flock` on its own file in `sessions/` and the last wrapper session exits
- **THEN** the wrapper removes its own session lock and leaves the dedicated machine running

#### Scenario: Host tool ends without removing its lock
- **WHEN** a host tool process ends while its file in `sessions/` remains, and a wrapper session later exits
- **THEN** the wrapper removes the unlocked file as stale and stops the dedicated machine when no other session lock is held

#### Scenario: Host tool lease blocks machine changes in setup
- **WHEN** a host tool holds a session lock and setup would change the dedicated machine's host CA import, or recreate it for a disk or volume change
- **THEN** setup refuses as it does for another wrapper session and leaves the machine unchanged

### Requirement: Machine lease documented for host tools on macOS
The macOS guide SHALL document the machine lease for host tools: the directory with its private `0700` modes, the lock files, the steps to join (lifecycle lock, refusal of another running machine, own session lock, start when stopped, lifecycle lock released) and to leave (lifecycle lock, own session lock removed, stop when no session lock is held), and that `podman machine` commands run with standard input closed.

#### Scenario: Kit author reads the macOS guide
- **WHEN** the author of a toolchain kit that builds a local image reads `docs/macos.md`
- **THEN** it names the lease directory and lock files, the join and leave steps, and the refusals for another running machine and for a missing dedicated machine
- **AND** it states that a lease held by the tool keeps the machine running for the wrappers, and that the last user to leave stops it
