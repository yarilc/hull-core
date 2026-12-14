# Tasks

## 1. Opal migration note in the reference

- [x] 1.1 In `hull-core`, create the branch `release-hull-ref-16` from `main`, after confirming:
  - `main` is `313616e19bf12da7b5f770dedc94fdaa127d17b9` and the tree is clean apart from this change's directory;
  - no tag `hull-ref-16` exists.

  In `tools/propagate.py` `migration_notes()`, add the shared-images check of design D1:
  - one constant for the marker `Wrappers share images.`;
  - a second line only when the guide has neither the unsafe rule nor the marker;
  - the existing "replace" line is unchanged.

  In `tests/test_propagate.py`, extend the guide test so that:
  - a short guide without the marker gets the new line and not the old one;
  - adding the note clears the line;
  - a guide with the old steps gets only the old line;
  - the reference guide gets neither;
  - the dry-run output prints the new line as `migration:`.

  Verify: `python3 -B tools/parallel_tests.py test_propagate` passes. `python3 -I tools/propagate.py ../hull-opal hull-ref-15 HEAD` prints the new `migration:` line, and the five other plans still print only the old one.
- [x] 1.2 Update "First adoption after `protect-shared-setup-images`" in `docs/propagation.md`:
  - `hull-opal`'s short guide gets the short note of design D2, linking to the reference section at the adopted commit;
  - its plan prints the new `migration:` line until the guide contains `Wrappers share images.`;
  - remove the sentence saying opal gets no line.

  Verify: `git diff --check` and `python3 -I tools/render_docs.py --check` pass. `grep -n "prints no such line" docs/propagation.md` finds nothing.

  Commit the tool, test and documentation changes on the branch.

## 2. Prepare and tag `hull-ref-16`

- [x] 2.1 Run `python3 -I -B tools/select-tests.py --tag hull-ref-15` and run what it prints, as design D5 describes. Haiku sub-agents use prepared scripts. Keep every log in a scratch directory outside the repository.

  Verify:
  - each report matches its log;
  - the unit failure IDs equal the clean-`main` baseline of `protect-shared-setup-images`, or each new ID is explained as environmental;
  - the strict validations, `git diff --check`, rendered docs and `legacy-names.py` pass;
  - the Python 3.9 compilation passes in the Rocky 9 image.
- [x] 2.2 Run the CI-equivalent reference packaging dry-run on the branch head: `SOURCE_DATE_EPOCH` from the commit, then `package_release.py --output-dir`, then `sha256sum -c SHA256SUMS`, then `--verify-archives`.

  Verify: both archives and `SHA256SUMS` are valid, and the self-check exits 0. Otherwise the failure is recorded with its cause.
- [x] 2.3 Add ``## Release `hull-ref-16` (2026-12-14)`` at the top of `docs/validation.md`, with:
  - the candidate, the environment, and the selector output with its `map sha256`;
  - one result per command;
  - citations of the earlier sections for evidence that is not repeated;
  - the shared inventory of the six files;
  - the follow-up list: origin `hull-ref-12` and tag check, push and hosted CI, `--full` modes on WSL and native Linux.

  Change the `Reference (...)` cell of the `hull-core` row in `docs/network-contract.md` to `hull-ref-16`, and commit "Prepare the hull-ref-16 reference release".

  Verify: `git diff --check` passes. `git diff main -- network setup launcher tests/test_setup.py tests/test_release_packaging.py .github` is empty, so the release preparation changes no shared file.
- [x] 2.4 Merge `release-hull-ref-16` into `main` with `--no-ff` ("Merge reference preparation for hull-ref-16"). Rerun the six dry runs against the merge commit, and confirm the same six modified files, no additions or removals, and the migration lines (five "replace", one opal note). Then create `git tag -a hull-ref-16 -m "Reference Hull: tag reused setup images, verify release archives and follow the analyzer kit pin"`.

  Verify:
  - `git cat-file -t refs/tags/hull-ref-16` prints `tag`;
  - `git rev-parse 'refs/tags/hull-ref-16^{commit}'` prints the merge commit;
  - `git rev-parse 'refs/tags/hull-ref-12^{commit}'` prints `48fa126e3ee389b7012e8659591aa3aa975ce750`.

## 3. Adopt in the five wrappers with removal steps

- [x] 3.1 For `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate`, one at a time:
  1. run `python3 -I tools/propagate.py ../<wrapper> hull-ref-15 hull-ref-16`;
  2. review the plan, then run it again with `--apply`;
  3. in the wrapper's `docs/setup.md`, replace the "Tags of earlier runs" paragraph and its code block with the reference text from "Wrappers share images." through the untag warning, and bring over the abandoned-candidate sentence. The wrapper's name stays wherever the text names one.

  Verify:
  - the branch `adopt-hull-ref-16` exists;
  - the manifest names `hull-ref-16` and its commit;
  - the six shared files are byte-identical to the tag (`git diff --no-index` against `git show hull-ref-16:<file>`);
  - in `docs/setup.md`, `grep -c 'only for a tag that no setup.json names'` prints `0` and `grep -c 'Wrappers share images.'` prints `1`, so `migration_notes()` no longer reports the guide.
- [x] 3.2 In each of the five wrappers, create the change `adopt-hull-ref-16` with `openspec new change`:
  - proposal, design and tasks, modeled on `hull-amber`'s archived `adopt-hull-ref-13`;
  - delta specs of design D6: `container-setup` ADDED "Release tags on reused images" and "Manual tag removal keeps in-use images", and `shared-launcher` ADDED "Analyzer pin follows the powershell toolchain kit".

  Validate it with `openspec validate adopt-hull-ref-16 --strict`, then archive it with spec sync on the adoption branch.

  Verify:
  - `openspec validate container-setup --strict --type spec` and `openspec validate shared-launcher --strict --type spec` pass in each wrapper, or report only warnings that were already on its `main`;
  - each main spec contains the three requirement headings.
- [x] 3.3 In each of the five wrappers, run the session checklist the plan printed, plus the extra checks of design D7:
  - the unit triad with a workspace-mounted `HULL_TEST_TMPDIR`;
  - `legacy-names.py`;
  - `--setup-runtime` and `--wrapper`;
  - the tagged render check;
  - `git diff --check`.

  The unit triads run in parallel Haiku sub-agents with prepared scripts, and the runner modes run serially.

  Verify:
  - each report matches its log;
  - the triad and `legacy-names.py` pass, and the reference-copy check reads the tagged tree;
  - each runner mode's result or exit status is recorded with its cause.
- [x] 3.4 In each of the five wrappers:
  1. fill the plan's validation template under "Adoption of `hull-ref-16`" in `docs/validation.md`, keeping `checklist map`, citing the reference release section at the tagged commit, and listing the follow-up as pending;
  2. commit with the printed message and the co-author trailer;
  3. run the CI-equivalent packaging dry-run on that commit (`--source-repository yarilc/<wrapper>`, `--source-revision <commit>`), and add its result to the record in an amended or follow-on commit;
  4. merge `adopt-hull-ref-16` into the local `main`.

  Verify:
  - `git -C ../<wrapper> log --oneline -3 main` shows the merge;
  - the tree is clean;
  - `python3 -I -c "import sys, pathlib; sys.path.insert(0, 'tools'); import importlib.util as u; s = u.spec_from_file_location('p', 'tools/propagate.py'); m = u.module_from_spec(s); s.loader.exec_module(m); print(m.migration_notes(pathlib.Path('../<wrapper>')))"` prints `[]`.

## 4. Adopt in `hull-opal`

- [x] 4.1 Run `python3 -I tools/propagate.py ../hull-opal hull-ref-15 hull-ref-16`, review the plan and run it again with `--apply`. Add the short "Wrappers share images." note of design D2 to `hull-opal`'s `docs/setup.md`, with the link to the reference's "Managed installation and launch" section at the `hull-ref-16` commit.

  Verify:
  - the branch, the manifest pins and the six shared files match the tag;
  - the link's commit equals `git rev-parse 'hull-ref-16^{commit}'`, and its anchor exists in the tagged guide;
  - `grep -c 'Wrappers share images.' docs/setup.md` prints `1`, and `migration_notes()` returns `[]` for `../hull-opal` (the check of 3.4).
- [x] 4.2 Run the checklist and the extra checks of design D7, as in 3.3. Fill and commit the "Adoption of `hull-ref-16`" record, and run the packaging dry-run with `--source-repository yarilc/hull-opal`. Merge into the local `main`.

  Verify: the same evidence as 3.3 and 3.4, and the record names the guide edit.

## 5. Synchronize the family

- [x] 5.1 Add each wrapper's session result to its "Real enforcement" cell. Copy the reference row and the six wrapper rows so that all seven `docs/network-contract.md` parity tables are identical, and commit "Synchronize family parity for hull-ref-16" on each `main`. The `hull-core` commit goes through a short branch merged into `main`.

  Verify:
  - the `sha256sum` of the extracted parity table is equal in all seven repositories;
  - every wrapper manifest names `hull-ref-16` and the same commit;
  - the six shared files have the same SHA-256 in all seven repositories;
  - `git diff --check` and `git status --short` are clean everywhere.

## Follow-up after closure

- Confirm on `origin` that `refs/tags/hull-ref-12^{}` is `48fa126e3ee389b7012e8659591aa3aa975ce750` (`git ls-remote --exit-code origin 'refs/tags/hull-ref-12^{}'`). SSH is unavailable in the session.
- The user pushes `hull-core` `main`, the tag `hull-ref-16` and the six wrapper `main` branches. Then check the shared `verify` job and the packaging dry-run in the seven hosted CI runs.
- Release host runs in `hull-core`: every mode of `python3 -I tools/select-tests.py --full`, in full, on WSL and on the native Linux host. Record them in the `hull-ref-16` release section.
- For each wrapper, on WSL or the native Linux host, from `hull-core`: `bash tools/adoption-run.sh ../<wrapper> hull-ref-15 hull-ref-16`.
- Operator check on the `hull` machine, after setup runs again from an adopted wrapper:
  - `podman image inspect --format '{{.RepoTags}}'` on the recorded proxy and toolchain IDs shows the new release's `setup-<release>` tags;
  - the read-only listing in the setup guide prints no tag that a `setup.json` names or whose image ID one records.
