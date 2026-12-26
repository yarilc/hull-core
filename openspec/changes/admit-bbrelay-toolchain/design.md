# Design

## Context

See proposal.md, "Why". The state that the design builds on:

- **The kit.** `bbrelay-toolchain` implements `add-bbrelay-toolchain` on its
  branch of the same name, at `3dac1ca` when this design was written. It
  carries:
  - `recipes/bbrelay.json`, which pins bbrelay `0.1.0` by `version`, archive
    URL and SHA-256;
  - a `README.md` that names the release and the archive;
  - the `.github/` copies of `kit-ref-8`.

  Its design D5, which the operator confirmed on 2026-12-25, asks this family
  change to admit bbrelay releases before `1.0.0` without the 36-hour wait.
  The other conditions still apply.
- **The published inputs.** bbrelay `v0.1.0` was published on GitHub at
  2026-12-26T18:24:20Z. `hull-core` `main` `77df74b` and the annotated tag
  `kit-ref-8` are pushed. `kit-ref-8` is tag object `aac83f7`, which peels
  to `adea130`, and hosted CI run `51989103663` passed on `77df74b`.
  `kit-ref-8` differs from `kit-ref-7` only in `.github/scripts/privacy.py`,
  which gained the bbrelay baselines. A dry run of `tools/propagate_kit.py`
  on `go-toolchain` writes only that file and `tests/test_reference_copy.py`
  ("Kit reference `kit-ref-8` (2026-12-26)").
- **Where the family names its kits:**
  - `tools/parity.py` `KITS`, which `tests/test_parity.py` compares with
    its own list and with the "Toolchain kits" paragraph of
    `docs/propagation.md`;
  - `tools/update-inputs.json` `repositories.kits`, which `test_update_check`
    compares with `parity.KITS` in order;
  - the repository table of `docs/templates/toolchains.md.tmpl`, rendered
    into `docs/toolchains.md`;
  - the counts in the "Family workspace" block, in `docs/propagation.md`
    ("the ten kits above", "the 17 repositories") and in the specs that
    this change modifies.
- **The 36-hour condition in the tool.** `evaluate()` in
  `tools/update-check.py` marks a release `pending` when its counted time is
  younger than `WINDOW` (36 hours). Pending releases are left out of the
  candidates and get a recheck line under "Follow-up". Bursts and the
  "after the candidate" signals use the same window. The inventory accepts
  only the fields that `validate_inventory()` knows. Unknown fields are
  ignored, not refused.
- **Coverage.** A scan hit is covered when it lies inside the span of a
  location's match. `*.md` files are not scanned, but a location may still
  read them. The scan has no pattern for a bare SHA-256, so a recipe's
  `sha256` field is not a pin shape.

## Goals / Non-Goals

**Goals:**
- After the change, `python3 -I tools/parity.py check` exits 0 over the
  eighteen repositories and the root. `python3 -I tools/update-check.py
  inventory` exits 0 with no gap and no differing copy.
- The exemption is stated once in the policy, applied by the tool, and
  cannot spread to another input without a failing test.

**Non-Goals:**
- Moving any pin. bbrelay stays at `0.1.0`, and no update check runs in
  this change.
- Changing `bbrelay` or the wrappers' rendered docs. The wrappers render
  the new table row when they adopt the next `hull-ref-*`.
- Publishing. The pushes, hosted CI and the kit release
  `bbrelay-toolchain` `v0.1.0` stay with the user.

## Decisions

### D1. One branch per repository, applied after the kit's own change

Each of the eighteen repositories works on a branch named
`admit-bbrelay-toolchain` and merges it into `main` with `--no-ff`. The
change starts only when these hold:
- `add-bbrelay-toolchain` has been verified, archived and merged onto
  `bbrelay-toolchain` `main`;
- every repository is clean on `main`;
- `hull-core`, the six wrappers and the ten existing kits are equal to
  `origin/main`. `bbrelay-toolchain` `main` may be ahead of its remote,
  because its push is the user's.

The inventory reads the kit's recipe, README and workflows from the checked
out tree, and the block sync commits on the kit's `main`. Started earlier,
the inventory would see stale locations and the sync would mix with the
kit's open change.

- **Alternative: admit the kit from its feature branch.** Rejected: the
  admission would depend on a branch that can still change under review.

### D2. The ten kits adopt `kit-ref-8` in the block pass

In each of the ten existing kits, the branch carries two commits:
1. "Adopt kit-ref-8: bbrelay privacy baselines", from
   `python3 -I tools/propagate_kit.py --apply ../<kit> kit-ref-8` after its
   dry run. It changes only `.github/scripts/privacy.py` and
   `tests/test_reference_copy.py`.
2. "Synchronize the family workspace block": `AGENTS.md` only, written by
   `tools/parity.py sync`.

`propagate_kit.py` refuses a dirty tree, so the adoption comes before the
sync. Validation follows the `kit-ref-7` record: the reference copy test,
the privacy check of the branch, `git diff --check` against the empty tree,
the CRLF scan, the `package_kit.py` metadata checks, `tools/legacy-names.py`,
the unit tests that `package_kit.py --unit-tests` lists, and two packaging
dry runs with equal `SHA256SUMS`. The wrappers and `bbrelay-toolchain` get
the second commit only.

- **Alternative: adopt `kit-ref-8` in a separate maintenance update.**
  Rejected: each kit would get two branches, two validations and two
  merges on the same day for two small edits.

### D3. A version-bounded wait exemption in the inventory

`tools/update-inputs.json` gains an optional input field,
`wait_exempt_below`, that holds a final semantic version. In `evaluate()`,
a version release whose key is below the bound is not marked `pending` for
its age. It stays `eligible` and gets the signal "under 36 hours: the
36-hour condition does not apply below `<bound>`". It therefore appears in
no pending list and in no recheck line. Every other step stays the same:
- the general-availability, release line, channel and withdrawal exclusions;
- bursts, which keep the 36-hour window;
- the "after the candidate" signals;
- the Decision cell, which still says `review: candidate <id>`.

A release at or above the bound is evaluated as for any other input. When
the pin itself reaches `1.0.0`, every later release is at or above the
bound, and the field has no effect, with no further change.

`validate_inventory()` refuses the field, so the command exits 2, when:
- its value is not `X.Y.Z` written with the ASCII digits `0` to `9`, with
  no leading zero and no pre-release or build part. A value with a
  non-ASCII digit, such as `1.0.1٠`, is therefore refused before any query;
- the input's scheme is not `semver`;
- the input has no `version` location.

A guard test in `InventoryGuardTests` asserts that only `bbrelay` declares
the field, with `1.0.0`. The policy in `upstream-update-admission` stays the
only place that grants an exemption, and the tool cannot be widened by data
alone.

- **Alternative: hard-code `bbrelay` in `update-check.py`.** Rejected: the
  tool takes every input fact from the inventory, and a name in the code
  would hide the rule from `inventory`.
- **Alternative: a per-input `wait_hours`.** Rejected: it would allow any
  wait and no end. The policy wants one fixed window and one exemption that
  ends by itself at `1.0.0`.
- **Alternative: leave the tool unchanged and let the agent override
  `pending` in the record.** Rejected: the record would start from a draft
  that contradicts the policy for every young bbrelay release, and
  `upstream-update-check` says that the tool applies conditions 1 to 4.

### D4. The `bbrelay` input

| Field | Value |
| --- | --- |
| `id`, `group`, `table` | `bbrelay`, `kits`, `Kit components and base images` |
| `line` | GitHub releases `vX.Y.Z` |
| `sources` | `github-releases` for `yarilc/bbrelay`, tag `^v(?P<version>[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?)$` |
| `notes` | the release page and the bbrelay `CHANGELOG.md` |
| `support` | no dated end: bbrelay publishes no support window, and fixes ship in new releases |
| `wait_exempt_below` | `1.0.0` |
| owner | `recipes/bbrelay.json`, `"version": "(?P<pin>[^"]+)"` |
| copies | the recipe's archive URL; the README lines `- release: …/releases/tag/v<pin>` and `- archive: …/releases/download/v<pin>/bbrelay-….tar` |

The tag pattern accepts an optional pre-release suffix, so
`from_github_releases()` passes a tag such as `v0.3.0-rc.1` to `evaluate()`.
There the general-availability check excludes it and names it in the draft,
as the scenario "Pre-release below the bound" requires. A pattern without
the suffix would drop the tag silently.

The entry has no OSV source: bbrelay belongs to no OSV ecosystem. The
asset's SHA-256 is not a location. The kit's own pin verification (its
design D6, `tests/test_recipes.py` and `tests/test_readme.py`) keeps the
recipe, the README and `docs/validation.md` equal. The two other README
mentions of `0.1.0` are prose, which `tests/test_readme.py` checks against
the recipe.

The four inputs of the shared kit workflows each gain the
`bbrelay-toolchain` locations, with the same patterns as `docgen-toolchain`:
- `actions-checkout-kits` and `actions-setup-python-kits`: `ci.yml` and
  `release.yml`;
- `actions-attest-build-provenance-kits`: `release.yml`;
- `psscriptanalyzer-kits`: `ci.yml`.

**Spike (2026-12-26).** Question: do these entries cover the kit with no gap
and no differing copy? Environment: this workspace on Linux `aarch64`, with
`bbrelay-toolchain` on `add-bbrelay-toolchain` at `3dac1ca` and every other
checkout on `main`. Command: `python3 -I tools/update-check.py inventory
--inventory <scratch copy>`. The scratch copy held the candidate entries
above and `bbrelay-toolchain` under `repositories.kits`. Result: exit 0, no
gap and no differing copy over all eighteen checkouts. Without the new
locations, the run scoped with `--repo bbrelay-toolchain` reported eight
gaps: six workflow pins, the recipe version and the recipe URL. The current tool ignored the unknown field.

### D5. Counts, lists and documentation

- `bbrelay-toolchain` goes last in `parity.KITS` and in
  `repositories.kits`, so the ordered comparison holds and existing diffs
  stay small. `tests/test_parity.py` keeps its sorted list, with the new name
  in place, and its docstring says "the eleven toolchain kits".
- `docs/propagation.md`:
  - the "Toolchain kits" paragraph lists the eleven kits;
  - the family alignment table says "the eleven kits above";
  - "Updating pinned upstream inputs" says 18 repositories, and gains one
    paragraph for the bounded exemption under condition 4, which names
    `wait_exempt_below`;
  - the order-of-conditions diagram is unchanged.
- The toolchain table row: `bbrelay-toolchain` | the bbrelay CLI
  (`bbrelay`) and its role skills, a default toolchain that pins a bbrelay
  release archive from GitHub; see the kit README | — | Releases. It goes
  after `openspec-toolchain`, the other default CLI toolchain.
- The "Family workspace" block changes one word: "ten" becomes "eleven". It
  names no kit, so no other line moves.
- `CHANGELOG.md` gains an `[Unreleased]` entry for the toolchain guide row,
  which the wrappers will render. The tooling and policy changes are
  reference-only and get no entry, as with `add-update-check-tool`.

### D6. Housekeeping rides on the change

- In the shared memory:
  - `working-practices.md` records that `bbrelay` is an independent sibling
    checkout outside the family, never synced or counted, and adds
    `.bbrelay/` to the workspace root items that are never deleted;
  - `status.md` and `open-items.md` record the published state and this
    change's local completion;
  - the memory index updates its lines.
- In `docs/validation.md`, the record "Add bbrelay and bbrelay-toolchain
  privacy baselines (2026-12-26)" lists the unavailable `actionlint` check
  under "Hosted CI after the user pushes", but no hosted workflow runs
  `actionlint`. The bullet moves to the top level of the follow-ups, and
  the hosted CI bullet records run `51989103663` as passed.
- Branch deletion needs the user's explicit request (shared memory,
  "Limits"). The task asks for it. Then it deletes `add-bbrelay-privacy-baselines`
  in `hull-core` and `add-bbrelay` in `bbrelay`, each only when it is
  merged into a published `main` whose hosted CI passed.

## Risks / Trade-offs

- [The kit's change is still under verification and may change its recipe
  or README.] Mitigation: D1 starts the change only from the kit's merged
  `main`, and task 1.1 reruns the inventory spike there before any edit.
- [A young bbrelay `0.x` release reaches sessions without the soak.]
  Mitigation: the kit's design D5 accepts this. Each pin move is a kit
  release with its smoke test, and bbrelay and the kit have one maintainer.
  The exemption ends at `1.0.0`.
- [The field is copied to another input to skip the wait.] Mitigation: the
  guard test of D3 fails, and the policy requirement names `bbrelay` alone.
- [`tools/parity.py sync` writes into a repository that is not on its
  branch.] Mitigation: task 1.1 creates the branches and checks them before
  the sync, and each sibling's diff is checked to hold `AGENTS.md` only.
- [Ten kit validations exceed one session's limits.] Mitigation: the
  `kit-ref-7` pattern of prepared scripts, each with its own log and scratch
  directory, run by a cheaper, faster model, and at most two containers at
  once.

## Migration Plan

Nothing migrates: no pin moves, and no session or recipe changes. To roll
back before the push, reset each repository's `main` to its merge parent.
After the push, revert the merges through a new change.
