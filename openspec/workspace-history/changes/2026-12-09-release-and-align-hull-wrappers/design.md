# Design

## Context

The audit found 103 shared files at `hull-ref-12` (`48fa126`) and verified their contents in all six wrappers. At the inspected `hull-core/main` (`8a07874`), the shared inventory had grown to 121 files, with 18 additions and 31 modifications. The release candidate will also include the reference fixes in this plan, so its final manifest is measured from the candidate itself.

The dry run against `8a07874` fails in `tools/propagate.py::shared_set` at `ast.literal_eval`. `tests/test_alignment.py` now expands the help fixture paths with a starred comprehension. A diagnostic pass that supplied the expanded inventory in memory produced an adoption plan for each wrapper. The supported dry run must reproduce that result directly.

## Goals / Non-Goals

**Goals**

- Roll out one qualified reference candidate and preserve exact copies across the six wrappers.
- Keep wrapper-local behavior, release history and existing operator-owned data intact during adoption.
- Preserve the distinction between local release completion and subsequent host validation.

**Non-Goals**

- Scope Git changes to local branches, commits and the annotated reference tag. Product versions and GitHub artifact releases are independent work.
- Keep the base image digest and the agent packages pinned at their current values. The dependency migration concerns OpenSpec packaging and state.

## Decisions

### Make the shared inventory readable from Git objects

Keep `SHARED_TESTS` literal in `hull-core/tests/test_alignment.py`, with each fixture path enumerated. The reader can then inspect both the current release and the previous tag using its existing literal parser. Verify the real inventory with the reference's propagation checks, including all twelve help fixture paths, and dry-run the candidate against the actual six repositories. Supporting arbitrary expressions in tagged files would widen the reader's input and add complexity to a static inventory.

### Include Opal before the candidate is frozen

Extend the reference's family inventory, current propagation documentation and parity table. Add `.rovodev`, `.config/acli`, `.local/share/acli` and the optional `.agents` destination to `setup/family-paths.json` using the categories in Opal's profile and launcher. Teach the family alignment check to report a present Hull sibling with a valid profile missing from the reserved-path table. Add a reference check that exercises that case and one that detects an Opal path conflict through the toolchain recipe check from another wrapper. Merely adding the parity row would leave cross-wrapper toolchain conflict detection incomplete.

The reference parity row for Opal can cite the verified `hull-ref-12` copy before the release. Opal gains `docs/network-contract.md` and `docs/setup.md` on adoption, grounded in the shared contracts and its own profile. Preserve its pinned ACLI installation, empty image home, private account and plugin state, read-only opt-in skill mount, exact provider policy and Rovo Dev arguments. Its checked-in `help/` files already anticipate commands absent from its current launcher, so regenerate them after adopting the launcher and moving its `agent_help` text. Continue using the Rovo Dev guides for harness-specific detail.

### Prepare, validate and tag a single reference commit

Use the workspace change to track the sequence and the owning repository changes to maintain local OpenSpec requirements. In `hull-core`, update the existing `reference-propagation` contract and the reserved-path checks before release. Validate with `tools/select-tests.py --tag hull-ref-12` and record the map digest, available results and unavailable modes. Keep `hull-ref-13` as the working name since the inspected clone ends at 12. Recheck local refs and the remote when reachable. Earlier remote checks lacked SSH and the HTTPS proxy returned 502. Record the evidence available at release time and avoid replacing any tag.

Include the validation entry and current reference parity cell in the release commit. Test propagation in dry-run mode against that commit by SHA for all six clean targets, then create the annotated tag on that same commit on `main`. Repeat the dry runs with the tag so the displayed adoption branch, pin and rendered output use the final name. Treat the tag as immutable. Post-adoption parity synchronization can update reference documentation on `main` while keeping the tagged shared inventory intact.

### Migrate wrapper-owned files in each adoption

Use `tools/propagate.py --apply` on a clean target to create its adoption branch and copy shared code. Apply the wrapper-owned changes and OpenSpec deltas on that branch. Existing wrapper capabilities keep their own spec paths, and Opal starts from `rovo-dev-wrapper`. Carry the release's ACL, traffic log, help, state and ephemeral home behavior into each wrapper's durable specs where applicable.

- Move the agent help hook text into `agent/help.txt`, regenerate the guides and `help/`, and check the installed copies serve the same output through Linux, macOS and Windows entry points.
- Remove the bundled OpenSpec install and the build-only inputs used solely by that step. Keep agent-specific npm steps and ACLI packaging. Update runtime, image-smoke and image-pin assertions for the new image and document the existing schema 3 kit. Use its normal registration and state paths. Verify with a disposable library or supported test fixture, and use the documented maintenance flow for rebuilds and qualification.
- Adopt Amber first and remove `.config/openspec` from both of its wrapper-owned declarations in the same adoption. Keep the one known difference eligible only while the sibling manifest still pins the old reference. Adjust the current stale-exception check and document the transition before tagging so the test passes with the legacy pairing and enforces the new mapping as soon as Amber adopts. This lets the shared test keep its tagged bytes throughout the rollout.
- Apply the runner migration described in `hull-core/docs/propagation.md` where the wrapper still needs it. Keep wrapper-owned setup, runtime and provider cases. Review installation fixture inputs, run-scoped resource names and native-volume `TMPDIR` handling when the selected modes exercise them.

## Risks / Trade-offs

- **Mixed recipe consumers** → Old launchers reject schema 3 recipes and may reject restoring a shared snapshot directory that contains one. Record the mixed-version constraint and use an adopted launcher for any required restore while the rollout is in progress. Keep existing host state and instruct operators to migrate Amber's OpenSpec data through the documented toolchain state layout.
- **Candidate drift** → Verify the exact tagged commit and base every wrapper on its own verified old manifest. Resolve shared failures in `hull-core` and use a successor tag if a release has already been tagged. Pause the affected adoption on a local failure and preserve the branch for diagnosis.
- **Runner or host limits** → Record session checks with command, outcome and map digest. Carry forward host-only checks as pending with their reason. Qualification and authenticated Rovo Dev use separate operator evidence where required.

## Migration Plan

1. Prepare and validate the reference candidate, then create its annotated tag once all six pre-tag dry runs pass.
2. Adopt Amber, then Cobalt, Jade, Opal, Quartz and Slate. Verify each branch, record its evidence, reconcile its local specs and merge its adoption into `main`.
3. Synchronize the seven-row parity table across all repositories. Confirm manifests, shared tree hashes, base pins and links against the adopted tag. Check the reference's family test again once Amber has crossed the migration boundary.
4. Record host follow-up separately. For any partial rollout, the last verified tag and validation record identify each wrapper's state. A rollback is a coordinated adoption of a known-good reference with the matching image and documented toolchain compatibility, keeping prepared snapshots and state directories intact.
