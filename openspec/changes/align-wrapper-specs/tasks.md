# Tasks

Session scratch goes under `.scratch/align-wrapper-specs/` in the workspace root, with one directory and one log per subagent or run. Checks may run in parallel subagents on a cheaper, faster model, each with a prepared script, and every report is checked against its log.

Checkboxes are marked in branch commits. A wrapper group's checkboxes are marked in one `hull-core` commit on `main` after that wrapper merges (design D9). A merge commit holds no edit of its own. Nothing is pushed.

Groups 1 and 2 run first. The wrapper groups 3 to 8 are independent once group 2 has merged, and `hull-opal` goes first. A wrapper group that finds another reference text false only because of its wording stops, and the rewrite goes through group 2's steps on a new `hull-core` branch (design D3, "Late finding").

Groups 10 to 12 apply the fixes of the verification of 2026-12-23 (design D11). Group 10 merges into `main` before group 11 starts. The wrapper tasks of group 11 are independent of one another, and `hull-opal` goes first. Group 12 closes the fixes.

Groups 13 to 15 apply the fixes of the verification of 2026-12-24 (design D12), in the same order. Group 13 merges into `main` before group 14 starts. The wrapper tasks of group 14 are independent of one another, and `hull-opal` goes first. Group 15 closes them.

Each wrapper group follows the same four steps, A to D:
- **A. Capabilities.** Create branch `align-wrapper-specs` from the wrapper's `main`. Create each product capability the wrapper lacks from the reference, with the wrapper's names: the reference Purpose (D7) and every requirement, each judged with D4.
- **B. Departures.**
  - Resolve every remaining `before` item of the wrapper's plan with D4 and D5, taking group 2's neutral texts.
  - Review each requirement of the survey's reference-only list that the wrapper carries unchanged.
  - Write `openspec/reference-exceptions.json` (D6) when an entry is needed.
- **C. Own capabilities and Purposes.**
  - Remove from the wrapper's own capabilities every requirement that restates a product requirement, and delete a capability left empty (D5).
  - Set each product Purpose to the reference's, with the wrapper's names (D7).
  - Search the wrapper, outside `openspec/changes/archive/`, for each renamed or removed title, and update each reference.
- **D. Checks, record and merge.**
  - Run the D10 checks.
  - Write the wrapper's record (D9).
  - Commit, and merge locally into the wrapper's `main`.
  - Mark the group's checkboxes in a `hull-core` commit on `main`.

## 1. Survey of the six wrappers

- [x] 1.1 Create branch `align-wrapper-specs-reference` in `hull-core` from `main`, and commit this change's planning artifacts on it.

  Verify that `openspec validate align-wrapper-specs --strict --no-interactive` passes on the branch.
- [x] 1.2 Save the six dry-run plans `python3 -I tools/propagate.py ../hull-<w> hull-ref-22 HEAD` under the scratch directory. Write the session script of design D4. It renders each reference block with a profile's names, and prints the digest of each requirement of the main specs through `tests/spec_alignment.py`.

  Verify the round trip for each of the six wrapper profiles and every requirement of every product capability: the rendered block, normalized with that profile, has the reference's digest.
- [x] 1.3 Classify the candidates.
  - Each candidate of design D3, and each other `different` item whose reference side names the shell, Bash or the reference, gets one decision, with its reason: neutral text, rename with neutral text, or reference-only.
  - List the reference requirements that state a fact true only for the reference, such as `container-launcher` "Offline is the default runtime mode", whose `provider` refusal holds only without authentication methods. The wrapper groups review them even where a wrapper's text is equal.
  - Pair each `extra` of the six plans with the missing reference requirement it may replace. Otherwise class it as an agent rule or a shared behavior that the reference lacks (D5).

  Write the list under the scratch directory. Verify with a script that every D3 candidate and every `extra` of the six plans has exactly one decision.

## 2. Reference texts in `hull-core`

- [x] 2.1 Write the product deltas of the survey's decisions in this change's `specs/`: MODIFIED or RENAMED blocks for neutral texts, and ADDED blocks for shared behaviors that the reference lacks and its code has. Use the neutral words of design D3. Update the proposal's "Modified Capabilities" with the settled list.

  Verify that:
  - `openspec validate align-wrapper-specs --strict --no-interactive` passes;
  - each neutral text is true for the reference, read against the reference's own files.
- [x] 2.2 Edit the Purposes directly in `openspec/specs/`: the `persistent-state` Purpose without Claude, and any other product Purpose that names the shell (design D3).

  Verify with a script that no product Purpose names a profile's display name, the shell or Bash, except the Purposes whose reason the survey list keeps.
- [x] 2.3 Search `hull-core` outside `openspec/changes/archive/` for each title that 2.1 renames, for example in `docs/launcher-test-map.md`, test names and docstrings, and update each reference.

  Verify that the search finds each old title only in this change's deltas.
- [x] 2.4 Edit `docs/propagation.md`:
  - add the tag step of design D8 before "Check CI and tag": the dry run for each wrapper against the commit to tag, and the rule for `before` and `range` items;
  - say that `check specs` stays red against `hull-ref-22` until each wrapper adopts `hull-ref-23` (D2), in place of "until `align-wrapper-specs` ends";
  - state the two new `wrapper-spec-alignment` rules where the document describes exceptions.

  Verify that the step meets the scenario "Procedure states the step", and that `git diff --check` passes.
- [x] 2.5 Sync all of this change's deltas into `openspec/specs/` through `openspec-sync-specs`, the two family deltas included.

  Verify that:
  - `openspec validate --specs` passes for all 43 specs;
  - each synced block equals its delta, and untouched blocks, their order and the Purposes not edited in 2.2 are unchanged, by a script that rebuilds the main specs;
  - the change still passes `openspec validate align-wrapper-specs --strict --no-interactive`.
- [x] 2.6 Run what `python3 -I tools/select-tests.py main` prints for the branch, and keep the output with its `map sha256` for the record. Run `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-wrapper-specs-reference`. Commit, and merge into `main`.

  Verify that:
  - every selected check and the privacy check pass;
  - the merge commit holds no edit of its own;
  - each wrapper's plan against the new `HEAD` lists, besides its earlier items, the requirements of this change's product deltas as `range` items, which shows that the plans see the synced texts.

## 3. `hull-opal`

- [x] 3.1 Step A. Create the six missing capabilities: `egress-traffic-log`, `persistent-state`, `project-egress-acl`, `provider-mode-guidance`, `toolchain-state` and `wrapper-help`.

  Verify that the plan lists no `missing-capability` item, and that `openspec validate --specs` passes in `hull-opal`.
- [x] 3.2 Step B.
  - Fix the copied reference literals, such as `HULL_CORE_` in `shared-launcher` "Shared variables stay outside product prefixes" and `hull-core` in `container-launcher` "Old option names have no special meaning".
  - Declare `runtime-image` "The runtime image starts Bash" `omitted`, and move "Runtime image entrypoint and home" to `rovo-dev-wrapper`.
  - Review every requirement of the survey's reference-only list, which `hull-opal` copied on 2026-12-14. One of them is `container-launcher` "Offline is the default runtime mode", against the `provider` setup default.

  Verify that the plan lists only the two `range` items of design D2, and no stale, unknown or unneeded exception.
- [x] 3.3 Step C for `rovo-dev-wrapper`.

  Verify with a scratch script that:
  - no own requirement has the title or normalized digest of a product requirement;
  - every product Purpose equals the reference's with `hull-opal`'s names;
  - the title search finds nothing.
- [x] 3.4 Step D.

  Verify that every D10 check passes, and that the record lists the plan counts (18 `before` items before), the created capabilities, each exception with its reason, the moved and deleted requirements, and any defect.

## 4. `hull-amber`

- [x] 4.1 Step A. Create the five missing capabilities: `egress-traffic-log`, `project-egress-acl`, `provider-mode-guidance`, `toolchain-state` and `wrapper-help`.

  Verify that the plan lists no `missing-capability` item, and that `openspec validate --specs` passes in `hull-amber`.
- [x] 4.2 Step B. Create `claude-wrapper` (D5) for the agent rules among the 19 extras, such as "Independent approvals", "Separate Claude authentication profiles" and "Pinned CLI matches the tested policy version". Delete the extras that a reference requirement supersedes, such as "First-user setup guidance".

  Verify that the plan lists only the two `range` items of design D2, and no stale, unknown or unneeded exception, and that `openspec validate --specs` passes with `claude-wrapper`.
- [x] 4.3 Step C for `claude-wrapper`.

  Verify the three checks of 3.3 for `hull-amber`.
- [x] 4.4 Step D.

  Verify that every D10 check passes, and that the record lists the plan counts (123 `before` items before) and the other contents of 3.4.

## 5. `hull-cobalt`

- [x] 5.1 Step A. Create the six missing capabilities: `egress-traffic-log`, `persistent-state`, `project-egress-acl`, `provider-mode-guidance`, `toolchain-state` and `wrapper-help`.

  Verify that the plan lists no `missing-capability` item, and that `openspec validate --specs` passes in `hull-cobalt`.
- [x] 5.2 Step B, for 91 different, 74 missing and 53 extra items.

  Verify that the plan lists only the two `range` items of design D2, and no stale, unknown or unneeded exception.
- [x] 5.3 Step C for `agent-authentication` and `container-session`. Among others, `container-session` restates `container-launcher` "Restricted launches require current local qualification".

  Verify the three checks of 3.3 for `hull-cobalt`.
- [x] 5.4 Step D.

  Verify that every D10 check passes, and that the record lists the plan counts (224 `before` items before) and the other contents of 3.4.

## 6. `hull-jade`

- [x] 6.1 Step A. Create the seven missing capabilities: `container-launcher`, `egress-traffic-log`, `persistent-state`, `project-egress-acl`, `provider-mode-guidance`, `toolchain-state` and `wrapper-help`. Each requirement that `hull-jade` states in `container-session` is judged against the reference text of `container-launcher`.

  Verify that the plan lists no `missing-capability` item, and that `openspec validate --specs` passes in `hull-jade`.
- [x] 6.2 Step B, for 100 different, 52 missing and 40 extra items.

  Verify that the plan lists only the two `range` items of design D2, and no stale, unknown or unneeded exception.
- [x] 6.3 Step C for `container-session`. Most of its 29 requirements restate `container-launcher`, for example "Optional session lifetime limit".

  Verify the three checks of 3.3 for `hull-jade`.
- [x] 6.4 Step D.

  Verify that every D10 check passes, and that the record lists the plan counts (199 `before` items before) and the other contents of 3.4.

## 7. `hull-quartz`

- [x] 7.1 Step A. Create the six missing capabilities: `egress-traffic-log`, `persistent-state`, `project-egress-acl`, `provider-mode-guidance`, `toolchain-state` and `wrapper-help`.

  Verify that the plan lists no `missing-capability` item, and that `openspec validate --specs` passes in `hull-quartz`.
- [x] 7.2 Step B, for 108 different, 80 missing and 49 extra items.

  Verify that the plan lists only the two `range` items of design D2, and no stale, unknown or unneeded exception.
- [x] 7.3 Step C for `container-session` (19 requirements).

  Verify the three checks of 3.3 for `hull-quartz`.
- [x] 7.4 Step D.

  Verify that every D10 check passes, and that the record lists the plan counts (243 `before` items before) and the other contents of 3.4.

## 8. `hull-slate`

- [x] 8.1 Step A. Create the six missing capabilities: `egress-traffic-log`, `persistent-state`, `project-egress-acl`, `provider-mode-guidance`, `toolchain-state` and `wrapper-help`.

  Verify that the plan lists no `missing-capability` item, and that `openspec validate --specs` passes in `hull-slate`.
- [x] 8.2 Step B, for 111 different, 79 missing and 48 extra items.

  Verify that the plan lists only the two `range` items of design D2, and no stale, unknown or unneeded exception.
- [x] 8.3 Step C for `container-session` (17 requirements).

  Verify the three checks of 3.3 for `hull-slate`.
- [x] 8.4 Step D.

  Verify that every D10 check passes, and that the record lists the plan counts (244 `before` items before) and the other contents of 3.4.

## 9. Acceptance, record and memory

- [x] 9.1 Create branch `align-wrapper-specs` in `hull-core` from `main` after the last wrapper merge. Run the six plans of design D2.

  Verify that each plan lists only the two `range` items of design D2, and keep their `requirement work:` lines for the record.
- [x] 9.2 Write the record "Change `align-wrapper-specs` (<date>)" in `docs/validation.md`. It holds:
  - the survey list;
  - the neutral texts and the Purpose edits;
  - a summary of each wrapper, with a link to its record;
  - the final plans;
  - the selector output of 2.6 and of this branch, with its `map sha256`;
  - the checks;
  - the state of `check specs` against `hull-ref-22`;
  - the defects found.

  Verify that the record names every exception file and every defect listed in the wrapper records, and that `git diff --check` passes.
- [x] 9.3 Update the shared memory. `status.md` gets the state of the specs. In `open-items.md`, under "Next reference tag":
  - step 2 is done;
  - the gate of design D8 runs again on the commit to tag;
  - `check specs` stays red until the adoptions;
  - the defects found are listed.

  Verify that the memory names no person other than "the user" or "the operator", and holds no email, credential, token or account detail.
- [x] 9.4 Run what `python3 -I tools/select-tests.py main` prints for the branch, and the privacy check of the branch. Commit, merge into `main`, and remove the scratch directory.

  Verify that:
  - every selected check passes;
  - the merge commit holds no edit of its own;
  - `git status` is clean in `hull-core` and in the six wrappers;
  - `.scratch/align-wrapper-specs/` is gone.

## 10. Fixes in `hull-core` (design D11)

- [x] 10.1 Create branch `align-wrapper-specs-fixes-reference` in `hull-core` from `main`, and commit this change's updated planning artifacts on it.

  Verify that `openspec validate align-wrapper-specs --strict --no-interactive` passes on the branch.
- [x] 10.2 Classify every requirement of the six wrappers' own capabilities with the restatement test of design D11: agent rule, restatement, split, or shared behavior that the reference lacks.
  - Each decision has its reason. A restatement or a split names the product requirement that applies.
  - Run the screening script of D11 first.
  - Every title or rule found in two or more wrappers' own capabilities gets a decision that names a product requirement, or the agent fact that makes it the agent's own.

  Write the list under the scratch directory. Verify with a script that:
  - every own requirement of the six wrappers has exactly one decision;
  - every product requirement that a decision names exists in the reference main specs, or in an ADDED block of 10.3;
  - every repeated title has a decision with its reason.
- [x] 10.3 Write in this change's deltas an ADDED block for each shared behavior that 10.2 finds. Each block is true for the reference, is implemented by its shared code, and stays at most 500 characters. Update the proposal's "Modified Capabilities" when a capability joins.

  Verify that:
  - `openspec validate align-wrapper-specs --strict --no-interactive` passes;
  - each text that design D11 or 10.3 changes is true for the reference, read against its own files:
    - the "Shell invocation" and "Guarded pipeline and terminal" scenarios, against `launcher/core.sh` and the guard bootstrap;
    - the renamed title, against `default_mode`;
    - each ADDED block, against the code that implements it.
- [x] 10.4 Search `hull-core` for the old `network-egress` runtime-mode title, outside `openspec/changes/archive/` and `docs/validation.md`, for example in `docs/launcher-contract.md`. Update each reference.

  Verify that the search finds the old title only in this change's `RENAMED` delta.
- [x] 10.5 In `tools/legacy-names.py`, narrow the old-option citation to `` an operator runs `hull- ``. Add the test case of D11 to `tests/test_legacy_names.py`.

  Verify that `test_legacy_names` passes, and that `python3 -I tools/legacy-names.py` passes in `hull-core` and on each of the six wrappers.
- [x] 10.6 Sync this change's deltas into `openspec/specs/` through `openspec-sync-specs`.

  Verify that:
  - `openspec validate --specs` passes for all 43 specs;
  - each synced block equals its delta, and untouched blocks and their order are unchanged, by a script that rebuilds the main specs;
  - an archive of the change in a disposable clone under the scratch directory reports the specs already in sync.
- [x] 10.7 Run what `python3 -I tools/select-tests.py main` prints for the branch, and what `python3 -I tools/select-tests.py 6b5eb05 90397ea` prints for commit `90397ea`, its manual Python 3.9 compile included. Keep both outputs with their `map sha256` for the record. Run `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-wrapper-specs-fixes-reference`. Commit, and merge into `main`.

  Verify that:
  - every selected check and the privacy check pass;
  - the merge commit holds no edit of its own;
  - besides the two `range` items of D2, each wrapper's plan against the new `HEAD` lists this group's changed texts as `range` items.

## 11. Wrapper fixes (design D11)

Each task works in its wrapper on branch `align-wrapper-specs-fixes`, created from the wrapper's `main`. It does the following:
- Take the reference texts of group 10: "Transparent invocation and terminal handling", the renamed "Runtime modes with a profile default", and each requirement that 10.3 added.
- Apply the decisions of 10.2 to the wrapper's own capabilities, and delete a capability left empty.
- Where no own requirement states the image's entrypoint and home, add one, from the `Containerfile` and the profile. Name that requirement in the reason of the wrapper's `runtime-image` "The runtime image starts Bash" entry.
- Replace the old `network-egress` runtime-mode title in each exception reason, and anywhere else outside `openspec/changes/archive/` and `docs/validation.md`.
- Run the D10 checks, and write the subsection "Fixes after verification (<date>)" of the wrapper's record (D11).
- Commit, merge locally into the wrapper's `main`, and mark the task in a `hull-core` commit on `main`.

Each task verifies that:
- the plan lists only the two `range` items of design D2, and no stale, unknown or unneeded exception;
- a scratch script finds none of the requirements that 10.2 classed as restatements, and each split leaves only the agent's part;
- an own requirement states the `ENTRYPOINT` of the wrapper's `Containerfile`;
- every D10 check passes.

- [x] 11.1 `hull-opal`: `rovo-dev-wrapper`, for example "Shared isolation boundary" and "Static rendered management help".
- [x] 11.2 `hull-amber`: the reference texts, and a `claude-wrapper` requirement for the `claude` entrypoint and home, which the corrected exception reason names.
- [x] 11.3 `hull-cobalt`: `container-session` and `agent-authentication`, for example "First-user setup guidance" and "Session name and init process".
- [x] 11.4 `hull-jade`: `container-session`, for example "Session name and init process", "Reserve session names atomically" and "Preserve session exit status", and a requirement for the `codex` entrypoint and home.
- [x] 11.5 `hull-quartz`: `container-session`, for example "Name collisions are confirmed by ownership" and "Interrupted creation is recovered by ownership label".
- [x] 11.6 `hull-slate`: `container-session`, for example "Explicit network mode admission", "Read-only engine queries are bounded", and "Provider credentials follow the selected provider", whose move reason in the first record names Pi.

## 12. Acceptance, record and memory of the fixes

- [x] 12.1 Create branch `align-wrapper-specs-fixes` in `hull-core` from `main` after the last wrapper merge of group 11. Run the six plans of design D2.

  Verify that each plan lists only the two `range` items of D2, and keep their `requirement work:` lines for the record.
- [x] 12.2 Write the subsection "Fixes after verification (<date>)" of the record "Change `align-wrapper-specs` (2026-12-23)" in `docs/validation.md` (design D11). It holds:
  - the findings and the decision list of 10.2;
  - the reference texts;
  - the tool fix, with both selector outputs of 10.7 and the departure of `90397ea` from D9;
  - a summary of each wrapper, with a link to its subsection;
  - the final plans;
  - the selector output of this branch, with its `map sha256`;
  - the checks.

  Verify that:
  - the subsection names every own requirement removed, split or added, every exception reason edited, and every wrapper subsection;
  - `git diff --check` passes.
- [x] 12.3 Update the shared memory. `status.md` states that the fixes merged. In `open-items.md`, step 2 of "Next reference tag" names the fixes and their record.

  Verify that the memory names no person other than "the user" or "the operator", and holds no email, credential, token or account detail.
- [x] 12.4 Run what `python3 -I tools/select-tests.py main` prints for the branch, and the privacy check of the branch. Commit, merge into `main`, and remove the scratch directory.

  Verify that:
  - every selected check passes;
  - the merge commit holds no edit of its own;
  - `git status` is clean in `hull-core` and in the six wrappers;
  - `.scratch/align-wrapper-specs/` is gone.

## 13. Warning fixes in `hull-core` (design D12)

- [x] 13.1 Create branch `align-wrapper-specs-warnings-reference` in `hull-core` from `main`, and commit this change's updated planning artifacts on it.

  Verify that `openspec validate align-wrapper-specs --strict --no-interactive` passes on the branch.
- [ ] 13.2 Run the image check of design D12 on the seven `Containerfile`s, and keep its output under the scratch directory. A mismatch that D12 does not name gets a text or an exception, decided as in D4.

  Verify that the output names, for each repository, every `runtime-image` product requirement that names an image fact, with its result, and that every mismatch has its decision.
- [ ] 13.3 Write the texts of D12 in this change's deltas:
  - in `runtime-image`, the MODIFIED "The runtime image starts Bash", the ADDED "The runtime image home and working directory" and "The runtime image provides the common toolset", and the REMOVED "The runtime image sets the default editor" with its reason and migration;
  - in `container-launcher`, the ADDED "Session containers carry one ownership label".

  Verify that:
  - `openspec validate align-wrapper-specs --strict --no-interactive` passes, and each requirement body is at most 500 characters;
  - each new or changed text is true for the reference, read against its `Containerfile` and, for the label, against `launcher/core.sh` at session creation and in `recover_container`;
  - the image check finds each new or changed `runtime-image` text true for all seven images.
- [ ] 13.4 Search `hull-core` for "The runtime image sets the default editor" and "The runtime image starts Bash", outside `openspec/changes/archive/` and `docs/validation.md`. Update each reference whose meaning changed.

  Verify that the search finds the removed title only in this change's `REMOVED` delta and in `docs/validation.md`.
- [ ] 13.5 In the case `test_container_launcher_citation_matches_wrapper_scenario_and_reports_another_line` of `tests/test_legacy_names.py`, name the old option in backticks on the line that the case expects reported.

  Verify that:
  - `test_legacy_names` passes on the branch;
  - in a disposable clone under the scratch directory, the case fails with the `tools/legacy-names.py` of `90397ea`;
  - `python3 -I tools/legacy-names.py` passes in `hull-core` and on each of the six wrappers.
- [ ] 13.6 Sync this change's deltas into `openspec/specs/` through `openspec-sync-specs`.

  Verify that:
  - `openspec validate --specs` passes for all 43 specs;
  - each synced block equals its delta, the removed requirement is gone, and untouched blocks and their order are unchanged, by a script that rebuilds the main specs;
  - an archive of the change in a disposable clone under the scratch directory reports the specs already in sync, with the removed requirement treated as already removed.
- [ ] 13.7 Run what `python3 -I tools/select-tests.py main` prints for the branch, and keep its output with its `map sha256` for the record. Run `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-wrapper-specs-warnings-reference`. Commit, and merge into `main`.

  Verify that:
  - every selected check and the privacy check pass;
  - the merge commit holds no edit of its own;
  - besides the two `range` items of D2, each wrapper's plan against the new `HEAD` lists only this group's texts and the stale `runtime-image` exception they cause.

## 14. Wrapper warning fixes (design D12)

Each task works in its wrapper on branch `align-wrapper-specs-warnings`, created from the wrapper's `main`. It does the following:
- Take the reference texts of group 13: add the two `runtime-image` requirements and the `container-launcher` one, and delete "The runtime image sets the default editor".
- Rename "Runtime image entrypoint and home" to "Runtime image entrypoint", and limit it as D12 states.
- Give the `runtime-image` "The runtime image starts Bash" entry the new digest and a reason that names "Runtime image entrypoint".
- Apply the revised decisions of D12, each with its reason and the product requirement that applies.
- Run the D10 checks, and write the subsection "Warning fixes after verification (<date>)" of the wrapper's record (D12).
- Commit, merge locally into the wrapper's `main`, and mark the task in a `hull-core` commit on `main`.

Each task verifies that:
- the plan lists only the two `range` items of design D2, and no stale, unknown or unneeded exception;
- the image check finds each `runtime-image` product requirement and the own entrypoint requirement true for the wrapper's `Containerfile`, or declared;
- a scratch script finds none of the removed sentences and requirements;
- every D10 check passes.

- [ ] 14.1 `hull-opal`: "Private Rovo Dev state", and "Runtime image entrypoint" with `acli` and `HULL_OPAL_CONFIG_DIR`.
- [ ] 14.2 `hull-amber`: "Runtime image entrypoint" with `claude` and `CLAUDE_CONFIG_DIR`.
- [ ] 14.3 `hull-cobalt`: "Complete documented toolset", and "Runtime image entrypoint" with `/usr/local/bin/hull-cobalt-entrypoint` only.
- [ ] 14.4 `hull-jade`: "Runtime image entrypoint" with `codex` and `CODEX_HOME`, and the `omitted` entry for `runtime-image` "A terminal editor is available in the runtime image", whose reason states that the image does not install `nano`.
- [ ] 14.5 `hull-quartz`: "Image with the common toolset", and "Runtime image entrypoint" with `pi` only.
- [ ] 14.6 `hull-slate`: "Generic image with the common toolset", the removal of "Common label namespace", and "Runtime image entrypoint" with `opencode` only.

## 15. Acceptance, record and memory of the warning fixes

- [ ] 15.1 Create branch `align-wrapper-specs-warnings` in `hull-core` from `main` after the last wrapper merge of group 14. Run the six plans of design D2.

  Verify that each plan lists only the two `range` items of D2, and keep their `requirement work:` lines for the record.
- [ ] 15.2 Write the subsection "Warning fixes after verification (<date>)" of the record "Change `align-wrapper-specs` (2026-12-23)" in `docs/validation.md` (design D12). It holds:
  - the findings and the image check output of 13.2;
  - the reference texts;
  - the revised decisions, each naming the entry of the 10.2 list it supersedes;
  - the test fix, with its run on `90397ea`;
  - a summary of each wrapper, with a link to its subsection;
  - the final plans;
  - the selector outputs of 13.7 and of this branch, with their `map sha256`;
  - the checks.

  In the record's "Follow-up after closure", list the Windows PowerShell 5.1 run as pending.

  Verify that:
  - the subsection names every requirement added, removed, renamed or split, every exception edited or added, and every wrapper subsection;
  - `git diff --check` passes.
- [ ] 15.3 Update the shared memory:
  - `status.md` states that the warning fixes merged;
  - in `open-items.md`, step 2 of "Next reference tag" names them and their record;
  - a new open item records that `hull-jade`'s image does not install `nano`, with its exception and the maintenance change that fixes it.

  Verify that the memory names no person other than "the user" or "the operator", and holds no email, credential, token or account detail.
- [ ] 15.4 Run what `python3 -I tools/select-tests.py main` prints for the branch, and the privacy check of the branch. Commit, merge into `main`, and remove the scratch directory.

  Verify that:
  - every selected check passes;
  - the merge commit holds no edit of its own;
  - `git status` is clean in `hull-core` and in the six wrappers;
  - `.scratch/align-wrapper-specs/` is gone.

## Follow-up after closure

- On a Windows host, run `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>` from `hull-core` on Windows PowerShell 5.1, for the renamed test labels of `tests/windows/shim_tests.ps1`, as the selector output of task 2.6 lists. Record the result in `docs/validation.md`.

## Workflow follow-up

- Archive this change when the user asks. Its deltas are already synced (2.5, 10.6 and 13.6), so the archive finds them synced.
- `share-runtime-cases`, then the gate of design D8 on the commit to tag, then `hull-ref-23` and the six adoptions. Each adoption's `--apply` writes the manifest.
- Push `hull-core` and the six wrappers when the user asks.
