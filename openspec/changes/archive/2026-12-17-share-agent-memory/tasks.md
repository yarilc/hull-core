# Tasks

## 1. Starting state

- [x] 1.1 Verify that `hull-core`, the six wrappers and the ten kits are each clean on `main`, equal to `origin/main` and without other local branches. Then create the branch `share-agent-memory` in each of them. The untracked change directory is the only exception in `hull-core` (`git status --short`). Copy the twelve private memory files and `MEMORY.md` of the Claude Code harness to `.scratch/share-agent-memory/private-before/` (design D6). Verify:
  - 17 repositories are on the branch;
  - the copy holds 13 files.

## 2. Shared memory in `hull-core`

- [x] 2.1 Check each entry of the twelve private files against the repositories: the Git log and `origin/main`, the `docs/validation.md` records, the specs and archived changes, and the files the entry names. Write one line per entry to `.scratch/share-agent-memory/check.md`: kept as is, corrected (and how), pointed to (and where), or dropped (and why) (design D3). Verify that every entry of the twelve files has a line.
- [x] 2.2 Write `openspec/workspace-history/memory/` as design D2 describes:
  - `README.md`, with the rules and one index line per file;
  - `status.md`;
  - `open-items.md`, where each item names its record or change;
  - `working-practices.md`;
  - `session-environment.md`.

  Fill them from the kept and corrected lines of 2.1 only, in the format of D2 and the wording rules of D1. Add a `memory/` paragraph to `openspec/workspace-history/README.md`. Verify:
  - the index lists exactly the four topic files;
  - every file carries `Updated: 2026-12-17` (or the day of the work);
  - `README.md` is at most about 60 lines;
  - a search of the memory finds no email address, no personal name of the user and no token-like string;
  - `python3 -I tools/legacy-names.py` and `git diff --check` exit 0.

## 3. Block rule in every repository

- [x] 3.1 Add the bullet of design D4 to the "Family workspace" block of `hull-core/AGENTS.md`, after the `workspace-history` bullet. Then run `python3 -I tools/parity.py sync`. Verify:
  - `python3 -I tools/parity.py check` prints `table`, `block`, `section` and `claude` aligned;
  - the block has one SHA-256 in all 17 repositories and in the root `AGENTS.md`;
  - each of the 16 siblings changed only its `AGENTS.md`.
- [x] 3.2 Run what `python3 -I tools/select-tests.py` prints for the `hull-core` branch against `main`, and keep its output with its `map sha256`. Then, through one Haiku subagent per group with a prepared script and its own log under `.scratch/share-agent-memory/`, run `python3 -I tools/legacy-names.py ../<repository>` and `git diff --check main` in each of the 16 siblings. Check each report against its log. Verify:
  - every selected check passes;
  - `openspec validate share-agent-memory --strict` passes;
  - no kit `AGENTS.md` has a CRLF line ending.

## 4. Record, commit and merge

- [x] 4.1 Add a section for `share-agent-memory` to `hull-core/docs/validation.md` with:
  - the selector output and its `map sha256`;
  - the check results of 3.2;
  - the counts of the migration check of 2.1 (kept, corrected, pointed to, dropped);
  - the block SHA-256;
  - the follow-up after closure.

  Commit on the branch in `hull-core` (memory, `workspace-history` README, `AGENTS.md`, record) and in each sibling (`AGENTS.md` only), with the co-author trailer. Merge the branch with `--no-ff` into `main` in all 17 repositories (design D7). Verify that `git status --short` and `git diff --check` are empty everywhere, except the change directory in `hull-core`.

## 5. Private memory

- [x] 5.1 Cut the Claude Code private memory down to a pointer (design D6):
  - write one reference file that points to `hull-core/openspec/workspace-history/memory/README.md`;
  - reduce `MEMORY.md` to its single index line;
  - delete the twelve topic files.

  Compare the scratch copies of 1.1 with the shared memory and `check.md`, and confirm that every kept or corrected entry is in the shared memory. Then remove `.scratch/share-agent-memory/`. Verify:
  - the private directory holds only `MEMORY.md` and the pointer file;
  - the scratch directory no longer exists.

## Workflow follow-up

- Archive `share-agent-memory` after review, syncing `family-workspace`. Commit the archive in `hull-core` and merge it into the local `main`.
- Delete the merged `share-agent-memory` branches on request, with `git branch -d`.

## Follow-up after closure

- Push `hull-core`, the six wrappers and the ten kits when the user asks, and check their hosted CI.
- In a session of another harness, for example Codex in `hull-jade`, confirm that the agent reads `hull-core/openspec/workspace-history/memory/README.md` before it works, and that its private memory, if it keeps one, only points there.
