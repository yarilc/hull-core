# Tasks

## 1. Analyzer pin (hull-core)

- [x] 1.1 Set PSScriptAnalyzer `1.25.0` with SHA-256 `14e634c828eb98efb9f40b2918ba90f139ed5eccdf663a2a747736d996995d60` in `tools/powershell.sh`, `.github/workflows/ci.yml` and `toolchain-kit/.github/workflows/ci.yml`. Update the expectations in `tests/test_powershell_tool.py`. Verify with `python3 -B tools/parallel_tests.py test_powershell_tool` and `git grep -n 1.24.0 -- tools .github toolchain-kit tests`, which returns nothing.
- [x] 1.2 Add the two pin tests of design D3 to `tests/test_powershell_tool.py`:
  - the internal consistency test, which always runs;
  - the comparison with `../powershell-toolchain/build.sh`, which skips with a reason when the sibling is absent and fails when its assignments cannot be parsed.

  Verify that both pass here, that the kit test fails on a temporary copy of the kit with `1.24.0`, and that it skips when pointed at a missing sibling.
- [x] 1.3 Run `bash tools/powershell.sh .` in this session with the registered `powershell` toolchain and verify that it exits 0. Fix any new 1.25.0 finding in hull-core's `*.ps1` files.

## 2. Toolchain documentation (hull-core)

- [x] 2.1 Rewrite "Standalone Toolchain Repositories" in `docs/templates/toolchains.md.tmpl` following design D4:
  - no Ubuntu row, no repository count, no analyzer version;
  - a link to each kit's GitHub Releases.

  Re-render with `python3 -I tools/render_docs.py` and verify with `python3 -I tools/render_docs.py --check` and `python3 -B tools/parallel_tests.py test_render_docs test_toolchains`.

## 3. Kit distribution (`kit-ref-3`)

- [x] 3.1 Commit groups 1 and 2 in hull-core, tag `kit-ref-3` locally, and copy `toolchain-kit/.github/` into the ten kits with `tools/propagate_kit.py`, regenerating each `tests/test_reference_copy.py`. Verify that each kit's `tests/test_reference_copy.py` passes and names `kit-ref-3`.
- [x] 3.2 Run `bash tools/powershell.sh <kit>` for every kit with `*.ps1` files. Fix any new 1.25.0 finding in the kit, and verify that each run exits 0.

## 4. Kit READMEs, build output and tests

- [x] 4.1 List all seven Hull products in the order of design D6 in every kit README that names the wrappers. Verify that `grep -L hull-opal */README.md` lists no kit with a wrapper list.
- [x] 4.2 Remove the "`hull-ref-N`" compatibility notes from the README of al2023, docgen, go, jvm, node, python, rocky9 and rust, and from the Go kit's `build.sh` and `build.ps1` output, following design D5. Verify that `grep -n 'hull-ref-' <kit>/README.md <kit>/build.sh <kit>/build.ps1` is empty for each kit.
- [x] 4.3 Change the OpenSpec kit's prerequisite to "Hull `v1.1.0` or later (schema 3 recipes)". Verify that `grep -n 'hull-ref-' openspec-toolchain/README.md` is empty.
- [x] 4.4 Update the README tests: `tests/test_build_sh.py` in al2023, go, node, rocky9 and rust, and `tests/test_readme.py` in docgen. Each asserts no `hull-ref-` in the README, and the OpenSpec kit asserts `v1.1.0`. Run each kit's host unit tests (`python3 -m unittest discover -s tests`, plus docgen's `tests/host`) in parallel sub-agents on Haiku, and verify that all ten pass.
- [x] 4.5 Commit each kit in two commits: the `kit-ref-3` copy, then the README, build output and test edits. Verify that `git -C <kit> status` is clean and that `git diff --check` passed before each commit.

## 5. Validation record

- [x] 5.1 Record the change in `docs/validation.md`:
  - the `python3 -I tools/select-tests.py` output with its `map sha256`, and the selected checks and their results;
  - the session `tools/powershell.sh` run;
  - the ten kit unit runs, and which runs shared an engine;
  - the known state that the wrappers' CI keeps the 1.24.0 pin until they adopt the next `hull-ref-N`.

  Verify with `openspec validate align-toolchain-docs-and-pssa-pin --strict`.

## Follow-up after closure

- The operator pushes hull-core, the `kit-ref-3` tag and the ten kits, then checks the `verify` job of each kit on GitHub.
- The next reference release (`hull-ref-16`) carries the CI pin and the re-rendered `docs/toolchains.md` to the six wrappers through the usual adoption.
- The next Hull product release and each kit's next release publish the corrected documentation.

## Workflow follow-up

- Archive the change and sync the `shared-launcher` spec after review.
