# Design

## Context

See `proposal.md` for motivation and scope. All six repositories (`hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`) are clean on `main` and synced with `origin/main`. The five wrappers are pinned to `hull-ref-11`, while `hull-core` is ahead with the archived `harden-ci-host-unit-tests` change (`3ba52fd`), modifying six shared files:
- `network/qualify.py` (in `SHARED_CODE`)
- `tests/test_guard.py`
- `tests/test_launcher.py`
- `tests/test_qualification.py`
- `tests/test_session.py`
- `tests/test_setup.py`

This change follows `hull-core/docs/propagation.md` strictly: tag in `hull-core`, dry-run + `--apply` via `tools/propagate.py` per wrapper, validate in the working session (using the session Podman engine where `AF_UNIX` is needed), merge each `adopt-hull-ref-12` branch into `main`, and synchronize `docs/network-contract.md` parity tables across all six repositories.

## Goals / Non-Goals

**Goals:**
- Publish annotated tag `hull-ref-12` on `hull-core` `main` with an up-to-date `docs/validation.md` release entry and `docs/network-contract.md` reference row.
- Propagate `hull-ref-11` → `hull-ref-12` cleanly via `tools/propagate.py --apply` to all five sibling wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`) without hand-editing shared files.
- Verify byte-for-byte manifest alignment (`tests/test_reference_copy.py`), `tests/test_alignment.py`, `tests/test_agent_profile.py`, `tools/legacy-names.py`, `git diff --check`, and Podman-backed regression tests for the six changed files in every wrapper.
- Keep `docs/network-contract.md` parity tables identical across all six repositories.

**Non-Goals:**
- Pushing branches or tags to `origin` (left to the operator after review).
- Bumping `VERSION` or cutting `v1.0.1` releases.
- Running host-only runtime runner modes (`tests/run-runtime.sh --setup-runtime`, `--qualification`, `--network`, etc.) that are unavailable inside the restricted working session; those are recorded as pending follow-up per `docs/propagation.md` §1 and §5 (`tools/adoption-run.sh`).
- Modifying per-wrapper `tests/test_wrapper.py` prefixes or `tests/test_render_docs.py` README line-count checks.

## Decisions

### 1. Pre-tag `hull-core` validation and commit order
Before creating `hull-ref-12`, run the session-available checks from `python3 -I tools/select-tests.py --tag hull-ref-11` (`map sha256 98170a496ecc4c568f3e1e2a5c36f96191a4026201c12871f3e9c4d0c5cad569`), including Python 3.9 compilation (`py_compile`) of the changed Python files in the available `localhost/al2023-systemd:1.0.0` image, static checks (`git diff --check`, `tools/render_docs.py --check`, `tools/legacy-names.py .`), OpenSpec strict validation on `hull-core` specs, and targeted Podman-backed unit tests. Record the results and unavailable runner modes in `hull-core/docs/validation.md` under `## Release \`hull-ref-12\` (2026-12-08)` and update the reference row in `hull-core/docs/network-contract.md` to `Reference (\`hull-ref-12\`, shared launcher core)`. Commit on `hull-core` `main`, then create annotated tag `hull-ref-12` on that commit.

**Why commit `docs/validation.md` and the `hull-core` parity row before tagging:** `tools/propagate.py` copies the reference commit SHA into every wrapper's `tests/test_reference_copy.py` and `docs/network-contract.md`. Recording the release entry and reference row on the tagged commit keeps the reference row immediately accurate when copied to the wrappers.

### 2. Mechanical propagation via `tools/propagate.py`
Run `python3 -I tools/propagate.py ../<wrapper> hull-ref-11 hull-ref-12` (dry run first, reviewing output for any unexpected `review:` or `migration:` lines), then `--apply` for each wrapper in alphabetical order (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`).

**Why `tools/propagate.py` over manual copying:** It guarantees byte-identity, updates `REFERENCE_TAG`/`REFERENCE_COMMIT`/`MANIFEST` SHA-256 hashes atomically, preserves historical `docs/network-contract.md` rows while updating only the two contract-adoption cells, and re-renders templated docs deterministically.

### 3. Parity table synchronization across all six repositories
After all five wrapper `adopt-hull-ref-12` branches are verified, committed, and merged into each wrapper's `main`, synchronize the six-row parity table in `docs/network-contract.md` across `hull-core` and all five wrappers (matching the `hull-ref-11` sync pattern in `hull-core` commit `5ab3f52`) and commit the parity sync where changed.

### 4. Working-session verification of `AF_UNIX` tests via Podman
Inside the confined agent sandbox, direct `AF_UNIX` socket creation is denied by the production guard (`EPERM`). To verify the `late.sock`, `/proc/<pid>/stat`, and deep-path `AF_UNIX` changes in each wrapper, run the targeted unit tests inside the session's rootless Podman engine (`localhost/al2023-systemd:1.0.0`) with a private `0700` `HULL_TEST_TMPDIR`, alongside host Python 3.11 execution of `test_reference_copy.py`, `test_alignment.py`, `test_agent_profile.py`, `tools/legacy-names.py`, and `git diff --check`.

## Risks / Trade-offs

- **`tools/propagate.py --apply` re-renders `README.md` in wrappers** → Review `git diff README.md docs/` on each `adopt-hull-ref-12` branch before committing to confirm only the expected tag/reference updates occurred and no wrapper-specific `agent/readme-notes.md` content was lost.
- **`hull-cobalt` has local commit `86104cd` (`tests/test_wrapper.py`) after `adopt-hull-ref-11`** → Safe: `tests/test_wrapper.py` is per-wrapper and excluded from `SHARED_TESTS` and `tests/test_reference_copy.py`, so `tools/propagate.py` will not treat it as a fork.
- **Host-only runtime modes (`--setup-runtime`, `--qualification`, `--guard`, `--wrapper`) cannot execute inside the session** → Expected per `docs/propagation.md` §1 and §5; record explicitly in `docs/validation.md` with pending follow-up (`tools/adoption-run.sh` on WSL / native Linux host after the user pushes `main` and `hull-ref-12`).
