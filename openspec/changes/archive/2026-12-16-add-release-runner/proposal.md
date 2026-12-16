# Proposal

## Why

Every release needs host runs on WSL and on the native Linux host. Each of
these runs every mode of `python3 -I tools/select-tests.py --full` in full
(`reference-propagation`, "Native hosts verify a tag after it is created").
Wrapper adoptions have `tools/adoption-run.sh` for this. The reference's own
release runs have no runner. The operator follows a hand-written list in a
file outside the repositories (`followup-hull-ref-16.txt` §3), with these
steps:

- build three images;
- export a private `HULL_TEST_TMPDIR`;
- run thirteen commands, then ten runner modes in a loop;
- pack the logs.

The release host runs of `hull-ref-16`, `hull-ref-17` and `hull-ref-18` are
all still pending. The list is long, so it is easy to stop halfway or to run
it on the wrong commit. It also records no environment, no skip reasons and no
image list, which an adoption run does.

## What Changes

- **New reference runner, `tools/release-run.sh`.** It runs as
  `bash tools/release-run.sh [--only <name>[,<name>...]] <tag>`. It is the
  sibling of `tools/adoption-run.sh` for the reference itself:
  - it refuses before anything runs unless the checkout is clean and its
    `HEAD` is the commit of the annotated release tag;
  - it records the environment;
  - it builds the runtime, guard toolchain and engine images from the
    checkout;
  - it runs every unit, lint, check and mode entry that the full tier selects,
    each into its own log, also after a failure;
  - it lists the manual steps without running them;
  - it writes a summary with exit statuses and skip reasons, and packs one new
    archive per run.

  Its exit status is zero only when everything passed.
- **Shared runner code.** The preflight, the archive, the summary, the skip
  parsing and the choice between the host Python and the runtime image move
  from `tools/adoption-run.sh` into `tools/run-common.sh`, which both runners
  source. `adoption-run.sh` behaves as before, and its tests stay unchanged.
- **Selector checklist.** `tools/select-tests.py --checklist` prints the
  selection as tab-separated `kind`, `name` and `command` lines, the shape
  `tools/propagate.py --checklist` already prints. The runner reads this
  output instead of a hand-written list.
- **Workspace checks.** `tools/test-areas.json` gains an optional
  `workspace_checks` list. It names the checks that need every sibling
  checkout beside `hull-core`, which today means only `guidelines`
  (`python3 -I tools/parity.py check block section`, added by
  `add-family-parity-tool`). The selector still prints such a check under
  "Checks", because sessions hold the whole workspace. `--checklist` gives it
  the kind `workspace`, and the runner lists it as not run, without effect on
  the result. A release host usually lacks the ten kits, and the family's
  alignment is verified when a change is made, not once per host.
- **Procedure.** The "Releases" section of `docs/propagation.md` names the
  runner line for each host, how to check out the tag, and how to record the
  archive's results. The release follow-up in `docs/validation.md` names the
  runner from then on.

## Capabilities

### New Capabilities

- `release-runner`: the one-step host run of a reference release. It covers
  the tag gate, the image builds, the entries and their logs, the summary,
  the archive, reruns and side effects.

### Modified Capabilities

- `test-selection`: a new requirement for the `--checklist` output of
  `tools/select-tests.py`, including the `workspace` kind for the map's
  workspace checks.
- `reference-propagation`: "Native hosts verify a tag after it is created"
  says that each host run uses `tools/release-run.sh` at the tag.

## Impact

- **hull-core:**
  - new `tools/release-run.sh`, `tools/run-common.sh` and
    `tests/test_release_run.py`;
  - `tools/adoption-run.sh`, refactored onto the common file;
  - `tools/select-tests.py`, `tools/areas.py` and `tests/test_areas.py`;
  - `tools/test-areas.json`, with `workspace_checks`, a `release-runner`
    area, and `tools/run-common.sh` added to the `propagation` area;
  - `docs/propagation.md`;
  - the change's record in `docs/validation.md`.

  These files are reference-only, so no tag and no adoption are needed.
  Release payloads exclude `tools/` and `tests/`.
- **Hosts:** the operator's WSL and native Linux hosts run the new runner for
  the next release. Running it there is follow-up after closure, because the
  working session has no such host.
- **Workspace root:** once this merges, `followup-hull-ref-16.txt` §3 is
  replaced. Its removal is left to the workspace cleanup.
