# Proposal

## Why

On 2026-12-02 the operator accepted two rules after the test review:
- **Narrow adoption perimeter.** A wrapper adoption no longer reruns shared tests that use only fixture profiles. It trusts the SHA-256 pin of `tests/test_reference_copy.py` and the reference's record, and runs only what meets its own image, profile and tests.
- **One host verification per release.** Full verification on WSL and on the native Linux host runs once per release, a batch of tags, not after every tag.

The specs, `docs/propagation.md` and `tools/propagate.py` still say the opposite:
- **Every tag.** The checklist modes run on both hosts after every tag. Fifteen tags since `sandbox-ref-38` carry pending host follow-ups that nobody will run one by one. The test review estimated about 68 hours for the per-tag adoption checklists of five wrappers on two hosts, against about 9 for one batch.
- **The wrapper unit entry.** A wrapper checklist names `--shared` when the runner offers it, which reruns every fixture-only shared module. It also names fixture-only modes: `--setup`, `--guard`, `--mux`, `--network-policy`, `--network-feasibility`. Their results equal the reference's, because the shared files and fixtures are byte-identical.

Two earlier changes made the narrow perimeter safe:
- `cover-provider-lifecycle-in-reference` covers in the reference the provider lifecycle the wrappers repeated, and maps their network runtime cases;
- `select-tests-by-area` derives the checklist from one map.

The operator also asked that every agent of these projects run independent checks in parallel on faster models: Haiku, GPT Luna or Gemini Hydrogen. The Claude agent already does this. The other agents (Codex, OpenCode, Pi, Antigravity) learn the rules only from each repository's `AGENTS.md`.

## What Changes

- **The wrapper perimeter in the checklist.** `tools/test-areas.json` names the runner modes that exercise a wrapper's own image, profile or tests: the default runtime mode, `--network`, `--setup-runtime`, `--qualification` and `--wrapper`. A wrapper checklist keeps only those, with the map's `-k` selections. Its host unit entry becomes `tests.test_reference_copy`, `tests.test_alignment` and `tests.test_agent_profile`, the shared modules that read the wrapper's real profile. `--shared` and the fixture-only modes leave the checklist. The report prints the map's digest.
- **The wrappers' one-time migration.** `docs/propagation.md` step 2 tells the first adoption after this change to:
  - narrow the wrapper's own runner: `--wrapper` runs `tests/test_wrapper.py` only, and `--shared` goes;
  - drop the network runtime cases that `docs/launcher-test-map.md` assigns to the reference;
  - fix the installation list those suites keep (`launcher/macos/guest.py`).

  This is the wrapper's own work, in its own adoption change.
- **Releases.** A release is the reference tag that the operator picks for the wrappers' next adoption.
  - After the release tag, the full tier (`python3 -I tools/select-tests.py --full`: every mode, no `-k`) runs on WSL and on the native Linux host as follow-up.
  - The release's section in `docs/validation.md` names the tags it covers. Their pending host follow-ups resolve to it.
  - Tags between releases carry no per-tag host follow-up: their session record and the release's host runs are the evidence.
- **Changes cite the selector.** A reference change's verification task names `python3 -I tools/select-tests.py` and its output, not a hand-written suite list. The record keeps the selector's output with the map digest, one row per command, the unavailable checks and the follow-up. It cites other sections instead of copying them.
- **Parallel checks on fast models.** The section "Change workflow and validation environments" of all six `AGENTS.md` files gains the rules on test selection, releases and parallel checks. Its text stays identical in the six repositories. An agent that can start subagents runs independent checks in parallel on a faster model (Haiku, GPT Luna, Gemini Hydrogen), verifies their reports, and records the parallel load.
- **Records and guidelines.** `docs/propagation.md` (steps 1, 2 and the host runs) and `docs/validation.md` with a release note for the tags still pending since `sandbox-ref-39`.

Not in this change:
- the wrappers' own runner, suites and testing guidelines, which their next adoption changes;
- a tool that checks the six `AGENTS.md` sections against each other (the tasks check them by hash);
- the launcher's container-name race.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `reference-propagation`:
  - "Checklist commands by changed component" and "Verification checklist after adoption" keep only the wrapper-facing modes and the real-profile unit modules;
  - "Native hosts verify a tag after it is created" becomes host verification per release;
  - "Adoption validation perimeter" names the one-time migration and the narrow perimeter.
- `change-validation`:
  - "Follow-up after closure" lets a release's host runs resolve the follow-ups of the tags it covers;
  - a new requirement: a change's verification comes from the selector, and independent checks run in parallel on faster models, as stated in every `AGENTS.md`.

## Impact

**Changed:**
- `tools/test-areas.json` (`wrapper_modes`), `tools/areas.py` (validation of the new key) and `tools/propagate.py` (perimeter and digest);
- `tests/test_propagate.py` and `tests/test_areas.py`;
- `docs/propagation.md` and `docs/validation.md`;
- the change-workflow section of `AGENTS.md` in `sandbox-container`, `claude-container`, `codex-container`, `opencode-container`, `pi-container` and `antigravity-container`.

**Unchanged:**
- shared files, so no tag is needed;
- `tools/adoption-run.sh`, which consumes the checklist as before;
- production code.

In each wrapper the change edits only `AGENTS.md`, on its own branch, as `close-changes-in-working-session` did. It needs no other session working in those repositories.
