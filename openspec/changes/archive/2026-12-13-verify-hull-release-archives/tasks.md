# Tasks

## 1. Packager checks

- [x] 1.1 In `.github/scripts/package_release.py`, refuse a payload that leaves out an imported local module (design D4). Add cases to `tests/test_release_packaging.py`:
  - a fixture whose payload file imports a tracked module left out of the payload fails, naming both files, and writes no archive;
  - standard library imports, imports inside functions and `try` blocks, and a module imported only from `tests/` pass;
  - a gitless checkout uses the filesystem walk.

  Verify with `python3 -B tools/parallel_tests.py test_release_packaging`.
- [x] 1.2 Add `--verify-archives <dir>` (design D1–D3): Python checksum verification, safe extraction of both formats with modes into a temporary directory inside `<dir>`, identical trees, manifest paths, `--hull-version` and `--hull-help` from the extracted tree with the fixed environment and timeout. Add test cases:
  - a valid pair passes;
  - each of these fails naming the archive and the member or check, with nothing extracted from an unsafe archive: a symlink, an absolute path, a `..` member, a member outside the stem, a format that differs in bytes or mode, a wrong checksum, a missing manifest file, a wrong version line and a help mismatch;
  - the fixture product is a minimal `<name>.sh` that answers `--hull-version` and `--hull-help`.

  Verify with `python3 -B tools/parallel_tests.py test_release_packaging`.
- [x] 1.3 Add `--check-smoke <tag>` and `--report-smoke` with the required checks `setup`, `version` and `session` (design D5). Add test cases on temporary Git repositories:
  - a valid record;
  - each of these is rejected with its reason: a wrong version, a missing architecture, a missing check pass, a run without date or operator, a short commit, a commit that is not an ancestor, and a later change outside `release-smoke.json`;
  - `--report-smoke` prints a note and exits 0 when the record is missing or invalid.

  Verify with `python3 -B tools/parallel_tests.py test_release_packaging`.
- [x] 1.4 Run the new self-check on real payloads with this checkout's packager:
  - `--output-dir` on a scratch directory, then `--verify-archives`, for hull-core and for each of the six wrapper checkouts with `--root ../hull-<name>`;
  - `--verify-archives` on the published `v1.1.0` assets in `/Volumes/SSD1/Workspace/sandboxes/hull-releases/hull-<name>-v1.1.0/assets/`.

  Verify that all thirteen runs pass. Record any failure with its output and fix it in this group if the change caused it.

## 2. Workflows, smoke record and release procedure

- [x] 2.1 In `.github/workflows/ci.yml`:
  - the static-checks step runs `package_release.py --report-smoke`;
  - the packaging dry-run runs `--verify-archives` after `sha256sum -c`.

  In `.github/workflows/release.yml`:
  - `--check-smoke "$tag"` runs after `--check-tag` and before packaging;
  - `--verify-archives dist` runs after `sha256sum -c`.

  Keep every action pinned by SHA. Verify by reading the diff, and that `python3 -B tools/parallel_tests.py test_alignment test_release_packaging` passes.
- [x] 2.2 In `tools/test-areas.json`, map `release-smoke.json` to a new area whose only check runs `python3 -I -B .github/scripts/package_release.py --report-smoke` (design D8). Verify with `python3 -B tools/parallel_tests.py test_areas`, and that `python3 -I tools/select-tests.py` on a commit that touches only `release-smoke.json` selects just that check and `git diff --check`.
- [x] 2.3 Document the procedure in `docs/propagation.md`, "Publication checks on GitHub":
  - the extracted-archive self-check;
  - the operator smoke with the D6 steps, the record format with an example, and the rollback note;
  - `--check-smoke` before tagging.

  In `AGENTS.md`, list `release-smoke.json` among the per-wrapper files. Verify that every command in the new text matches the packager's options (`--help`), and that `python3 -I tools/render_docs.py --check` passes.

## 3. Post-publication verification tool

- [x] 3.1 Add `tools/verify-published-release.py` (design D7), for Python 3.9 or later. Add `tests/test_verify_published_release.py` with a fake `gh` on `PATH` in `HULL_TEST_TMPDIR`, covering:
  - a valid product release: assets, checksums, attestation arguments with `--signer-workflow`, the peeled commit printed, and the self-check run after the attestations;
  - a valid kit release with `--kit`, where nothing from the archive runs;
  - each of these fails naming the repository and check: an extra or missing asset, a checksum mismatch, a failed attestation with no archive file run, a failed self-check, and a missing `gh`;
  - the owner default from the `origin` remote;
  - several repositories with one failure, which still verifies the others and exits non-zero.

  Map both files in `tools/test-areas.json` (design D8). Verify with `python3 -B tools/parallel_tests.py test_verify_published_release test_areas`.
- [x] 3.2 Document the tool in `docs/propagation.md`, after the release steps, as the post-publication verification for products and kits. Remove `/Volumes/SSD1/Workspace/sandboxes/fetch-hull-releases.sh`, and keep `hull-releases/`. Verify that the documented invocation matches `python3 -I tools/verify-published-release.py --help`, and that the script is gone.

## 4. Validation record

- [x] 4.1 Run what `python3 -I tools/select-tests.py main HEAD` prints for the change, on a commit of the working tree. Run the independent checks in parallel on Haiku sub-agents, each with its own scratch directory, and check each report against its log. Also compile the changed Python files with Python 3.9 (Rocky 9 image). Record in `docs/validation.md`:
  - the selector output and `map sha256`;
  - each result, with failures compared against `main`;
  - the thirteen self-check runs of task 1.4;
  - checks unavailable in the session with their reason, such as actionlint, ShellCheck without an image, and `gh`.

  Verify that every recorded command passes or is recorded as unavailable or as a pre-existing failure.

## Follow-up after closure

- Run `tools/verify-published-release.py v1.1.0` for the seven products, and with `--kit` for one kit release, on a host with `gh` and GitHub access, and record the results in `docs/validation.md`.
- Check the `verify` job on GitHub after the push, including actionlint-equivalent workflow parsing, ShellCheck and the new self-check step on x86_64.
- The wrappers adopt the shared `.github/` changes with the next `hull-ref-N`. Their next product release needs a `release-smoke.json` on `x86_64` and `aarch64`.

## Workflow follow-up

- Archive the change after review, sync the specs, then commit and merge into `main`.
