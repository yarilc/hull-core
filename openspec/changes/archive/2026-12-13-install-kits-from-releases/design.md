# Design

## Context

- **Kit READMEs.** Each of the ten READMEs is written by hand for its kit, with its own layout:
  - **go, jvm, node, python, rust, openspec and docgen:** they clone in each platform section, and upgrade with `git pull`.
  - **al2023 and rocky9:** they build "from this checkout" in the Linux and Windows sections, and clone only on macOS.
  - **powershell:** it runs `./build.sh` with no install step.
  - **Repository-only files:** several operator sections run files that the archive leaves out: 3 to 7 references to `./tests/…` per README, smoke and service tests included.
- **Kit specs.** Each kit repository has its own OpenSpec specs. Docgen's `operator-kit` requires an operator documentation section; the go and other kit specs describe the registration directory, including "Kit cloned directly in the home directory". None of them requires cloning, so no kit spec conflicts with this change.
- **Registration directory.** Every `build.sh` and `build.ps1` registers from `<kit>/tests` when the kit's parent contains the recipe directory, and stops with "clone the kit again" when `tests/` is missing.
- **Spike, in the working session on 2026-12-13.** The `go-toolchain` HEAD was packaged with its own packager and run with `env -i` and a scratch `HOME`:
  - the archive's checksum line verified with `grep … SHA256SUMS | sha256sum -c -`;
  - extracted under `$HOME/kits/`, `./build.sh` wrote the recipe offline and exited 0;
  - extracted directly in `$HOME`, it stopped with that message, exit 1.
- **Shared kit files.** `toolchain-kit/.github/` in hull-core reaches the kits as a byte-identical reference copy, pinned by `kit-ref-N` through `tools/propagate_kit.py`. The latest tag is `kit-ref-3`.

## Goals / Non-Goals

**Goals:**
- An operator can install, upgrade and roll back any kit from its verified release without Git.
- The README in a release archive always installs that same release.

**Non-Goals:**
- Changing the registration directory logic, recipes, images or printed commands.
- Releasing the kits. Each kit's next release, with its `VERSION` bump, is separate.
- An installer script. The README steps stay explicit commands that operators can read.

## Decisions

**D1. One change in hull-core, committed per repository.** As with `align-toolchain-docs-and-pssa-pin`:
- the hull-core packager change is committed on a branch;
- that commit is tagged `kit-ref-4` and propagated to each kit with `tools/propagate_kit.py`, dry run first;
- each kit's README, stop message and tests are committed on its own `install-kits-from-releases` branch, then merged fast-forward into `main`.

The kits' own specs do not change.

**D2. Extract into the archive's versioned directory under a kit directory.**
- The directory is `~/kits/<kit>-vX.Y.Z/`, or `C:\Kits\<kit>-vX.Y.Z\` on Windows. The archive creates that directory itself, so no renaming is needed.
- An upgrade extracts next to the previous version, and the printed commands name the version.
- The kit directory keeps the kit out of the home directory, which avoids the missing-`tests/` stop.

Alternative rejected: renaming to a fixed `~/kits/<kit>`. An upgrade would then replace the directory that the current registration came from, before the new build is known to work.

**D3. Portable verification commands.**
- **Linux and macOS:**
  - `curl -fLO` fetches the archive and `SHA256SUMS`;
  - `grep ' <archive>$' SHA256SUMS | sha256sum -c -` checks it, with `shasum -a 256 -c -` on macOS. This avoids `--ignore-missing`, which the macOS `shasum` may lack.
- **Windows:**
  - `Invoke-WebRequest -OutFile` fetches the files;
  - the lowercase `Get-FileHash` value is compared with the archive's `SHA256SUMS` line;
  - `Expand-Archive` extracts the archive.
- **Attestation:** `gh attestation verify <archive> --repo yarilc/<kit> --signer-workflow yarilc/<kit>/.github/workflows/release.yml`, the same binding that `tools/verify-published-release.py` uses. The README says what the checksum alone does not prove.
- **Browser downloads on Windows:** they carry the Mark of the Web, which `RemoteSigned` blocks. The Windows section gives `Get-ChildItem -Recurse | Unblock-File` for that case only.

**D4. The README version check lives in the shared kit packager.** `package_kit.py` gains a README check, run by `--check-version` (the CI static step and the release publish step) and by every packaging run (the CI dry-run and the tagged release):
- It reads the kit name and `VERSION`.
- It collects `<kit>-v<semver>.tar.gz` and `.zip` names and `/<kit>/releases/download/v<semver>/` paths.
- It fails when one names another version, or when neither archive of `VERSION` appears.

The patterns require digits, so the `X.Y.Z` placeholders in general text and other projects' release paths do not match.

Alternative rejected: one test per kit. That would be ten copies to keep aligned, which the reference copy already solves.

**D5. README structure.**
- **Operator sections.** Each platform section starts with "Install from a release" (D2, D3), then keeps the kit's build options and printed commands. The examples of printed commands use the versioned directory.
- **Verification.** Operator verification uses `--hull-toolchain verify <name>` and, where the kit documents one, a check inside a session that uses only files in the session.
- **Maintainer section.** A section titled "Maintainers: working from a clone" holds `git clone`, `git pull`, smoke tests, host unit tests and lock updates. A kit that already has a maintainer section moves these items there.
- **Per-kit tests.** Each kit's README tests:
  - assert the new structure, so that `git clone` and `git pull` appear only after the maintainer heading;
  - assert the printed-command examples against `VERSION`;
  - drop the assertions on the old clone path.

**D6. Stop message only.**
- `build.sh` reads `the kit has no tests directory (<path>); move the kit into a subdirectory such as ~/kits/ and run the build again`.
- `build.ps1` reads the same with `C:\Kits\`.

Each kit's build tests gain one case: a kit placed directly in a temporary home, without `tests/`, is refused with this message and writes no recipe. The PowerShell tests do the same where the kit runs `build.ps1` tests.

## Risks / Trade-offs

- **[Until each kit's next release, `main` and the archives hold different READMEs]** → The README on GitHub installs the current release, `v1.0.0` or openspec `v1.0.1`, which exists and builds from its archive (spike). The archive's older README still clones. That ends with each kit's next release, which D4 forces to carry a matching README.
- **[Ten hand-written READMEs drift in wording]** → D4 checks the version, and the per-kit tests check the structure. A common section layout (D5) keeps a review across the kits short.
- **[`gh` is not installed on many operator hosts]** → The checksum step works without it. The README states the limit, and the release page offers the GitHub CLI link.
- **[macOS or Windows steps cannot run in the session]** → The session runs the Linux flow from a packaged archive for one offline kit (go) and the stop message in a scratch home. The macOS and Windows install steps are follow-up on those hosts.

## Migration Plan

1. Commit the packager check in hull-core, tag `kit-ref-4`, and propagate it.
2. Update each kit's README, stop message, tests and `CHANGELOG.md` `[Unreleased]`, and merge.
3. Release each kit later, with its `VERSION` and README bumped together.

Rollback: revert the commits per repository. The tag `kit-ref-4` stays, unused.
