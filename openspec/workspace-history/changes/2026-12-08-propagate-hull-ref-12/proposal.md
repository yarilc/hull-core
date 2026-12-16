# Proposal

## Why

The archived `hull-core` change `harden-ci-host-unit-tests` (merged into `hull-core` `main` at `3ba52fd`) updated six shared files (`network/qualify.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/test_qualification.py`, `tests/test_session.py`, and `tests/test_setup.py`) to eliminate two CI race conditions (`late.sock` bind-before-listen and `/proc/<pid>/stat` TOCTOU) and to bind synthetic `AF_UNIX` sockets via directory file descriptors so tests never hit the 108-byte `sun_path` limit under deep `HULL_TEST_TMPDIR` paths. All five sibling wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`) are still pinned at `hull-ref-11` and do not yet carry these fixes. Tagging `hull-ref-12` in `hull-core` and propagating it across all five wrappers brings the entire Hull family back into lockstep alignment.

## What Changes

- Record the `hull-ref-12` validation summary in `hull-core/docs/validation.md` (covering `python3 -I tools/select-tests.py --tag hull-ref-11` checks runnable in the working session and documenting unavailable runtime modes as pending follow-up), update `hull-core/docs/network-contract.md`'s reference row to `hull-ref-12`, and create the annotated tag `hull-ref-12` on `hull-core` `main`.
- Run `tools/propagate.py` (dry run, then `--apply`) from `hull-core` against all five sibling wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`) from `hull-ref-11` to `hull-ref-12`, updating the six shared files, `tests/test_reference_copy.py` manifests, current-state doc references, and rendered docs on each wrapper's `adopt-hull-ref-12` branch.
- Verify each wrapper adoption with `tests/test_reference_copy.py`, `tests/test_alignment.py`, `tests/test_agent_profile.py`, `tools/legacy-names.py`, `git diff --check`, and targeted Podman-backed unit regression tests; record each adoption in the wrapper's `docs/validation.md`; commit on `adopt-hull-ref-12` and merge into each wrapper's `main`.
- Synchronize the `docs/network-contract.md` parity tables across `hull-core` and all five wrappers so the reference row and all five wrapper rows match identically everywhere.

## Capabilities

### New Capabilities

### Modified Capabilities

<!-- None: workspace-root specs (`product-naming`, `provider-mode-guidance`, `shared-runtime-base`) are unchanged, and the underlying `network-egress` and `unit-test-runner` requirements were already synced into `hull-core/openspec/specs/` when `harden-ci-host-unit-tests` was archived. `.openspec.yaml` declares `skip_specs: true`. -->

## Impact

- **Repositories touched (6):** `hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`.
- **Shared files propagated (6 of 103):** `network/qualify.py`, `tests/test_guard.py`, `tests/test_launcher.py`, `tests/test_qualification.py`, `tests/test_session.py`, `tests/test_setup.py`.
- **Qualification code identity:** Because `network/qualify.py` is in `SHARED_CODE`, adopting `hull-ref-12` updates the qualified code digest in every wrapper; existing installations will re-qualify cleanly on next restricted launch.
- **Out of scope:** Pushing branches/tags to `origin`, bumping `VERSION` or cutting `v1.0.1` GitHub Releases, modifying wrapper-specific `tests/test_wrapper.py` prefixes, or altering `test_render_docs.py`'s 160-line README threshold.
