# family-workspace Specification

## Purpose

Define the shared workspace in which the Hull family is developed: where family-wide history is versioned, and the guidance that every repository gives every agent about that workspace.

## Requirements

### Requirement: Family history is versioned in hull-core
An artifact with historical or shared value for the family that is not a spec or change of `hull-core` SHALL be kept in `hull-core` under `openspec/workspace-history/`, never only in the unversioned workspace root. Tools that list the reference's OpenSpec changes SHALL NOT count that directory, and release archives SHALL NOT include it.

#### Scenario: Root archive moved
- **WHEN** the archived changes of the workspace root's `openspec/` move into `hull-core`
- **THEN** each one appears unchanged under `openspec/workspace-history/changes/<date>-<name>/`, with a README at `openspec/workspace-history/README.md` that describes the directory
- **AND** the root `openspec/` keeps only `config.yaml` and a README that points to `hull-core/openspec/workspace-history/`

#### Scenario: Adoption dry run
- **WHEN** `tools/propagate.py` plans an adoption across a tag range that added files under `openspec/workspace-history/`
- **THEN** it lists none of them among the reference's OpenSpec changes

#### Scenario: Release payload
- **WHEN** a release archive of `hull-core` is packaged
- **THEN** no path under `openspec/workspace-history/` is in it

### Requirement: Every repository carries the family workspace block
The `AGENTS.md` of `hull-core`, of each wrapper and of each toolchain kit SHALL contain the family workspace block between `<!-- family-workspace:start -->` and `<!-- family-workspace:end -->`, with the same text in every repository. Each of these repositories SHALL have a `CLAUDE.md` that holds only `@AGENTS.md`.

#### Scenario: Agent in a toolchain kit
- **WHEN** an agent starts in a toolchain kit checkout
- **THEN** it reads the block in the kit's `AGENTS.md`, and a Claude session loads it through `CLAUDE.md`

#### Scenario: Same block everywhere
- **WHEN** the block's text changes in one repository
- **THEN** the same change makes the same edit in every other repository, and the block bodies have one SHA-256

### Requirement: The block states the workspace rules
The block SHALL state the sibling layout and that the workspace root is unversioned. It SHALL state that family-wide changes and specs live in `hull-core/openspec/` and family history in `hull-core/openspec/workspace-history/`, and that session scratch goes under `.scratch/<topic>/` in the workspace root. It SHALL also state how subagents run checks, that documentation is in English and chat with the user in Italian, and that commits and merges stay local until the user asks for a push.

#### Scenario: Family change started from a wrapper
- **WHEN** an agent working in a wrapper starts a change that touches every repository
- **THEN** the block directs it to `hull-core/openspec/changes/`

#### Scenario: Scratch for a check
- **WHEN** an agent needs logs, scripts or a test temporary directory for a check
- **THEN** it creates them under `.scratch/<topic>/` in the workspace root, never in a repository or in a new directory at the root
- **AND** it removes them once their results are recorded

#### Scenario: Work committed
- **WHEN** an agent has committed and merged a change's work
- **THEN** it does not push until the user asks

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
