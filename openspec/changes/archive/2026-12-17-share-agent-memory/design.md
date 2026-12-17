# Design

## Context

See `proposal.md` for the motivation. The current state:

- **The private memory.** The Claude Code harness keeps a file memory for this workspace outside every repository: twelve topic files and a `MEMORY.md` index, which it loads when a session starts.
  - The files mix several kinds of content: open follow-ups, the user's decisions, session environment lessons, working practices, and commit and state logs that the repositories already record.
  - Several entries are stale. For example, `hull-rename-plan` still lists pushes from 2026-12-06 as pending, and `toolchains-v1-release` opens with "implementation not started" above its later "DONE".
- **The family workspace block.** `AGENTS.md` carries the block in `hull-core`, the six wrappers, the ten toolchain kits and the unversioned workspace root. It is the only text that every agent of the family reads.
  - `tools/parity.py sync` copies it from `hull-core`, and `parity.py check block` and `test_alignment` keep it identical everywhere.
  - The `family-workspace` spec fixes what it states. The requirement "The block states the workspace rules" is close to the 500-character limit of `openspec validate --strict`, so the new rule gets a requirement of its own.
- **`openspec/workspace-history/`.**
  - The `family-workspace` spec already requires that shared material of the family be kept here, never only in the workspace root.
  - `tools/propagate.py` does not list it among the reference's changes, and the release packager leaves it out.
  - `tools/legacy-names.py` skips it, through `SKIPPED_PREFIXES`.
  - `tools/test-areas.json` maps every `openspec/` path to the `legacy` check, and `AGENTS.md` to the `guidelines`, `render` and `legacy` checks.

## Goals / Non-Goals

**Goals:**
- One memory that every agent of the family can read and update, versioned with `hull-core`.
- Entries that are current when this change closes, each checked against the repositories.
- No second copy that can drift: the private memory only points to the shared one.

**Non-Goals:**
- No tool reads, validates or lints the memory. No tool changes.
- No change to the other harnesses' own memory features. The block rule applies to any of them.
- No move of facts that the repositories already record. The memory points to them instead.

## Decisions

### D1. Location and publication

The memory lives in `hull-core/openspec/workspace-history/memory/`, as the user chose.
- **Why there:** it is versioned, it follows the existing `family-workspace` rule for shared material, and every sibling checkout reaches it at `../hull-core/openspec/workspace-history/memory/`.
- **Alternative rejected:** a `.agents/memory/` directory in the workspace root. It would stay local and unpublished, but it would be unversioned and would break that rule.

Consequence: the memory is published on GitHub with the next `hull-core` push.
- It names the user only as "the user" or "the operator".
- It holds no email address, credential, token or account detail.
- Repository names, workspace paths and commit IDs are allowed, as in `docs/validation.md`.

### D2. Structure and format

A short `README.md` and four topic files:

| File | Holds |
| --- | --- |
| `README.md` | What the memory is for, the rules for reading and writing it, and one index line per file |
| `status.md` | Where the family stands: latest reference release and adoptions, product release, kit releases, and what has been pushed, each with its record |
| `open-items.md` | Open follow-ups and backlog, each with the record or change it comes from |
| `working-practices.md` | How the user wants work done, beyond the block: planning boundaries, container limits, subagent runs, release and adoption mechanics, OpenSpec limits |
| `session-environment.md` | What an agent session in a Hull wrapper looks like, its traps and their workarounds |

Format:
- Plain Markdown, in English.
- A title, then `Updated: YYYY-MM-DD`, then short bullet entries.
- Practices carry a "Why" and a "How to apply" line.
- No harness-specific front matter.

The `README.md` stays under about 60 lines, because every session reads it. One topic per file keeps concurrent edits from different agents in different files. Alternative rejected: one file per fact, as the private memory has. It multiplies files, makes the index long, and is what let stale entries pile up.

### D3. Content criteria

A fact goes into the memory only when later sessions need it and no repository records it.

- **Already recorded elsewhere:** what a spec, an archived change, a `docs/validation.md` record or the Git history already records gets at most a pointer. This covers commit lists, task counts and decisions explained in archived designs.
- **Check against the repositories:** during the migration, each private entry is checked against the repositories (Git log, `origin/main`, validation records, the files it names).
  - What is resolved is dropped.
  - What is stale is corrected.
  - The check results stay in the session scratch until closure.
- **Harness-specific notes:** a note that applies to one harness only names that harness inside a shared entry. An example is a Claude Haiku subagent dropping long command prefixes. Such a note does not stay private.

### D4. Block rule

One bullet is added to the block, after the `workspace-history` bullet:

```text
- Shared agent memory lives in `hull-core/openspec/workspace-history/memory/`.
  Read its `README.md` when a session starts. Record there, through a
  `hull-core` commit, what later sessions need and no repository records;
  an agent's private memory only points to it.
```

- **Where it is written:** the bullet goes into `hull-core/AGENTS.md`, then `tools/parity.py sync` writes the same block everywhere else. The block keeps one SHA-256.
- **The spec:** the `family-workspace` delta ADDS two requirements and leaves "The block states the workspace rules" unchanged, because adding the rule there would cross the strict length limit.

### D5. Memory updates after closure

- **Where to commit:**
  - an update is a single `hull-core` commit on `main` when `hull-core` is clean on `main`;
  - when the update belongs to a change in progress, it goes on that change's branch.
- **What to update:** the topic file and its index line, with the new date.
- **Push:** only when the user asks, as the block already states.

### D6. Private memory

When the shared memory is on `hull-core` `main`, the Claude Code private memory is cut down:
- `MEMORY.md` keeps one index line;
- one file points to the shared `README.md`;
- the twelve topic files are deleted.

Each of them is copied first to the session scratch. The copies are removed at closure, once every entry has been checked against the shared memory.

Other harnesses that keep a memory follow the same block rule on their next session. That is an operator check after closure.

### D7. Repositories, branches and merges

`hull-core` and its 16 siblings each get the branch `share-agent-memory`, created from a clean `main` that equals `origin/main`. `hull-core` commits the memory, the README of `workspace-history`, the block and the validation record. Each sibling commits only its `AGENTS.md`.

The merges into `main` with `--no-ff` happen in the apply, not at the archive. The private memory must point at a shared memory that is already on `main`, and agents in the siblings read the block from `main`. The archive later syncs the spec only.

## Risks / Trade-offs

- [Personal data reaches a public repository] → Before each memory commit, search the memory for email address patterns, the user's name and token-like strings, and keep the D1 wording rules.
- [Entries go stale again] → Each file carries its update date. The block rule makes an agent correct an entry the repositories contradict, instead of acting on it.
- [Every session reads the index, which costs context] → The `README.md` stays short, and only the files a task needs are read.
- [Two agents edit the memory at once] → One topic per file. Git reports a conflict on the second commit, and the second agent merges by hand.
- [The private memory loses something the check judged wrongly] → The scratch copies stay until closure and are compared with the shared memory before removal.
- [`legacy-names.py` skips the memory] → A pre-rename name there goes unreported. The memory is reference material, and quoting old names in history entries is expected, so the skip stays.

## Migration Plan

1. Branch all 17 repositories. Write and check the shared memory, then add the block rule and sync it.
2. Run the selected checks, record them, commit, and merge into `main` everywhere.
3. Cut the private memory down to the pointer, then remove the scratch.
4. After closure: the user pushes, and an operator check confirms that another harness's agent reads the memory in its next session.

Rollback: revert the merges. The private memory can be rebuilt from the shared files.
