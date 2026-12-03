## MODIFIED Requirements

### Requirement: Follow-up after closure
Runs on other environments SHALL come after the change closes. `tasks.md` SHALL list them as plain bullets under "Follow-up after closure", never as checkboxes. The validation record SHALL list each one as pending, and later its result, or the release whose host runs covered it. A defect they find SHALL be fixed by a new change; the closed change SHALL NOT be reopened.

#### Scenario: Windows check in the tasks
- **WHEN** a change needs a Windows PowerShell 5.1 check
- **THEN** it is a bullet under "Follow-up after closure" in `tasks.md`, and OpenSpec counts no open task for it

#### Scenario: Follow-up passes
- **WHEN** a follow-up run passes on the lab host
- **THEN** its result is added to the change's or the tag's section of `docs/validation.md`, and its pending entry is resolved

#### Scenario: Release covers the host runs
- **WHEN** a tag's pending follow-up is a runner mode on WSL or the native Linux host, and a later release's host runs pass
- **THEN** the tag's pending entry resolves to that release's section, without a run of its own

#### Scenario: Follow-up finds a defect
- **WHEN** a follow-up run finds a defect
- **THEN** a new change fixes it, and the closed change's artifacts are unchanged

### Requirement: Guidelines reach every agent
Each of the six repositories (`sandbox-container`, `claude-container`, `codex-container`, `opencode-container`, `pi-container`, `antigravity-container`) SHALL state this rule in `AGENTS.md`, in a section named "Change workflow and validation environments", whose text SHALL be the same in all six. Each SHALL have a `CLAUDE.md` that holds only the import `@AGENTS.md`.

#### Scenario: Claude session in a repository
- **WHEN** a Claude session works in one of the six repositories
- **THEN** it loads that repository's `AGENTS.md` through `CLAUDE.md`

#### Scenario: Guidelines edited
- **WHEN** a maintainer changes a repository's guidelines
- **THEN** only `AGENTS.md` changes, and `CLAUDE.md` still holds only `@AGENTS.md`

#### Scenario: No conflicting guideline
- **WHEN** a maintainer reads `AGENTS.md` in any of the six repositories
- **THEN** no line asks for another environment within a change, and the Windows PowerShell 5.1 check, sessions opened on other hosts and operator checks with real accounts are named as follow-up after closure

#### Scenario: Same section in every repository
- **WHEN** the section's text changes in one repository
- **THEN** the same change makes the same edit in the other five, and the six section bodies have one SHA-256

## ADDED Requirements

### Requirement: Verification comes from the selector
A reference change's verification task SHALL name `python3 -I tools/select-tests.py` and run what it prints, instead of a hand-written list of suites. The change's record SHALL keep the selector's output with the map's digest, one result per command, the unavailable checks with their reason and the follow-up, and SHALL cite another section instead of copying it.

#### Scenario: Tasks of a reference change
- **WHEN** a reference change's `tasks.md` is written
- **THEN** its verification task names the selector, and lists no suite the selector would not print

#### Scenario: Record of a closed change
- **WHEN** a change's record is written in `docs/validation.md`
- **THEN** it holds the selector's output and `map sha256`, the result of each printed command, and references to other sections rather than copies of them

### Requirement: Independent checks run in parallel on faster models
An agent that can start subagents SHALL run independent checks of a change in parallel on a faster model, such as Haiku, GPT Luna or Gemini Hydrogen. Independent checks include separate runner modes, unit runs in different images, and log summaries. The agent SHALL verify a subagent's report before recording it, and the record SHALL name the parallel load of checks that shared an engine.

#### Scenario: Two runtime modes in one change
- **WHEN** a change needs `--network` and `--qualification`
- **THEN** the agent starts one fast-model subagent per mode at the same time, reads their reports, and checks their key claims in the logs

#### Scenario: Collision between parallel suites
- **WHEN** a check fails because a parallel suite on the same engine took a resource it needed
- **THEN** the agent reruns that check alone, and the record names both the parallel failure and the result of the run alone

#### Scenario: Agent without subagents
- **WHEN** an agent cannot start subagents
- **THEN** it runs the checks itself, in parallel processes where the tools allow
