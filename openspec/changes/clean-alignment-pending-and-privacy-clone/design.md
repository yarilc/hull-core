# Design

## Context

See proposal.md, "Why". The current state that shapes the approach:

- `tests/test_alignment.py` is a shared test. `tools/propagate.py` copies it to the six wrappers with each `hull-ref-*`. Its family table test runs in every checkout. The stale-entry check runs only where `tools/propagate.py` exists, that is in `hull-core`. It fails on an entry that is unused, whose product is present, and whose product still pins the entry's tag.
- `ADOPTION_PENDING` maps `(product, kind, path)` to a reference tag. `family_differences` hides a difference only when the entry matches and `product_on_legacy_pin` finds that exact tag in the product's `tests/test_reference_copy.py`.
- Three tests use the mechanism:
  - `test_family_differences_are_reported` uses synthetic products and its own pending map;
  - `test_amber_exception_follows_the_legacy_pin` and `test_storage_migration_exceptions_follow_the_legacy_pin` read the real entries and build product names from parts, so that the identifier scan passes.
- All six wrappers are clean on `main` and pin `hull-ref-20` (checked on 2026-12-22). `FamilyTableAlignment` passes there with no entry in use.
- `tests/test_privacy.py` exists only in `hull-core`. `setUp` creates `self.repo` with `git init` and sets `user.name` and `user.email` in its local config. The linked worktree case is the only one that uses a clone for more than one command.

### Spikes of 2026-12-22

Environment: a `hull-amber` session on Linux `aarch64` (kernel `7.2.11-300.fc45.aarch64`, Podman Machine on a macOS host), Git 2.39.5, Python 3.11.2. The workspace is on a `virtiofs` mount, and `/hull-scratch` is native `xfs`. `hostname -d` prints nothing.

1. **Does the host name cause the privacy test failure?**
   - Command: `python3 -B -m unittest tests.test_privacy.PrivacyTests.test_documented_hook_commands_share_installation_with_linked_worktree`, with `HULL_TEST_TMPDIR` first under `.scratch/` on the workspace, then under `/hull-scratch/`.
   - Result on the workspace: 11 failures in 11 runs alone: six "Author identity unknown" (`128 != 1`), one "fatal: unknown error occurred while reading the configuration files", and four `FileNotFoundError` on the final read of `clone/.git/config`. Two whole-module runs also failed, each with this case as the only failure of 34 tests.
   - Result on `/hull-scratch`: 5 passes in 5 runs alone, and the whole module passed (34 tests, OK).
   - The host name has no domain in both places, so it is not the cause. Without a readable local config, the missing domain only decides which error Git prints.
2. **What makes the config disappear?** Plain Git commands on the workspace, without the checker. A Python loop polled `os.path.exists` every 0.1 s:
   - after `git clone` (local, or `--no-local`), `<clone>/.git/config` disappears 0.81 to 0.91 s later. `HEAD`, `packed-refs`, `description` and `index` stay. The result is the same with `git config` or `git worktree add` right after the clone.
   - after `git init` followed by `git config`, the file stays. It also stays when `git config` writes it again 1.5 s after the clone.
   - 3 s after a clone, `git -C <clone> remote -v` prints nothing. After `ls <clone>/.git`, the file is found again and `remote -v` prints `origin`.
   - Replacing a file by rename from Python did not reproduce it, whether the old file was closed, open or memory-mapped.
3. **Does the test pass without the clone?** A copy of the case that uses `self.repo` and a worktree linked to it, with the same commands and assertions, passed 6 times in 6 runs on the workspace.

The spike scripts and their scratch directories were removed after these results were written here.

## Goals / Non-Goals

**Goals:**

- No adoption-pending entry that cannot apply. The mechanism stays covered by a product-neutral test.
- A privacy test that passes on the session's `virtiofs` workspace and still checks what it was written for: the documented hook commands, one installation shared by a checkout and its linked worktree, a rejected committer in that worktree, and an unchanged Git config.
- A correct diagnosis in the records and the shared memory.

**Non-Goals:**

- A change to the stale-entry rule. On 2026-12-22 the user chose to remove the entries only.
- A workaround for the `virtiofs` clone defect outside this test. The defect may also affect Hull sessions on macOS. A candidate item in `open-items.md` tracks it.
- A change to `.github/scripts/privacy.py` or to its kit copy.

## Decisions

### D1. Empty `ADOPTION_PENDING` and keep the mechanism

`ADOPTION_PENDING = {}` stays in place, with a comment that gives the entry format and says when to remove an entry. `product_on_legacy_pin`, the `pending` argument and the stale-entry check stay as they are. The constants used only by the entries and their tests go: `AMBER_OPEN_SPEC`, `OPAL`, `QUARTZ`, `SLATE` and `SLATE_CACHE`. The comment above them, about the split identifiers, goes too.

- Alternative: remove the mechanism. Rejected, because the next table migration would have to add it back, and `prepare-hull-ref-13` and `release-hull-ref-18` both needed it.
- Alternative: report an entry whose product has moved to another tag. The user declined it on 2026-12-22. `docs/propagation.md` (D5) states that the reference removes an entry by hand.

### D2. One product-neutral test replaces the two product tests

The new test `test_pending_exception_follows_the_legacy_pin` follows the style of `test_family_differences_are_reported`. It uses temporary checkouts with synthetic names, a synthetic table and its own pending map with one `shared_dirs` entry and one `agent_mounts` entry, pinned to a synthetic tag. It checks:

- with the manifest on the entry's tag: no difference, and both entries are in use;
- with the manifest on another tag: the two differences, worded as in the spec scenario, and no entry in use;
- with no manifest: `product_on_legacy_pin` returns false, and the differences come back.

The test reads no real product name, so the identifier scan needs no split strings. `test_family_differences_are_reported` keeps its own pending case.

- Alternative: keep the two tests with synthetic entries. Rejected, because they repeat one behavior under product names that no longer have entries.

### D3. The linked worktree case uses `self.repo`

The case drops `git clone` and the two `git config --local` calls. It runs the same steps on `self.repo` and on a worktree linked to it:

- tag `v1.2.3`;
- read the config;
- `identity` and `hooks install` in the repository;
- `hooks status` and the two documented `check --ref` calls in the worktree;
- a commit in the worktree with a private committer address, which is rejected with "Disallowed committer";
- `hooks remove` in the worktree, then `hooks status` in the repository, which reports the hooks missing;
- the config read again, unchanged.

Why: `setUp` already gives `self.repo` the local identity the clone received. The checker installs hooks in the common Git directory, which a repository created with `git init` has as well. The clone added no checked behavior. Spike 2 shows that its config is what the `virtiofs` mount loses.

The patch also checks that the case still fails when something breaks. It runs once with `hooks install` removed, so the worktree commit succeeds, and the case must fail. Then the mutation is reverted.

- Alternative: keep the clone and pass the author and committer through the environment. Rejected: in spike 1 the final read of `.git/config` failed anyway, and Git sometimes cannot read its configuration at all.
- Alternative: keep the clone and list `.git` before each step to make the file reappear. Rejected, because it depends on undocumented cache behavior of one host.
- Alternative: point `HULL_TEST_TMPDIR` at `/hull-scratch` only. Rejected as the fix, because the test should pass where the session guidance puts it. The memory still offers it as the workaround for other tests that clone.

### D4. The two spec scenarios keep their names

In "Family reserved-path table", the scenarios "Amber moves off the bundled OpenSpec release" and "Siblings transition off hull-ref-17 onto four-class storage paths" keep their names. Their steps change: a product past the tag that still declares an old path fails the reference test, because no entry covers it. That is the behavior once the entries are gone. The new scenario "Adoption-pending entry follows the product's pin" states the mechanism without a product name.

- Alternative: drop the two scenarios from the MODIFIED block. OpenSpec 2.4.1 refuses this: `openspec validate --strict` reports "MODIFIED … omits scenario(s) the current spec still has", and the archive refuses to apply such a block.
- Alternative: remove the requirement and add it again under a new name. Rejected, because the requirement name is cited in `tests/test_alignment.py` and in the records.

### D5. Documentation and records

- `docs/propagation.md`:
  - In "First adoption with toolchain state", the Amber bullet ends after "the reference removes the matching `ADOPTION_PENDING` entry in `tests/test_alignment.py`". The clause about the test failing until then goes.
  - The paragraph starting "Amber's `.config/openspec` entry" becomes a general paragraph. An entry ties one difference to the product's current tag. The stale-entry test fails only while the product still pins that tag but no longer needs the entry. Once the product adopts a later tag the entry does nothing, and the reference removes it.
- `docs/validation.md`:
  - A new record "Change `clean-alignment-pending-and-privacy-clone` (<date>)" gives the removed entries, the corrected diagnosis with the spike results, the mutation check, the selector output with its `map sha256`, the results and the follow-up.
  - The "Session environment" paragraph of "Privacy test: runner variables (2026-12-21)" gets one sentence pointing to the new record. Its text stays as it is.
- Shared memory:
  - `open-items.md`: the two "Small cleanups" bullets go. The `hull-cobalt` bullet stays. A candidate item records the `virtiofs` clone defect and its possible effect on sessions.
  - `session-environment.md`: a trap entry for `git clone` on the `virtiofs` workspace, with the workaround: `HULL_TEST_TMPDIR` under `/hull-scratch/<topic>/`, or a listing of `<clone>/.git`. The "Shape" line saying `/hull-scratch` is `ext4` becomes "native storage (`ext4` or `xfs`)", from `findmnt` on 2026-12-22.
  - `README.md`: the `Updated:` lines.

## Risks / Trade-offs

- [The wrappers keep the inert entries until their next adoption] → They hide nothing, because no wrapper pins `hull-ref-12` or `hull-ref-17`, and the stale-entry check does not run in a wrapper. The next `hull-ref-*` replaces the file byte for byte.
- [A later entry can stay after its product adopts, as these did] → `docs/propagation.md` states that the reference removes it. The user accepted this when declining a stricter rule.
- [The privacy case no longer runs the commands in a clone, which the guide calls a "pushing clone"] → For the checker and Git hooks, a clone and an initialized repository differ only in remote configuration, which neither reads. The guide does not change.
- [The `virtiofs` defect can hit another test that clones and runs Git more than about 0.8 s later] → Only this case does that today: the shallow clone case runs one command at once. The memory entry names the workaround.

## Migration Plan

Local commits on a branch `clean-alignment-pending-and-privacy-clone` from `hull-core` `main`, merged with `--no-ff`. Roll back by reverting the merge. Nothing is tagged or pushed.
