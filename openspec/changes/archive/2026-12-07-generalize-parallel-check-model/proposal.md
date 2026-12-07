# Proposal

## Why

The parallel-checks rule names three models: "a faster model, such as Haiku, GPT Luna or Gemini Hydrogen". It appears in the `change-validation` spec and in the change-workflow section of all six `AGENTS.md` files. Some agents can reach more than one of those models at the same time, and the list reads as a choice the projects make for them. Which fast model an agent uses is the agent's own detail: each agent keeps it in its own instructions or memory. The rule stays valid, but its text must be generic.

## What Changes

- **The rule drops the model names.** "in parallel on a faster model, such as Haiku, GPT Luna or Gemini Hydrogen" becomes "in parallel on a faster model". Everything else in the rule stays: which checks are independent, verifying each report against the logs, recording the parallel load, and rerunning alone a check that failed because of another suite on the same engine.
- **The six `AGENTS.md` sections.** The change-workflow section of `AGENTS.md` in `hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate` gets the same one-line edit. Its body stays identical in the six repositories.

Not in this change:
- the records in `docs/validation.md` and the archived changes that name the models a past session actually used. They describe what happened and stay as written;
- each agent's own instructions or memory, which keep naming the model the agent uses;
- `.release-copy/`, a working checkout of `hull-core` outside this repository's tree.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `change-validation`: "Independent checks run in parallel on faster models" no longer names example models.

## Impact

**Changed:**
- `openspec/specs/change-validation/spec.md`, through the spec sync at archive;
- the change-workflow section of `AGENTS.md` in the six repositories.

**Unchanged:**
- shared files, code and tests, so no tag and no adoption run are needed;
- each `CLAUDE.md`, which stays `@AGENTS.md`.

In each wrapper the change edits only `AGENTS.md`, on its own branch, as `validate-releases-in-batches` did.
