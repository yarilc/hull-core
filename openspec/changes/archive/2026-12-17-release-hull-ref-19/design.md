# Design

## Context

See `proposal.md` for the motivation.

**State on 2026-12-17:**

- `hull-core` `main` is `faf9d5e674cda7e784d49da3b9eea6378baf27e4`, equal to `origin/main`, with green hosted CI.
  - The previous reference tag is `hull-ref-18` (`93259e4095c57536d51be6c6b385d43907f9dd48`).
  - The merged local branches of the two engine changes still exist.
- Eight changes were merged since `hull-ref-18`. Only two of them touch the shared inventory:
  - `use-native-overlay-in-session-engine` (merge `7731cfb`);
  - `rebuild-local-images-after-machine-recreation` (merge `839729d`).
- The other six are reference-only: `keep-parity-history-commits`, `powershell-test-tmpdir`, `version-workspace-openspec-history`, `add-family-parity-tool`, `add-release-runner` and `move-kit-caches-to-hull-cache`.
- The six wrappers are clean on `main`, equal to `origin/main`, pinned to `hull-ref-18`, and have no active OpenSpec change.
- `python3 -I tools/propagate.py ../<wrapper> hull-ref-18 HEAD` exits 0 for all six, and reports:
  - **10 modified shared files:** `launcher/engine/Containerfile`, `launcher/engine/storage.conf`, `network/qualify.py`, `setup/engine.py`, `setup/setup.py`, `setup/toolchains.py`, `tests/test_engine.py`, `tests/test_qualification.py`, `tests/test_setup.py` and `tests/test_toolchains.py`;
  - **nothing added, removed or not adopted**, no `review:` line and no `migration:` line;
  - **rendered docs:** `README.md` and `docs/toolchains.md`;
  - **reference changes:** 9. Only the two engine changes have deltas for capabilities the wrappers carry: `container-setup`, `session-container-engine` and `toolchain-library`;
  - **checklist:**
    - the unit triad;
    - `legacy-names.py`;
    - `--setup-runtime`, `--qualification`, `--wrapper` and `--network`;
    - `-k SessionEngineTests` (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate`), or the full default mode (`hull-opal`, whose runner defines no selection);
  - **preparation:** an engine image build;
  - the map digest `0b396a56…`.
- `python3 -I tools/select-tests.py --tag hull-ref-18` prints:
  - the full unit suite, ShellCheck, and Python 3.9 compilation of 19 files;
  - `git diff --check`, `parity.py check block section`, `render_docs.py --check` and `legacy-names.py`;
  - strict validation of 14 capabilities;
  - six runner modes: `--setup`, `--setup-runtime`, `--qualification`, `--wrapper`, default and `--network`.
- **Evidence already recorded in `docs/validation.md`:**
  - "Runtime modes on the macOS Podman Machine" ran `main` `839729d`:
    - the builds, `--qualification`, `--wrapper` and the network engine test passed;
    - `SessionEngineTests` passed with a systemd target on kernel overlay;
    - the remaining failures came from the test harness on the `aarch64` SELinux VM.
  - "macOS upgrade with hull-core as the canary" ran `main` `701f05d`, and recorded the guided store rebuild and the benchmark.
  - Neither `701f05d` nor `faf9d5e` changed a shared file.
- **Session limits, as for `hull-ref-18`:**
  - the session has no runtime or guard image, no registry access and no SSH;
  - `hull-slate`'s runner needs a Unix socket, which the session denies;
  - `localhost/docgen:1.0.0`, `localhost/al2023-systemd:1.0.0` and `localhost/powershell:1.0.0` are available to the session engine.
- **Wrapper-owned text the copy does not reach:**
  - every wrapper's `docs/setup.md` has the "Shared host stores are not guaranteed backward-compatible" paragraph, followed by "The previous release is retained.". The reference inserts its store rebuild steps between the two;
  - `hull-amber/docs/network-contract.md` lists "the FUSE and TUN devices" in its engine qualification text;
  - `hull-quartz/SECURITY.md` lists `/dev/fuse` among the engine's hardening exceptions.
- **Wrapper specs differ from the reference's:**
  - the wrappers word their own requirements, so the requirement blocks the engine changes modify differ by a few lines;
  - `toolchain-library` "Local images on machine hosts are documented" exists only in `hull-opal`;
  - none of the six has the requirements those changes add.

## Goals / Non-Goals

**Goals:**

- One annotated tag, `hull-ref-19`, whose shared inventory is byte-identical to `main` `839729d`, the commit the macOS runs used.
- An automated gate in the propagation plan for the wrapper-owned documentation steps.
- Six adoptions merged into local `main`, with synced specs, records and aligned parity tables.

**Non-Goals:**

- No change to any shared file, including removing the inert `hull-ref-12` and `hull-ref-17` `ADOPTION_PENDING` entries. They apply only while a sibling pins those tags, and none does.
- The macOS test-harness defects, the engine task limit and the CPU budget. Each opens its own change.
- Pushes, product releases, and runs on other hosts. These are follow-up.

## Decisions

### D1. The release preparation changes only reference-only files

The branch `release-hull-ref-19` edits only these files:
- `tools/propagate.py`, `tests/test_propagate.py` and `docs/propagation.md`;
- `docs/validation.md`, and the reference cell of `docs/network-contract.md`.

`git diff --stat 839729d <merge>` must then list no file of the wrappers' manifest. The macOS phase 1 and phase 2 records therefore stand as the tag's runtime evidence on `aarch64`. The release record cites them, rather than leaving the runtime modes with no run at all while they are unavailable in the session.

**Alternative:** fold the harness defects or the engine budget into the release. Rejected, because each changes shared code that the macOS runs did not verify, and each needs its own design.

### D2. Migration notes for the documentation the copy does not reach

`migration_notes(target)` gets two generic checks, in the style of the `isolate-wrapper-setup-images` checks:

- **Setup guide.** `docs/setup.md` exists and lacks either:
  - `.has-mount-program`, from the store rebuild steps;
  - `Build each of those images again`, from the local-image rebuild.

  The note asks for the reference's text, from "The first release whose session engine runs nested containers on the kernel's overlay file system" through "needs the rebuild once more". It goes after the shared-store paragraph of "Managed installation and launch", and the note names the new `docs/propagation.md` section.
- **FUSE wording.** `docs/network-contract.md` or `SECURITY.md` matches `/dev/fuse` or `FUSE and TUN devices`. The note asks to describe the engine with the TUN device and no FUSE device, as the reference's contract does.

`tests/test_propagate.py` covers each note:
- present on a wrapper without the edit;
- absent after it;
- absent for a guide that carries both sentences.

The dry runs must print the setup note for all six wrappers, and the FUSE note for `hull-amber` and `hull-quartz` only.

**Alternative:** rely on the checklist in `docs/propagation.md` alone. Rejected, because the notes give the adoption a mechanical completion check, as earlier documentation migrations had.

### D3. Wrapper adoption steps

All six wrappers have the same plan, so each adoption does the same steps:

1. Dry run, then `--apply` (branch `adopt-hull-ref-19`).
2. In `docs/setup.md`, insert the reference's text from D2 verbatim, after the shared-store paragraph and before "The previous release is retained.". The text names no wrapper command, and `hull` is the family's default machine name, so nothing is substituted.
3. Only in `hull-amber/docs/network-contract.md` and `hull-quartz/SECURITY.md`, change the engine's device list to the TUN device and no FUSE device. No other wording changes.
4. Confirm that `migration_notes()` is empty, that `render_docs.py --check --target ../<wrapper> --tag hull-ref-19` exits 0, and that the manifest pins `hull-ref-19`.

The wrappers' `CHANGELOG.md` stays as it is: since `hull-ref-15`, the wrappers have recorded adoptions only at product releases.

### D4. Wrapper spec deltas start from the wrapper's own text

Each `adopt-hull-ref-19` change takes its deltas from the two archived reference changes:

| Capability | ADDED | MODIFIED |
| --- | --- | --- |
| `session-container-engine` | Engine storage on kernel overlay | Engine for sessions with library images; Fixed engine hardening exceptions; Engine documentation |
| `toolchain-library` | Old-format image store is refused; Restore reports local images lost with the machine; Local images on machine hosts are documented (all except `hull-opal`) | Read-only image store in the library; Local images on machine hosts are documented (`hull-opal` only) |
| `container-setup` | Setup deletes an empty old-format image store; Setup stops on an old-format store with image toolchains | none |

- **ADDED requirements** take their final text from the reference's main spec at the tag, with the wrapper's name where the reference names `hull-core`.
- **MODIFIED blocks** start from the wrapper's current requirement and apply the same edits that the reference delta made. They keep the wrapper's own scenarios and wording, because a MODIFIED block replaces the whole requirement.
- "Local images on machine hosts are documented" is ADDED in five wrappers, because they never synced it from `document-machine-lease-contract`. It is ADDED in its final text after `rebuild-local-images-after-machine-recreation`.

Each change passes `openspec validate adopt-hull-ref-19 --strict` and is archived with the specs synced. After the archive, `openspec validate --specs --strict` may report only the requirement-length warnings that the wrapper's `main` already has.

### D5. Verification in the session

**`hull-core`, before the tag.** Haiku subagents run the checks that the selector prints. Each gets a prepared script, its own directory and log under `.scratch/release-hull-ref-19/`, and a `HULL_TEST_TMPDIR` on the workspace mount.
- **Unit suites.** The full suite runs on host Python, and in `localhost/docgen:1.0.0` on Python 3.12. Each runs both on the candidate and on a detached `hull-ref-18` baseline worktree. A failure counts against the release only when it fails on the candidate alone and is not caused by the session.
- **Python 3.9** compilation of the selected files runs in `localhost/al2023-systemd:1.0.0`, as for `hull-ref-18`.
- **In the main session:**
  - the static checks, `parity.py check block section` and strict OpenSpec validation;
  - the CI-equivalent packaging dry-run;
  - serial probes of the six runner modes, ShellCheck and the engine build.
- Every report is checked against its log. The record names the groups that shared the engine.

**Wrappers.** Each wrapper gets one Haiku subagent with a prepared script for:
- the unit triad on host Python;
- `legacy-names.py`, `git diff --check`, and `render_docs.py --check` at the tag;
- strict OpenSpec validation;
- the packaging dry-run, with `--source-repository yarilc/<wrapper>` and `--source-revision <commit>`.

The main session probes the runner modes serially, and records each actual result or the reason it is unavailable.

### D6. The change directory stays untracked until the archive

`openspec/changes/release-hull-ref-19/` stays out of the release commits, as `release-hull-ref-18` did, so the tag carries no active change. `tools/release-run.sh` refuses a dirty tree. A tagged active change would also add its validation to every host's full tier. The archive commit adds it after the last adoption.

### D7. A defect found during adoption, before any push

A shared test may fail in a wrapper because of shared code, as `hull-opal`'s alignment case did for `hull-ref-18`:
- The fix goes on a `hull-core` branch, and the unpushed tag moves to its merge.
- Wrappers already adopted take the corrected file on their adoption branch.
- The release record names both commits.

Once the tag is pushed, a defect opens a new change and a new tag, as `docs/propagation.md` step 3 says.

**Alternative:** always use a new tag. This is not needed while nothing is published, and the `hull-ref-18` precedent kept one tag per release.

## Risks / Trade-offs

- **[An earlier-release wrapper marks the rebuilt store old-format again]** → The release changes no code for this. Each adopted guide carries the warning (spec scenario). The follow-up orders the upgrades: until every installed wrapper has rerun setup, `--hull-toolchain add`, `restore` and `remove` run only from `hull-core` or from an adopted wrapper. A store marked again is repaired by the documented rebuild.
- **[Windows hosts still hold an old-format store]** → The first adopted wrapper's setup stops with the machine-recreation steps, and names the local-image toolchains to rebuild with their kits. Phase 2 exercised this path on macOS, and Windows stays a pending follow-up of `use-native-overlay-in-session-engine`.
- **[Session unit results are noisy]** → The baseline comparison in D5 separates session failures from regressions, as it did for `hull-ref-18`.
- **[Runtime modes do not run in the session]** → They are recorded as unavailable. The tag cites the macOS records (D1), and the follow-up runs `tools/release-run.sh` on WSL and on the native Linux host.
- **[Spec drift in the wrappers]** → D4 edits each wrapper's own requirement instead of pasting the reference's. Strict validation and the archive's sync check catch a dropped scenario.

## Migration Plan

1. **`hull-core`, branch `release-hull-ref-19`:**
   - make the D2 notes, their tests and the propagation section;
   - run the D5 checks;
   - record the release and move the reference parity cell;
   - commit, and merge with `--no-ff` into `main`;
   - confirm that the six dry runs exit 0 and print the expected notes;
   - tag with `git tag -a hull-ref-19 -m "Reference Hull: session engine on kernel overlay and local-image rebuild guidance"`.
2. **Adopt in the six wrappers** (D3, D4 and D5):
   - record "Adoption of `hull-ref-19`" in each `docs/validation.md`, and add the result to the wrapper's Real enforcement cell;
   - commit, and merge into local `main`.
3. **Family parity:**
   - run `python3 -I tools/parity.py sync`, then `check table`, which prints `table: aligned`;
   - commit in each repository it wrote, `hull-core` through `sync-parity-hull-ref-19`;
   - check that `test_alignment` passes in all seven repositories.
4. **Archive** `release-hull-ref-19`, syncing `reference-release-adoption`.
5. **Operator follow-up:**
   - push the seven `main` branches and `hull-ref-19`, and check hosted CI;
   - run `tools/release-run.sh` on WSL and on the native Linux host;
   - run `tools/adoption-run.sh` for the six wrappers;
   - on each host, rerun `--hull-setup` for every installed wrapper. On macOS, check after the last one that the store marker still reads `false`.

**Rollback before push:**
- delete the local tag;
- reset `hull-core` `main` to `faf9d5e`;
- in each wrapper, `git switch main && git branch -D adopt-hull-ref-19`, or reset `main` to its current commit when the adoption was already merged.
