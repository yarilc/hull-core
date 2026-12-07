# Design

## Context

The rule lives in two places (see proposal.md - Why):
- the requirement "Independent checks run in parallel on faster models" of `change-validation`;
- the "Parallel checks" bullet of the section "Change workflow and validation environments" in the six `AGENTS.md` files.

On 2026-12-07 the six section bodies have one SHA-256 (`79d70f15d428…`), as "Guidelines reach every agent" requires. The section is level 2 everywhere except `hull-cobalt`, where it is level 1. Each `CLAUDE.md` is `@AGENTS.md`. The five wrappers have clean trees on `main`, level with `origin/main`.

`AGENTS.md` is in the `DOCUMENTS` that `tools/propagate.py` renders. The section is not a shared file, though: `validate-releases-in-batches` edited it directly in each repository, and this change follows that precedent.

## Goals / Non-Goals

**Goals:**
- the rule names no model, in the spec and in the six `AGENTS.md` files;
- the six section bodies keep one SHA-256 after the edit.

**Non-Goals:**
- rewording the rest of the bullet, or other bullets of the section;
- a tool that checks the six sections against each other: the tasks check them by hash, as before.

## Decisions

### D1. The edited bullet

The bullet loses only the example list. Its rewrapped text:

```text
- **Parallel checks:** an agent that can start subagents runs independent
  checks in parallel on a faster model: separate runner modes, unit runs in
  different images, log summaries. It checks each report against the logs
  before recording it, and the record names the checks that shared an
  engine. A check that failed because of another suite on the same engine
  runs again alone, and the record names both results. An agent without
  subagents runs the checks itself, in parallel processes where the tools
  allow.
```

`AGENTS.md` does not say where the model comes from. Each agent already reads its own instructions or memory, and a sentence about them would add nothing the agent can act on. The spec states it, with a scenario for an agent that reaches several fast models, so the intent survives a later edit of the bullet.

Alternatives considered:
- **Drop "faster model" too** ("in parallel on subagents"). Rejected by the operator: the rule still asks for a faster model, it just does not name one.
- **Drop the rule.** Rejected: the parallel load, the log check and the rerun alone are still wanted.

### D2. Editing the wrappers

Each wrapper gets a branch `generalize-parallel-check-model` with only its `AGENTS.md` edited, as in `validate-releases-in-batches`. Before editing, each wrapper must show a clean working tree on `main` and no branch newer than its last merge. Commits and merges happen at archive time, when the operator asks. The operator pushes.

No tag and no adoption: no shared file changes, and `tools/propagate.py` copies no `AGENTS.md` section text.

### D3. Verification

The selector prints the session checks: `python3 -I tools/select-tests.py` on this change. With `AGENTS.md` and `openspec/` changed, it prints `git diff --check`, the docs `render` check and `openspec validate generalize-parallel-check-model --strict`.

A script checks across the six repositories:
- one SHA-256 for the six section bodies;
- each `CLAUDE.md` still `@AGENTS.md`;
- no `AGENTS.md` names Haiku, Luna or Hydrogen;
- `git diff --check` in each repository.

## Risks / Trade-offs

- **[An agent without a model in its own instructions picks its default model]** → The check still runs in parallel and its report is still checked against the logs. Only the speed changes, not the evidence.
- **[The six sections drift]** → The hash check of D3, and the scenario "Same section in every repository".
- **[Old records still name models]** → They describe past sessions, not rules. `docs/validation.md` and archived changes stay as written.

## Migration Plan

No code migration. Rollback is a revert of the reference commit and of each wrapper's `AGENTS.md` commit.
