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

### Requirement: Private email addresses stay out of new Git identities
Each family repository SHALL require GitHub user noreply addresses for new human authors, committers and annotated taggers. Only the exact GitHub web-flow service address is additionally allowed for a committer. The check SHALL inspect raw identities independently of display aliases, cover every commit reachable beyond the repository's fixed public baseline, and refuse an incomplete inspection.

#### Scenario: An override changes one identity
- **WHEN** the effective author or committer of a local commit uses a personal address despite a safe repository default
- **THEN** the installed local check stops the commit and identifies the failing role
- **AND** both the legacy username and numeric-ID-plus-username GitHub noreply formats pass

#### Scenario: Older history is preserved
- **WHEN** a candidate descends from the recorded public baseline and a private address occurs only in that baseline or its ancestors
- **THEN** that address does not block the candidate and the check changes no object, ref or asset

#### Scenario: A merge conceals an offending commit
- **WHEN** a merge has safe identities but one commit introduced on a side branch has a private committer address, even one masked by a mailmap
- **THEN** the check rejects the candidate and identifies the offending commit and role

#### Scenario: History cannot be established
- **WHEN** the baseline is missing, the candidate has unrelated history or inspection is incomplete
- **THEN** the check fails with recovery guidance and does not silently advance the baseline

### Requirement: Local protection before publication
Each family checkout SHALL provide an explicit, reversible way to enable local commit, merge and pre-push checks. Activation SHALL preserve existing hooks and global Git configuration. Before transfer the enabled checks SHALL inspect every proposed non-deletion ref, including annotated tag identities, and reject the entire push on any failure. The family workspace guidance SHALL describe activation and the manual check for an unconfigured checkout.

#### Scenario: Existing hook belongs to the operator
- **WHEN** activation would replace an unrelated hook or redirect a configured hook directory
- **THEN** activation leaves the configuration and files unchanged and explains how to integrate the check manually

#### Scenario: Multiple references are pushed
- **WHEN** a new branch, a deletion and an annotated tag pointing at an already checked commit are offered together, and the tagger uses a private address
- **THEN** the tagger fails the check before transfer, even if the current branch is safe
- **AND** a deletion alone introduces no identity to check

#### Scenario: Local protection is removed
- **WHEN** the operator deactivates protection in one clone
- **THEN** only unchanged files or settings installed by that activation are removed and other repositories remain unaffected

### Requirement: Anonymized documentation and examples
Every family repository SHALL keep personal email addresses, identifiable user profile paths and operator-specific workspace roots out of its current documentation, including templates, help, validation and smoke records, OpenSpec specs, plans, archived files and shared memory. Shared examples in launcher tests SHALL use synthetic profiles. The documentation check SHALL include fenced examples and diagnostic transcripts.

#### Scenario: A profile is copied from a real session
- **WHEN** a tracked record names a personal macOS, Linux, Windows or WSL home, or embeds a workstation-specific volume and checkout root
- **THEN** the check fails until the identifying part is replaced by a variable, placeholder or documented synthetic profile
- **AND** a safe example can retain its drive syntax, path suffix, technical measurements and outcome

#### Scenario: Third-party contact in an archived proposal
- **WHEN** an archived document contains a personal maintainer mailbox
- **THEN** the check rejects it even when the contact came from a public registry
- **AND** describing the maintainer relationship without the mailbox is accepted

#### Scenario: An intermediate commit exposes a private value
- **WHEN** a commit after the baseline introduces an identifying path in documentation and another commit removes it before the push
- **THEN** the history check rejects the outgoing range
- **AND** removing an existing baseline finding alone passes the history check

#### Scenario: The worktree differs from the index
- **WHEN** a personal address is staged but the unstaged copy has already been anonymized
- **THEN** the installed commit check rejects the staged version without printing the address

#### Scenario: Intentional public attribution
- **WHEN** a document contains the required license attribution, public project URLs, a public operator alias, a synthetic example address or a versioned package reference
- **THEN** those values alone do not fail the check or require removal
- **AND** neighboring private data still fails

### Requirement: Privacy diagnostics do not repeat findings
Local and hosted checks SHALL report the category and a safe location for each failure without printing matched values, source excerpts, full identities, private absolute paths or unfiltered tool errors. Unreadable required inputs SHALL fail the check.

#### Scenario: A finding occurs in validation evidence
- **WHEN** an offending line or its file name includes personal information
- **THEN** diagnostics give the rule and line number with a safe repository-relative location or opaque file identifier
- **AND** neither output stream nor the recorded validation summary contains the identifying text

### Requirement: The block directs agents to the update admission policy
The family workspace block SHALL state that a pinned upstream input changes only to a release that the update admission policy admits. It SHALL name the section of `hull-core/docs/propagation.md` that describes the procedure.

#### Scenario: Agent asked to update a component
- **WHEN** an agent in a toolchain kit or a wrapper is asked to update a pinned upstream input
- **THEN** the block directs it to the policy's procedure before it chooses a version

#### Scenario: Same rule everywhere
- **WHEN** `tools/parity.py check` runs after the rule is added
- **THEN** the block, with the rule, is identical in all seventeen repositories and in the workspace root
