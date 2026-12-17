# Proposal

## Why

`hull-core` `main` at `faf9d5e` is pushed and its CI is green. Since `hull-ref-18` (`93259e4`), it has merged the session engine on kernel overlay and the local-image rebuild guidance, both already verified on the macOS Podman Machine:
- phase 1 ran the runtime modes in the VM;
- phase 2 was a real upgrade with `hull-core` as the canary, where the parallel `al2023-systemd` benchmark ran 3.1 to 4.3 times faster.

The six wrappers still pin `hull-ref-18`, so their sessions keep the slower fuse-overlayfs engine. There is also an operator hazard. On a host that has already rebuilt its image store, an earlier-release wrapper's `--hull-toolchain add`, `restore` or `remove` marks the store old-format again. Until the wrappers adopt the release, only `hull-core` may run those commands. Phase 3 cuts the reference release and brings it to every wrapper.

## What Changes

- **Pre-tag preparation in `hull-core`** (branch `release-hull-ref-19`). No file of the shared inventory changes, so the macOS evidence of `main` stays valid for the tag:
  - `tools/propagate.py` `migration_notes()` gets two checks:
    - a wrapper `docs/setup.md` that lacks the one-time image store rebuild steps;
    - a wrapper-owned current document that still describes a FUSE device for the session engine.
  - `tests/test_propagate.py` covers both checks.
  - `docs/propagation.md` gains a "First adoption after `use-native-overlay-in-session-engine` and `rebuild-local-images-after-machine-recreation`" section, and names the tags `hull-ref-1` to `hull-ref-19`.
- **Reference release `hull-ref-19`:**
  - run every check that `python3 -I tools/select-tests.py --tag hull-ref-18` prints, and record a check the session cannot run as unavailable, with its reason;
  - run the CI-equivalent packaging dry-run;
  - record ``## Release `hull-ref-19` (2026-12-17)`` in `docs/validation.md`. It cites the macOS phase 1 and phase 2 records, and has one pending `bash tools/release-run.sh hull-ref-19` entry for WSL and one for the native Linux host;
  - move the reference parity cell to `hull-ref-19`;
  - merge with `--no-ff`, and create the annotated tag.
- **Adoption in all six wrappers** (`adopt-hull-ref-19` in `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, `hull-slate`):
  - `tools/propagate.py ../<wrapper> hull-ref-18 hull-ref-19 --apply` copies 10 shared files, with nothing added or removed:
    - `launcher/engine/{Containerfile,storage.conf}`;
    - `network/qualify.py`;
    - `setup/{engine,setup,toolchains}.py`;
    - `tests/test_{engine,qualification,setup,toolchains}.py`.
  - It also renders `README.md` and `docs/toolchains.md`.
  - Each wrapper's `docs/setup.md` gets the reference's one-time image store rebuild steps.
  - `hull-amber`'s `docs/network-contract.md` and `hull-quartz`'s `SECURITY.md` stop describing a FUSE device for the engine.
  - A wrapper-local OpenSpec change `adopt-hull-ref-19` syncs `container-setup`, `session-container-engine` and `toolchain-library`.
  - Each wrapper runs the printed session checklist, the packaging dry-run and records the result, then merges into local `main`.
- **Family parity:**
  - `tools/parity.py sync` and `check table` give identical seven-row tables;
  - the alignment test passes in all seven repositories.
- **BREAKING (operators, image toolchains):** after a wrapper's setup installs the adopted release, an image store written by an earlier release must be rebuilt once. Setup deletes an empty one. Otherwise it stops with the steps for the host:
  - on macOS and Windows, recreate the machine and restore;
  - on native Linux, remove, rerun setup and add.

  The macOS store was already rebuilt in phase 2.
- **Local only:** nothing is pushed. No product `VERSION`, `CHANGELOG.md`, `release-smoke.json` or `vX.Y.Z` tag changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `reference-release-adoption`: "Adoption carries required wrapper migrations" gains a scenario for adopting the kernel-overlay session engine:
  - the wrapper setup guides carry the one-time store rebuild, including local images;
  - no wrapper-owned document describes a FUSE device;
  - the wrapper specs carry the engine, store and restore requirements;
  - the propagation plan reports no pending migration note.

## Impact

- **`hull-core`:**
  - `tools/propagate.py`, `tests/test_propagate.py` and `docs/propagation.md`;
  - `docs/validation.md`, and the reference parity cell of `docs/network-contract.md`;
  - `openspec/specs/reference-release-adoption/spec.md` at archive;
  - the local annotated tag `hull-ref-19`.
- **Each wrapper:**
  - the 10 shared files and `tests/test_reference_copy.py`;
  - the rendered `README.md` and `docs/toolchains.md`;
  - `docs/setup.md`, the tag references that `--apply` rewrites, and `docs/network-contract.md` (parity table and Real enforcement cell);
  - `docs/validation.md`, and `openspec/specs/{container-setup,session-container-engine,toolchain-library}/spec.md` through `adopt-hull-ref-19`;
  - also `docs/network-contract.md` engine text in `hull-amber`, and `SECURITY.md` in `hull-quartz`.
- **Operators:** every installed wrapper reruns `--hull-setup` after the push. Until the last one has, `--hull-toolchain add`, `restore` and `remove` run only from `hull-core` or from an adopted wrapper.
- **Out of scope:**
  - the macOS test-harness defects (`amd64` samples, SELinux label for the runner container, forwarding the sample overrides, the reusable-report assumption);
  - the engine task limit near six systemd targets, and the engine CPU budget;
  - product releases, pushes, and host runs.
