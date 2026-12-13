## 1. Packager

- [x] 1.1 Refuse excluded tracked files referenced by `build.sh` or `build.ps1` in `collect_release_files`
- [x] 1.2 Cover literal, backslash and quoted-split references, an `include` override and no false positive in `toolchain-kit/.github/scripts/test_kit_packaging.py`
- [x] 1.3 Run the tests that `tools/select-tests.py` selects and record them in `docs/validation.md`

## 2. Distribution

- [x] 2.1 Tag `kit-ref-2` locally
- [x] 2.2 Copy `toolchain-kit/.github/` into the ten kits and update each `tests/test_reference_copy.py`, then run each kit's unit tests

## 3. openspec-toolchain 1.0.1

- [x] 3.1 Keep `tools/bundle.py` in `release.json`, bump `VERSION` to 1.0.1, add the CHANGELOG section and `tests/test_release_payload.py`
- [x] 3.2 Record the operator smoke runs on x86_64 and aarch64 in `release-smoke.json`

## Follow-up after closure

- Done 2026-12-13: hull-core, `kit-ref-2`, the ten kits and the `openspec-toolchain` `v1.0.1` tag pushed. The release was verified (see `release-record.md`), and `openspec` was reinstalled from the v1.0.1 archive on macOS.
