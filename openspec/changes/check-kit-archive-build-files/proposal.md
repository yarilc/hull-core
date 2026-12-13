## Why

The `openspec-toolchain` v1.0.0 release archives omitted `tools/bundle.py`. The packager excludes `tools/` by default, and the kit's `release.json` did not keep the assembler. As a result, `build.sh` and `build.ps1` failed from the extracted archive with `No module named 'bundle'`.

The `toolchain-releases` spec already requires that an archive be usable without the repository. No check enforced it, so CI, the smoke record and the release workflow all passed. The smoke tests run on a Git checkout, where the excluded file exists.

## What Changes

- The kit packager refuses a payload that excludes a tracked file referenced by the kit's build scripts (`build.sh`, `build.ps1`). It catches both a literal path and a path built from a quoted directory and a quoted file name, as in `Join-Path 'tools' 'bundle.py'`.
- The check runs wherever the payload is collected: in CI (`verify` packages the kit) and in the release workflow before publication.
- The fix is shared as `kit-ref-2` and propagated to the ten kits.
- `openspec-toolchain` 1.0.1 keeps `tools/bundle.py` in its archives and adds a kit test for its build files.

## Capabilities

### New Capabilities

### Modified Capabilities

- `toolchain-releases`: new requirement "Archive holds the build script inputs", enforced by the packager.

## Impact

- hull-core: `toolchain-kit/.github/scripts/package_kit.py`, its tests, and the `kit-ref-2` tag.
- Ten kits: an updated `.github/` copy and reference manifest.
- `openspec-toolchain` additionally: `release.json`, `VERSION` 1.0.1, `CHANGELOG.md`, `tests/test_release_payload.py`.
- The v1.0.1 release of `openspec-toolchain` needs new operator smoke runs on both architectures before the tag is pushed.
