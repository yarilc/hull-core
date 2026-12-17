## ADDED Requirements

### Requirement: Agents share one memory in hull-core

The family SHALL keep one agent-neutral memory in `hull-core` under `openspec/workspace-history/memory/`, with a `README.md` that indexes every file in one line. Each file SHALL cover one topic and carry the date of its last update. The memory SHALL hold only what the repositories do not record, and SHALL NOT hold personal data, credentials or account details, because it is published with `hull-core`.

#### Scenario: Agent looks for open follow-ups

- **WHEN** an agent in any repository of the family needs the open follow-ups or a past decision of the user
- **THEN** it finds them in a file that the memory's `README.md` lists, with the date of that file's last update

#### Scenario: Fact already recorded in a repository

- **WHEN** a fact is already recorded in a spec, a change, a validation record or the Git history
- **THEN** the memory holds at most a pointer to that record, never a copy of it

#### Scenario: Nothing private is published

- **WHEN** an agent writes to the memory
- **THEN** the text names the user only as "the user" or "the operator", and holds no email address, credential, token or account detail

### Requirement: The block directs agents to the shared memory

The family workspace block SHALL tell every agent to read the shared memory's index when a session starts, and to keep the memory current through `hull-core` commits. When an agent's harness keeps a private memory, that memory SHALL hold only a pointer to the shared index and notes that apply to that harness alone.

#### Scenario: Session starts in a wrapper

- **WHEN** an agent starts in a wrapper checkout, such as Codex in `hull-jade`
- **THEN** the block directs it to `hull-core/openspec/workspace-history/memory/README.md` before it relies on any earlier knowledge of the workspace

#### Scenario: Agent learns a lasting fact

- **WHEN** an agent learns something that later sessions need and no repository records
- **THEN** it updates the topic file and the index line, with the date, in a `hull-core` commit
- **AND** it pushes only when the user asks

#### Scenario: Entry contradicted by the repositories

- **WHEN** an agent finds a memory entry that the repositories contradict
- **THEN** it corrects or removes the entry in the same way, instead of acting on it

#### Scenario: Harness with a private memory

- **WHEN** a harness loads a private memory when a session starts
- **THEN** that memory points to the shared index and holds no copy of the shared entries
