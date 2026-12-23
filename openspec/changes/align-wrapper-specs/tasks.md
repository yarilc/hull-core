# Tasks

Session scratch goes under `.scratch/align-wrapper-specs/` in the workspace root, with one directory and one log per subagent or run. Checks may run in parallel subagents on a cheaper, faster model, each with a prepared script, and every report is checked against its log.

Checkboxes are marked in branch commits. A wrapper group's checkboxes are marked in one `hull-core` commit on `main` after that wrapper merges (design D9). A merge commit holds no edit of its own. Nothing is pushed.

Groups 1 and 2 run first. The wrapper groups 3 to 8 are independent once group 2 has merged, and `hull-opal` goes first. A wrapper group that finds another reference text false only because of its wording stops, and the rewrite goes through group 2's steps on a new `hull-core` branch (design D3, "Late finding").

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

- [ ] 8.1 Step A. Create the six missing capabilities: `egress-traffic-log`, `persistent-state`, `project-egress-acl`, `provider-mode-guidance`, `toolchain-state` and `wrapper-help`.

  Verify that the plan lists no `missing-capability` item, and that `openspec validate --specs` passes in `hull-slate`.
- [ ] 8.2 Step B, for 111 different, 79 missing and 48 extra items.

  Verify that the plan lists only the two `range` items of design D2, and no stale, unknown or unneeded exception.
- [ ] 8.3 Step C for `container-session` (17 requirements).

  Verify the three checks of 3.3 for `hull-slate`.
- [ ] 8.4 Step D.

  Verify that every D10 check passes, and that the record lists the plan counts (244 `before` items before) and the other contents of 3.4.

## 9. Acceptance, record and memory

- [ ] 9.1 Create branch `align-wrapper-specs` in `hull-core` from `main` after the last wrapper merge. Run the six plans of design D2.

  Verify that each plan lists only the two `range` items of design D2, and keep their `requirement work:` lines for the record.
- [ ] 9.2 Write the record "Change `align-wrapper-specs` (<date>)" in `docs/validation.md`. It holds:
  - the survey list;
  - the neutral texts and the Purpose edits;
  - a summary of each wrapper, with a link to its record;
  - the final plans;
  - the selector output of 2.6 and of this branch, with its `map sha256`;
  - the checks;
  - the state of `check specs` against `hull-ref-22`;
  - the defects found.

  Verify that the record names every exception file and every defect listed in the wrapper records, and that `git diff --check` passes.
- [ ] 9.3 Update the shared memory. `status.md` gets the state of the specs. In `open-items.md`, under "Next reference tag":
  - step 2 is done;
  - the gate of design D8 runs again on the commit to tag;
  - `check specs` stays red until the adoptions;
  - the defects found are listed.

  Verify that the memory names no person other than "the user" or "the operator", and holds no email, credential, token or account detail.
- [ ] 9.4 Run what `python3 -I tools/select-tests.py main` prints for the branch, and the privacy check of the branch. Commit, merge into `main`, and remove the scratch directory.

  Verify that:
  - every selected check passes;
  - the merge commit holds no edit of its own;
  - `git status` is clean in `hull-core` and in the six wrappers;
  - `.scratch/align-wrapper-specs/` is gone.

## Follow-up after closure

None. The change edits only specs and documents, so it needs no run on another host.

## Workflow follow-up

- Archive this change when the user asks. Its deltas are already synced (2.5), so the archive finds them synced.
- `share-runtime-cases`, then the gate of design D8 on the commit to tag, then `hull-ref-23` and the six adoptions. Each adoption's `--apply` writes the manifest.
- Push `hull-core` and the six wrappers when the user asks.
