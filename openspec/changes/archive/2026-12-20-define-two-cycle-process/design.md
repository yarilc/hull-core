# Design

## Context

See proposal.md, "Why". The state the design builds on:

- **Reference tags.** `docs/propagation.md` step 1 already tags shared work at
  its merge commit. In practice the tags batched several changes: `hull-ref-20`
  covered nine, under its own section "Release `hull-ref-20`", and it ran the
  full modes of `select-tests.py --tag hull-ref-19`.
- **Two meanings of "release".** The "Releases" subsection and the
  `reference-propagation` requirement "Native hosts verify a tag after it is
  created" call a release "the tag the operator picks for the wrappers' next
  adoption". The product release `vX.Y.Z` is defined separately, in
  "Publication checks on GitHub". It is gated by CI and by `release-smoke.json`,
  which `release.yml` checks with `--check-smoke`.
- **Adoptions.** Each wrapper adopted each tag through an OpenSpec change
  `adopt-hull-ref-N`, with spec deltas built by a three-way merge
  (`working-practices.md`).
- **The 2026-12-20 pilot.** It moved four agent CLI pins without OpenSpec:
  - one pin commit, one record commit and a `--no-ff` merge per wrapper;
  - then a commit that removed the superseded `upgrade-*` plan.
- **Version literals in tests.** `hull-cobalt` and `hull-quartz` tests already
  read the CLI pin. The literals remain in these tests:
  - `hull-amber`: `tests/test_image_pins.py` (two mutation cases),
    `tests/test_network_runtime.py:440`;
  - `hull-jade`: `tests/test_image_pins.py` (three), `tests/test_network_runtime.py:505`,
    `tests/test_setup_runtime.py:194,282`;
  - `hull-opal`: `tests/test_runtime.py:48`;
  - `hull-slate`: `tests/test_image_pins.py` (three), `tests/test_network_runtime.py:375`,
    `tests/test_runtime.py:557`, `tests/test_setup_runtime.py:150,234`,
    `tests/image-smoke.sh:9`, plus four lines of its `AGENTS.md`.
- **Pinned versions in specs.** Several main specs name pinned versions. A word
  diff of the 11 set-aside pin plans against their main specs, run on
  2026-12-20 with a scratch script, found the following:
  - nine deltas change only version or digest literals;
  - `upgrade-antigravity-cli` and `refresh-al2023-image-and-mirror` also reword
    their requirements so that they name no version.
- **Harness-private memory.** The Claude Code project memory held only a pointer
  to the shared memory, and it was removed at the user's request on
  2026-12-20. The block line, the memory README and the `family-workspace`
  requirement still allow such a memory.
- **Session constraints.** The wrapper launchers refuse a TCP engine, so the
  runner modes cannot run in this session. At most two containers run at once.

## Goals / Non-Goals

**Goals:**
- One short document that any agent reads to know which kind of work it is
  doing and which steps it needs.
- Pin updates and adoptions without OpenSpec, still verified in the session
  and recorded.
- A release procedure that needs no OpenSpec change and no host run before the
  tag.
- No tool change: `propagate.py`, `adoption-run.sh`, `release-run.sh`,
  `select-tests.py` and `parity.py` keep their interfaces.

**Non-Goals:**
- The update check tool, release `v1.2.0` and the backfill of wrapper
  changelogs since 1.1.0.
- Rewording specs so that they name no version. A literal in a spec stays, and
  is edited in place (D5).
- Kit releases and the kit reference `kit-ref-N`.

## Decisions

### D1. A tag per session of shared work, not pins to `main` commits

The user chose this on 2026-12-20. The tools stay as they are:
- the wrappers' manifests keep naming a tag;
- `propagate.py` and `adoption-run.sh` keep taking two tags;
- the parity table keeps "Adopted `hull-ref-N`".

The cost of a tag was what came with it, not the tag itself: the release
section, full modes over a batch, and an adoption change per wrapper. The tag
now goes on the last merge into `main` of the shared work of one session, and
the work's own record names it. The runs before tagging (`select-tests.py --tag
<previous>`, modes in full) are unchanged, and with one session per tag they
cover only that work.

Alternative: pin `hull-core` `main` commits and tag only at the product
release. Fewer tags, but `propagate.py`, the six manifests, `parity.py`,
`adoption-run.sh` and their tests would change. If tags become a nuisance,
this stays possible later.

### D2. A release is the product release

"Release" now means only `vX.Y.Z`. Its reference is the latest `hull-ref` tag,
which every wrapper pins at the candidates. The host runs move from "the tag
the operator picks" to that reference:
- `release-run.sh` runs at it, on WSL and on the native Linux host;
- `adoption-run.sh` runs for each wrapper from the previous release's
  reference.

Both run after the `vX.Y.Z` tags, as follow-up, because the user chose CI and
the smoke as the gate. The `release-runner` and `adoption-runner` specs are
unchanged: they take a `hull-ref` tag, and the reference tag is one.

The release record is a section "Product release `vX.Y.Z` (date)" of `hull-core`
`docs/validation.md`. The `v1.1.0` record was a workspace-history change. A
section keeps the record beside the reference records it cites, and the
release needs no change directory.

Alternative: gate the tag on the host runs. More assurance, but the release
waits for two hosts and for any failure of the environment. The user did not
choose it.

### D3. What separates a planned change from a maintenance update

The test is whether the behavior that a requirement states changes. A pin, an
adoption, or a fix to tests, documentation or records changes none, so it is a
maintenance update. The same pin can be a planned change when its new release
changes stated behavior: a new provider host, or a new Node.js line that
`shared-runtime-base` names.

A maintenance update keeps the commit shape of the pilot:
1. the edit commits (for example "Pin Codex 0.179.0");
2. the record commit, with the changelog entry in the edit commit;
3. a `--no-ff` merge "Merge <subject>".

An adoption keeps its five commits (`working-practices.md`). The shapes are
practices, so they go in the shared memory and not in a spec.

### D4. Adoption deltas go into the wrapper's main specs

Without an adoption change, there is no delta to archive in the wrapper. The
adoption branch edits the wrapper's main specs directly, with the three-way
merge already described in `working-practices.md`. The record names each
reference change and each capability it touched. The reference change was
reviewed in `hull-core`, so the wrapper only transcribes it. A wrapper decision
that the reference cannot describe, such as the form of a removed hook's
replacement, makes the adoption a planned change in the wrapper.

### D5. Versions that requirements name are edited in place

Two options for a requirement that says, for example, "For `agy` 1.5.25, …":
- reword it once so that it names no version, as two of the set-aside plans
  did. Every such spec in 17 repositories would need a planned change;
- edit the literal in the maintenance update that moves the pin, and name the
  line in the record.

The second keeps the evidence: the requirement still says which release the
hosts were measured on. It needs no rewording now. The two plans' rewordings
are dropped. A later planned change can still reword a spec when it touches
the requirement for another reason.

### D6. Changelog entries

These come from Keep a Changelog, which every product's `CHANGELOG.md` already
cites:
- an entry goes under `## [Unreleased]`, `### Added`, `### Changed` or
  `### Fixed`, in the merge that changes what the product ships;
- an adoption adds the reference's entries from its range that apply to the
  wrapper, worded for it. A `hull-core` entry about `hull-core`'s own image
  does not apply;
- at the release, the section becomes `## [X.Y.Z]`, and an empty
  `## [Unreleased]` heading stays above it.

`package_release.py` reads only `## [X.Y.Z]`, so the empty section changes
nothing in the notes. `hull-cobalt` and `hull-slate` get their `[Unreleased]`
heading with their first entry. The backfill since 1.1.0 belongs to `v1.2.0`.

### D7. Where the process is written

- `docs/release-cycles.md` (new, in `hull-core`) is the entry point, about two
  pages:
  - both cycles, with an ASCII diagram;
  - the two kinds of work and their steps;
  - pins in batches and pinned versions in specs;
  - the changelog rule;
  - the release steps, gate, record and host runs;
  - patch releases.

  It links to `docs/propagation.md` for the mechanics, and does not copy them.
- `docs/propagation.md` changes these parts:
  - "1. Decide whether a new tag is needed": a tag per session of shared work,
    whose record is the work's own;
  - "Releases": the product release's reference and the host runs after the
    tags;
  - "Publication checks on GitHub": starts by pointing to the release steps;
  - steps 2 to 5: the adoption is a maintenance update and applies its deltas
    and changelog entries;
  - "Applying a pin in the reference": pins in batches, the changelog entry,
    and versions in specs.
- `AGENTS.md`:
  - The "Change workflow and validation environments" section is copied to the
    seven by `parity.py sync`. It gains a first bullet on the two cycles and
    the two kinds of work, pointing to `hull-core` `docs/release-cycles.md` as
    code text, not a link: the section is identical in the seven repositories,
    and a relative link would not resolve in a wrapper.
  - Its "After closure" bullet says "once per product release, after its tags,
    at the reference tag every wrapper pins".
  - Its first paragraph speaks of work, a planned change or a maintenance
    update, instead of only a change.

### D8. Instructions only in shared areas

- The block line "an agent's private memory only points to it" becomes "Agents
  keep no harness-private memory: every instruction lives in `AGENTS.md` or in
  this memory". `parity.py sync` writes it into the 17 repositories and the
  workspace root.
- The memory README rule follows.
- The user's global Claude Code instructions file is the user's. Its rules are
  already in shared areas, all but one:
  - the language rule is in the block;
  - Podman for missing tools, host absolute paths and `/toolchains/toolchains.md`
    are in `session-environment.md`;
  - parallel checks on a faster model are in the section.

  The missing one is the model: for Claude Code, the faster model is Haiku.
  It goes into `working-practices.md`, "Subagent runs", naming the harness.
  The design does not edit or empty the user's file.

### D9. How the tests read the pin

- Each runtime module reads the pin where it checks the version, the way
  `hull-quartz` reads `.version`. It applies a one-line regular expression to
  `ROOT / 'Containerfile'`, for example `^ARG CODEX_VERSION=(\S+)$`. Runtime
  modules do not import `test_image_pins`, so the modules stay independent. No
  new file is added, so no area map entry is needed.
- `hull-opal` compares the full pinned value, `1.3.43-stable`, which
  `acli --version` prints.
- The edited mutation cases of `test_image_pins.py` take the current pin
  from the recipe they already parse (`pins()`). Their diverging version is
  one patch number higher. A synthetic mismatch may also use a fixed value
  distinct from the current pin. This preserves the existing mismatch
  cases in `hull-opal` and `hull-cobalt`.
- `hull-slate`'s `tests/image-smoke.sh` runs inside the session, where the
  `Containerfile` is not mounted. `tests/test_runtime.py` passes
  `EXPECTED_OPENCODE_VERSION` beside `EXPECTED_UID`.
- `hull-slate` `AGENTS.md` names the pin location instead of `2.4.4`. Its lesson
  about the `SHA256SUMS` entries of 2.4.4 stays, because it is history.

### D10. Verification in the session

- **`hull-core`:**
  - what `python3 -I tools/select-tests.py` prints for the changed files;
  - `python3 -I tools/parity.py check`, all three items, after the sync;
  - `openspec validate --strict`;
  - legacy-names, `git diff --check`, and the packaging dry-run with
    `--verify-archives`.
- **Each wrapper:** the host unit modules `tests.test_image_pins`,
  `tests.test_agent_profile`, `tests.test_network_policy`,
  `tests.test_alignment` and `tests.test_reference_copy`, compared with `main`
  as in the pilot's script. Then the following checks:
  - `py_compile` of the changed runtime modules;
  - the strings that the changed runtime tests now expect, evaluated against
    the `--version` outputs recorded on 2026-12-20, and for `hull-slate`
    against `opencode v2.4.4` from its `AGENTS.md`;
  - a bump rehearsal: in a disposable copy under `.scratch/`, move the pin and
    the policy's `tested.cli`, with `hull-slate`'s URLs and checksums too, and
    rerun the unit modules unchanged. This shows the spec scenario "Agent CLI
    bump". `hull-cobalt` and `hull-quartz` get the same rehearsal, as the
    baseline the others match;
  - the packaging dry-run, legacy-names and `git diff --check`.
- **The runner modes** that run the changed runtime tests, `--network`,
  `--setup-runtime` and the default mode, are unavailable in the session. The
  record says why, and their follow-up resolves to the next product release's
  `adoption-run.sh`.
- **Every proposed branch:** `privacy.py check --ref`.
- **Parallel runs.** Unit runs go to parallel Haiku subagents. Each gets a
  prepared script, its own scratch directory and its own log, under
  `.scratch/two-cycle/`. Every report is checked against its log.

## Risks / Trade-offs

- **[Risk] A maintenance update hides a behavior change.** For example, a pin
  whose new release needs a new host.
  → **Mitigation:** the update check's inventory and changelog review come
  first. A changed host or interface makes the work a planned change
  (release-cycles, "Pin update with a new host").
- **[Risk] Main specs edited without a change drift from the record.**
  → **Mitigation:** the record names each line edited in place and each
  reference change transcribed. Spec validation runs in the update.
- **[Risk] More tags.** One per session of shared work, where one tag used to
  cover nine changes.
  → **Mitigation:** tags cost a line each, and the host runs are per product
  release. If the count becomes a nuisance, D1's alternative stays available.
- **[Risk] A defect found only by the host runs ships in `vX.Y.Z`.**
  → **Mitigation:** the smoke covers setup, version and an offline session on
  both architectures. The host runs follow within the release, and a patch
  release ships the fix. The user accepted this trade-off for speed.
- **[Risk] Changelog entries are forgotten in the continuous cycle.**
  → **Mitigation:** the record template and the release step check every
  product's `[Unreleased]` section before the version is set. The `v1.2.0`
  backfill shows the cost of skipping it.
- **[Trade-off] The block line changes in 17 repositories,** for one sentence.
  The parity tool writes it, and each repository commits it on the change
  branch.

## Migration Plan

1. In `hull-core` on the branch `define-two-cycle-process`:
   - the documents;
   - the `AGENTS.md` block and section;
   - the shared memory;
   - the record.
2. `parity.py sync`. In each of the other 16 repositories, commit the synced
   `AGENTS.md` on a branch of the same name. In the four wrappers, also commit
   the test changes and the record on it.
3. Verify (D10), then merge each branch with `--no-ff`. The user pushes the 17
   `main` branches. No tag and no version change.
4. Work in flight follows the new rules from the merge on:
   - **OpenCode and Antigravity recheck** (from 2026-12-21T09:22Z): maintenance
     updates that remove `upgrade-opencode` and `upgrade-antigravity-cli`.
     Antigravity edits `1.5.25` in its `network-egress` spec in place (D5).
   - **`hull-ref-20` proxy recheck:** if it fails, a maintenance update fixes
     it under `hull-ref-21`, and the wrappers adopt it as maintenance updates.
   - **`hull-ref-20` host runs:** they resolve to the record of `v1.2.0`.
   - **The nine kit plans** are removed by the maintenance updates that apply
     their pins. `migrate-hull-runtime-node24` stays planned.
5. Rollback: revert the merge in each repository. The change touches
   documents, records, the memory and per-wrapper tests, with no tool or
   shared file.
