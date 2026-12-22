## MODIFIED Requirements

### Requirement: A started change closes in the working session
Once a change of the sandbox family is applied, its tasks SHALL be carried out and verified only in the working session, the environment where the agent works. No task SHALL wait for the operator or for another environment: the WSL host or the macOS Podman Machine outside the session, a native Linux host, a Windows host or a real installation.

#### Scenario: Tasks of a new change
- **WHEN** a change's tasks are written
- **THEN** none asks the operator or another environment to run a check, and each verification names a command the working session can run

#### Scenario: Code with known lab-host differences
- **WHEN** a change modifies code whose runtime suites are known to behave differently on the Rocky 9 lab host
- **THEN** the tasks verify it with the session's checks, and the lab host run is listed in the follow-up after closure

#### Scenario: Session on the Mac
- **WHEN** the working session runs in a wrapper on the macOS Podman Machine
- **THEN** no task runs a command on the machine itself, outside the session, and a check that needs the machine is listed in the follow-up after closure

### Requirement: Follow-up after closure
Runs on other environments SHALL come after the change closes. `tasks.md` SHALL list them as plain bullets under "Follow-up after closure", never as checkboxes. The validation record SHALL list each one as pending, and later its result, or the release whose host runs covered it. A defect they find SHALL be fixed by a new change; the closed change SHALL NOT be reopened.

#### Scenario: Windows check in the tasks
- **WHEN** a change needs a Windows PowerShell 5.1 check
- **THEN** it is a bullet under "Follow-up after closure" in `tasks.md`, and OpenSpec counts no open task for it

#### Scenario: Follow-up passes
- **WHEN** a follow-up run passes on the lab host
- **THEN** its result is added to the change's or the tag's section of `docs/validation.md`, and its pending entry is resolved

#### Scenario: Release covers the host runs
- **WHEN** a tag's pending follow-up is a runner mode on WSL or on the macOS Podman Machine, and a later release's host runs pass
- **THEN** the tag's pending entry resolves to that release's section, without a run of its own

#### Scenario: Follow-up finds a defect
- **WHEN** a follow-up run finds a defect
- **THEN** a new change fixes it, and the closed change's artifacts are unchanged
