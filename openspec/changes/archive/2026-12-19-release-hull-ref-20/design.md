# Design

## Context

See `proposal.md` for the motivation.

**State on 2026-12-19 at 19:20Z:**

- `hull-core` `main` is `a0107a6f2eca7d841eba45a6d95fc1fa14861605`, equal to `origin/main`. The previous reference tag is `hull-ref-19` (`7d06d4e`). No `hull-ref-20` tag exists.
- The branch `release-hull-ref-20` holds two commits on `a0107a6`:
  - `a91a62b`, the record "Release `hull-ref-20`", with the session checks of `select-tests.py --tag hull-ref-19`. Its follow-up list makes the merge and tag wait for the proxy recheck, due at or after 2026-12-20T23:07:22Z. This change moves that gate to the push (D1);
  - `1071684`, the shared memory.
- The only active `hull-core` change besides this one is `migrate-hull-runtime-node24`. It is tracked on `main`, so the tag carries it, and the full tier validates it strictly. That validation passes.
- **Shared inventory since `hull-ref-19`:** the same plan for all six wrappers. 14 modified files:
  - `.github/scripts/package_release.py`, and `.github/workflows/ci.yml` and `release.yml`;
  - `launcher/engine/Containerfile`;
  - `network/Containerfile`, `network/README.md`, `network/control.py` and `network/guard-build.Containerfile`;
  - `tests/test_alignment.py`, `test_guard.py`, `test_launcher.py`, `test_platform.py`, `test_release_packaging.py` and `test_setup.py`.

  The plan also adds `.github/scripts/privacy.py` and removes nothing. It prints no migration note. It asks to review two lines of each wrapper's `AGENTS.md` that name `.github/scripts/privacy.py`, and renders `README.md`.
- **Wrappers:** each is clean on `main`, equal to `origin/main`, and pins `hull-ref-19`. The `main` commits are `hull-amber` `1d7e4c5`, `hull-cobalt` `e803af6`, `hull-jade` `b1d403a`, `hull-opal` `554cba2`, `hull-quartz` `72b3cb4` and `hull-slate` `3b94011`. Each has one planned, tracked change for its agent CLI pin.
- **Wrapper specs:**
  - All six carry `network-egress`. Its requirement "Restricted sessions run the application under a confined init" has the reference's `hull-ref-19` wording, without the edits of `fix-non-dumpable-guard-tests`; `hull-quartz` differs only by blank lines.
  - `workspace-mounts` already uses the `operator` profile name that `protect-git-and-documentation-privacy` introduced.
  - The other capabilities changed since `hull-ref-19` (`family-workspace`, `github-releases`, `toolchain-releases`, `upstream-update-admission`) are not carried by the wrappers.
- **Privacy:** `privacy.py check --ref refs/heads/main` fails in every wrapper at `tests/test_launcher.py:1329`, the file the adoption replaces.
- **Session:** Linux `aarch64` with a rootless TCP engine. It runs at most two containers at once. It reaches the registries only while the user enables network access.

## Goals / Non-Goals

**Goals:**

- One local annotated tag `hull-ref-20`, created now and pushed only after the proxy recheck holds. Its shared inventory is byte-identical to `a0107a6`, the candidate of the recorded session checks.
- Six adoptions merged into local `main`, each with a passing privacy check, a synced `network-egress` spec and a packaging dry-run.
- Identical parity tables, and a shared memory that matches the result.

**Non-Goals:**

- No change to a shared file. The x86_64-only guard fixture and the other macOS harness defects need changes of their own.
- No pin change. If the recheck fails, a new change corrects the pin before anything is pushed (D2, D7).
- The recheck and the push are not tasks of this change: they follow its closure.

## Decisions

### D1. The tag is local until the recheck; the branch stays reference-only

The merge, the tag and the six adoptions happen now, in local repositories. The push of the tag and of the seven `main` branches waits for the recheck in D2. Before the merge the branch gets only reference-only documents:
- the tag list in `docs/propagation.md`;
- the reference cell of `docs/network-contract.md`;
- the follow-up lines that wait for the next release;
- in the release record, the gate moved from the tag to the push.

`git diff --name-only a0107a6 <merge>` must list no file of the wrappers' manifest. The session checks recorded at `a0107a6` therefore remain the tag's evidence.

**Alternatives:**
- Tag only after the recheck. The user chose it first, then rejected it: it held every task, the adoptions included, for 36 hours. It protected nothing more, because a tag is published only by the push, and D7 lets an unpushed tag move.
- Tag and push before the recheck. A failed recheck would then need a new change, a `hull-ref-21` tag and a second published adoption round.

### D2. The recheck gates the push

At or after 2026-12-20T23:07:22Z, after this change closes and before any push, with network access:
- read the Docker Hub metadata of `3.11-slim-bookworm` and `3.11.18-slim-bookworm`, and the `docker-library/repo-info` index history;
- confirm in the registry that the admitted index `239247b4474b` and its `linux/amd64` and `linux/arm64/v8` children still resolve;
- check the Debian security tracker for DLA-4975-1 and for any later DLA against the admitted package versions.

The recheck holds when the index is not withdrawn and no later build fixes a defect that the admitted build carries. A newer routine rebuild that fixes nothing in the admitted build does not supersede it.

The result goes into "Change `refresh-proxy-python-base`", replacing its pending follow-up, and into the release record, through a commit on `hull-core` `main` before the push. The tag stays on its merge commit: the record is a reference-only document.

If the index is withdrawn or superseded, nothing is pushed. A new emergency check runs for the input, as `docs/propagation.md` "Emergency fixes" requires, and opens its own change. That change corrects the pin and follows D7: it moves the unpushed tag and repeats the six adoptions on it.

If the session has no network access at the time, the recheck is unavailable and the push waits: it is the gate the user chose. The recheck's scripts live under `.scratch/proxy-recheck/`.

### D3. Wrapper adoption steps

All six wrappers have the same plan, so each adoption does the same steps on a branch `adopt-hull-ref-20`:

1. Dry run, then `--apply`.
2. Review the two `AGENTS.md` lines that name `.github/scripts/privacy.py`. They belong to the family block, which `tools/parity.py` keeps in step, and are correct once the file exists. No edit is expected.
3. Confirm that:
   - `migration_notes()` is empty;
   - `render_docs.py --check --target ../<wrapper> --tag hull-ref-20` exits 0;
   - `tests/test_reference_copy.py` pins `hull-ref-20`;
   - `privacy.py check --ref refs/heads/adopt-hull-ref-20` passes, for the first time since `hull-ref-19`.

The planned agent CLI change in each wrapper stays as it is. It applies later on the adopted `main`. The wrappers' `CHANGELOG.md` stays as it is, as for `hull-ref-19`.

### D4. Wrapper spec delta

Each `adopt-hull-ref-20` change has one MODIFIED block in `network-egress`, "Restricted sessions run the application under a confined init". It applies the two edits of `fix-non-dumpable-guard-tests` to the wrapper's own requirement:
- the waiting guard "SHALL be non-dumpable";
- the "Confined supervisor" scenario adds "the application cannot list the waiting guard's descriptors or open its memory".

The wrappers already carry the reference's wording, so the block equals the reference's delta and keeps every scenario. Each change passes `openspec validate adopt-hull-ref-20 --strict` and is archived with its spec synced. Afterwards, `openspec validate --specs --strict` may report only the warnings already on the wrapper's `main`.

### D5. Verification

**`hull-core`.** After the D1 edits:
- run `select-tests.py` for the branch's working-tree changes, and run what it prints;
- after the merge, run the CI-equivalent packaging dry-run on the merge commit, the commit the tag points to. As for `hull-ref-19`, this means `SOURCE_DATE_EPOCH` from it, `sha256sum -c` and `--verify-archives`.

**Wrappers.** One Haiku subagent per wrapper runs a prepared script, with its own directory and log under `.scratch/release-hull-ref-20/`. The script covers:
- the unit triad on host Python, with `HULL_TEST_TMPDIR` on the workspace mount;
- `legacy-names.py`, `git diff --check`, and `render_docs.py --check` at the tag;
- strict OpenSpec validation;
- the packaging dry-run, with `--source-repository yarilc/<wrapper>` and `--source-revision <commit>`. The dry-run is required because the shared release packager changed.

Every report is checked against its log.

**Runner modes.** The main session runs each wrapper's checklist modes serially:
- through a scratch copy of the wrapper's runner that uses the engine user, the method of "Release `hull-ref-20`";
- only when the wrapper's runtime and guard toolchain images build in the session, and only for cases that fit in two containers.

The record names every other mode as unavailable, with its reason.

### D6. The change directory stays untracked until the archive

`openspec/changes/release-hull-ref-20/` stays out of the release commits, as for `release-hull-ref-19`, so the tag carries no extra active change and the hosts' clean-tree check passes. The archive commit adds it after the last adoption and the parity sync.

### D7. A defect or a failed recheck before the push

A shared test may fail in a wrapper because of shared code, or the recheck in D2 may fail. Until the user pushes:
- the fix goes on a `hull-core` branch, through the change that the defect or the new emergency check opens;
- the unpushed tag moves to its merge;
- the wrappers take the corrected files: on their adoption branch while it is open, otherwise by repeating the adoption from their commit before it (see Rollback);
- the release record names both commits.

After the push, a defect opens a new change and a new tag, as `docs/propagation.md` step 3 requires.

## Risks / Trade-offs

- **[The recheck finds the pin withdrawn or superseded]** → Nothing is pushed. The new emergency check opens a change that corrects the pin, moves the unpushed tag and repeats the six adoptions (D7). The cost is one more local adoption round, against a low chance of failure.
- **[A later session pushes before the recheck]** → The release record, `status.md` and `open-items.md` state that the push waits for the recheck, and the recheck is the first item of the follow-up. Pushes happen only on the user's request.
- **[No network when the recheck is due]** → The push waits. The user enables access for the session, or the recheck runs on a host and its record is committed here.
- **[The engine, full qualification and nested systemd never ran in a session]** → The tag cites the session record, and the host release runs are its first real runs. A failure after the push opens a new change and tag (D7).
- **[Wrapper runner modes need images the session may not build]** → D5 records each mode's actual result or reason. `tools/adoption-run.sh` on the hosts covers the rest.
- **[Installed wrappers run stale images]** → The proxy, engine and guard identities change, so operators rerun `--hull-setup` for every installed wrapper after the push. The follow-up lists it.

## Migration Plan

1. **`hull-core`, branch `release-hull-ref-20`:**
   - verify the starting state, make the D1 document edits and run the D5 checks;
   - commit, and merge with `--no-ff` into `main` ("Merge reference preparation for hull-ref-20");
   - confirm that the six dry runs `hull-ref-19 HEAD` exit 0 with the plan above;
   - run the packaging dry-run on the merge;
   - tag with `git tag -a hull-ref-20 -m "Reference Hull: guard compiler on Alpine 3.25.1, proxy base and session engine refresh, privacy gate"`, then `privacy.py check --ref refs/tags/hull-ref-20`.
2. **Adopt in the six wrappers** (D3, D4 and D5). Record "Adoption of `hull-ref-20`" in each wrapper's `docs/validation.md`, add the result to its Real enforcement cell, commit, and merge into local `main`.
3. **Family parity:**
   - run `tools/parity.py sync` and `check table`;
   - commit in each wrapper, and in `hull-core` through `sync-parity-hull-ref-20`;
   - update the shared memory;
   - check `test_alignment` in all seven repositories.
4. **Archive** `release-hull-ref-20`, without spec sync (`skip_specs`).
5. **Push gate, after closure:** at or after 2026-12-20T23:07:22Z, the recheck (D2) and its record on `main`. If it fails, stop: nothing is pushed, and the new change follows D7.
6. **Operator follow-up**, once the recheck holds:
   - push the seven `main` branches and the tag;
   - run the host release runs and adoption runs;
   - rerun `--hull-setup` for every installed wrapper.

**Rollback before push:**
- delete the local tag;
- reset `hull-core` `main` to `a0107a6`;
- in each wrapper, delete `adopt-hull-ref-20`, or reset `main` to its commit above when the adoption was already merged.
