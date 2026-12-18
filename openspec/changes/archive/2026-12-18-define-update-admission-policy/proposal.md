# Proposal

## Why

The family has no written rule for choosing which upstream release replaces a pinned input. Past updates applied an unwritten practice, "the newest stable release at least 72 hours old", which appears only in validation records. Toolchain kits follow a different rule, "the latest available patch release", in the `toolchain-releases` spec. Neither rule looks at what the vendor published after the candidate. On 2026-12-18 an age-only rule would have picked Claude Code 2.1.351, whose regressions from 2.1.348 and 2.1.349 the next release, 2.1.352, fixed. That evening it would also have admitted OpenCode 2.6.0, after three follow-up releases had shipped within 27 hours. Neither rule says how an urgent security or critical fix gets in.

The user wants a policy that puts stability and security first. It should exclude unstable builds, builds that are too new, and builds that a recent hotfix supersedes. It should read changelogs and documentation before it admits a release, and always consider emergency fixes for critical defects and security problems.

## What Changes

- **New family-wide policy.** It covers every pinned upstream input of the seventeen repositories:
  - agent CLIs;
  - base, auxiliary and toolchain images;
  - kit components;
  - locked packages;
  - pinned GitHub Actions.

  A pin changes only to a release that the policy admits. A release is admitted when it:
  - is a general-availability build, taken from the vendor's stability or LTS channel where one exists; nightly, canary, alpha, beta, release candidate, preview, insiders, next, dev, test and snapshot builds are excluded;
  - has not been withdrawn: not deprecated, unpublished, yanked, retracted or removed by its vendor;
  - has been public for at least 36 hours;
  - is settled: no release published in the last 36 hours fixes a defect that the candidate brings in after the current pin;
  - has passed a review of the release notes, changelogs, upgrade notes, known issues and security advisories, from the current pin up to the newest published release.
- **Emergency fixes are always considered.** Every check looks for releases that fix a security vulnerability or a critical defect. When the defect affects the family's use of the current pin, the fixing release can be admitted before its 36 hours or its settling. It must still be a general-availability release, it must not be withdrawn, it must pass the review, and an independent vendor source must confirm the fix. The record names the conditions it waived, and a recheck follows once the 36 hours have passed.
- **Support windows are reported.** Each check reports pinned inputs whose release line is out of security support, or loses it within 180 days. Two examples today: the guard compiler's Alpine 3.20 has been out of support since 2026-04-01, and Debian 12 now relies on LTS support. Such an input moves to a supported line through its own change.
- **Every check leaves a record:** the check time, the candidates, every exclusion with its reason, the sources read, and the choice.
- **Kit release rule.** `toolchain-releases` changes from "the latest available patch release" to "the newest admitted patch release" of each declared line.
- **Procedure and pointer.**
  - The procedure moves to a new section of `docs/propagation.md`, with current names.
  - The stale "Updating pinned image inputs" section of `docs/validation.md`, which still uses pre-rename names, becomes a pointer to it.
  - The "Family workspace" block of `AGENTS.md` gains one rule that points every agent to the policy.
- **First dry run.** The procedure runs once, at closure. It records the admissible candidates of every pinned input without changing any pin. Actual updates follow in their own changes.

## Capabilities

### New Capabilities

- `upstream-update-admission`: how a pinned upstream input of any family repository may change:
  - the admission conditions;
  - the changelog and documentation review;
  - the emergency path for security and critical fixes;
  - the support-window report;
  - the record that every check leaves.

### Modified Capabilities

- `toolchain-releases`: "Current upstream pins at release" now pins the newest admitted patch release of each declared line, and the newest admitted digest for image sources, instead of the latest available one.
- `family-workspace`: adds a requirement that the family workspace block direct agents to the update admission policy.

## Impact

- **`hull-core`:**
  - `docs/propagation.md`, with a new section;
  - `docs/validation.md`, where the stale procedure section becomes a pointer and the dry-run record is added;
  - the `AGENTS.md` block;
  - at archive time, `openspec/specs/upstream-update-admission/spec.md`, `toolchain-releases/spec.md` and `family-workspace/spec.md`.
- **The six wrappers and the ten toolchain kits:** the `AGENTS.md` block only, through `tools/parity.py sync`.
- **The workspace root's `AGENTS.md`:** unversioned, updated by the same sync.
- **No code, image, pin or test change.**
  - The policy relies on review: no tool enforces it.
  - `docs/propagation.md` is already a source-only document for the release packager.
- **Later work this policy governs, each in its own change:**
  - the agent CLI bumps;
  - the reference image pins;
  - the kit refresh;
  - the GitHub Actions move to the Node 24 majors;
  - the guard compiler and Debian line moves.
