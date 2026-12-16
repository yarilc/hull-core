# Tasks

## 1. Prepare the reference release candidate

- [x] 1.1 Record the `hull-core` candidate and each wrapper's clean `main`, verified old tag, commit and manifest. Check local tag occupancy and query the remote when available. Resolve the release name from those refs and record any remote access limitation. Verify the starting tag and commit against `tests/test_reference_copy.py` in all six wrappers.
- [x] 1.2 In `hull-core`, make `SHARED_TESTS` literal, keeping all twelve help fixture paths. Add a regression check using the real shared inventory and run it with `tests/test_propagate.py` and the selected alignment checks. Verify the old tag still parses with the same reader.
- [x] 1.3 Add Opal's profile and mount paths to `setup/family-paths.json`. Update `reference-propagation`, reference adoption guidance, the current family inventory and the parity table to cover all six wrappers. Make the alignment check detect an unlisted sibling, and scope the Amber exception to its legacy pin. Verify the table against actual sibling profiles and test the missing-sibling, cross-wrapper Opal path conflict, legacy Amber and adopted Amber cases.
- [x] 1.4 Run the full modes selected by `python3 -I tools/select-tests.py --tag hull-ref-12` that the reference working session supports. Run independent checks in parallel with faster agents, check their logs and rerun shared-engine interference failures in isolation. Record the selector map digest, result of every selected command and the reason for unavailable checks in `hull-core/docs/validation.md`. Resolve change-caused failures before tagging and strictly validate the reference OpenSpec change.
- [x] 1.5 Close the reference preparation change and commit the release record and reference parity cell on `hull-core/main`. Dry-run `python3 -I tools/propagate.py ../<wrapper> hull-ref-12 <candidate-sha>` against all six clean wrappers. Verify that every plan covers the complete shared inventory and that the dry runs leave the targets clean. Create the annotated `hull-ref-N` tag on that exact commit, verify its object type and peeled commit, then repeat all six dry runs with the tag and review the rendered-output and migration lists.

## 2. Adopt Amber and verify the OpenSpec migration

- [x] 2.1 Apply the tagged plan to Amber with `tools/propagate.py --apply`. Move its agent help text to `agent/help.txt`, remove bundled OpenSpec and both `.config/openspec` declarations, update its image tests and runner, and reconcile its local specs and guides. Verify tag byte identity, generated help, image pins, wrapper behavior and an offline schema 3 recipe check against Amber's new mapping.
- [x] 2.2 Run Amber's printed adoption checklist and the supported maintenance rebuild, image smoke and qualification checks using disposable test state. Record command-level results, the reference evidence and host follow-up in Amber's validation record. Strictly validate its adoption change, commit and merge it into `main`, then rerun the core family alignment check with Amber at its new pin.

## 3. Adopt the remaining wrappers

For each target, use the reviewed tagged plan and `--apply`, reconcile its local OpenSpec requirements, regenerate docs and help, remove the bundled OpenSpec install, and apply the relevant runner and image-test migrations from the design. Run its printed adoption checklist and supported maintenance image and qualification checks. Record the reference evidence, the checklist map digest, individual results and remaining follow-up. Strictly validate the local adoption change, then commit and merge the verified branch into `main`.

- [x] 3.1 Adopt Cobalt. Verify the reference copy, the rendered help and docs, schema 3 recipe acceptance, and the Antigravity authentication and wrapper checks selected by the adoption.
- [x] 3.2 Adopt Jade. Verify the reference copy, the rendered help and docs, schema 3 recipe acceptance, and the Codex profile and wrapper checks selected by the adoption.
- [x] 3.3 Adopt Opal. Add its network contract with a Rovo Dev parity row and its setup reference. Verify every README contract link resolves, the rendered management help matches the launcher, and the reference copy and schema 3 recipe checks pass. Run the wrapper's credential-free ACLI image, shared-state, skills opt-in, command dispatch and exact provider-policy checks.
- [x] 3.4 Adopt Quartz. Verify the reference copy, the rendered help and docs, schema 3 recipe acceptance, and the Pi profile and wrapper checks selected by the adoption.
- [x] 3.5 Adopt Slate. Verify the reference copy, the rendered help and docs, schema 3 recipe acceptance, and the OpenCode profile and wrapper checks selected by the adoption.

## 4. Verify family-wide alignment

- [x] 4.1 Synchronize the seven-row network-contract parity table across the reference and the six wrappers. Verify the table text matches in all seven repositories, every adoption cell names the final tag and historical enforcement evidence keeps its original tag and result.
- [x] 4.2 Compare all six manifests against the release's shared inventory and peeled commit, run reference-copy checks in every wrapper, and confirm the seven base digests match. Verify the adopted image recipes omit bundled OpenSpec, the guides point to the schema 3 kit, and the already-rendered fixture files remain byte-identical to the tag. Run `git diff --check` and confirm each repository ends on clean `main` with the recorded adoption and parity commits.
- [x] 4.3 Reconcile the workspace deltas with the final seven-project inventory and run `openspec validate release-and-align-hull-wrappers --strict`. Record the resolved tag and commit and the remaining host checks in the change and reference validation record.

## Follow-up after closure

- Run the reference release modes from `tools/select-tests.py --full` on WSL and native Linux, then record results in the reference release entry.
- Run `bash tools/adoption-run.sh ../<wrapper> hull-ref-12 <release-tag>` on a supported host for each wrapper and log the manual Windows and Apple Silicon checks. Perform Opal's real-account verification only with separate operator authorization.
- Publishing local branches and the annotated tag is an operator follow-up under the reference propagation procedure.
