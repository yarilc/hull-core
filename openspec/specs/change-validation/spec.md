# change-validation Specification

## Purpose

Define where a change in the sandbox family is verified and closed: only in the working session, with spikes on other environments while the change is designed and runs on other environments as follow-up after closure.

## Requirements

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

### Requirement: Unavailable checks do not block closure
A check the working session cannot run, or one that fails because of the session's environment, SHALL be recorded in `docs/validation.md` with its reason and SHALL move to the follow-up after closure. It SHALL NOT block the change's closure. A failure caused by the change itself SHALL be fixed in the change.

#### Scenario: No engine in the session
- **WHEN** the session has no container engine and a task names a runtime mode
- **THEN** the record shows the mode as unavailable in the session with that reason, the mode is listed in the follow-up, and the task can be completed

#### Scenario: Failure from the session's environment
- **WHEN** a budget subtest fails because the session's engine applies no cgroup limits
- **THEN** the record names that cause, the subtest is listed in the follow-up, and the change can close

#### Scenario: Failure from the change
- **WHEN** a unit test fails because of the change's code
- **THEN** the change does not close until the test passes

### Requirement: Spikes only before a change starts
A check on another environment SHALL be allowed only as a spike, while a change is explored, proposed or designed, to answer one specific question. The design SHALL record the spike's question, environment, command and result. A spike SHALL NOT be a task.

#### Scenario: Spike during design
- **WHEN** a design needs to know whether the lab host's engine mounts `/dev` read-only for the runner's client
- **THEN** the spike runs before the tasks are written, and `design.md` records its question, host, command and result

#### Scenario: Question during the change
- **WHEN** a question that only another environment can answer arises after the change was applied
- **THEN** the question is listed in the follow-up after closure, and no task waits for its answer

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

### Requirement: Guidelines reach every agent
Each of the seven repositories (`hull-core`, `hull-amber`, `hull-jade`, `hull-slate`, `hull-quartz`, `hull-cobalt`, `hull-opal`) SHALL state this rule in `AGENTS.md`, in a section named "Change workflow and validation environments", whose text SHALL be the same in all seven. Each SHALL have a `CLAUDE.md` that holds only the import `@AGENTS.md`.

#### Scenario: Claude session in a repository
- **WHEN** a Claude session works in one of the seven repositories
- **THEN** it loads that repository's `AGENTS.md` through `CLAUDE.md`

#### Scenario: Guidelines edited
- **WHEN** a maintainer changes a repository's guidelines
- **THEN** only `AGENTS.md` changes, and `CLAUDE.md` still holds only `@AGENTS.md`

#### Scenario: No conflicting guideline
- **WHEN** a maintainer reads `AGENTS.md` in any of the seven repositories
- **THEN** no line asks for another environment within a change, and the Windows PowerShell 5.1 check, sessions opened on other hosts and operator checks with real accounts are named as follow-up after closure

#### Scenario: Same section in every repository
- **WHEN** the section's text changes in one repository
- **THEN** the same change makes the same edit in the other six, and the seven section bodies have one SHA-256

### Requirement: Verification comes from the selector
A reference change's verification task SHALL name `python3 -I tools/select-tests.py` and run what it prints, instead of a hand-written list of suites. The change's record SHALL keep the selector's output with the map's digest, one result per command, the unavailable checks with their reason and the follow-up, and SHALL cite another section instead of copying it.

#### Scenario: Tasks of a reference change
- **WHEN** a reference change's `tasks.md` is written
- **THEN** its verification task names the selector, and lists no suite the selector would not print

#### Scenario: Record of a closed change
- **WHEN** a change's record is written in `docs/validation.md`
- **THEN** it holds the selector's output and `map sha256`, the result of each printed command, and references to other sections rather than copies of them

### Requirement: Independent checks run in parallel on faster models
An agent that can start subagents SHALL run independent checks of a change in parallel on a faster model. Which model is the agent's own choice, named in its own instructions or memory; the guidelines and this spec name none. Independent checks include separate runner modes, unit runs in different images, and log summaries. The agent SHALL verify a subagent's report before recording it, and the record SHALL name the parallel load of checks that shared an engine.

#### Scenario: Two runtime modes in one change
- **WHEN** a change needs `--network` and `--qualification`
- **THEN** the agent starts one fast-model subagent per mode at the same time, reads their reports, and checks their key claims in the logs

#### Scenario: Collision between parallel suites
- **WHEN** a check fails because a parallel suite on the same engine took a resource it needed
- **THEN** the agent reruns that check alone, and the record names both the parallel failure and the result of the run alone

#### Scenario: Agent without subagents
- **WHEN** an agent cannot start subagents
- **THEN** it runs the checks itself, in parallel processes where the tools allow

#### Scenario: Agent with several fast models
- **WHEN** an agent can reach more than one faster model
- **THEN** it picks the model its own instructions or memory name, and the rule in `AGENTS.md` names no model to prefer

### Requirement: Runtime suites run in parallel on one engine
The reference's runtime suites SHALL name each run's workspace uniquely, so that the sessions they launch from it never share a name prefix with another run's. A check of remaining containers or engines SHALL match only the names derived from its own run's workspace. Sessions of a qualification gate keep the gate's own workspace name; the launcher resolves their name collisions.

#### Scenario: Two runner modes at the same time
- **WHEN** `bash tests/run-runtime.sh --network` and `bash tests/run-runtime.sh --qualification` run at the same time on one engine
- **THEN** the sessions each suite launches from its workspace take names with different prefixes, and a collision between the two runs' gate sessions ends in a started session, not a failed launch

#### Scenario: Cleanup check beside another run
- **WHEN** the runtime suite checks that its session left no container, while another run's session container exists on the engine
- **THEN** the check passes, because it matches only its own workspace's names
