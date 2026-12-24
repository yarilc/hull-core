# Proposal

## Why

`check-wrapper-spec-alignment` gave the family a check of the wrappers' product specs. Its first run found that no wrapper passes. On 2026-12-23, with `hull-core` at `a3d68cd`, each wrapper's dry-run plan to the reference's `main` listed this requirement work:

| Wrapper | Different | Missing | Extra in a product capability | Missing capability | `range` items |
| --- | --- | --- | --- | --- | --- |
| `hull-amber` | 65 | 34 | 19 | 5 | 2 |
| `hull-cobalt` | 91 | 74 | 53 | 6 | 2 |
| `hull-jade` | 100 | 52 | 40 | 7 | 2 |
| `hull-opal` | 10 | 1 | 1 | 6 | 2 |
| `hull-quartz` | 108 | 80 | 49 | 6 | 2 |
| `hull-slate` | 111 | 79 | 48 | 6 | 2 |

Every item except the `range` ones is marked `before`, so it is older than the range. The `range` items are the two `session-container-engine` requirements of `align-nested-task-limit`. The missing capabilities are `egress-traffic-log`, `project-egress-acl`, `provider-mode-guidance`, `toolchain-state` and `wrapper-help` in every wrapper, `persistent-state` in every wrapper but `hull-amber`, and `container-launcher` in `hull-jade`.

The user deferred `hull-ref-23` until these gaps are closed (2026-12-23). Its adoption turns the check on in wrapper CI. Without this change, every wrapper's CI would fail at that adoption.

Some reference texts are false for an agent wrapper only because the reference is a shell. One example is `container-isolation` "Agent containers drop all capabilities and privilege gains". Design D4 of `check-wrapper-spec-alignment` asks this change to make such texts agent-neutral first.

These neutral texts reach `main` before any tag. So, on 2026-12-23, the user chose to align the wrappers with the reference's `main`, the candidate for `hull-ref-23`, and not with `hull-ref-22`. Against `hull-ref-22`, each neutral text would need a temporary variant. A variant cannot cover a renamed title either.

## What Changes

- **Reference texts first.** This happens in `hull-core`, before any wrapper is edited.
  - A survey of the six wrappers settles which reference product requirements are false for a wrapper only because they name the shell, Bash or the reference.
  - Those requirements get agent-neutral texts.
  - Behavior that only the reference has is stated in its own requirement, so that wrappers can omit it whole.
  - A shared behavior that wrappers state but the reference lacks is added to the reference.
  - The `persistent-state` Purpose stops naming Claude.
  - The product deltas are synced into `main` specs before the wrappers align, because the plans compare with those specs.
- **Each wrapper aligned.** In each of the six wrappers:
  - each missing product capability is created from the reference, with the wrapper's names;
  - each departure is resolved by one order of preference: take the reference text, take a neutral reference text, move the agent's own rule to the wrapper's own capability, then declare a `variant` or an `omitted` entry, with its reason, in `openspec/reference-exceptions.json`;
  - extra requirements are deleted when a reference requirement supersedes them, and moved when they state the agent's own rule;
  - the wrapper's own capabilities keep only the agent's rules, and copies of product requirements are removed;
  - `hull-amber`, which has no capability of its own, gets `claude-wrapper`, after `hull-opal`'s `rovo-dev-wrapper`;
  - product capability Purposes follow the reference's;
  - documents and tests that name a renamed or removed requirement are updated;
  - each wrapper's `docs/validation.md` records the work.
- **Acceptance.** On `hull-core` `main`, each wrapper's dry-run plan from its pinned tag lists no `before` item. Its only `range` items come from other changes; today they are the two `session-container-engine` requirements, whose code arrives with the adoption. `python3 -I tools/parity.py check specs` measures against the pinned `hull-ref-22`, so it stays red until each wrapper adopts `hull-ref-23`. `docs/propagation.md` says so.
- **Tag gate.** A new tag is created only when no wrapper's plan to it lists a `before` item. `docs/propagation.md` adds the step to the tag procedure, which checks again before `hull-ref-23`.
- **Two family rules.** Reference product texts hold for every wrapper. A wrapper's own capability holds only its agent's rules.
- **Fixes after verification.** The verification of 2026-12-23 found five problems:
  - copies of product requirements under other titles in five wrappers' own capabilities;
  - a scenario that is false for the wrappers;
  - a title that is false for the wrappers;
  - no statement of the image entrypoint in two wrappers;
  - an unrecorded tool fix.

  The change removes the copies and adds to the reference any shared behavior they reveal. It corrects the two texts, states each wrapper's entrypoint, narrows the `tools/legacy-names.py` citation with a test, and records the fixes (design D11).
- **Fixes after the second verification.** The verification of 2026-12-24 found five warnings, and checking the image texts for them found two more problems:
  - entrypoint texts that are false for three wrappers' images;
  - a test that misses the defect it was written for;
  - one rule stated in six wrappers;
  - partial restatements in own capabilities;
  - a missing Windows follow-up;
  - the default-editor text, false for three wrappers;
  - no `nano` in `hull-jade`'s image.

  The change splits `runtime-image` "The runtime image starts Bash", adds the home and common-toolset requirements, and removes the default-editor requirement. It adds a `container-launcher` ownership-label requirement and narrows the wrappers' entrypoint requirements. It fixes the test, lists the follow-up, and declares `hull-jade`'s missing editor as an exception with an open item (design D12).
- **No product code and no tag.** No launcher, network, setup, image, profile or CI file changes. Only two code changes are made: the `tools/legacy-names.py` old-option citation, with its test, and the test labels of the shared `tests/windows/shim_tests.ps1`, renamed with their requirement. `hull-ref-23` follows as planned. It carries this change, `share-runtime-cases`, `check-wrapper-spec-alignment`, `align-nested-task-limit` and `drop-unguarded-vsock-control`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `wrapper-spec-alignment`: adds "Reference product texts hold for every wrapper" and "A wrapper's own capability holds only its agent's rules".
- `reference-propagation`: adds "A new tag leaves the wrappers no older requirement work".
- The product capabilities with neutral texts or added shared behaviors: `container-isolation`, `container-launcher`, `container-setup`, `macos-launcher`, `network-egress`, `persistent-state`, `provider-mode-guidance`, `runtime-image`, `shared-launcher`, `toolchain-library`, `toolchain-state`, `windows-launcher` and `workspace-mounts`. The fixes may add to this list any product capability that receives a shared behavior (design D11).

## Impact

- **`hull-core`:**
  - this change's deltas, synced early into `openspec/specs/`;
  - direct Purpose edits in `openspec/specs/`;
  - `docs/propagation.md`, for the tag step and the state of `check specs`;
  - `docs/validation.md`, for the change record;
  - the shared memory, for the sequence and the state;
  - `tools/legacy-names.py` and `tests/test_legacy_names.py`, for the old-option citation;
  - `tests/windows/shim_tests.ps1` and the documents that name a renamed requirement.
- **Wrappers.** Each of the six wrappers changes:
  - `openspec/specs/`, both product capabilities and its own;
  - `openspec/reference-exceptions.json`, where needed;
  - `docs/validation.md`;
  - any document or test that names a changed requirement.

  The work happens on one branch per wrapper, merged locally.
- **Untouched:** launchers, network and setup code, images, profiles and CI. Among the shared files, only the test labels of `tests/windows/shim_tests.ps1` change. The manifest `openspec/reference-requirements.json` waits for the `hull-ref-23` adoption, whose `--apply` writes it.
- **Out of scope:**
  - `share-runtime-cases`;
  - the `hull-ref-23` tag and its adoptions;
  - the toolchain kits;
  - code for a behavior that a reference text states but a wrapper's own files lack. Such a case is declared `omitted` or `variant` with that reason, and recorded as an open item.
