# Tasks

## 1. Migration notes and adoption guide in `hull-core`

- [x] 1.1 Verify the starting state, then create the branch `release-hull-ref-19` from `main`. Verify each of these:
  - `hull-core` `main` is `faf9d5e674cda7e784d49da3b9eea6378baf27e4` and equal to `origin/main`;
  - no `hull-ref-19` tag exists;
  - `hull-ref-18` peels to `93259e4095c57536d51be6c6b385d43907f9dd48`;
  - the six wrappers are clean on `main`, pin `hull-ref-18`, and have no active change. Their `main` commits are `hull-amber` `5eb022e`, `hull-cobalt` `994d53c`, `hull-jade` `7749248`, `hull-opal` `32c06f3`, `hull-quartz` `3f5e61a` and `hull-slate` `f8370b6`;
  - after the switch, `git status --short` shows only the untracked change directory (design D6).
- [x] 1.2 Add the two migration notes of design D2 to `tools/propagate.py` `migration_notes()`, tests first.
  - Write the cases in `tests/test_propagate.py` and confirm that they fail. Each note must appear on a wrapper without the edit, and disappear after it. A guide that carries both sentences gets no setup note.
  - Then implement the notes.
  - Verify that `python3 -B tools/parallel_tests.py test_propagate` passes.
  - Verify that `python3 -I tools/propagate.py ../<wrapper> hull-ref-18 HEAD` exits 0 for all six. Each plan prints the setup-guide note, and only `hull-amber` and `hull-quartz` print the FUSE note.
- [x] 1.3 In `docs/propagation.md`:
  - name the tags `hull-ref-1` to `hull-ref-19`;
  - add the section "First adoption after `use-native-overlay-in-session-engine` and `rebuild-local-images-after-machine-recreation`".

  The section covers:
  - the setup-guide text and where it goes, and the FUSE wording (design D3);
  - the spec deltas, which start from the wrapper's own requirements and ADD "Local images on machine hosts are documented" where it is absent (design D4);
  - the operator's upgrade order: until every installed wrapper has rerun setup, `--hull-toolchain add`, `restore` and `remove` run only from `hull-core` or from an adopted wrapper.

  Verify:
  - the section quotes the two sentinel strings the setup note looks for;
  - `git diff --check` and `python3 -I tools/legacy-names.py` exit 0;
  - the documentation tests that `python3 -I tools/select-tests.py` lists for the file pass.

## 2. Verify, record and tag `hull-ref-19`

- [x] 2.1 Commit the preparation on the branch, without the change directory. Then:
  - Run `python3 -I tools/select-tests.py --tag hull-ref-18`, and keep its output and `map sha256` for the record.
  - Write one script per independent check under `.scratch/release-hull-ref-19/`, each with its own log and a `HULL_TEST_TMPDIR` on the workspace mount.
  - Run them in parallel through Haiku subagents, and check each report against its log (design D5):
    - the full unit suite on host Python, on the candidate and on a detached `hull-ref-18` worktree;
    - the same in `localhost/docgen:1.0.0`;
    - Python 3.9 compilation of the selected files in `localhost/al2023-systemd:1.0.0`, with `test_propagate`, `test_toolchains` and `test_setup`.
  - Run in the main session:
    - `git diff --check`, `python3 -I tools/parity.py check block section`, `render_docs.py --check` and `legacy-names.py`;
    - strict validation of the 14 capabilities and of `release-hull-ref-19`;
    - the CI-equivalent packaging dry-run: `SOURCE_DATE_EPOCH` from `HEAD`, `--source-repository yarilc/hull-core`, `--source-revision <sha>`, `sha256sum -c SHA256SUMS`, then `--verify-archives`. Remove its output afterwards;
    - serial probes of the six runner modes, ShellCheck and the engine build.

  Verify:
  - every selected check passes, matches the `hull-ref-18` baseline, or is recorded as unavailable with its reason;
  - no failure appears only on the candidate because of the change;
  - `git diff --stat 839729d HEAD` lists no file of the wrappers' manifest (design D1).
- [x] 2.2 Add ``## Release `hull-ref-19` (2026-12-17)`` at the top of `docs/validation.md`, with:
  - the candidate, and the eight changes and the preparation it covers;
  - the environment, and how the checks ran, naming the groups that shared the engine;
  - the selector output with its `map sha256`, and one result per check;
  - the macOS evidence, cited by section: "Runtime modes on the macOS Podman Machine" (`839729d`) and "macOS upgrade with hull-core as the canary" (`701f05d`);
  - the unavailable checks;
  - the follow-up list, with a pending `bash tools/release-run.sh hull-ref-19` entry for WSL and one for the native Linux host.

  Then:
  - in the change records since `hull-ref-18`, name `hull-ref-19` in the follow-up lines that wait for the next release;
  - change the reference row's cell in `docs/network-contract.md` to `hull-ref-19`;
  - commit "Prepare the hull-ref-19 reference release", and merge with `--no-ff` into `main` ("Merge reference preparation for hull-ref-19");
  - confirm that the six dry runs `hull-ref-18 HEAD` exit 0 with the notes of 1.2;
  - create the annotated tag with the message of design Migration Plan step 1.

  Verify:
  - `git cat-file -t refs/tags/hull-ref-19` prints `tag`;
  - `git rev-parse 'refs/tags/hull-ref-19^{commit}'` equals `main`;
  - `hull-ref-12` still peels to `48fa126e3ee389b7012e8659591aa3aa975ce750`, and `hull-ref-18` to `93259e4`.

## 3. Adopt `hull-ref-19` in the six wrappers

- [x] 3.1 In `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz` and `hull-slate`:
  - run `python3 -I tools/propagate.py ../<wrapper> hull-ref-18 hull-ref-19`, then the same with `--apply`;
  - insert the reference's store rebuild text into `docs/setup.md`, after the shared-store paragraph and before "The previous release is retained." (design D3);
  - change the engine's device wording to the TUN device and no FUSE device, in `hull-amber/docs/network-contract.md` and in `hull-quartz/SECURITY.md` only.

  Verify for each wrapper:
  - `migration_notes()`, called from `hull-core` on the checkout, returns `[]`;
  - `python3 -I tools/render_docs.py --check --target ../<wrapper> --tag hull-ref-19` exits 0;
  - `tests/test_reference_copy.py` pins `hull-ref-19` and its commit;
  - `git diff --stat` lists only the copied files, the manifest, the rendered docs, the documents whose tag references `--apply` rewrote, and the edits above.
- [x] 3.2 In each wrapper, create an `adopt-hull-ref-19` OpenSpec change with the deltas of design D4:
  - `session-container-engine`, `toolchain-library` and `container-setup`;
  - MODIFIED blocks start from the wrapper's own requirement text;
  - "Local images on machine hosts are documented" is ADDED in the five wrappers without it, and MODIFIED in `hull-opal`.

  Validate it with `openspec validate adopt-hull-ref-19 --strict`, then archive it with the specs synced. Verify:
  - each wrapper's main specs contain the six requirements that the two reference changes add;
  - `openspec validate --specs --strict` reports nothing beyond the warnings of the wrapper's `main`.
- [x] 3.3 In each wrapper, run the printed session checklist:
  - through one Haiku subagent per wrapper: the unit triad with `HULL_TEST_TMPDIR` on the workspace mount, `legacy-names.py`, `git diff --check` and strict OpenSpec validation, each with its own log under `.scratch/release-hull-ref-19/` and checked against it;
  - in the main session, the runner modes as serial probes.

  Then:
  - record "Adoption of `hull-ref-19`" in `docs/validation.md`, from the plan's template, with its checklist map, the citation of the reference's release record, the unavailable checks and the pending follow-up;
  - add the result to the wrapper's Real enforcement cell;
  - commit with the printed message and the co-author trailer;
  - run the CI-equivalent packaging dry-run on that commit (`--source-repository yarilc/<wrapper>`, `--source-revision <commit>`, `sha256sum -c`, `--verify-archives`), record its result, remove its output, and merge `adopt-hull-ref-19` into the local `main`.

  Verify for each wrapper:
  - the working tree is clean;
  - every checklist entry passed or is recorded as unavailable with its reason;
  - the dry-run verified both archives.

## 4. Family parity

- [x] 4.1 Run `python3 -I tools/parity.py sync`, then `python3 -I tools/parity.py check table`. Commit the contracts it wrote:
  - in each wrapper on `main`;
  - in `hull-core` through the branch `sync-parity-hull-ref-19`, merged with `--no-ff`.

  Verify:
  - `python3 -I tools/parity.py check` prints `table: aligned`, `block: aligned` and `section: aligned`;
  - `test_alignment` passes in `hull-core` and in the six wrappers, with no product skipped and no pending entry used;
  - all six manifests pin `hull-ref-19`;
  - `git status --short` and `git diff --check` are empty in all seven repositories.
- [x] 4.2 Check the contents of `.scratch/release-hull-ref-19/`, then remove it. Verify that the directory no longer exists.

## Workflow follow-up

- Archive `release-hull-ref-19`, syncing its delta into `reference-release-adoption`. Commit the archive and merge it into the local `main` of `hull-core`. Push only when the user asks.
- Delete the merged local branches on request, with `git branch -d`.

## Follow-up after closure

- Push `hull-core` `main`, the tag `hull-ref-19` and the six wrappers' `main`. Check hosted CI in all seven repositories.
- Confirm on `origin` that `refs/tags/hull-ref-12^{}` peels to `48fa126e3ee389b7012e8659591aa3aa975ce750`, and that `hull-ref-18` and `hull-ref-19` are published.
- `bash tools/release-run.sh hull-ref-19` on WSL: pending.
- `bash tools/release-run.sh hull-ref-19` on the native Linux host: pending.
- From `hull-core` on WSL or the native Linux host: `bash tools/adoption-run.sh ../<wrapper> hull-ref-18 hull-ref-19`, for each of the six wrappers.
- macOS:
  - rerun `--hull-setup` for every installed wrapper. Until the last one has, run `--hull-toolchain add`, `restore` and `remove` only from `hull-core` or from an adopted wrapper;
  - afterwards, check that `.images/storage/overlay/.has-mount-program` still reads `false`, and that a session with a library image starts an engine without a mount program.
- Windows:
  - the first adopted wrapper's setup stops on the old-format store. Recreate the machine, restore, and rebuild the local-image toolchains with their kits;
  - then check a session engine on the WSL kernel.
- The manual steps that `tools/release-run.sh` lists as not run.
