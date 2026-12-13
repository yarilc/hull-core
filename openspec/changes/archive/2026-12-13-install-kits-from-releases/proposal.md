## Why

The ten toolchain kit READMEs tell operators to install with `git clone` of `main` and to upgrade with `git pull`. `main` can hold unreleased commits that were never smoke-tested. The verified GitHub Release that `toolchain-releases` guarantees appears only in a closing "Releases" section, without the steps to use it.

Several operator instructions also use files that the release archive leaves out, such as `./tests/smoke.sh`. A kit extracted directly in the home directory stops with "clone the kit again", because the registration commands would enter the missing `tests/` directory.

The kits are published at `v1.0.0`, with openspec at `v1.0.1`, so a verified release now exists for every kit.

## What Changes

- **Install, upgrade and roll back from releases.** In every kit README, each platform section (Linux and WSL2, Windows, macOS) installs from the kit's release:
  1. download the archive and `SHA256SUMS`;
  2. verify the checksum and the build provenance attestation;
  3. extract under a kit directory such as `~/kits/` or `C:\Kits\`, into `<kit>-vX.Y.Z/`;
  4. build and register with the printed commands.

  The upgrade section installs the new release next to the old one. Rollback registers the previous recipe again.
- **Operator steps use only archive files.**
  - Checks that need repository-only files, such as smoke tests and host unit tests, move to a maintainer section that starts from a clone.
  - `git clone` and `git pull` appear only there.
  - Operators verify an installation with `--hull-toolchain verify`.
- **The README names the kit's own release.** The commands use the version in `VERSION`. The shared kit packager refuses a README in which any `<kit>-vX.Y.Z` archive name, or any `releases/download/vX.Y.Z` path of the kit's own repository, names another version, or which names no archive of the current version. CI therefore fails on a stale README, and a release can only publish a README that installs itself.
- **Clearer stop when there is no `tests/` directory.** When `build.sh` or `build.ps1` finds no `tests/` directory to register from, the message tells the operator to move the kit into a subdirectory such as `~/kits/`. The old text was "clone the kit again". The behavior does not change.
- **Rollout:**
  - the packager check reaches the kits through a new `kit-ref-4` reference copy;
  - each kit gets a `CHANGELOG.md` `[Unreleased]` entry;
  - no kit is released here.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `toolchain-releases`:
  - new requirements: operator documentation that installs from the verified release, a README that names the kit's own version, and the stop message for a kit without `tests/`;
  - the archive packaging requirement now requires that the archive alone covers the operator steps.

## Impact

- **hull-core:**
  - `toolchain-kit/.github/scripts/package_kit.py` and `tests/test_kit_packaging.py`;
  - a `kit-ref-4` tag;
  - `docs/validation.md`.
- **All ten kits:**
  - `README.md`;
  - the stop message in `build.sh` and `build.ps1`;
  - the README tests (`tests/test_build_sh.py`, or `tests/test_readme.py` in docgen and openspec);
  - `.github/` and `tests/test_reference_copy.py` at `kit-ref-4`;
  - `CHANGELOG.md`.
- **Operators:** they see the new instructions on GitHub at once, and inside the archives from each kit's next release. Each kit's next release needs a `VERSION` bump, and its README must name that version, which the packager enforces.
- **Out of scope:** no change to recipes, images, the registration commands or the wrappers.
