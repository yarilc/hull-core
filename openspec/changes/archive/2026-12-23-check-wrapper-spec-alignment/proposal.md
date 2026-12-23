# Proposal

## Why

The wrappers' main specs no longer state what their shared code does, and nothing in the family detects it. On 2026-12-23, each wrapper's specs were compared with the reference's main specs at `hull-ref-22`, the tag all six pin. Every product name of each profile was replaced by a placeholder, and whitespace was collapsed. Of the reference's 551 requirements in 42 capabilities:

| Wrapper | Equal | Different | Missing | Extra in a shared capability |
| --- | --- | --- | --- | --- |
| `hull-amber` | 219 | 65 | 35 | 19 |
| `hull-cobalt` | 145 | 91 | 75 | 53 |
| `hull-jade` | 134 | 100 | 53 | 40 |
| `hull-opal` | 300 | 10 | 1 | 1 |
| `hull-quartz` | 122 | 108 | 81 | 49 |
| `hull-slate` | 120 | 111 | 80 | 48 |

- **Missing requirements** come mostly from ADDED requirements of reference changes archived between 2026-11-08 and 2026-12-08, before adoptions applied range deltas (D4 of `define-two-cycle-process`, 2026-12-20). For example, `session-container-engine` "Nested engine defaults and PID-namespace-safe reconciliation" is only in `hull-opal`.
- **Different texts** sit mostly in the capabilities that five wrappers kept from before the reference held its role: `container-isolation`, `container-launcher`, `runtime-image`, `workspace-mounts` and `network-egress`.
- **False copies.** `hull-opal` copied the full reference baseline on 2026-12-14, including requirements that are true only for the reference shell. Its `container-launcher` "Offline is the default runtime mode" says that `provider` SHALL fail, but `provider` is the Rovo Dev setup default.
- **Missing capabilities.** `egress-traffic-log`, `project-egress-acl`, `wrapper-help` and `toolchain-state` are in no wrapper, `container-launcher` is not in `hull-jade`, and `persistent-state` is only in `hull-amber`. Yet every wrapper ships their code.

The root cause is that no check exists. An adoption transcribes deltas by hand. The plan marks every capability that the target lacks as `[not in target]`, so a missing product capability is skipped like a reference-only one. A MODIFIED delta for a requirement that the wrapper lacks has nothing to merge into, and is dropped without a warning.

The user deferred `hull-ref-23` until these gaps are closed (2026-12-23). Closing them by hand without a check would let them open again with the next adoption. This change provides the check. The planned change `align-wrapper-specs` then uses it to close the gaps.

## What Changes

- **Capability classes.** A reference-only list, `tools/spec-classes.json`, classes every reference capability as `product` or `family`. Every wrapper carries a `product` capability, which the check covers. A `family` capability speaks for the whole family and stays in `hull-core`. A test fails when a capability is unclassified, or when the list names a capability that does not exist. The archive commit, which creates its main spec, adds `wrapper-spec-alignment` itself to the list.
- **Comparison module.** A new shared module, `tests/spec_alignment.py`, reads requirement blocks and replaces a profile's product names with placeholders. It digests each normalized block and compares a checkout's specs with a manifest and its exceptions. It reads no profile itself: callers pass the profile in.
- **Requirement manifest.** Each wrapper gets `openspec/reference-requirements.json`. It holds the tag, the commit, the normalization version, the family capability names and one digest for each requirement of each product capability. Only `tools/propagate.py --apply` writes it, from the reference's main specs at the new tag.
- **Declared exceptions.** Each wrapper can keep a hand-written `openspec/reference-exceptions.json`. Each entry names a capability, a requirement, the kind (`variant` or `omitted`), a reason and the digest of the reference text it was reviewed against. When the reference later changes that requirement, the digests no longer match, and the check fails until the exception is reviewed again.
- **Wrapper check.** A new checkout check in the shared `tests/test_alignment.py` compares the wrapper's specs with its manifest and exceptions. It fails on:
  - a missing product capability or requirement;
  - a different text;
  - an extra requirement in a product capability;
  - a family capability in the wrapper;
  - an exception that is stale, unknown or unneeded.

  It runs in wrapper CI and in the adoption checklist, which already name `test_alignment`. It is self-contained: CI has no sibling checkout.
- **Family check.** `python3 -I tools/parity.py check specs` runs the same comparison for all six wrappers. It computes each wrapper's expected digests from `hull-core` at the tag that wrapper pins, with that tag's capability classes, or the running checkout's for a tag that has none. It reports a manifest that differs from them, and prints a word diff for each different text. It only checks: `sync` never writes a spec.
- **Adoption.** The plan lists the requirement work for the target against the new tag. Each requirement is marked `range` when the reference changed it between the tags, or `before` when it already differed. `[not in target]` remains only for family capabilities. An adoption brings the wrapper's product capabilities to the reference's main specs at the new tag: a requirement that a reference change modifies after that tag comes with the next tag.
- **Documentation and records.**
  - `docs/propagation.md`: the adoption steps, the exception file and the family check;
  - `AGENTS.md`: the two new per-wrapper files;
  - `docs/validation.md`: the change record;
  - the shared memory.
- **No tag in this change.** The change modifies shared files (`tests/spec_alignment.py`, `tests/test_alignment.py`). Its tag waits, as the user decided: `hull-ref-23` is created after `align-wrapper-specs`. It carries this change, `share-runtime-cases`, `align-nested-task-limit` and `drop-unguarded-vsock-control`.

## Capabilities

### New Capabilities

- `wrapper-spec-alignment`: how a wrapper's product specs are held equal to the reference's at the tag it pins. It covers the capability classes, the normalization and digest of a requirement, the requirement manifest, the declared exceptions and the wrapper's own check.

### Modified Capabilities

- `reference-propagation`:
  - "Reference changes of the range" marks only family capabilities as not in the target;
  - "Adoptions are maintenance updates" makes the adoption reach the reference's main specs at the new tag, verified by the wrapper check;
  - new requirements: the applied run writes the requirement manifest, and the plan lists the requirement work.
- `family-alignment`: "Check reports every difference" accepts the item `specs`, and a new requirement defines the family spec check.

## Impact

- **`hull-core`:**
  - code: `tools/spec-classes.json` (new), `tests/spec_alignment.py` (new, shared), `tests/test_alignment.py` (shared), `tools/propagate.py` and `tools/parity.py`;
  - tests: `tests/test_propagate.py` and `tests/test_parity.py`;
  - `tools/test-areas.json`;
  - documents: `docs/propagation.md`, `AGENTS.md` and `docs/validation.md`, and the shared memory;
  - specs: `openspec/specs/` at the archive.
- **Wrappers:** no edit in this change. They receive the module and the check with `hull-ref-23`. `parity.py check specs` already works on them from the workspace, with no manifest, which is how `align-wrapper-specs` measures its work.
- **Out of scope:**
  - aligning the wrappers' specs, their `Purpose` sections and the reference's own `persistent-state` Purpose, which still names Claude (`align-wrapper-specs`);
  - shared runtime cases (`share-runtime-cases`);
  - comparing `Purpose` sections and requirement order;
  - the toolchain kits.
