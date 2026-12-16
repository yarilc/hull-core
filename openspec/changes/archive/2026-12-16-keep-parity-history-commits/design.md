# Design

## Context

`rewrite_contract()` in `tools/propagate.py` handles the network contract in
two passes. The first pass moves the old tag only in the reference line pair
`` `<old tag>` (commit `<old commit>`) `` and in the contract adoption cells
of the target's row and of the reference row. The second pass replaces the
old commit in the whole text, including the parity table. The archived
change `keep-parity-history-in-propagation` chose this on purpose, because
"a full commit hash names only the current copy". See proposal.md, Why, for
how that changed.

The seven contracts on `main` after the `hull-ref-18` parity sync:
- **Parity table:** the header is
  `| Wrapper | Contract adoption | Implementation | Real enforcement | Auth compatibility |`,
  and there are seven rows. The full commits inside the table are four
  release-record links in the hull-core row's real enforcement cell:
  - `c16ab0d…` for `hull-ref-15`;
  - `2beb1b8…` for `sandbox-ref-59`;
  - `6d60f4a…` for `hull-ref-17`;
  - `93259e4…` for `hull-ref-18`.

  Each pins the tag commit of the record it links. The wrapper rows link
  their own repositories, never a hull-core tag commit.
- **Reference line:** `hull-jade`, `hull-cobalt`, `hull-slate`,
  `hull-quartz` and `hull-opal` carry
  `` `hull-ref-18` (commit `93259e4…`) ``. `hull-amber` and `hull-core`
  have no such line.
- **Outside the table**, no full commit appears other than that reference
  line.

## Goals / Non-Goals

**Goals:**
- An applied run leaves every commit in the parity table's history as it
  was, and still moves the reference line.
- The dry run shows kept commit mentions, so a reviewer sees them.

**Non-Goals:**
- **Repairing past adoption commits.** Their tables were already corrected by
  each release's parity synchronization, and the history of a wrapper
  repository is not rewritten.
- **The other current-state documents.** `README.md`, `AGENTS.md`,
  `CONTRIBUTING.md` and `docs/setup.md` keep today's rule: every mention of
  the old tag and the old commit moves.
- **The report format.** The documents line keeps the shape
  `docs/network-contract.md (<replaced>, <kept> kept)`.

## Decisions

1. **In the parity table, the old commit follows the tag's cell rule.** The
   old commit moves only in the contract adoption cell of the target's row and
   of the reference row, the same two cells where the old tag moves. Every
   other cell and row of the table keeps it. Outside the table, the old commit
   still moves anywhere, after the reference line pair.
   - *Alternative: skip commits inside URLs anywhere.* It is rejected because
     it depends on link syntax. It would also miss a history entry that cites
     a commit as code (`` `abc…` ``) rather than in a link. In addition, it
     would stop moving a permalink that a current-state line points at the
     copied state on purpose.
   - *Alternative: move the old commit only in the reference line pair.* It is
     rejected because it changes behavior outside the table, which the defect
     does not need, and it would stop moving a current prose line that names
     the commit without the tag.
   - *Alternative: skip the whole table.* Today this gives the same result,
     because no adoption cell carries a commit. It is rejected because a
     single rule for both values in those two cells is easier to state and
     test.
2. **"Kept" counts both values.** The documents line's kept number adds the
   old-commit mentions the run keeps to the old-tag mentions it keeps. A
   separate commit count would change the report format that
   `docs/propagation.md` documents, for no review benefit: the reviewer only
   needs to know that something stays, and then reads the file.
3. **The fixture mirrors the real table.** The `CONTRACT` fixture in
   `tests/test_propagate.py` gets two commit-pinned record links:
   - one in the reference row's real enforcement cell, as the real tables
     have;
   - one in another wrapper's row (Codex), so that both table branches of
     the rewrite are covered: the two adoption rows, and every other row.

   The helper that builds the expected adopted contract moves the old commit
   only outside the table, and the dry run's expected counts change with it.
   The new test checks that both links still name the old commit. It also
   checks that the reference line and the closing "Commit … is the copied
   state." line name the new commit.
4. **Validation on disposable clones.** The unit fixture is a model, so a
   real run checks the actual tables too. It runs in a scratch directory on
   the workspace mount, never on the real checkouts or tags:
   - Clone `hull-core`, `hull-jade` (which has the reference line) and
     `hull-amber` (which has none) side by side.
   - In the `hull-core` clone only, create the scratch tag `hull-ref-19`.
   - Run the tool, first from the pre-fix `main` to reproduce the rewrite,
     then from the fix commit.
   - Expected with the fix: in both targets, the hull-core row's
     `blob/93259e4…` link is unchanged, and the target's and the reference's
     adoption cells name `hull-ref-19`. In `hull-jade`, the reference line
     also names `hull-ref-19` with its commit.

## Risks / Trade-offs

- [A current reference inside the table names the old commit outside the two
  adoption cells, so it would now stay.] → None exists in the seven
  contracts (Context). The dry run's kept count shows any such mention, and
  the procedure already copies the whole table from hull-core after each
  release, which fixes a stale cell.
- [The kept number now mixes tags and commits.] → `docs/propagation.md` says
  what it counts. The number is for review, and no tool parses it.

## Migration Plan

None. The next adoption runs the fixed tool from this checkout, because the
tool reads its rules from the running code and the tags from this
repository. Rollback is a revert of the change's commits.
