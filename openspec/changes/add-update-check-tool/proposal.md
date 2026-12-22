# Proposal

## Why

Every update check so far has been written from scratch. That includes the
family-wide dry run of 2026-12-18, the agent CLI checks of 2026-12-20 and
2026-12-21, the check for product release v1.2.0 (2026-12-20) and the kit
check of 2026-12-21. Each time, an agent rebuilt the list of pinned inputs by
hand, wrote query scripts under `.scratch/`, ran them, and deleted them once
the record was written, as "Running a check" in `docs/propagation.md` asks.
The list was never the same twice. For example, the v1.2.0 check covers the
PowerShell lint image's base and PSScriptAnalyzer, but has no row for the
PowerShell 7.6.11 that `tools/powershell.sh` pins.

The periodic cycle starts every product release with a family update check
(`release-cycles`). The policy's design (`define-update-admission-policy`)
set aside a checking tool "for now", to be built later on top of the record
format. `define-two-cycle-process` named it as the next change.
The mechanical conditions of the policy repeat at every check:
- the current pins;
- the releases after them, with their publication times;
- general availability, the stability channel, withdrawals and the 36 hours;
- the pending times and the support windows.

The judgments are the part that needs a reader: the changelog review, the
family's use, and whether a younger release is a hotfix.

## What Changes

- **A central inventory**, `tools/update-inputs.json` in `hull-core`, of every
  pinned upstream input of the 17 family repositories. These are the inputs
  that "Updating pinned upstream inputs" lists:
  - agent CLIs and base images;
  - the auxiliary images and test samples of `hull-core`;
  - kit components and kit images;
  - locked packages;
  - GitHub Actions.

  Each input names the following:
  - its owner location and the copies of that location in other
    repositories;
  - the pattern that reads its current pin;
  - its source and its release line or stability channel;
  - its support window, with the vendor page.
- **A tool**, `tools/update-check.py` (standard library, Python 3.9 or
  later), with two commands:
  - `inventory`, offline. It reads the current pins from the sibling
    checkouts. It reports a pin that the files hold but the inventory does
    not declare, a declared location whose pattern no longer matches, and a
    copy that differs from its owner, such as a wrapper that has not yet
    adopted a reference tag.
  - `check`, online. It queries each input's source. It applies the
    mechanical conditions: general availability, the stability channel,
    withdrawals, and 36 hours by the later publication time. It computes
    when a pending release becomes a candidate, and reports the support
    windows that are past or end within 180 days. It marks for the review
    the younger releases after a candidate, the bursts, and the advisories
    against the current pin, and it lists the release notes to read. It
    prints a draft record in the format of "Recording a check", and the
    same data as JSON.
- **Review stays with the agent.** The tool never decides an admission and
  never edits a repository. Its "Decision" column names the candidate as
  waiting for review, or says that nothing newer exists. An agent reads the
  notes, judges the family's use and hotfixes, completes the record, and
  applies the pins through the continuous cycle.
- **No guessing.** A query that fails or is refused marks its input as
  unavailable, with the reason, and the command exits non-zero. The tool
  never fills a gap from an older answer.
- **Scopes.** `--group products|kits`, `--repo` and `--input` narrow a run.
  A run for one wrapper's agent CLI and a full release check use the same
  tool.
- **Guidance.**
  - `docs/propagation.md` ("Running a check", "Recording a check") and
    `docs/release-cycles.md` (product release step 1, "Pin batches")
    start every check from the tool's draft.
  - The shared memory's "Two-cycle process follow-up" moves on.
- **No reference tag and no product version.** `tools/` is neither in the
  shared inventory nor in the product archives. The change edits only
  `hull-core`, and it reads the other 16 checkouts without writing to them.

## Capabilities

### New Capabilities

- `upstream-update-check`: the inventory of pinned upstream inputs. It
  covers the following:
  - the coverage check of the inventory against the repositories;
  - the mechanical conditions that the tool applies, and what it leaves to
    the review;
  - the draft record and its JSON form;
  - the handling of failed queries;
  - the check that every family update check starts from.

### Modified Capabilities

None. The admission policy (`upstream-update-admission`) and the cycles
(`release-cycles`) keep their requirements. The tool implements the policy's
mechanical conditions and its record format, and it changes neither.

## Impact

- **`hull-core`:**
  - `tools/update-check.py` and `tools/update-inputs.json` (new);
  - `tests/test_update_check.py` and `tests/fixtures/update-check/` (new);
  - `tools/test-areas.json`;
  - `docs/propagation.md`, `docs/release-cycles.md` and `docs/validation.md`;
  - the shared memory (`open-items.md`, `status.md`);
  - at the archive, `openspec/specs/upstream-update-check/spec.md`.
- **The six wrappers and the ten kits:** no file changes. The tool reads
  their checkouts.
- **Network:** `check` needs direct HTTPS access to the registries and
  vendor sites that the policy's source table lists, and to OSV. In an
  offline or mirror session it reports every input as unavailable.
  `inventory` and the tests need no network.
- **Out of scope:**
  - applying admitted pins: each repository keeps its own procedure;
  - the next family update check itself, which runs when the user asks for a
    release or a check;
  - reading or summarizing changelogs;
  - lifecycle dates from an aggregator: the inventory keeps the vendor dates;
  - the kit release procedure (`toolchain-releases`).
