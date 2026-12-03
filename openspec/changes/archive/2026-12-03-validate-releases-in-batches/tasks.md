# Tasks

**Where tests run:**
- Tests that need Git run on the host, with `SANDBOX_TEST_TMPDIR` on the workspace mount.
- The unit discovery runs in `docgen:1.0.0`, on a fast-model subagent in parallel with the host runs.
- Python 3.9 checks run in the Rocky 9 image (`c7307cfbcff9`).

## 1. Wrapper perimeter in the checklist

- [x] 1.1 Add `wrapper_modes` to `tools/test-areas.json` and validate it in `tools/areas.py` (design D1). Add a validation case to `tests/test_areas.py`. Verify that `test_areas` passes and that a wrapper mode outside `mode_order` is refused.

- [x] 1.2 In `tools/propagate.py` (design D1, D2):
  - keep only offered wrapper modes and their selections;
  - make the host unit entry `tests.test_reference_copy tests.test_alignment tests.test_agent_profile`;
  - never name `--shared`;
  - print the map digest and the `migration:` lines.

  Update `tests/test_propagate.py` to the scenarios of the `reference-propagation` delta, including Claude's `sandbox-ref-35` to `sandbox-ref-36` order and the fixture-only modes case.

  Verify:
  - `test_propagate` and `test_adoption_run` pass on the host;
  - dry runs on `claude-container` and `codex-container` from `sandbox-ref-38` to `sandbox-ref-53` print the narrow checklist, the digest, and for Codex the `migration:` lines;
  - neither wrapper changes.

## 2. Procedure and record

- [x] 2.1 Update `docs/propagation.md`:
  - step 1 refers to the selector's `--tag`;
  - step 2 has the narrow perimeter and the one-time migration list (design D2);
  - the host runs happen once per release (design D3).

  Check the text against the implementation.

- [x] 2.2 Add to `docs/validation.md`:
  - the section of this change;
  - the note that the pending host follow-ups of `sandbox-ref-39` to `sandbox-ref-53` resolve to the next release (design D3).

## 3. The six `AGENTS.md` sections

- [x] 3.1 Confirm that each wrapper has a clean tree on `main` and no branch newer than its last merge (design D5). Then edit the change-workflow section of `AGENTS.md` in the six repositories as design D4 describes, on a branch `validate-releases-in-batches` in each wrapper.

  Verify with a script:
  - the six section bodies have one SHA-256;
  - each `CLAUDE.md` is `@AGENTS.md`;
  - no line asks for another environment within a change;
  - `git diff --check` passes in each repository.

## 4. Verification and record

- [x] 4.1 Run what `python3 -I tools/select-tests.py` prints for this change. Run in parallel:
  - the host unit tests that need Git;
  - the unit discovery in Docgen, on a fast-model subagent;
  - the Python 3.9 compile;
  - `openspec validate validate-releases-in-batches --strict`.

  Record the selector output with the map digest and each result in this change's section of `docs/validation.md`.

## Follow-up after closure

- The next release, chosen by the operator: the full tier on WSL and on the native Linux host, recorded under the release's section, which then resolves the pending host follow-ups of `sandbox-ref-39` onward.
- Each wrapper's first adoption after this change: the one-time migration of design D2, in its own adoption change.

## Workflow follow-up

- Archive the change with its spec sync. Commit and merge on a branch in the reference and in each wrapper (`AGENTS.md` only) when the operator asks. No tag is needed.
