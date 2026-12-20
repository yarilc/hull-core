# Spec Delta

## MODIFIED Requirements

### Requirement: The block directs agents to the shared memory
The family workspace block SHALL tell every agent to read the shared memory's index when a session starts, and to keep the memory current through `hull-core` commits. No agent SHALL keep a harness-private memory. Every instruction and note for the agents SHALL live in `AGENTS.md` or in the shared memory. A note that applies to one harness SHALL name that harness inside its entry.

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
- **WHEN** an agent's harness offers a private memory, such as Claude Code's project memory
- **THEN** the agent writes nothing there, and records the note in the shared memory, naming the harness when the note applies only to it

#### Scenario: Instruction only in a harness-specific file
- **WHEN** an instruction for the agents exists only in a file that one harness reads
- **THEN** it is added to `AGENTS.md` or to the shared memory, so that every CLI reads it
