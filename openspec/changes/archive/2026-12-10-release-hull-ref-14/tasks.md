# Tasks

## 1. Prepare and tag the reference release

- [x] 1.1 Confirm that `hull-core` `main` contains `6f2b9606ff84d296c1bf1e8c6e452303a796dc0a`, that `hull-ref-14` is available for the intended release, and that each target has a clean checkout pinned to `hull-ref-13`. Recheck the shared-file scope with six `tools/propagate.py` dry runs against the candidate SHA. Expect `.github/workflows/ci.yml` as the sole changed shared file.
- [x] 1.2 Run `python3 -I tools/select-tests.py --tag hull-ref-13` in `hull-core` and execute the selected working-session checks in full. Record the selector output with `map sha256`, validated prior evidence, each result or environment limitation, and the pending native and GitHub follow-up in the `hull-ref-14` section of `docs/validation.md`. Update the reference adoption cell in `docs/network-contract.md` and verify the release evidence and shared-file diff before committing the release preparation on `main`.
- [x] 1.3 Create the annotated local `hull-ref-14` tag on the verified release commit. Verify `git cat-file -t refs/tags/hull-ref-14` returns `tag`, `git rev-parse 'refs/tags/hull-ref-14^{commit}'` returns the selected commit, and the tagged `.github/workflows/ci.yml` contains `fetch-depth: 0`.

## 2. Adopt and verify in the six wrappers

- [x] 2.1 For `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, and `hull-slate`, run `python3 -I tools/propagate.py ../<wrapper> hull-ref-13 hull-ref-14` from `hull-core`. Review the shared diff and generated documentation, then rerun the accepted plan with `--apply`. Verify the `adopt-hull-ref-14` branch, both reference pins, the manifest digest, and the byte-identical CI workflow in each wrapper.
- [x] 2.2 For each adoption, run the session checklist printed by `tools/propagate.py` in the wrapper's working session. Record each command and result, the checklist map digest and the pending follow-up in its `docs/validation.md`. Confirm the reference-copy check reads the tagged tree and passes. Review and commit each validated adoption branch, then merge it into the wrapper's local `main` according to the propagation procedure.

## 3. Verify family alignment

- [x] 3.1 Synchronize the reference row and all six adoption rows in the network-contract parity tables using the validation evidence. Verify identical family parity tables, all six manifests pinned to the same annotated tag's commit, and identical workflow hashes across all seven repositories. Check `git diff --check` for the final changes and verify that each local `main` contains the expected results.

## Follow-up after closure

- Confirm `origin` advertises the expected peeled `hull-ref-12` commit and follow the historical-tag procedure in `docs/propagation.md` if it is absent or mismatched.
- Follow the maintainer's GitHub publication procedure for the reference tag and affected branches. Verify the shared `verify` job and packaging dry-run in the reference and six wrappers, then confirm the required check for `main` in each repository.
- Run the full-tier native WSL and Linux release modes in the reference and the adoption runner for each wrapper, recording the results in the corresponding validation records.
- Archive this OpenSpec rollout after the local adoption tasks are complete.
