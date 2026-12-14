# Design

## Context

See proposal.md for the motivation.

**State on 2026-12-14:**

- `hull-core` `main` is `313616e19bf12da7b5f770dedc94fdaa127d17b9`, aligned with `origin/main`. The last tag is `hull-ref-15`, the merge `c16ab0d4b013739314ed63e83b72dedc8f7f7211`.
- The six wrappers are clean, on `main`, aligned with `origin`, and pinned to `hull-ref-15`. None has an active OpenSpec change.

**Dry runs** `python3 -I tools/propagate.py ../<wrapper> hull-ref-15 313616e…`. All six report the same result:

- modified: `.github/scripts/package_release.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `setup/setup.py`, `tests/test_release_packaging.py` and `tests/test_setup.py`;
- no file added, removed or not adopted, and no `review:` line;
- rendered docs: `README.md` and `docs/toolchains.md`;
- the same session checklist: the unit triad, `legacy-names.py`, `--setup-runtime` and `--wrapper`, with the runtime image `localhost/hull-<wrapper>:latest`.

The `migration:` line for `docs/setup.md` appears in five plans and not in `hull-opal`'s. Opal's 76-line guide links to the reference guide and has no tag removal steps.

**Reference changes listed by the plans:**

| Change | Capabilities in the target | Action in the adoption |
| --- | --- | --- |
| `protect-shared-setup-images` | `container-setup` (2 ADDED) | Adopt, in all wrappers except `hull-opal`. |
| `align-toolchain-docs-and-pssa-pin` | `shared-launcher` (1 ADDED, "Analyzer pin follows the powershell toolchain kit") | Adopt, in all wrappers except `hull-opal`. |
| `align-container-sandboxing` | — | None. It is listed only because commit `1db315f` ticked stale checkboxes in its archived `tasks.md`, and its deltas were adopted long ago. |
| The other nine | — | None: their capabilities are `[not in target]`. |

`hull-opal` has neither `container-setup` nor `shared-launcher`; its only spec is `rovo-dev-wrapper`.

**Selector** `python3 -I -B tools/select-tests.py --tag hull-ref-15`, map `0ef556f5…`:

- 110 changed paths;
- the full unit suite;
- ShellCheck, PowerShell, and Python 3.9 compilation of 15 files;
- the checks: `git diff --check`, rendered docs, `legacy-names.py`, `actionlint` on the kit workflows, and 11 strict spec validations;
- the runner modes `--setup`, `--setup-runtime`, `--wrapper` and the default mode.

Earlier sections of `docs/validation.md` hold most of these results. Each archived change since `hull-ref-15` has one.

**Session limitations, as recorded in those sections:**

- The runner modes exit 125, because `localhost/hull-core:latest` is absent and the localhost registry refuses the connection.
- `git fetch` and `git ls-remote` have no SSH.
- About 10 `test_setup` and 39 `test_launcher` failures are environment failures, identical on a clean `main`.

## Goals / Non-Goals

**Goals:**

- `hull-opal`'s plan prints a migration line until its guide carries the shared-images note. The adoption then delivers the same operator guidance to all six wrappers.
- One annotated tag, `hull-ref-16`. Six adoptions pin it, and seven parity tables are identical.
- Each wrapper's record holds its own checks and packaging dry-run, and cites the reference record for the shared tests.

**Non-Goals:**

- Product releases: `VERSION`, `CHANGELOG.md`, `release-smoke.json` and `vX.Y.Z` tags, in the reference and in the wrappers. The `[Unreleased]` entries in `hull-core` already describe the setup change.
- Pushing anything. Running host modes, which are follow-up.
- Changing setup, the shared code, or the removal procedure itself.

## Decisions

### D1. Detect the opal migration by the note's first sentence

`migration_notes()` keeps the current check: a guide that contains `only for a tag that no setup.json names` gets the existing "replace" line. A new check adds a second line, worded for a guide without removal steps, when the guide:

- has no unsafe rule, and
- does not contain `Wrappers share images.`.

The new line reads:

`docs/setup.md does not say that wrappers share setup images: add the reference's note "Wrappers share images." with a link to its manual tag removal (docs/propagation.md, "First adoption after protect-shared-setup-images")`.

The wording is final in the implementation.

The first sentence is a stable marker:

- the five guides that copy the reference text contain it;
- opal's short note starts with it;
- the reference guide contains it, so a reference copy yields no line.

**Alternatives:**

- Detect opal by name or by the link URL. A name check is a wrapper identifier in a tool. A URL check breaks when the adoption rewrites the commit in `docs/setup.md`.
- Document the opal step only in `docs/propagation.md`. That leaves no check, which is what the user asked to fix.

### D2. Opal's note is short and links to the pinned reference section

Opal's guide links to the reference for shared detail; mirror profiles already work that way. It gets a short section with:

- the "Wrappers share images." paragraph, shortened. It covers the shared proxy, engine and toolchain images, records by ID, and why `podman ps` can show another wrapper's tag.
- the rule in one sentence: remove a `setup-*` tag only when no `setup.json` of any wrapper names it or records its image ID. Never use `podman image rm --force`.
- a link to the reference's "Managed installation and launch" section at the `hull-ref-16` commit, where the read-only listing commands live.

`--apply` rewrites the full commit in `docs/setup.md`, so later adoptions keep the link pinned to the adopted tag. Copying the whole bash block would duplicate shared procedure in a guide that deliberately stays short.

### D3. Tag the merge commit of a preparation branch

This follows `docs/propagation.md` step 1 and the `hull-ref-15` precedent (`122013a` merged as `c16ab0d`).

On the branch `release-hull-ref-16` in `hull-core`, make two commits:

1. the opal migration line, with its test and documentation;
2. the release record and the reference parity cell.

Then:

- merge the branch into `main` with `--no-ff`;
- tag the merge commit: `git tag -a hull-ref-16 -m "Reference Hull: tag reused setup images, verify release archives and follow the analyzer kit pin"`;
- verify with `git cat-file -t` (`tag`) and `git rev-parse 'hull-ref-16^{commit}'`.

The OpenSpec change directory stays untracked until the archive, as for `hull-ref-14`. The tagged tree then lists no active release change.

**Before tagging:**

- rerun the six dry runs against the merge commit;
- confirm the shared inventory is still the six files above. Commit 1 touches only `tools/`, `tests/test_propagate.py` and `docs/`, which are not shared.

### D4. `hull-ref-16` is a release

`hull-ref-16` is the tag the wrappers adopt next, so per "Releases" its record is ``## Release `hull-ref-16` (2026-12-14)``. The record:

- names the tags it covers (only `hull-ref-16` since `hull-ref-15`);
- lists every `--full` mode on WSL and on native Linux as pending follow-up.

### D5. Reference checks reuse cited evidence and run the rest

Run what `select-tests.py --tag hull-ref-15` prints after commit 1. The map digest and the path count can change, and the record keeps the printed output.

- **Unit and lint:**
  - the full unit suite;
  - ShellCheck and PowerShell;
  - Python 3.9 compilation, in the Rocky 9 image `b8e4494df188` with `--network=none`.
- **Checks:**
  - `git diff --check`, rendered docs and `legacy-names.py`;
  - `actionlint` when its image is available. Otherwise record it as unavailable and cite the operator Linux host run recorded under `install-kits-from-releases`;
  - the strict spec validations.
- **Runner modes:** run serially; expected exit 125, which is recorded.
- **Packaging dry-run:** the CI-equivalent reference dry-run. It runs `package_release.py --output-dir`, then `sha256sum -c SHA256SUMS`, then `--verify-archives`. It uses `SOURCE_DATE_EPOCH` from the candidate commit, `--source-repository yarilc/hull-core` and `--source-revision <candidate>`.

**Execution:** per the user's instructions, Haiku sub-agents run the independent checks in parallel. Each gets a prepared script outside the repository, with a fixed working directory, a `PATH` without `/usr/local/bin`, a workspace-mounted `HULL_TEST_TMPDIR` and `timeout 590`. The unit suite is split into `test_launcher` and the rest. Each report is checked against its log before recording, and the record names the checks that shared the session engine.

The unit results are compared with the clean-`main` baseline of `protect-shared-setup-images`. A new failure ID caused by the release blocks the tag.

### D6. Wrapper adoption changes carry the applicable deltas

Five wrappers create `openspec/changes/adopt-hull-ref-16` (proposal, design, tasks), following `hull-amber`'s `adopt-hull-ref-13`. Its delta specs are:

- `container-setup`: ADDED "Release tags on reused images" and "Manual tag removal keeps in-use images". The text comes from the reference and its names are generic.
- `shared-launcher`: ADDED "Analyzer pin follows the powershell toolchain kit". The text notes that the wrapper's shared CI workflow carries the pin, and the reference's host unit test enforces it.

The change is validated with `--strict` and archived with sync on the adoption branch, before the commit. `hull-opal` gets no change: no capability applies, and its guide edit is recorded in `docs/validation.md`, as `hull-ref-15`'s adoption was.

### D7. Each wrapper runs its checklist, render check and packaging dry-run

The session runs:

- the printed `Run in the session:` line;
- `python3 -I ../hull-core/tools/render_docs.py --check --target ../<wrapper> --tag hull-ref-16`;
- `git diff --check`;
- strict validation of the synced specs, in the five wrappers;
- the CI-equivalent packaging dry-run on the committed adoption branch, with `--source-repository yarilc/<wrapper>` and `--source-revision <adoption commit>`. This is required by "Adoption carries required wrapper migrations": the release changes the packager and the shipped docs.

The runner modes are expected to exit 125, which is recorded. The six unit triads run in parallel Haiku sub-agents, with one prepared script per wrapper. The runner-mode probes run serially on the shared engine.

The record is the plan's template, filled in. It cites the reference's release section at the tagged commit, keeps `checklist map`, and lists the follow-up as pending.

### D8. Parity after all six merges

`--apply` moves only the wrapper's own adoption cell and the reference cell. After each merge, the wrapper's "Real enforcement" cell gains its session result next to its earlier tags. When all six are merged:

- copy each wrapper row into the other six repositories;
- check that the seven tables are byte-identical: compare the normalized table blocks with `sha256sum`.

The parity edits go to `main` in each wrapper as one commit, "Synchronize family parity for hull-ref-16", as for `hull-ref-15`.

## Risks / Trade-offs

- **[A fixture in `test_propagate` asserts an exact empty migration list for a target with `docs/setup.md`]** → The current list-equality tests use targets without a guide. Run the module in full, and update a fixture only when its target has a guide.
- **[`main` moves before the tag]** → Recheck that `313616e` is an ancestor and rerun the six dry runs on the merge commit before `git tag`.
- **[A tag or `adopt-hull-ref-16` branch already exists]** → Stop and inspect it. `propagate.py` refuses an existing branch.
- **[A wrapper's checklist fails because of shared code]** → Delete its adoption branch and fix the code in the reference under a new tag. The adoptions that already passed stay.
- **[The packaging dry-run needs GitHub metadata]** → Pass the repository and revision explicitly. A failure caused by the environment is recorded as unavailable, with the CI run as follow-up.
- **[The origin `hull-ref-12` check cannot run without SSH]** → Record it as pending follow-up, as in `hull-ref-14` and `hull-ref-15`. The local tag peels to the trusted `48fa126e…`.
- **[Sub-agents misreport results]** → Keep every log in a scratch directory outside the repositories, compare each summary with its log, and remove the directory after recording.

## Migration Plan

1. In `hull-core`, on `release-hull-ref-16`:
   - commit the opal migration line;
   - run the selector checks;
   - commit the release record and the parity cell;
   - merge into `main`, tag, and verify.
2. For each wrapper:
   - dry-run against the tag, then `--apply`;
   - do the guide edit, and the adoption change where there is one;
   - run the checklist, render check and packaging dry-run, and record the results;
   - commit, then merge `adopt-hull-ref-16` into `main`.
3. Synchronize the parity tables in seven repositories and verify them.
4. The user pushes `hull-core` `main`, the tag `hull-ref-16` and the six wrapper `main` branches. The follow-up runs on the hosts.

**Rollback before the push:** delete the local tag and reset the branches. A failed wrapper is discarded with `git switch main && git branch -D adopt-hull-ref-16`.
