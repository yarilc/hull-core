# Tasks

## 1. Legacy-name citations

- [x] 1.1 Add the nine citations of design D1 to `CITATIONS` in `tools/legacy-names.py`. Verify that `python3 -I tools/legacy-names.py` exits 0 on this checkout, and that it still reports the same names on an uncited line: add one to a scratch copy of the spec in a temporary Git checkout.
- [x] 1.2 In `tests/test_legacy_names.py`, add a case with a cited `product-naming` spec line and the same old name on another line of that spec. Verify that `python3 -B tools/parallel_tests.py test_legacy_names` passes, and that the new case fails against the tool without the citations.

## 2. Selector map

- [x] 2.1 Add `"checks": ["legacy"]` to the `openspec` area and `"legacy"` to the `docs` area's checks in `tools/test-areas.json`. Verify that `python3 -I tools/select-tests.py` prints `python3 -I tools/legacy-names.py`, both on a commit that changes only `openspec/specs/product-naming/spec.md` and on one that changes only `README.md`.
- [x] 2.2 In `tests/test_areas.py`, add a case that loads the real map and checks that the selection includes `legacy` for a main spec change and for a `docs/` change. Verify that `python3 -B tools/parallel_tests.py test_areas` passes.

## 3. Record

- [x] 3.1 Add an entry to `docs/validation.md` with:
  - the CI failure and its cause;
  - the `python3 -I tools/select-tests.py main HEAD` output and its `map sha256`, from a commit of the working tree;
  - the results of every selected check, run on parallel Haiku sub-agents with their own scratch directories, each report checked against its log;
  - checks unavailable in the session with their reason.

  Verify that `python3 -I tools/legacy-names.py`, `git diff --check` and `openspec validate cite-product-naming-legacy-names --strict` pass.

## Follow-up after closure

- Push hull-core and check that the `verify` job's "Static checks and release metadata validation" step passes.

## Workflow follow-up

- Archive the change, sync the `product-naming` and `test-selection` specs, then commit and merge into `main`.
