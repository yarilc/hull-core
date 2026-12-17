# Tasks

## 1. Git identity policy

- [x] 1.1 Add `.github/scripts/privacy.py` in `hull-core` with the D2 boundaries and redacted diagnostics. Verify with `git merge-base --is-ancestor` that exactly one listed commit matches each of the 17 tips. Record counts only and keep every pre-existing ref intact.
- [x] 1.2 Implement `identity` and the Git object checks for `check --ref`. Add synthetic repositories in `tests/test_privacy.py` covering both noreply forms, the service role, malformed and lookalike domains, explicit overrides, independent author and committer failures, merge parents, mailmaps and nested annotated tags. Assert correct exit codes and absence of sentinel values on both streams.
- [x] 1.3 Cover boundaries using synthetic history. Verify a pre-existing private identity passes below the cutoff, a new one fails, missing or ambiguous ancestry and shallow history fail safely, and no check contacts a remote or changes refs.
- [x] 1.4 Document the policy, local configuration, residual historical exposure and recovery in `docs/propagation.md`. Map checker changes and the new tests in `tools/test-areas.json`. Verify `python3 -I tools/select-tests.py` selects the privacy cases for both product and kit policy changes.

## 2. Documentation check and local hooks

- [x] 2.1 Implement D4 for staged blobs, candidate trees and additions in intermediate commits. Add cases for partial staging, merges, renames, a disclosure removed later, removal of old findings, fenced logs, encoded links, templates, smoke records and archived plans. Assert each unsafe case fails without reproducing the value.
- [x] 2.2 Cover Unix, Windows, WSL and volume paths alongside package names, Git remotes, public attribution and synthetic profiles. Verify scoped exceptions allow only the intended match and unreadable input or a sensitive filename produces safe diagnostics.
- [x] 2.3 Implement local hook installation, status, removal and the three entry points in D3. Exercise real commits, automatic merges and pushes to disposable local bare repositories. Verify hook conflicts leave files untouched, edited hooks survive removal and a rejected multi-ref push changes no destination ref.
- [x] 2.4 Document explicit per-clone activation, update, conflict handling and manual branch and tag checks in the maintainer guide and the shared `AGENTS.md` block. Verify the documented commands in a disposable clone, including an alternate worktree. Leave the operator's Git configuration untouched.

## 3. Sanitize the current family trees

- [x] 3.1 Inventory all 17 tracked trees with the checker and review the documentation for contextual identifiers. Keep any working list under `.scratch/protect-git-and-documentation-privacy/`. Verify coverage of every repository and record only counts, categories and safe locations.
- [x] 3.2 Replace profile paths and workstation roots in current validation records, guides, templates, help, memory and OpenSpec material. Review archived documents in place, including the third-party contacts in the `hull-slate` dependency review and the Windows transcript in `openspec-toolchain/docs/validation.md`. Verify preserved dates, commands, technical outcomes, public attribution and links. Regenerate affected outputs with the existing renderer and verify its `--check` result.
- [x] 3.3 Replace just the identifying profile in the current `workspace-mounts` scenario and reference launcher fixture with the delta's synthetic profile. Verify the sanitized requirement matches the delta exactly. Make the same editorial substitution in each wrapper's own spec and archived examples. Verify refusal still precedes engine calls and state creation, and the neighboring accepted cases are unchanged. Apply shared test copies only through reference propagation.
- [x] 3.4 Run `python3 -I tools/parity.py sync` from the reference after checking for unrelated drift. Verify `python3 -I tools/parity.py check block section`, review the synchronized diff and commit repository-owned edits locally so each propagation target is clean.

## 4. Product and kit publication

- [x] 4.1 Add the identical checker to `toolchain-kit/.github/scripts/`. Add a reference-only equality check and integrate both CI templates before diagnostics that could disclose data. Exercise PR, main and release ref selection, including a tag pointing at the wrong commit. Verify standalone operation, full checkout, existing permission limits and a blocked release on failure.
- [x] 4.2 Check the actual staged tar and ZIP members, rendered documentation and final notes in both packagers. Keep smoke output private. Extend product packaging tests with a bad member in only one format, generated pin text, a forbidden manifest entry and clean Git-free builds. Verify unsafe outputs never reach publication and valid archives remain deterministic.
- [x] 4.3 Enforce the kit exclusions ahead of explicit includes while preserving build-reference checks. Update `tests/test_kit_packaging.py` expectations for member lists and commit-pinned validation links. Verify name and directory overrides, invalid anchors, forbidden dependencies, permitted build helpers and byte-identical repeat builds.
- [x] 4.4 Extend `openspec-toolchain/tests/test_release_payload.py` to check both formats. Verify required bundle inputs and recipes remain present while repository-only records are absent. Update the maintainer packaging guidance and verify its examples agree with both packagers.

## 5. Reference verification and kit rollout

- [x] 5.1 Run `python3 -I tools/select-tests.py main HEAD --checklist` on the committed reference branch and run what it prints. Use separate prepared scripts, scratch directories and logs for independent parallel checks on faster subagents. Review every log and rerun any collision alone. Record the selection, map digest, results, shared engines and unavailable checks with reasons in `docs/validation.md`. Fix all change-caused failures.
- [x] 5.2 Run `python3 -I .github/scripts/privacy.py check --ref HEAD` on the actual committed reference candidate, including its validation record. Run the product packaging dry-run and verify the sanitized example, both archive formats, checksums, extracted self-check and redacted notes check. Confirm the prospective synced specs also pass in a disposable checkout.
- [x] 5.3 Create the next local annotated `kit-ref-N` on the verified commit from 5.2. Verify its tagger and tree with `check --ref refs/tags/<tag>`. For each of the ten clean kit branches review `python3 -I tools/propagate_kit.py <kit> <tag>` before `--apply`. Commit copied files and pins together. Verify each manifest against the same tag and peeled commit.
- [x] 5.4 In each kit run the tests listed by `python3 -I -B .github/scripts/package_kit.py --unit-tests`, the privacy check on its tip and the kit CI packaging dry-run twice with one timestamp. Verify matching checksums, both formats, required helpers and safe notes. Record sanitized results per kit and distinguish pre-existing environment failures.

## 6. Wrapper readiness and integration

- [x] 6.1 Run `python3 -I tools/select-tests.py --tag <previous-hull-ref>` and execute its selections in full. Rehearse propagation from candidate tags in disposable checkouts of all six wrappers, starting with `python3 -I tools/propagate.py <wrapper> <old> <candidate>` in dry-run mode. Resolve every unexpected omission, stale copy or migration warning before the real reference tag.
- [x] 6.2 In those checkouts rehearse application and execute the generated adoption checklists. Verify the candidate privacy check and CI packaging dry-run on each resulting commit, both archives, links and checksums. Confirm that synchronized specs and the shared fixture use the same synthetic profile. Record the candidate commits and clearly mark rehearsal results.
- [x] 6.3 Review the final family evidence in `docs/validation.md`. Verify all 17 candidate trees are accounted for, existing release tags still resolve to their original objects, all pending host work is listed, and `git diff --check` is clean. Remove only the reviewed session scratch directory and verify it is gone.

## Workflow follow-up

- After review and explicit archive authorization, sync the four deltas and archive the reference change. Check the real reference tree again, merge locally and create the next annotated `hull-ref-N` under the normal reference release procedure.
- Carry the verified reference into all six wrappers through the coordinated adoption workflow. Dry-run before applying, preserve wrapper-specific spec text, verify the recorded tag, manifests, parity and checklists, and repeat the privacy and archive checks on the actual adopted commits. Rehearsal alone does not establish adoption.
- Verify every final branch and new annotated tag with `check --ref` before any separately authorized push. Leave all older commits, tags, releases, checksums and attestations intact.

## Follow-up after closure

- On each pushing host, explicitly enable the reviewed hooks or integrate the manual checks with existing hooks. Verify status and local refusal with synthetic data.
- After an authorized push, record hosted CI results and the normal WSL and native Linux release and adoption follow-ups. Repeat checks unavailable in the session.
- At the next separately authorized product and kit releases, verify the published archives, release notes, checksums and attestations using the established procedure.
