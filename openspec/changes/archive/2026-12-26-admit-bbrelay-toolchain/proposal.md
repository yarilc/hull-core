# Proposal

## Why

`bbrelay-toolchain` brings the bbrelay CLI into the shared toolchain library
of every Hull session. Its change `add-bbrelay-toolchain` builds the kit, but
the family does not know the kit yet. `tools/parity.py` does not keep its
`AGENTS.md` block aligned, the toolchain guide does not list it, and
`tools/update-inputs.json` does not hold its pins, so `update-check.py` would
report each of them as a gap. The kit's design D5, which the operator
confirmed on 2026-12-25, also needs a rule that the policy does not have yet:
until bbrelay `1.0.0`, a bbrelay release can be pinned without the 36-hour
wait. bbrelay `v0.1.0` and `hull-core` `kit-ref-8` are now published, so the
kit can join the family.

## What Changes

- `bbrelay-toolchain` becomes the eleventh toolchain kit, and the family
  counts eighteen repositories:
  - `tools/parity.py` and `tests/test_parity.py` add it to `KITS`;
  - `docs/propagation.md` adds it to the "Toolchain kits" list and to the
    family alignment table, and the inventory paragraph says 18 repositories;
  - the "Family workspace" block says "the eleven toolchain kits".
    `tools/parity.py sync` writes the block into all eighteen repositories
    and into the workspace root.
- `docs/templates/toolchains.md.tmpl` and the rendered `docs/toolchains.md`
  gain a `bbrelay-toolchain` row. The wrappers render it when they adopt the
  next `hull-ref-*`.
- The update admission policy gains a bounded exemption. A bbrelay release
  below `1.0.0` needs no 36-hour wait, while every other condition still
  applies. From `1.0.0` on, the wait applies again, with no further change.
  `docs/propagation.md` states the rule in "Updating pinned upstream inputs".
- `tools/update-check.py` reads an optional per-input field,
  `wait_exempt_below`. A release below that version is not marked pending
  for its age, and the draft says that the wait does not apply.
  `tests/test_update_check.py` covers both sides of the boundary, and it
  allows the field only on the `bbrelay` input, with `1.0.0`.
- `tools/update-inputs.json` lists `bbrelay-toolchain` under
  `repositories.kits`. It adds the kit's workflow copies to the four inputs
  of the shared kit workflows: `actions/checkout`, `actions/setup-python`,
  `actions/attest-build-provenance` and PSScriptAnalyzer. It also adds the
  input `bbrelay`, owned by `bbrelay-toolchain/recipes/bbrelay.json`, with
  the recipe URL and the README release lines as copies.
- The ten existing kits adopt `kit-ref-8`, which carries the bbrelay privacy
  baselines, in the same pass as the block sync. Each kit has its own branch,
  validation and `--no-ff` merge. The six wrappers and `bbrelay-toolchain`
  receive only the block.
- Housekeeping in `hull-core`:
  - the shared memory records that `bbrelay` is an independent sibling
    checkout outside the family, and adds `.bbrelay/` to the workspace root
    items that are never deleted;
  - `status.md`, `open-items.md` and the memory index record the published
    state;
  - the pending `actionlint` check of the privacy baseline record becomes a
    separate follow-up, because hosted CI does not run it;
  - with the user's approval, the merged and published branches
    `add-bbrelay-privacy-baselines` (`hull-core`) and `add-bbrelay`
    (`bbrelay`) are deleted.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `family-alignment`: "Shared texts and where they live" covers eleven
  kits, and the block covers eighteen repositories and the root.
- `family-workspace`: "The block directs agents to the update admission
  policy" names eighteen repositories.
- `upstream-update-admission`: the 36-hour condition has one bounded
  exception. A new requirement exempts bbrelay releases below `1.0.0`, and
  only them.
- `upstream-update-check`: the inventory covers 18 repositories and holds
  the bbrelay pin. The mechanical conditions honor a declared wait
  exemption, and new requirements define `wait_exempt_below` and limit it to
  the exemption that the policy allows.

## Impact

- `hull-core`:
  - code and tests: `tools/parity.py`, `tests/test_parity.py`,
    `tools/update-check.py`, `tests/test_update_check.py` and
    `tools/update-inputs.json`;
  - documentation: `AGENTS.md`, `docs/propagation.md`,
    `docs/templates/toolchains.md.tmpl`, `docs/toolchains.md` and
    `docs/validation.md`;
  - the shared memory under `openspec/workspace-history/memory/`.
- The ten existing kits: `.github/scripts/privacy.py`,
  `tests/test_reference_copy.py` and `AGENTS.md`.
- The six wrappers, `bbrelay-toolchain` and the workspace root: `AGENTS.md`
  only.
- Not changed: `bbrelay`, every recipe and every pin. The inventory gains
  locations but no pin moves.
- Ordering: apply only after `add-bbrelay-toolchain` is verified, archived
  and merged onto `bbrelay-toolchain` `main`. The inventory reads that
  kit's recipe, README and workflows, and the block sync commits on its
  `main`.
- Publication stays with the user: the push of the eighteen `main` branches,
  hosted CI, and the kit release `bbrelay-toolchain` `v0.1.0`.
