# Proposal

## Why

On 2026-12-19 the family drew up a matrix of upstream updates, the six agent
CLIs among them. By the evening of 2026-12-20, four CLIs had been updated, and
no product release had been made since 1.1.0 (2026-12-11). The process makes
every step a full OpenSpec cycle:

- each pin update in `hull-core` was its own change with its own record: nine
  on 2026-12-19;
- each `hull-ref` tag got a release section and full runner modes, and each
  wrapper adopted it through its own OpenSpec change: twelve adoption changes
  for `hull-ref-19` and `hull-ref-20`;
- each agent CLI had a planned `upgrade-*` change in its wrapper.

"Release" means two things: the `hull-ref` tag that the operator picks for the
wrappers' next adoption, which sets when host runs happen, and the
downloadable product release `vX.Y.Z`. Five reference tags followed 1.1.0
without a product release. `hull-cobalt` and `hull-slate` have no
`[Unreleased]` changelog section, and no wrapper changelog lists the shared
changes it adopted since 1.1.0.

On 2026-12-20 a lighter path updated four agent CLIs in a few hours:
- one update check;
- one branch, one record and one changelog entry per wrapper;
- no OpenSpec change.

The user asked for two cycles: a continuous cycle that targets `main`, and a
periodic cycle that makes a tag and a downloadable release. The user also asked
that every agent instruction live in areas that every CLI reads, not in a memory
specific to one harness.

## What Changes

- **Two cycles**, in a new `docs/release-cycles.md`, the entry point for every
  agent and maintainer:
  - **Continuous cycle.** `main` receives every piece of work once it is
    implemented, verified in the working session and merged. The user pushes,
    and the work is done when CI passes on the pushed `main`.
  - **Two kinds of work.**
    - A *planned change* (OpenSpec) changes behavior or a requirement.
    - A *maintenance update* (no OpenSpec) changes no requirement. Examples:
      pins admitted by the update policy, a reference adoption, or a fix to
      tests, documentation or records.
    - Both follow the working-session rules of `change-validation`. A
      maintenance update keeps its verification, unavailable checks and
      follow-up in its `docs/validation.md` record.
  - **Pin updates in batches.** One update check covers many inputs. In each
    repository, the admitted pins move on one branch with one record, instead
    of one change per input.
  - **Changelog.** Every merge that changes what a product ships adds an entry
    under `## [Unreleased]` in that product's `CHANGELOG.md`. An adoption also
    carries the reference entries of its range that apply to the wrapper.
  - **Periodic cycle.** A release starts when the user asks for it:
    1. a family update check, whose admitted pins land in the continuous cycle
       first;
    2. every wrapper on the latest `hull-ref` tag;
    3. `VERSION` and the `[Unreleased]` sections become `X.Y.Z` in the seven
       products;
    4. the operator smoke on `x86_64` and `aarch64`;
    5. CI on the pushed `main`;
    6. the `vX.Y.Z` tags, then publication and the published-asset check.

    CI and the smoke are the gate. The family release record is a section of
    `hull-core` `docs/validation.md`. A release needs no OpenSpec change.
  - **Host runs once per product release, after its tags.**
    - `tools/release-run.sh` runs at the release's reference tag on WSL and on
      the native Linux host.
    - `tools/adoption-run.sh` runs for each wrapper, from the previous
      release's reference.
    - A defect they find is fixed in the continuous cycle and ships in a patch
      release when the user asks.
- **Reference tags per shared change.** A `hull-core` change or update that
  touches the shared inventory is tagged `hull-ref-N` when it merges. Its own
  record is the tag's record, with no separate release section. The six
  wrappers adopt the tag in the continuous cycle as maintenance updates, with no
  OpenSpec change in the wrapper:
  - the reference changes' spec deltas go straight into the wrapper's main
    specs, for the capabilities it has;
  - an adoption that needs a wrapper design decision becomes a planned change
    in that wrapper.

  The tools do not change.
- **Instructions only in shared areas.**
  - Agents keep no harness-private memory. Every instruction and note lives in
    `AGENTS.md` or in the shared memory of `hull-core`. A note for one harness
    names that harness inside its entry.
  - The "Family workspace" block of `AGENTS.md`, the 18 copies the parity tool
    keeps, drops "an agent's private memory only points to it", and the shared
    memory's README rule changes to match.
  - The Claude Code private pointer was removed on 2026-12-20.
- **Tests read the agent CLI pin.**
  - In `hull-amber`, `hull-jade`, `hull-opal` and `hull-slate`, the tests that
    check the CLI version read it from the `Containerfile` instead of a
    literal, as `hull-cobalt` and `hull-quartz` already do. `hull-slate`'s
    `tests/image-smoke.sh` gets the expected version from its caller.
  - `hull-slate` `AGENTS.md` names the `Containerfile` instead of the version.
  - A pin update then edits only the pin, the policy's `tested` metadata, the
    documentation that names the version, the record and the changelog.
- **Guidance.**
  - `docs/propagation.md` (tagging, releases, adoption steps 2 to 5, applying
    pins) and the "Change workflow and validation environments" section of
    `AGENTS.md` follow the cycles; the parity tool copies that section to the
    seven Hull repositories.
  - The shared memory records the working practices and decides the 12
    set-aside planned changes. Eleven only move pins. Their spec deltas
    change pinned or measured versions. Two of them also reword requirements
    so that they name no version, and that rewording is dropped. Each plan is
    removed by the maintenance update that applies its input.
    `migrate-hull-runtime-node24` stays planned, because it moves the runtime
    to a new Node.js line that `shared-runtime-base` names.
- **No reference tag and no product version.** No file of the shared inventory
  changes. Each repository commits and merges locally, and the user pushes.

## Capabilities

### New Capabilities

- `release-cycles`: covers the following:
  - the continuous and periodic cycles;
  - planned changes and maintenance updates, and the pinned versions that
    requirements name;
  - pin updates in batches and `[Unreleased]` changelog entries;
  - the product release steps and gate;
  - host runs after the release tags, and patch releases;
  - version checks that read the pin.

### Modified Capabilities

- `reference-propagation`:
  - "Native hosts verify a tag after it is created": a release is now the
    product release, and its reference is the `hull-ref` tag every wrapper pins
    at its candidate. The host runs come after the product release tags.
  - New requirement "Each shared change is tagged when it merges".
  - New requirement "Adoptions are maintenance updates".
- `family-workspace`: "The block directs agents to the shared memory". No
  harness keeps a private memory, and every instruction lives in `AGENTS.md` or
  the shared memory.

## Impact

- **`hull-core`:**
  - `docs/release-cycles.md` (new), `docs/propagation.md`, `AGENTS.md`
    (block and section);
  - `docs/validation.md`, the shared memory (`README.md`,
    `working-practices.md`, `open-items.md`, `status.md`);
  - at the archive, `openspec/specs/{release-cycles,reference-propagation,family-workspace}/spec.md`.
- **The six wrappers:**
  - `AGENTS.md` (block and section) and `docs/validation.md`;
  - `hull-amber`: `tests/test_image_pins.py`, `tests/test_network_runtime.py`;
  - `hull-jade`: `tests/test_image_pins.py`, `tests/test_network_runtime.py`,
    `tests/test_setup_runtime.py`;
  - `hull-opal`: `tests/test_runtime.py`;
  - `hull-slate`: `tests/test_image_pins.py`, `tests/test_network_runtime.py`,
    `tests/test_runtime.py`, `tests/test_setup_runtime.py`,
    `tests/image-smoke.sh`.
- **The ten kits and the workspace root:** the block line of `AGENTS.md`, synced
  by `tools/parity.py`. The workspace root is not versioned.
- **Out of scope:**
  - the update check tool, which is the next change;
  - release `v1.2.0`, including the wrapper changelog entries for the shared
    changes since 1.1.0;
  - the OpenCode and Antigravity recheck;
  - the pending `hull-ref-20` proxy recheck and host runs, which resolve to
    the next product release;
  - kit releases, which keep the `toolchain-releases` procedure;
  - the user's own global Claude Code instructions file, which the user owns.
