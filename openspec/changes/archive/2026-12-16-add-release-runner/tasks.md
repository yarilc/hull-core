# Tasks

Scratch for this change goes under `.scratch/add-release-runner/` in the workspace root. `add-family-parity-tool` is merged (`65d9c1c`), so this branch starts from a `main` that already holds its edits to `tools/test-areas.json` and `docs/propagation.md`.

## 1. Selector checklist

- [x] 1.1 Create the branch `add-release-runner` from a clean hull-core `main`. Then:
  - add `--checklist` to `tools/select-tests.py` as design D1 describes: it excludes `--json`, and it shows up in the docstring and in `--help`;
  - add the optional `workspace_checks` list to the map's validation in `tools/areas.py` (design D8);
  - set `"workspace_checks": ["guidelines"]` in `tools/test-areas.json`.

  In `tests/test_areas.py`, add cases for:
  - the full tier, where every line has three fields, names are unique, the unit entry is `unit`, and the modes run `setup` to `network` with `runtime` for the default mode;
  - a `-k` selection, which keeps its map name;
  - `py39` as `manual`;
  - `guidelines` as `workspace` in the checklist, while the grouped output still lists it under "Checks";
  - a `workspace_checks` entry that names no check, or that is not a list of strings, which the map validation refuses;
  - an active change, which prints an `openspec-<item>` check;
  - `--checklist` together with `--json`, which is refused.

  Verify:
  - the new cases fail before the edit and pass after it;
  - `python3 -B tools/parallel_tests.py test_areas test_propagate` passes;
  - `python3 -I tools/select-tests.py --full --checklist` on the session checkout prints the same commands, in the same order, as `--full`.

## 2. Common runner file and adoption runner

- [x] 2.1 Run `python3 -B tools/parallel_tests.py test_adoption_run` on the unchanged branch and save the log as the baseline. Move the shared logic of `tools/adoption-run.sh` into `tools/run-common.sh` (design D2):
  - the common skip parser also reads the parallel runner's `skip '<reason>'  <id>` lines (design D5);
  - add a `# shellcheck source=` directive where `adoption-run.sh` sources the file;
  - keep the arguments, output and exit statuses of `adoption-run.sh` unchanged.

  Verify:
  - `tests/test_adoption_run.py` is byte-identical to `main`, and passes with the same test count as the baseline;
  - `bash tools/shellcheck.sh .` passes;
  - `git diff main -- tests/test_adoption_run.py` is empty.

## 3. Release runner

- [x] 3.1 Write `tests/test_release_run.py`, reusing the stub style of `tests/test_adoption_run.py`. Each case uses a disposable Git checkout with an annotated `hull-ref-2` tag on `HEAD`, holding:
  - stub `tools/select-tests.py`, `tools/shellcheck.sh`, `hull-core.sh` and `tests/run-runtime.sh`, and the build inputs `network/guard-build.Containerfile` and `launcher/engine/Containerfile`;
  - stub `podman` and Python on `PATH`;
  - the variables `HULL_RELEASE_CHECKOUT`, `HULL_RELEASE_HOST_PYTHON` and `HULL_RELEASE_MIN_FREE_KIB`.

  Cover every scenario of the `release-runner` spec:
  - the tag gate: a lightweight tag, `HEAD` past the tag, an untracked file and a malformed tag name, each exiting 2 with no log directory;
  - the three builds in order, with their IDs recorded;
  - a failed guard build, where no entry runs and the run still has an archive;
  - low free space, where nothing is built;
  - unit tests on a Python 3.12 host and on a Python 3.9 host (in the runtime image);
  - a failing mode that does not stop the later ones;
  - a `NOT PREPARED` skip in parallel-runner form;
  - manual lines;
  - a `workspace` entry, listed as not run and without effect on the exit status, with no kit checkout beside the fixture;
  - two runs giving two archives;
  - `--only network` and an unknown `--only` name;
  - an unchanged `git status` and `HEAD` after a run.

  Verify that the module fails before the runner exists.
- [x] 3.2 Write `tools/release-run.sh` (design D3 to D6), with a header comment like that of `adoption-run.sh`: usage, sources, exit status, side effects and test-only variables. Verify:
  - `python3 -B tools/parallel_tests.py test_release_run test_adoption_run` passes;
  - `bash tools/shellcheck.sh .` passes;
  - `bash tools/release-run.sh` without arguments prints the usage and exits 2;
  - in the session checkout, which is not at a tag, `bash tools/release-run.sh hull-ref-18` exits 2, naming `HEAD` and the tag's commit, and creates nothing in the home directory.
- [x] 3.3 Update `tools/test-areas.json` as design D7 describes. Verify:
  - `python3 -B tools/parallel_tests.py test_areas` passes;
  - the branch's selector range prints `test_release_run`, `test_adoption_run` and `test_areas`.

## 4. Procedure

- [x] 4.1 Rewrite "Releases" in `docs/propagation.md` (design D7):
  - the checkout on the tag (`git switch --detach hull-ref-N`);
  - the runner line for WSL and for the native Linux host;
  - `--only` reruns;
  - where the archive and `summary.txt` are;
  - how their results replace the pending entries of the release section.

  Verify:
  - each command in the new text matches the runner's usage line;
  - `python3 -I tools/render_docs.py --check` passes;
  - `python3 -I tools/legacy-names.py` passes.

## 5. Verification and record

- [x] 5.1 Run `python3 -I tools/select-tests.py main HEAD` in hull-core and every check it prints. Add a compile of the changed Python files under the Rocky 9 image's Python 3.9. For unit runs:
  - keep `/usr/local/bin` out of `PATH`;
  - set `HULL_TEST_TMPDIR` to a new `0700` directory under the scratch directory, removed afterwards;
  - run independent checks in parallel on Haiku sub-agents, each from a prepared script with its own log;
  - check every report against its log.

  Verify that every printed check passes, or is recorded as unavailable in the session with its reason.
- [x] 5.2 Add an entry at the top of hull-core's `docs/validation.md` with:
  - the selector output and its `map sha256`;
  - the red and green results of 1.1, 3.1 and 3.2;
  - the `test_adoption_run` counts before and after the refactor;
  - the results of 3.3 to 5.1;
  - the checks unavailable in the session;
  - the follow-up below as pending.

  Commit it on the branch. Verify that `openspec validate add-release-runner --strict`, `python3 -I tools/legacy-names.py` and `git diff --check main` pass.

## Follow-up after closure

- Push hull-core, and check that its hosted CI is green.
- At the next release, run `bash tools/release-run.sh hull-ref-N` on WSL and on the native Linux host, and record both archives in the release section.

## Workflow follow-up

- Archive the change after review, syncing `release-runner` (new), `test-selection` and `reference-propagation`. Then merge the branch with `--no-ff` into hull-core `main`.
- After the merge, with the user's go-ahead, remove `followup-hull-ref-16.txt` §3 from the workspace root, or the whole file once §4 to §7 are also done. Update the `workspace-cleanup-2026-12-16` memory.
