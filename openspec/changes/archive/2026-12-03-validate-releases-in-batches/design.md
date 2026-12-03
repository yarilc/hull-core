# Design

## Context

See proposal.md for the motivation.

**`tools/propagate.py` `checklist()` since `select-tests-by-area`:**
- it reads `tools/test-areas.json` through `tools/areas.py`;
- it keeps every mode the target's runner offers;
- when the runner offers `--shared`, that replaces the host unit entry;
- otherwise the unit entry lists `tests.test_reference_copy`, `tests.test_alignment` and the changed shared test modules without an offered mode.

**What the wrappers' runners offer:**
- Codex, Pi and Antigravity offer `--shared`, which runs every shared module, `test_launcher` included.
- Every wrapper's `--wrapper` mode runs `test_launcher` and `test_wrapper`.

**Shared test modules that read a checkout's real profile.** `REAL_READERS` in `tests/test_alignment.py` lists them: `sandbox_profile.py`, `test_alignment`, `test_agent_profile` and `test_qualification`.
- `test_qualification` runs its gate through the real wrapper in `--qualification`.
- Every other shared module uses only the fixture profiles, so it gives the same result in every wrapper.

**The change-workflow section of `AGENTS.md`:**
- One body (SHA-256 `6235a8ad790c…`) in the six repositories.
- Antigravity puts the title at heading level 1, the others at level 2.
- No test compares the six; `close-changes-in-working-session` checked them by hash.

**Pending host follow-ups.** `docs/validation.md` lists host follow-ups pending for every tag from `sandbox-ref-39` to `sandbox-ref-53`. The wrappers are on `sandbox-ref-38`.

## Goals / Non-Goals

**Goals:**
- A wrapper checklist names only what the wrapper's own inputs can change: its image, profile, own tests, and the gate through its wrapper.
- Host verification on WSL and on the native Linux host happens once per release, and resolves the follow-ups of the tags it covers.
- Every agent of the six repositories reads the same rules on test selection, releases and parallel checks.

**Non-Goals:**
- Editing the wrappers' runners, suites or other guidelines. Their next adoption does it, following the procedure (D2).
- Automating the six-way comparison of `AGENTS.md`.
- Choosing the next release. The operator picks it when asking for the wrappers' adoption.

## Decisions

### D1. Wrapper modes and unit entry in the checklist

`tools/test-areas.json` gains `"wrapper_modes": ["--setup-runtime", "--qualification", "--wrapper", "", "--network"]`. These are the modes that run a wrapper's own test files or its real image, profile and wrapper:

| Mode | Runs |
| --- | --- |
| `--setup-runtime` | `test_setup_runtime` |
| `--wrapper` | `test_wrapper`; also `test_launcher` until the runner is narrowed (D2) |
| default runtime | `test_runtime` |
| `--network` | `test_network_runtime` |
| `--qualification` | the gate through the checkout's own wrapper |

`tools/areas.py` validates that every wrapper mode is in `mode_order`.

`checklist()` keeps a mode only when it is a wrapper mode that the target's runner offers. The `-k` selections follow the same filter. The host unit entry is always `python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile`:
- **`test_reference_copy`** checks the pin;
- **`test_alignment`** checks the profile against the hooks and the policy;
- **`test_agent_profile`** checks the real profile.

Changed shared test modules without a wrapper mode no longer join the unit entry. `--shared` is never named.

The report adds `checklist map: tools/test-areas.json sha256 <digest>`, and `--checklist` output stays line-compatible for `tools/adoption-run.sh`.

The reference's selector (`tools/select-tests.py`) is unchanged: the reference runs every mode its changes select.

Alternatives considered:
- **Keep `--shared` and filter inside the wrappers' runners.** Rejected: the rule belongs to the procedure, and runners differ.
- **Drop `--qualification` from the wrapper modes**, keeping only its provider-identity case (review F6). Deferred: the full mode is short, and it is the only real-wrapper gate test.

### D2. The wrappers' one-time migration

`docs/propagation.md` step 2 gains a "first adoption after `validate-releases-in-batches`" list, for the wrapper's own adoption change:
- `tests/run-runtime.sh`: `--wrapper` runs `test_wrapper.py` only, and `--shared` goes;
- `tests/test_network_runtime.py`: the cases that `docs/launcher-test-map.md` "Network runtime cases" maps to `reference:` go, and the installation copies the qualified shared code, as the reference does since `sandbox-ref-53`;
- `AGENTS.md` "Testing Guidelines": no `test_launcher` on every change.

The report helps with that step. When the target's runner still offers `--shared`, or its `--wrapper` pattern names `test_launcher`, it prints a `migration:` line that names the item and the step. The tool edits none of these files.

### D3. Releases

A release is the reference tag that the operator picks for the wrappers' next adoption.

**The release's section in `docs/validation.md`:**
- is titled `## Release \`sandbox-ref-N\` (date)`;
- names the tags it covers, from the previous release onward;
- lists the full tier's host runs as follow-up: every mode of `python3 -I tools/select-tests.py --full`, without `-k`, on WSL and on the native Linux host, and their results.

**Tags in between.** A tag that is not a release records only the session's checks. Its host follow-up line reads `resolved by the next release`, and later names the release.

**Applied now.** This change adds a note to the record: the pending host follow-ups of `sandbox-ref-39` to `sandbox-ref-53` resolve to the next release. It does not choose that release.

The adoption runner keeps its form: each wrapper runs `tools/adoption-run.sh <checkout> <old> <release>` once per release.

### D4. The change-workflow section of `AGENTS.md`

The body gains two bullets, and one bullet changes. The text is identical in all six repositories; only the title's level differs in Antigravity.

- **Choosing the checks** (new):
  - in `sandbox-container`, a change runs what `python3 -I tools/select-tests.py` prints, and records that output with its `map sha256`;
  - a wrapper adoption runs the checklist that `tools/propagate.py` prints, which covers only the wrapper's own image, profile and tests.
- **Parallel checks** (new): an agent that can start subagents runs independent checks in parallel on a faster model, such as Haiku, GPT Luna or Gemini Hydrogen. Independent checks are separate runner modes, unit runs in different images, and log summaries. The agent verifies each report before recording it, and records the parallel load. A check that failed because of another suite on the same engine runs again alone.
- **After closure** (changed): host runner modes run once per release, the tag the operator picks for the wrappers' next adoption, and they cover the tags since the previous release.

The verification checks:
- one SHA-256 for the six bodies;
- `CLAUDE.md` still `@AGENTS.md`;
- no line that asks for another environment within a change.

### D5. Editing the wrappers

Each wrapper gets a branch `validate-releases-in-batches` with only its `AGENTS.md` edited, as `close-changes-in-working-session` did.

Before editing, each wrapper must show:
- a clean working tree on `main`;
- no branch newer than its last merge.

Commits and merges happen at archive time, when the operator asks. The operator pushes.

### D6. Verification

The selector prints the session checks: `python3 -I tools/select-tests.py` on this change.

- **Unit tests:** `test_propagate`, `test_areas` and `test_adoption_run` on the host.
- **Unit discovery:** in Docgen, run by a fast-model subagent in parallel with the host run.
- **Dry runs:** `tools/propagate.py` on `claude-container` (no `--shared`) and on `codex-container` (with `--shared`), from `sandbox-ref-38` to `sandbox-ref-53`. They show the narrow checklist and the `migration:` lines, and change neither wrapper.
- **Statics:** the hash check of D4, the Python 3.9 compile, `git diff --check` in the six repositories, and strict validation.

## Risks / Trade-offs

- **[A shared module has a wrapper-specific effect the perimeter misses]** → The shared modules that read the real profile stay in the unit entry, and the real-wrapper modes stay. The reference runs every fixture-only mode before each tag, and the release's host runs cover both hosts. A miss found later opens a change that adds the mode to `wrapper_modes`.
- **[Until a wrapper narrows its runner, `--wrapper` still runs `test_launcher`]** → The `migration:` line names it at every adoption until the runner changes.
- **[Releases make host failures surface later]** → The session runs every mode it can before each tag, as today. Host-only failures (SELinux, aarch64, nested engines) were found by follow-ups anyway, and a release batches them on purpose. A defect found then opens a change, as before.
- **[The six `AGENTS.md` sections drift]** → The tasks check the hash, and the spec scenario requires the same edit in all six.

## Migration Plan

No migration of code. The wrappers follow D2 at their next adoption. Rollback is a revert of the reference commit and of each wrapper's `AGENTS.md` commit.
