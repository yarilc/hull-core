# Tasks

## 1. Starting state

- [x] 1.1 Verify that `hull-core`, the six wrappers and the ten kits are each clean on `main` and equal to `origin/main`. In `hull-core`, the untracked change directory is the only exception (`git status --short`). Then create the branch `define-update-admission-policy` in each of the seventeen. Verify that all seventeen are on the branch.

## 2. Procedure in `hull-core`

- [x] 2.1 Add the section "Updating pinned upstream inputs" to `docs/propagation.md` (design D9). It holds:
  - what counts as a pinned upstream input;
  - the order of the conditions (D2), with the diagram;
  - the stability channel rule (D3);
  - the 36 hours and which time counts (D4);
  - the recent-fix rule and the meaning of "the family's use" (D5), with the Claude Code and OpenCode examples of 2026-12-18;
  - the review sources table (D6);
  - the emergency path (D7);
  - the support-window report (D8);
  - the record template (D9);
  - the reference's own build steps: exact `HULL_CORE_MAINTENANCE=1`, the rebuild, setup or requalification, and a dated record.

  Write a scratch list under `.scratch/define-update-admission-policy/` that maps each requirement and scenario of `specs/upstream-update-admission/spec.md` to the paragraph that covers it. Verify:
  - every requirement has a line in the list;
  - the section names no pre-rename variable;
  - `python3 -I tools/legacy-names.py` and `git diff --check` exit 0.
- [x] 2.2 Replace the body of "Updating pinned image inputs" in `docs/validation.md` with a pointer to the new section, and keep its heading (D9). Verify:
  - `CLAUDE_CODE_VERSION`, `OPENSPEC_VERSION` and `CLAUDE_CONTAINER_MAINTENANCE` no longer appear in that section;
  - the new section names the three obligations of the `runtime-image` scenario "Maintainer updates a pinned input": maintenance authorization, a dated validation entry and requalification;
  - the reference `Containerfile` is unchanged;
  - a family-wide search for links to `#updating-pinned-image-inputs` in `hull-core` finds none broken.

## 3. Block rule in every repository

- [x] 3.1 Add the bullet of design D9 to the "Family workspace" block of `hull-core/AGENTS.md`, after the shared-memory bullet. Then run `python3 -I tools/parity.py sync`. Verify:
  - `python3 -I tools/parity.py check` reports the block aligned;
  - the block has one SHA-256 in all seventeen repositories and in the root `AGENTS.md`;
  - each sibling changed only its `AGENTS.md`;
  - no kit `AGENTS.md` has a CRLF line ending.

## 4. First family-wide check (dry run)

- [x] 4.1 Under `.scratch/define-update-admission-policy/`, prepare scripts that build the inventory of pinned upstream inputs, as design D10 describes. The scripts read:
  - the `Containerfile`s and auxiliary image references in `hull-core` and the wrappers;
  - the kit recipes and `Containerfile`s;
  - `docgen-toolchain/image/requirements.lock`;
  - the pinned `uses:` lines of every workflow;
  - the pins in `hull-core/tools/` and in the test samples.

  Verify that a grep over the seventeen repositories (digests, `*_VERSION` arguments, recipe sources, Action commits) finds no pin that the inventory misses.
- [x] 4.2 For every inventory row, query its source for the releases after the current pin. Apply the mechanical conditions of D2 to D4: channel, withdrawal, age and the later timestamp. Then compute the support windows of D8 from the vendors' lifecycle pages. Haiku subagents may run the query groups, each with a prepared script, its own scratch directory and its own log. Verify:
  - every report matches its log;
  - every row has a current pin, a newest release, a newest release that meets the age condition, and a support date;
  - queries refused by a rate limit were retried, not guessed.
- [x] 4.3 Review the changelogs and documentation of every input that has a newer release (D5 to D7), from the current pin up to the newest release. Decide the admitted release, the exclusions with their conditions, the pending times and any emergency. Verify:
  - every exclusion names its condition and the source read;
  - every relevance judgment states its reason;
  - every emergency names its independent vendor source.
- [x] 4.4 Record the check in `hull-core/docs/validation.md` with the template of D9:
  - one table per input group;
  - the support-window list;
  - the emergency list;
  - the follow-up changes the check calls for.

  Verify that the record covers every inventory row, and that `git diff --name-only main` on every branch lists no pinned file: no `Containerfile`, recipe, lock or workflow changed.

## 5. Checks, record, commit and merge

- [x] 5.1 Run what `python3 -I tools/select-tests.py` prints for the `hull-core` branch against `main`, and keep its output with its `map sha256`. Then, through one Haiku subagent per group, each with a prepared script and its own log under `.scratch/define-update-admission-policy/`, run for each of the sixteen siblings:
  - `python3 -I tools/legacy-names.py ../<repository>` from `hull-core`;
  - `git diff --check main` in the sibling.

  Check each report against its log. Verify that every selected check passes, and that `openspec validate define-update-admission-policy --strict` passes.
- [x] 5.2 Add a section for `define-update-admission-policy` to `hull-core/docs/validation.md` with:
  - the selector output and its `map sha256`;
  - the results of 5.1;
  - the block SHA-256;
  - a pointer to the dry-run record of 4.4;
  - the follow-up after closure.

  Commit on the branch, with the co-author trailer:
  - in `hull-core`: the procedure, the pointer, `AGENTS.md` and the records;
  - in each sibling: `AGENTS.md` only.

  Merge the branch with `--no-ff` into `main` in all seventeen repositories. Verify that `git status --short` and `git diff --check` are empty everywhere, except the change directory in `hull-core`.
- [x] 5.3 Update the shared memory in `hull-core/openspec/workspace-history/memory/`:
  - in `open-items.md`, add one item per follow-up change of 4.4, each pointing to the dry-run record;
  - correct `status.md` wherever the repositories contradict it, for example the `share-agent-memory` push.

  Update the `Updated:` lines and the index, and commit on `main`. Then remove `.scratch/define-update-admission-policy/`. Verify:
  - the memory names no personal data;
  - the scratch directory no longer exists.

## Workflow follow-up

- Archive the change after review, which syncs `upstream-update-admission`, `toolchain-releases` and `family-workspace` into `openspec/specs/`.
- Push only when the user asks.
- Follow-up after closure, each in its own change under this policy, as the dry-run record lists them:
  - the agent CLI pin updates of the wrappers. Each adds a pointer to the policy in that wrapper's "Updating pinned image inputs" section;
  - the reference's auxiliary image pins, such as the session engine, ShellCheck and the proxy base;
  - the kit refresh before the kits' next release;
  - the move of the GitHub Actions to their Node 24 majors;
  - the guard compiler's move off Alpine 3.20, and the PowerShell lint image's move from PowerShell 7.4 to the 7.6 LTS line;
  - a plan for the Node.js 22 line, which loses support on 2027-04-30;
  - the watches: a `node:22-bookworm-slim` or `python:3.11-slim-bookworm` rebuild that carries DLA 4975-1 (emergency path), and an OpenSpec release on `skills` 1.11.0 or later.
