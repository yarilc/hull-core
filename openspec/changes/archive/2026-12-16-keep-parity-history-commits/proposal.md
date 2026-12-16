# Proposal

## Why

`tools/propagate.py --apply` replaces the old tag's commit everywhere in a
wrapper's `docs/network-contract.md`, including inside the history of the
parity table. The rule "the old commit wherever it appears" assumed that a
full commit hash names only the current copy. That stopped being true once
the hull-core row began to link its release records at the tag commit
(`.../hull-core/blob/<tag commit>/docs/validation.md#release-...`), as the
release documentation rules require for repository-only links.

The adoption of `hull-ref-18` showed the defect in all six wrappers. For
example, `hull-amber`'s adoption commit `38f28c0` rewrote the hull-core row's
link to the `hull-ref-17` record from `blob/6d60f4a...` (the `hull-ref-17`
commit) to the new tag's commit. The family parity synchronization restored
the link by copying hull-core's table. Today the same row links the
`hull-ref-18` record at `93259e4...`, so the next adoption would move that
link too. The fix must land before the next reference tag is adopted.

## What Changes

- **The old commit follows the same table rule as the old tag.** In
  `docs/network-contract.md`, the tool replaces the old commit outside the
  parity table, as it does today, so the reference line
  `` `<tag>` (commit `<commit>`) `` keeps moving. Inside the parity table
  it replaces the old commit only in the contract adoption cell of the
  target's row and of the reference row. Real enforcement cells, other
  columns and other wrappers' rows keep their commit-pinned links.
- **The dry run counts kept commits.** The network contract's "kept" count
  covers the old-commit mentions the tool keeps, as well as the old-tag
  mentions.
- **Matching documentation.** `docs/propagation.md` and the tool's docstrings
  describe the narrowed commit rule.
- `tests/test_propagate.py` covers a commit-pinned record link in the parity
  history. Its fixture contract gains such links, as the real tables have.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `reference-propagation`: "Network contract references" replaces the old
  commit only outside the parity table and in the two contract adoption
  cells. It adds a scenario for a commit-pinned record link in the parity
  history, and counts kept commit mentions in the dry run.

## Impact

- **Code:** `tools/propagate.py` and `tests/test_propagate.py`. Both are
  reference-only and never copied to wrappers. No shared file changes, so no
  new `hull-ref-N` tag is needed and no wrapper adopts anything. The next
  adoption runs the fixed tool from this checkout.
- **Documentation:** `docs/propagation.md`, and the change's record in
  `docs/validation.md`.
- **Wrappers:** none changes. Their current parity tables are correct: the
  `hull-ref-18` parity synchronization restored the rewritten links.
- **Validation:** runs here, without an engine: the checks that
  `tools/select-tests.py` prints for the change, plus applied runs on
  disposable clones of two wrappers that propagate to a scratch tag. One
  wrapper has the reference line with its commit, and one does not.
