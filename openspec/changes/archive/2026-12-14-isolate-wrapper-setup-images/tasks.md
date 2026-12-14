# Tasks

## 1. Per-Wrapper Setup Image Label and Reuse Validation

- [x] 1.1 Update `build_image()` in `setup/setup.py` to pass `--label io.hull.product=<PROFILE.name>` on `podman build` for engine, proxy, and guard toolchain builds, and verify with unit tests in `tests/test_setup.py` that `podman build` receives `--label io.hull.product=<profile.name>` and that two distinct profiles produce different build labels.
- [x] 1.2 Add `image_product_label(name, env)` in `setup/setup.py` and gate reuse of `images['engine']`, `images['proxy']`, and `images['toolchain']` in `main()` on `image_product_label(...) == PROFILE.name`; verify with unit tests in `tests/test_setup.py` that an unlabeled or foreign-labeled image triggers a rebuild even when `--hull-advanced-setup` declines refresh, while a matching labeled image is reused and tagged.
- [x] 1.3 Verify that the engine image retains its `io.containers.capabilities` label alongside `io.hull.product` and that `tests/test_setup.py`, `tests/test_engine.py`, `tests/test_alignment.py`, and `tests/test_legacy_names.py` pass via `python3 -m unittest`.

## 2. Setup Guide, Propagation Rules, and Changelog

- [x] 2.1 Update `docs/setup.md` to replace the cross-wrapper shared-image explanation with per-wrapper image identity (`io.hull.product=<wrapper>` with shared filesystem layers on disk, and ID sharing across retained releases of the same wrapper) while retaining the ID-safe manual `setup-*` tag removal commands and `podman ps` / `podman image inspect` examples; verify the wording matches the `container-setup` spec delta and passes `python3 tools/legacy-names.py`.
- [x] 2.2 Update `tools/propagate.py` (`migration_notes()`) and `docs/propagation.md` (adding a migration section for `isolate-wrapper-setup-images`) so wrapper guides still carrying `"Wrappers share images."` or `UNSAFE_TAG_RULE` receive an accurate adoption note and updated guides pass cleanly; verify with updated unit tests in `tests/test_propagate.py`.
- [x] 2.3 Add an entry under `## [Unreleased]` in `CHANGELOG.md` summarizing per-wrapper image labeling and reuse migration, and verify `git diff CHANGELOG.md` shows no edits to released sections.

## 3. End-to-End Integration Verification

- [x] 3.1 Run the host unit test suite and runtime setup/qualification checks (`bash tests/run-runtime.sh --setup-runtime` and `bash tests/run-runtime.sh --qualification`) in a session with a working rootless Podman service, verifying that built engine, proxy, and guard toolchain images carry `io.hull.product=hull-core` and pass setup smoke and qualification.
- [x] 3.2 Run `openspec validate "isolate-wrapper-setup-images" --strict` inside `hull-core` and confirm zero errors or warnings.

## Workflow follow-up

- Archive `isolate-wrapper-setup-images` once implementation and verification are complete.
- Tag the next `hull-ref-N` release and propagate `setup/setup.py` and the `docs/setup.md` update to all six agent wrappers with `tools/propagate.py`.
