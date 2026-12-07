# Tasks

**Where checks run:** in the working session. The checks are short static checks; no runner mode and no image is involved.

## 1. The reference's `AGENTS.md` (`hull-core`)

- [x] 1.1 Replace the "Parallel checks" bullet of the section "Change workflow and validation environments" in `AGENTS.md` with the text of design D1. Verify that `grep -nE 'Haiku|Luna|Hydrogen' AGENTS.md` prints nothing, that the bullet still names the log check, the parallel load and the rerun alone, and that `CLAUDE.md` is still `@AGENTS.md`.

## 2. The five wrappers' `AGENTS.md`

- [x] 2.1 Confirm that `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate` each have a clean working tree on `main` and no branch newer than its last merge (design D2). Then create a branch `generalize-parallel-check-model` in each and make the same edit to the section's body as in 1.1, keeping `hull-cobalt`'s level-1 title.

  Verify with a script across the six repositories:
  - the six section bodies have one SHA-256;
  - each `CLAUDE.md` is `@AGENTS.md`;
  - no `AGENTS.md` matches `Haiku|Luna|Hydrogen`;
  - only `AGENTS.md` differs from `main` in each wrapper;
  - `git diff --check` passes in each repository.

## 3. Verification and record

- [x] 3.1 Run what `python3 -I tools/select-tests.py` prints for this change (expected: `git diff --check`, the docs `render` check, `openspec validate generalize-parallel-check-model --strict`). Record the selector output with its `map sha256`, each result, the section's SHA-256 before and after, and the result of the script in 2.1 in this change's section of `docs/validation.md`. Verify that every printed command passed and that `openspec validate generalize-parallel-check-model --strict` reports the change valid.

## Follow-up after closure

None: no runner mode, image or shared file changes.

## Workflow follow-up

- Archive the change with its spec sync, then check that `openspec/specs/change-validation/spec.md` names no model.
- Commit and merge on a branch in the reference and in each wrapper (`AGENTS.md` only) when the operator asks. The operator pushes. No tag is needed.
