# Proposal

## Why

`hull-core` `main` at `a0107a6` is pushed. Since `hull-ref-19` (`7d06d4e`) it has merged the guard compiler on Alpine 3.25.1, a proxy base with the glibc DLA 4975-1 fix, Podman 6.2.1 for the session engine, the observer-based guard tests and the privacy gate. The six wrappers still pin `hull-ref-19`. Their `--guard` fails on the two tests that `fix-non-dumpable-guard-tests` rewrote, and their `privacy.py check --ref refs/heads/main` fails at the profile path in `tests/test_launcher.py`. Both fixes reach them only through a reference release and its adoption.

The session checks of the release candidate are already recorded on the branch `release-hull-ref-20` ("Release `hull-ref-20`"). The proxy base was admitted under the emergency path at 2026-12-19T11:07:22Z, so its 36-hour recheck is due at or after 2026-12-20T23:07:22Z. The user chose to tag and adopt now, locally, and to push only after that recheck. A local tag is not published, and an unpushed tag can still move (design D7), so no published tag can carry a pin that the recheck withdraws, and no work waits 36 hours.

## What Changes

- **Reference release `hull-ref-20`** on the existing branch `release-hull-ref-20`:
  - name `hull-ref-20` in `docs/propagation.md`'s tag list, in the reference row of the parity table in `docs/network-contract.md`, and in the follow-up lines of the change records since `hull-ref-19` that wait for the next release;
  - state in the release record that the push, not the tag, waits for the recheck;
  - merge with `--no-ff` into `main`, confirm the six propagation dry runs against the merge, and create the local annotated tag `hull-ref-20`.
- **Adoption in the six wrappers** (`adopt-hull-ref-20` in `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz` and `hull-slate`):
  - `tools/propagate.py ../<wrapper> hull-ref-19 hull-ref-20 --apply` copies 14 shared files and adds `.github/scripts/privacy.py`. The dry runs report no migration note and the same plan for all six;
  - a wrapper-local `adopt-hull-ref-20` change syncs the `network-egress` delta of `fix-non-dumpable-guard-tests`: the waiting guard is non-dumpable, and the application cannot list its descriptors or open its memory;
  - each wrapper runs its printed session checklist and the packaging dry-run, because the shared release packager changed, then records the result and merges into local `main`.
- **Family parity.** `tools/parity.py sync`, then `check table`, give identical seven-row tables. Each wrapper's Real enforcement cell names its `hull-ref-20` result.
- **Shared memory.** `status.md` and `open-items.md` record the tag and the adoptions, state that the push waits for the recheck, and close the items they resolve.
- **Local only.** Nothing is pushed. No product `VERSION`, `CHANGELOG.md`, `release-smoke.json` or `vX.Y.Z` tag changes.
- **Push gate, after closure.** At or after 2026-12-20T23:07:22Z, recheck `python:3.11-slim-bookworm` `239247b4474b` under the emergency path of `docs/propagation.md`, and record the result in "Change `refresh-proxy-python-base`" and in the release record. The push of the tag and of the seven `main` branches waits for a recheck that holds. If the index was withdrawn or superseded by a fix of its own, nothing is pushed: a new emergency check opens its own change, which corrects the pin, moves the unpushed tag and repeats the six adoptions.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None in `hull-core`, so `.openspec.yaml` sets `skip_specs: true`. The `network-egress` requirement the wrappers sync is already in `hull-core`'s main spec. The release carries out existing contracts:
- `reference-release-adoption`: one annotated tag, byte-identical wrapper copies, packaging dry-runs when the release packager changes, and identical parity tables;
- `upstream-update-admission`: the recheck that follows an emergency admission, which this release makes the gate of its push;
- `reference-propagation`, `change-validation` and `test-selection`: dry runs and `--apply`, session checks and honest records.

## Impact

- **`hull-core`:**
  - `docs/validation.md`, `docs/propagation.md` and the reference cell of `docs/network-contract.md`, all reference-only documents;
  - the shared memory under `openspec/workspace-history/memory/`;
  - the local annotated tag `hull-ref-20`.
- **Each wrapper:**
  - the 14 copied files, `.github/scripts/privacy.py` and `tests/test_reference_copy.py`;
  - the rendered `README.md`, and the documents whose tag references `--apply` rewrites;
  - `docs/validation.md`, `docs/network-contract.md`, and `openspec/specs/network-egress/spec.md` through `adopt-hull-ref-20`.
- **Operators:** after the recheck and the push, `bash tools/release-run.sh hull-ref-20` on WSL and on the native Linux host. These are the first host runs of the new guard, proxy base and session engine. Then `tools/adoption-run.sh` for the six wrappers, and `--hull-setup` again for every installed wrapper, because the proxy, engine and guard images change.
- **Out of scope:**
  - `migrate-hull-runtime-node24`, which is left for the release after this one;
  - the wrappers' planned agent CLI changes;
  - the x86_64-only guard fixture and the other macOS harness defects;
  - the recheck itself, pushes, product releases and host runs, which follow closure.
