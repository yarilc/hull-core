# Tasks

## 1. Shared kit packager

- [x] 1.1 In `toolchain-kit/.github/scripts/package_kit.py`, add the README version check (design D4), run by `--check-version` and by every packaging run. Add cases to `tests/test_kit_packaging.py`:
  - a README naming both archives of `VERSION` passes;
  - an archive name or a `/<kit>/releases/download/v…/` path with another version fails, naming the README and the version;
  - a README naming no archive of `VERSION` fails;
  - `X.Y.Z` placeholders and another project's `releases/download/v7.5.0/` path are ignored.

  Update the existing fixtures' READMEs. Verify with `python3 -B tools/parallel_tests.py test_kit_packaging`.
- [x] 1.2 Commit the packager change on the hull-core branch `install-kits-from-releases` and tag that commit `kit-ref-4`. Verify that `python3 -I tools/propagate_kit.py ../go-toolchain kit-ref-4` (dry run) lists only `.github/scripts/package_kit.py` and `tests/test_reference_copy.py`.

## 2. Kits

The kit steps for one kit, on its new branch `install-kits-from-releases`:
- **README:** rewrite it as in design D2, D3 and D5:
  - install from a release in each platform section;
  - upgrade and rollback from releases;
  - operator verification with `--hull-toolchain verify`;
  - repository-only checks and `git clone`/`git pull` only under "Maintainers: working from a clone";
  - printed-command examples in the versioned directory.
- **Stop message:** in `build.sh` and `build.ps1`, change it as in design D6.
- **Tests:**
  - update the README tests to the new structure and to `VERSION`;
  - add the missing-`tests/` case to the build tests, and to the PowerShell build tests where the kit has them.
- **Changelog:** add a `CHANGELOG.md` `## [Unreleased]` entry.
- **Reference copy:** propagate `kit-ref-4` with `python3 -I tools/propagate_kit.py --apply <kit> kit-ref-4` from hull-core.
- **Verification:**
  - the kit's host unit tests;
  - its PowerShell tests, in the `powershell` toolchain image, where it has them;
  - `bash tools/powershell.sh <kit>` from hull-core;
  - `python3 -I -B .github/scripts/package_kit.py --check-version`;
  - a packaging dry-run into a scratch directory;
  - `git diff --check`.

  Compare any failure with the kit's `main`. Fix failures caused by the change, and record failures that also occur on `main` as such.
- **Merge:** commit, then fast-forward `main`.

- [x] 2.1 Apply the kit steps to `go-toolchain`, and verify as listed.
- [x] 2.2 Apply the kit steps to `jvm-toolchain`, and verify as listed.
- [x] 2.3 Apply the kit steps to `node-toolchain`, and verify as listed.
- [x] 2.4 Apply the kit steps to `python-toolchain`, and verify as listed.
- [x] 2.5 Apply the kit steps to `rust-toolchain`, and verify as listed.
- [x] 2.6 Apply the kit steps to `openspec-toolchain`, keeping its "Old bundles" and "Updating OpenSpec" content under the right section. Verify as listed.
- [x] 2.7 Apply the kit steps to `docgen-toolchain`, keeping the `operator-kit` spec's documented workflows: machine setup, CA staging, the WSL2 guidance and the upgrade warning about running sessions. Verify as listed, and that `tests/test_readme.py` passes in the `docgen` image.
- [x] 2.8 Apply the kit steps to `al2023-systemd-toolchain`, replacing "from this checkout" with the extracted directory. Verify as listed, and compare the recorded aarch64 failures with `main`.
- [x] 2.9 Apply the kit steps to `rocky9-systemd-toolchain`, in the same way as 2.8. Verify as listed, and compare the recorded aarch64 failures with `main`.
- [x] 2.10 Apply the kit steps to `powershell-toolchain`, adding the install step that its sections lack and moving `./tests/smoke.sh` to the maintainer section. Verify as listed.

## 3. Integration and record

- [x] 3.1 Repeat the design spike with the updated `go-toolchain`, in a scratch directory with `env -i` and a scratch `HOME`:
  - package it with its packager, and verify the archive's line with the README's checksum command, as written;
  - extract it under `$HOME/kits/`, run `./build.sh`, and compare the printed registration command with the README's example;
  - extract it directly in `$HOME`, and check that the new stop message appears and that no recipe is written.

  Verify that both outcomes match the spec scenarios.
- [x] 3.2 Check that `docs/toolchains.md` in hull-core still matches the kits' READMEs. Then add an entry to `docs/validation.md` with:
  - the `python3 -I tools/select-tests.py main HEAD` output and its `map sha256`;
  - the per-kit results of group 2, with failures compared against `main`;
  - the spike of 3.1;
  - checks unavailable in the session with their reason.

  Run the independent per-kit checks in parallel on Haiku sub-agents, each with its own top-level scratch directory, and check every report against its log. Verify that each recorded command passes, or is recorded as unavailable or as a pre-existing failure.

## Follow-up after closure

- Push hull-core, `kit-ref-4` and the ten kits. Check each kit's `verify` job on GitHub.
- Release each kit in its own change: bump `VERSION`, update the README's version, smoke-test, and tag.

## Workflow follow-up

- Archive the change after review, sync the `toolchain-releases` spec, then commit and merge hull-core into `main`.
