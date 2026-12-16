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
