# Design

## Context

See `proposal.md` for motivation.

**State on 2026-12-14:**

- `hull-core` `main` is `42711efae166a51d77b2bcb6d6d19ef2fccec7ed`, aligned with `origin/main` (hosted CI green). The last reference tag is `hull-ref-16` (`86ad198e8a977bd05f23b7e760fb37a5a2cbcad1`).
- All six wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, `hull-slate`) are clean on `main...origin/main`, pinned to `hull-ref-16` (`86ad198e8a977bd05f23b7e760fb37a5a2cbcad1`), with no active OpenSpec changes.

**Dry runs** (`python3 -I tools/propagate.py ../<wrapper> hull-ref-16 HEAD`) all exit 0 and report:

- `modified`: `setup/setup.py`, `tests/test_setup.py`;
- `added`: none, `removed`: none, `not adopted`: none, no `review:` lines;
- `rendered docs`: `README.md`, `docs/mirrors.md`, `docs/toolchains.md`;
- `Run in the session`: unit triad (`tests.test_reference_copy`, `tests.test_alignment`, `tests.test_agent_profile`), `legacy-names.py`, `--setup-runtime`, `--wrapper` (`Images needed: localhost/hull-<wrapper>:latest`);
- `checklist map`: `tools/test-areas.json sha256 0ef556f5255e45fa60e794d8efad6eff0e90dae73c8b413eccfaff527ed5096e`;
- `migration:` identical across all six wrappers (including `hull-opal`):
  `docs/setup.md still says wrappers share setup image IDs: replace its shared-images note with the reference's text starting with "Each wrapper owns its setup image IDs." (docs/propagation.md, "First adoption after isolate-wrapper-setup-images")`.

**Reference changes listed by the plans:**

| Change | Capabilities in target | Action in adoption |
| --- | --- | --- |
| `isolate-wrapper-setup-images` | `container-setup` (1 MODIFIED, 1 ADDED) | Adopt in `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`; `[not in target]` in `hull-opal`. |
| `document-upgrade-shared-store-reset` | `container-setup` (1 ADDED) | Adopt in `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`; `[not in target]` in `hull-opal`. |
| `release-hull-ref-16` | none | No spec action. |

**Selector** (`python3 -I tools/select-tests.py --tag hull-ref-16`, map `0ef556f5...`):

- 27 changed paths since `hull-ref-16`;
- Unit tests: `python3 -B tools/parallel_tests.py`;
- Lint: Python 3.9 compilation (Rocky Linux 9 image) of `setup/setup.py`, `tests/test_propagate.py`, `tests/test_setup.py`, `tools/propagate.py`;
- Checks: `git diff --check`, `python3 -I tools/render_docs.py --check`, `python3 -I tools/legacy-names.py`, `openspec validate container-setup --strict --type spec`;
- Runner modes: `--setup`, `--setup-runtime`, `--wrapper`.

**Session constraints (consistent with `Release hull-ref-16`):**

- Runner modes exit 125 when `localhost/<wrapper>:latest` is absent and the localhost registry refuses connection.
- `git ls-remote` / `git fetch` have no SSH in the session (`hull-ref-12` is verified locally at `48fa126e3ee389b7012e8659591aa3aa975ce750`; remote check stays pending follow-up).
- Full `hull-core` unit discovery on `aarch64` with `/tmp` `noexec` has known environment-only failures matching the `hull-ref-16` baseline; any new failure ID caused by the release blocks the tag.

## Goals / Non-Goals

**Goals:**

- Cut one annotated reference tag `hull-ref-17` in `hull-core` with a complete release validation record and packaging dry-run.
- Propagate `setup/setup.py`, `tests/test_setup.py`, and rendered `README.md`, `docs/mirrors.md`, and `docs/toolchains.md` to all six wrappers on branch `adopt-hull-ref-17`.
- Carry both wrapper-owned `docs/setup.md` updates (`isolate-wrapper-setup-images` and `document-upgrade-shared-store-reset`) cleanly into all six wrappers, clearing `migration_notes()` everywhere.
- Sync `container-setup` specs in the five wrappers that define it, run every wrapper's checklist and release archive dry-run, merge all six adoptions locally, and synchronize byte-identical seven-row parity tables across all seven repositories.

**Non-Goals:**

- Editing `setup/setup.py`, `tools/propagate.py`, or any shared code (already tested, merged, and CI-green on `hull-core` `main`).
- Cutting product releases (`VERSION`, wrapper `CHANGELOG.md`, `release-smoke.json`, or `vX.Y.Z` tags).
- Pushing branches or tags to GitHub, or executing WSL / native Linux host follow-up runs (`adoption-run.sh` / `--full` host runs).

## Decisions

### D1. Tag the merge commit of preparation branch `release-hull-ref-17` with no pre-tag code changes

Follow `docs/propagation.md` step 1 and the `hull-ref-16` precedent:

1. Branch `release-hull-ref-17` from `hull-core` `main` (`42711ef`).
2. Run the selector checks (`select-tests.py --tag hull-ref-16`) and the reference packaging dry-run.
3. Add `## Release \`hull-ref-17\` (2026-12-14)` at the top of `docs/validation.md` (covering `hull-ref-17` since `hull-ref-16`, citing operator real-Podman 6.2.0 verification from `isolate-wrapper-setup-images` alongside session results, and listing `--full` WSL/native Linux host runs as pending follow-up) and update the `hull-core` parity cell in `docs/network-contract.md` to `hull-ref-17`. Commit `"Prepare the hull-ref-17 reference release"`.
4. Leave `openspec/changes/release-hull-ref-17/` untracked until archival after parity synchronization so the tagged tree carries no active release change.
5. Merge `release-hull-ref-17` into `main` with `--no-ff` (`"Merge reference preparation for hull-ref-17"`), rerun the six dry runs against the merge commit to confirm the same two modified shared files (`setup/setup.py`, `tests/test_setup.py`), and create the annotated tag:
   `git tag -a hull-ref-17 -m "Reference Hull: isolate per-wrapper setup image IDs and document shared-store upgrade reset"`.

**Alternatives:**
- Tag `42711ef` directly without a release preparation commit: breaks `docs/propagation.md` step 1, which requires the release validation record and `hull-core` parity cell to be present in the tagged commit so wrappers can cite the tagged commit.

### D2. Execute reference and wrapper unit checks in parallel Gemini Hydrogen (`flash`) sub-agents

- Run the reference unit suite (split into balanced groups with private `0700` `HULL_TEST_TMPDIR` outside `/tmp`, plus `TMPDIR` on workspace storage where `noexec` `/tmp` interferes) and Python 3.9 compilation (in cached Rocky Linux 9 image `b8e4494df188` with `--network=none`) alongside static checks and the reference packaging dry-run.
- Compare reference unit failure IDs directly against the `hull-ref-16` baseline (`74` environmental failure IDs recorded in `docs/validation.md`); any regression blocks the tag.
- Run the six wrapper unit triads (`tests.test_reference_copy`, `tests.test_alignment`, `tests.test_agent_profile`) in parallel `flash` sub-agents, while running `--setup-runtime` and `--wrapper` probes serially on the shared engine. Check every sub-agent report against raw command output before recording in `docs/validation.md`.

### D3. Apply both `docs/setup.md` operator migrations on the same adoption branch

Each wrapper owns its `docs/setup.md`, so `--apply` updates tag/commit references while both guide changes are edited manually on `adopt-hull-ref-17`:

- **Five wrappers with full guides (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`):**
  1. Replace the `"Wrappers share images."` section through the `podman image rm --force` warning with the reference's text from `"Each wrapper owns its setup image IDs."` through the updated untag warning, keeping the wrapper's name wherever referenced.
  2. Immediately after `"To install updated source, run setup from the reviewed updated checkout..."` under `## Managed installation and launch`, insert the reference's consolidated shared-store upgrade reset checklist (`"Shared host stores are not guaranteed backward-compatible across Hull upgrades..."`), replacing `hull-core` with the wrapper's command name (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`).
- **`hull-opal` (short guide):**
  1. Replace the `"Wrappers share images."` paragraph under `## Setup images` with a short note starting with `"Each wrapper owns its setup image IDs."` covering per-wrapper `io.hull.product` image IDs with shared filesystem layers, the ID-safe manual `setup-*` tag removal rule across retained releases and pre-migration installations, and the link to `hull-core`'s `"Managed installation and launch"` section at the `hull-ref-17` commit.
  2. Add a concise shared-store upgrade reset reminder naming `--hull-toolchain`, `--hull-mirror`, and `--hull-acl` (noting that backward compatibility across Hull upgrades is not guaranteed and that wrapper credentials and persistent toolchain state are preserved) with a link to `hull-core`'s `"Managed installation and launch"` section at the `hull-ref-17` commit.

Verify `migration_notes()` returns `[]` for all six wrappers and `legacy-names.py` exits 0 everywhere.

### D4. Wrapper OpenSpec adoption changes (`adopt-hull-ref-17`) where `container-setup` exists

- `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, and `hull-slate` each create `openspec/changes/adopt-hull-ref-17` (`proposal.md`, `design.md`, `tasks.md`, `specs/container-setup/spec.md`) following `adopt-hull-ref-16`:
  - `MODIFIED`: `Manual tag removal keeps in-use images` (carrying the exact updated text and five scenarios from `hull-core`);
  - `ADDED`: `Per-wrapper setup image identity` (4 scenarios);
  - `ADDED`: `Upgrade documentation covers shared-store reset` (3 scenarios).
- Strictly validate (`openspec validate adopt-hull-ref-17 --strict`) and archive with spec sync into `openspec/specs/container-setup/spec.md` on the adoption branch before committing.
- `hull-opal` has only `rovo-dev-wrapper` (no `container-setup` spec), so it gets no OpenSpec change and records both `docs/setup.md` edits in `docs/validation.md`, matching `hull-ref-16`.

### D5. Mandatory release packaging dry-runs for changed shipped documentation

Per `reference-release-adoption` ("Adoption includes a release documentation change"), because `hull-ref-17` modifies shipped documentation (`docs/setup.md`, `docs/mirrors.md`, `docs/toolchains.md`, and `README.md`) in `hull-core` and all six wrappers:

- Run the CI-equivalent packaging dry-run (`SOURCE_DATE_EPOCH` from the candidate/adoption commit, `package_release.py --output-dir`, `sha256sum -c SHA256SUMS`, `--verify-archives` with `--source-repository yarilc/<repo>` and `--source-revision <commit>`) in `hull-core` and in every wrapper, writing temporary archives outside the repositories and cleaning them up afterward.
- Record the verified commit, archive count, and dry-run result in each repository's `docs/validation.md`.

### D6. Synchronize identical parity tables across all seven repositories after the six merges

After all six `adopt-hull-ref-17` branches are merged into each wrapper's local `main`:

- Update `hull-core`'s `"Real enforcement"` cell with the `hull-ref-17` summary and each wrapper's `"Real enforcement"` cell with its `hull-ref-17` adoption summary (preserving every earlier tag and result).
- Copy the resulting seven rows identically into `docs/network-contract.md` in all seven repositories and verify identical SHA-256 across all seven normalized tables.
- Commit `"Synchronize family parity for hull-ref-17"` directly on `main` in each wrapper and through a short branch (`sync-parity-hull-ref-17`) merged with `--no-ff` into `hull-core` `main`.

## Risks / Trade-offs

- **[`main` moves or working tree is dirty in any repository before execution]** → Confirm clean trees and expected commits (`42711ef` in `hull-core`, `hull-ref-16` in all six wrappers) before creating branches or tagging.
- **[`adopt-hull-ref-17` branch or `hull-ref-17` tag already exists]** → Check before starting; `propagate.py` refuses an existing adoption branch.
- **[A wrapper's `docs/setup.md` misses either the image-identity migration or the shared-store reset checklist]** → Verify `migration_notes()` returns `[]` AND grep each wrapper's `docs/setup.md` for both `"Each wrapper owns its setup image IDs."` and `"Shared host stores"` (or `"shared host stores"` in `hull-opal`) plus `--hull-toolchain`, `--hull-mirror`, `--hull-acl`.
- **[Broken anchor or unpinned commit link in `hull-opal/docs/setup.md`]** → Verify the commit hash in `hull-opal/docs/setup.md` equals `git rev-parse 'hull-ref-17^{commit}'` and passes `package_release.py --verify-archives`.
- **[Origin `hull-ref-12` check and hosted CI cannot run without SSH/network]** → Verify `hull-ref-12` locally (`48fa126e3ee389b7012e8659591aa3aa975ce750`) and record remote verification, push, and WSL/native Linux host runs (`adoption-run.sh` and `--full`) as pending follow-up.

## Migration Plan

1. In `hull-core` on branch `release-hull-ref-17`: run selector checks and packaging dry-run, commit `docs/validation.md` and `docs/network-contract.md`, merge `--no-ff` into `main`, verify six dry runs against the merge commit, and create annotated tag `hull-ref-17`.
2. In the five full-guide wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`): dry-run then `--apply`, update `docs/setup.md` (both migrations), archive `adopt-hull-ref-17` with `container-setup` spec sync, run checklist + render check + packaging dry-run, record in `docs/validation.md`, commit, and merge into local `main`.
3. In `hull-opal`: dry-run then `--apply`, update `docs/setup.md` (short image-identity note + shared-store upgrade reminder pinned to `hull-ref-17`), run checklist + render check + packaging dry-run, record in `docs/validation.md`, commit, and merge into local `main`.
4. Synchronize identical seven-row parity tables across all seven repositories and verify SHA-256 equality, clean working trees, and byte-identical shared files.
5. Operator pushes `hull-core` `main`, tag `hull-ref-17`, and the six wrapper `main` branches, then runs host follow-up.

**Rollback before push:** delete local tag `hull-ref-17` and reset local branches; discard any individual wrapper adoption with `git switch main && git branch -D adopt-hull-ref-17`.
