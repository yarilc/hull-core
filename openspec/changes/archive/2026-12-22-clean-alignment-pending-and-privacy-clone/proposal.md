# Proposal

## Why

The shared memory lists two small cleanups for `hull-core` tests. Both leave a test that no longer tells the truth.

- **Obsolete adoption-pending entries.** `ADOPTION_PENDING` in `tests/test_alignment.py:160-172` still holds 11 entries: `hull-amber` `.config/openspec` (pinned to `hull-ref-12`) and ten storage migration entries of `hull-opal`, `hull-quartz` and `hull-slate` (pinned to `hull-ref-17`). All six wrappers pin `hull-ref-20` today, so no entry can apply. The stale-entry check reports an entry only while its product still pins the entry's tag, so these entries were never reported. `release-hull-ref-19` left them on purpose (its design, Non-Goals). Two unit tests, the toolchain-state spec and `docs/propagation.md` still describe them as live exceptions.
- **Privacy test fails in macOS sessions.** `test_privacy` `test_documented_hook_commands_share_installation_with_linked_worktree` fails in the session when run alone. The record "Privacy test: runner variables (2026-12-21)" and the shared memory explain this with a host name that has no domain. Exploration on 2026-12-22 found a different cause:
  - The session's workspace is a `virtiofs` mount (macOS host, `aarch64`). About 0.8 s after `git clone`, the clone's `.git/config` can no longer be found by path, until a directory listing of `.git` brings it back. A `git init` repository is not affected.
  - The test clones `self.repo`, sets the identity in the clone's config, and commits in a linked worktree more than a second later. By then Git no longer sees that config. The commit stops with "Author identity unknown", "unknown error occurred while reading the configuration files", or the final read of `.git/config` raises `FileNotFoundError`.
  - On 2026-12-22 it failed 8 times out of 8 when run alone, and also failed in a whole-module run. With `HULL_TEST_TMPDIR` on the native `xfs` `/hull-scratch`, the unchanged test passed 5 times out of 5 alone and in the module run. The host name had no domain in both runs.

## What Changes

- **`tests/test_alignment.py` (shared):**
  - `ADOPTION_PENDING` becomes empty. The mechanism stays: `product_on_legacy_pin`, the `pending` argument of `family_differences`, and the reference's stale-entry check, with its current rule unchanged.
  - The product constants used only by those entries and their two tests go.
  - `test_amber_exception_follows_the_legacy_pin` and `test_storage_migration_exceptions_follow_the_legacy_pin` become one test that uses synthetic product names and its own pending map. It checks that an entry hides the difference while the product pins the entry's tag, and that the difference comes back once the pin moves on.
- **`tests/test_privacy.py` (reference only):** the linked worktree case drops `git clone`. It runs the same documented commands and asserts the same results on `self.repo`, which `setUp` creates with `git init` and configures, and on a worktree linked to it.
- **`docs/propagation.md`:** the paragraph about Amber's `.config/openspec` entry becomes a general description of adoption-pending entries:
  - an entry is tied to the product's pin;
  - the stale-entry check does not report an entry once its product has moved on;
  - the reference removes the entry when the product adopts.

  In the `move-openspec-to-toolchain` adoption steps, the clause saying that the family table test fails until the entry is removed goes, because `prepare-hull-ref-13` removed that behavior.
- **Records and memory:**
  - `docs/validation.md` records the change and corrects the diagnosis of the 2026-12-21 record. The old record keeps its text, and the new record cites it.
  - The shared memory closes the two "Small cleanups" bullets. `session-environment.md` gains the `virtiofs` clone trap and its workaround.
  - `open-items.md` gains a candidate item: check how the clone defect affects Hull sessions on macOS.
- **No reference tag.** `tests/test_alignment.py` reaches the wrappers with the next `hull-ref-*`, which already waits for the user's request. `tests/test_privacy.py` is not a shared file. Tests and maintainer documentation take no changelog entry.
- **Local only.** `hull-core` commits and merges locally. The user pushes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `toolchain-state`: the requirement "Family reserved-path table" keeps its text.
  - Its two scenarios for the Amber and `hull-ref-17` exceptions keep their names, but now state that these migrations have no exception left: a product past the tag that still declares an old path fails the test.
  - A product-neutral scenario is added: an adoption-pending entry hides a difference only while the product pins the entry's tag.

The privacy test change keeps the checker's behavior and the `family-workspace` requirement on local checks as they are.

## Impact

- **`hull-core`:**
  - `tests/test_alignment.py` (shared) and `tests/test_privacy.py`;
  - `docs/propagation.md`, `docs/validation.md`;
  - the shared memory: `open-items.md`, `session-environment.md` and the `README.md` index;
  - `openspec/specs/toolchain-state/spec.md` at the archive.
- **Wrappers and kits:** no change now. The wrappers take the new `tests/test_alignment.py` with the next `hull-ref-*`. Until then their copy keeps the inert entries, which do nothing.
- **Out of scope:**
  - a stricter stale-entry rule, which the user declined on 2026-12-22;
  - any fix or workaround for the `virtiofs` clone defect in the launcher or the setup. The candidate item tracks it.
  - the `hull-cobalt` `gemini-api` item in "Small cleanups".
