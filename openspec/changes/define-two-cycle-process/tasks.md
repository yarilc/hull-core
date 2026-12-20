# Tasks

## 1. Process documents and shared memory in `hull-core`

- [x] 1.1 On a branch `define-two-cycle-process` from `main`, write `docs/release-cycles.md` (design D7):
  - the two cycles, with an ASCII diagram;
  - planned changes and maintenance updates (D3), with the commit shapes and the record contents;
  - admitted pins in batches, and pinned versions named by requirements (D5);
  - the changelog rule (D6);
  - the release steps: the update check, the common reference, `VERSION` and the changelog sections, the smoke, CI, the tags, publication and `tools/verify-published-release.py`;
  - the gate, the record "Product release `vX.Y.Z` (date)", the host runs after the tags, and patch releases (D2);
  - links to `docs/propagation.md` for the mechanics.

  Verify: each requirement of the `release-cycles` delta names a paragraph that states it, checked one by one. Every local link and anchor resolves; the packaging dry-run in 1.5 checks them.
- [x] 1.2 Edit `docs/propagation.md` (design D1, D2, D4 to D6):
  - "1. Decide whether a new tag is needed": one tag per session of shared work, on the last merge, named by the work's own record, with no release section;
  - "Releases": the product release, its reference tag, and the host runs after the `vX.Y.Z` tags, recorded in the product release record;
  - "Publication checks on GitHub": opens with a pointer to the release steps of `docs/release-cycles.md`;
  - steps 2 to 5: the adoption is a maintenance update; it applies the reference deltas to the wrapper's main specs and the reference changelog entries to the wrapper's `[Unreleased]` section; `adoption-run.sh` runs once per product release, from the previous release's reference;
  - "Applying a pin in the reference" and "Recording a check": admitted pins in batches, the changelog entry, and versions in specs edited in place.

  Verify:
  - `grep -n 'operator picks\|adoption change' docs/propagation.md` finds no current-state rule left;
  - every `propagation.md#<anchor>` that the seven repositories cite still matches a heading (`grep -rho 'propagation.md#[a-z0-9-]*'` against the rendered heading slugs).
- [x] 1.3 Edit `hull-core` `AGENTS.md` (design D7, D8):
  - in "Change workflow and validation environments": the first paragraph speaks of work (planned change or maintenance update); a first bullet on the two cycles points to `hull-core` `docs/release-cycles.md` as code text; the "After closure" bullet ties the host runs to the product release;
  - in the family workspace block: replace "an agent's private memory only points to it" with the rule that agents keep no harness-private memory.

  Verify that `CLAUDE.md` still holds only `@AGENTS.md`, and that the block and the section are the only parts of `AGENTS.md` that changed (`git diff --stat` and a read of the diff).
- [x] 1.4 Update the shared memory (design D3, D8):
  - `README.md`: the harness rule says that no harness keeps a private memory;
  - `working-practices.md`:
    - under "Releases and adoptions", the maintenance update commit shape, and the adoption that applies the deltas to the main specs;
    - under "Subagent runs", Claude Code's faster model is Haiku;
  - `open-items.md`: the decision for each of the 12 set-aside plans. Eleven are removed by the maintenance update that applies their input; the rewordings of `upgrade-antigravity-cli` and `refresh-al2023-image-and-mirror` are dropped; `migrate-hull-runtime-node24` stays planned. The "Two-cycle process" section points to this change;
  - the `Updated:` lines and the index lines.

  Verify that every entry names its record or change, and that the text names the user only as "the user" or "the operator" (`privacy.py staged` passes).
- [x] 1.5 Run `python3 -I tools/select-tests.py` for the working tree's changes, and everything it prints. Then run the following:
  - `openspec validate define-two-cycle-process --strict`;
  - `python3 -I tools/legacy-names.py .` and `git diff --check`;
  - the packaging dry-run with `SOURCE_DATE_EPOCH` from `HEAD`, `sha256sum -c SHA256SUMS` and `--verify-archives`.

  Commit the documents, `AGENTS.md` and the memory, without the change directory.

  Verify: every printed check passes, or is recorded as unavailable in the session with its reason, and the dry-run verifies both archives.

## 2. Family sync of `AGENTS.md`

- [x] 2.1 Run `python3 -I tools/parity.py sync` from `hull-core`. In each of the other 16 repositories (the six wrappers and the ten kits), create a branch `define-two-cycle-process` from `main` and commit the synced `AGENTS.md` with the co-author trailer.

  Verify:
  - `python3 -I tools/parity.py check` prints `block: aligned`, `section: aligned` and `table: aligned`;
  - each of the 16 commits changes only `AGENTS.md`;
  - the workspace root's `AGENTS.md` holds the new block line;
  - every `CLAUDE.md` still holds only `@AGENTS.md`.

## 3. Wrapper tests that read the pin

- [x] 3.1 In `hull-amber`, on its branch (design D9):
  - the `version range` and `diverging cli` cases of `tests/test_image_pins.py`, and their message check, take the pinned `CLAUDE_CODE_VERSION` from the recipe, with the diverging version derived from it;
  - `tests/test_network_runtime.py` expects the version read from `Containerfile`.

  Verify:
  - `tests.test_image_pins` passes;
  - `py_compile` of `tests/test_network_runtime.py` passes;
  - the expected string evaluates to `2.1.352`, which the `--version` output recorded on 2026-12-20, `2.1.352 (Claude Code)`, contains.
- [x] 3.2 In `hull-jade`, on its branch:
  - the three mutation cases of `tests/test_image_pins.py` and their message check take `CODEX_VERSION` from the recipe;
  - `tests/test_network_runtime.py` and the two checks of `tests/test_setup_runtime.py` expect `codex-cli <pin>`.

  Verify:
  - `tests.test_image_pins` passes;
  - `py_compile` of both runtime modules passes;
  - the expected string evaluates to `codex-cli 0.179.0`, the recorded output.
- [x] 3.3 In `hull-opal`, on its branch, `tests/test_runtime.py` expects the full pinned `ACLI_VERSION` read from `Containerfile`.

  Verify:
  - `py_compile` passes;
  - the expected value evaluates to `1.3.43-stable`, which the recorded `acli version 1.3.43-stable` contains.
- [x] 3.4 In `hull-slate`, on its branch:
  - the version and URL mutation cases of `tests/test_image_pins.py` and their message check take `OPENCODE_VERSION` from the recipe;
  - `tests/test_network_runtime.py`, `tests/test_runtime.py` and both checks of `tests/test_setup_runtime.py` expect `opencode v<pin>`;
  - `tests/test_runtime.py` passes `EXPECTED_OPENCODE_VERSION` to `tests/image-smoke.sh`, which compares against it;
  - `AGENTS.md` names the pin location instead of `2.4.4` in its current-state lines, and keeps the `SHA256SUMS` lesson of 2.4.4.

  Verify:
  - `tests.test_image_pins` passes;
  - `py_compile` and `bash -n tests/image-smoke.sh` pass, and `bash tools/shellcheck.sh .` from `hull-core` passes for the script;
  - the expected string evaluates to `opencode v2.4.4`;
  - `grep -rn '2\.4\.4' tests/` finds no literal.
- [x] 3.5 Write `.scratch/two-cycle/verify.sh <wrapper>`. It runs the host unit modules `tests.test_image_pins`, `tests.test_agent_profile`, `tests.test_network_policy`, `tests.test_alignment` and `tests.test_reference_copy` on the branch and on a `main` worktree beside symlinked siblings, and reports failures found only on the branch. Then it runs the bump rehearsal in a disposable copy (design D10):
  - move the agent CLI pin and the policy's `tested.cli`, and for `hull-slate` its URLs and checksums;
  - rerun the same modules without a test edit.

  Last, it runs the packaging dry-run with `--verify-archives`, `legacy-names.py` and `git diff --check main...HEAD`. It writes its own log and a summary ending in `DONE`. Run it for the six wrappers through Haiku subagents, each with its own directory and log, and check every report against its log.

  Verify for each wrapper:
  - no unit failure on the branch that `main` lacks;
  - the rehearsal passes without a test edit, with `hull-cobalt` and `hull-quartz` as the baseline;
  - the dry-run verifies both archives;
  - legacy-names and the diff check exit 0.

## 4. Records and merges

- [x] 4.1 In `hull-core` `docs/validation.md`, on the branch of group 1, record "Change `define-two-cycle-process` (2026-12-20)":
  - the selector output with its `map sha256`, and each result;
  - the parity check;
  - each wrapper's unit, rehearsal and dry-run results from 3.5;
  - the word diff of the set-aside plans (design, "Context");
  - the removal of the Claude Code private memory at the user's request;
  - the runner modes unavailable in the session, with the reason;
  - the follow-up, which resolves to the next product release.

  Verify that `git diff --check`, `legacy-names.py` and `privacy.py staged` pass.
- [x] 4.2 In `hull-amber`, `hull-jade`, `hull-opal` and `hull-slate`, add a short section "Tests read the agent CLI pin (2026-12-20)" to `docs/validation.md`. It cites the `hull-core` record, gives the wrapper's results, and lists its runtime modes as pending until the next product release. Add no changelog entry, because only tests and records change (design D6). Verify that `git diff --check` and `privacy.py staged` pass in each.
- [x] 4.3 Merge `define-two-cycle-process` into the local `main` of the 17 repositories with `--no-ff`.

  Verify on each branch before the merge:
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/define-two-cycle-process` passes.

  Verify after the merges:
  - `privacy.py check --ref refs/heads/main` passes and the working tree is clean;
  - `python3 -I tools/parity.py check` prints three `aligned` lines.
- [x] 4.4 In the shared memory, on `hull-core` `main`:
  - `status.md` names the merged change and the 17 `main` branches that await the push;
  - `open-items.md` moves the two-cycle section to "next: the update check tool and `v1.2.0`".

  Then check the contents of `.scratch/two-cycle/` and remove it.

  Verify that `privacy.py check --ref refs/heads/main` passes and that the directory no longer exists.

## Workflow follow-up

- Archive `define-two-cycle-process` when the user asks: it creates `release-cycles` and syncs `reference-propagation` and `family-workspace`, on a branch merged into `main` with `--no-ff`.
- The user pushes the 17 `main` branches. Delete the merged branches on request, with `git branch -d`.

## Follow-up after closure

- After the push, check hosted CI in the 17 repositories.
- The runner modes that run the changed runtime tests resolve to the next product release's `tools/adoption-run.sh` on WSL or the native Linux host:
  - `hull-amber`: `--network`;
  - `hull-jade`: `--network` and `--setup-runtime`;
  - `hull-opal`: the default runtime mode;
  - `hull-slate`: the default runtime mode, `--network` and `--setup-runtime`.
