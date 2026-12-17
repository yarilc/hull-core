# Proposal

## Why

The family's working knowledge is kept outside the repositories, in a memory private to one agent's harness. That knowledge covers open follow-ups, the user's decisions, session environment lessons and working practices. Codex, OpenCode, Pi, Rovo Dev and Antigravity also work in this workspace, from the six wrappers, but they cannot read that memory. Each of them has to rediscover the same lessons, and none of them sees the open follow-ups. Part of the private memory is also stale: some items it lists as pending were closed weeks ago.

## What Changes

- Add an agent-neutral shared memory to `hull-core`, in `openspec/workspace-history/memory/`:
  - a `README.md` that states the rules and indexes every file with one line;
  - a few topic files, in plain Markdown, each dated with the day of its last update.
- Fill it from the twelve files of the private memory:
  - check every fact against the repositories;
  - drop what is resolved, or already recorded in a spec, a change, a validation record or the Git history;
  - consolidate the rest by topic, in wording that names no harness except where a note applies to one harness only.
- Describe `memory/` in `openspec/workspace-history/README.md`.
- Add one rule to the "Family workspace" block of `AGENTS.md`. Every agent reads the shared memory's index when a session starts, and keeps the memory current through `hull-core` commits. `tools/parity.py sync` copies the block into the sixteen other repositories and the unversioned workspace root.
- Reduce the private memory that this harness loads at startup to a pointer to the shared index, so that no second copy can drift.
- The shared memory is published with `hull-core` at the next push. It holds no personal data, credentials or account details.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `family-workspace`: adds a requirement for the shared agent memory: its place, its index, what it holds and what it never holds, how agents keep it current, and the block rule that directs every agent to it.

## Impact

- **`hull-core`:**
  - new `openspec/workspace-history/memory/`;
  - `openspec/workspace-history/README.md`;
  - the `AGENTS.md` block;
  - `openspec/specs/family-workspace/spec.md` at archive time;
  - `docs/validation.md`.
- **The six wrappers and the ten toolchain kits:** the `AGENTS.md` block only.
- **The workspace root's `AGENTS.md`:** unversioned, updated by `tools/parity.py sync`.
- **Tools:** no change. `tools/propagate.py` and the release packager already ignore `openspec/workspace-history/`, and `tools/legacy-names.py` already skips it as history.
- **Outside the repositories:** the private memory directory of the Claude Code harness.
