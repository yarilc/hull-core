# Tasks

## 1. Upstream admission

- [x] 1.1 Recheck `actions/attest-build-provenance` in family workflows under the family admission policy and record the result in `docs/validation.md`. Read v3 and v4 release and migration notes, and verify that the v4.2.2 composite uses SHA-pinned `actions/attest` v4.2.1 with `runs.using: node24`. Verify that the entry contains the sources, timestamps, version or digest, and the decision. When the input is held, defer the pin change until a candidate is admitted.

## 2. Pin update and session verification

- [x] 2.1 Change the full SHA and version comment of `actions/attest-build-provenance` in release.yml under `.github/workflows/` and `toolchain-kit/.github/workflows/` in `hull-core`. Propagate through the respective reference workflows. Verify the source and copied workflow diffs reference the same full commit SHA for this Action and preserve the existing workflow gates.
- [x] 2.2 Check the affected YAML, SHA-to-tag resolution and `action.yml` at the pinned commit. Run the selector and affected local release packaging checks, then verify the reference-copy contracts for the Hull and kit cohorts when adopted. Run `python3 -I tools/select-tests.py` for the actual changed paths and include its output and map SHA-256 in the validation entry. Verify `git diff --check` and that the dated validation entry records the decision, previous and selected pin, supported checks, and reasons for any unavailable checks.

## Follow-up after closure

- After an authorized push, read the first affected hosted CI and, when applicable, the next authorized release run. Coordinate the remaining Node 24 Actions changes before the rollout.
