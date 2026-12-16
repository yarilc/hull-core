# Proposal

## Why

`hull-ref-18` (`storage-classes-foundation`) shrank the session `tmpfs` mounts (`/tmp` from 512 MiB to 128 MiB, `/var/tmp` to 64 MiB) and added the guest cache `/hull-cache` and the per-session scratch `/hull-scratch`, but the five language kits still point every cache at `/tmp`: `GOCACHE=/tmp/go-build`, `GOPATH=/tmp/go`, `-Dmaven.repo.local=/tmp/m2`, `npm_config_cache=/tmp/npm-cache`, `PIP_CACHE_DIR=/tmp/pip-cache` and `CARGO_HOME=/tmp/cargo`. A spike in a `hull-ref-18` session measured 33 MiB of Go build cache for a one-file module, so ordinary builds will fill the 128 MiB `/tmp` once the next Hull product release ships `hull-ref-18` while operators keep the kit v1.0.0 recipes. The design of `storage-classes-foundation` already lists this as follow-up "[5] toolchain recipe updates in the 5 language kits", and `docs/toolchains.md` already tells recipe authors where caches and executable scratch belong.

## What Changes

- **go-toolchain**: both recipes set `GOPATH=/hull-cache/go` (module cache kept across sessions), `GOCACHE=/hull-scratch/go-build` and `GOTMPDIR=/hull-scratch`; the note asking agents to create a workspace `GOTMPDIR` is replaced by a note on where modules and builds go.
- **jvm-toolchain**: both `maven3.9` recipes set `MAVEN_OPTS=-Dmaven.repo.local=/hull-cache/maven/repository -Djava.io.tmpdir=/hull-scratch`; the jansi warning note is removed, because jansi then loads its native library. `java21` is unchanged.
- **node-toolchain**: both recipes set `npm_config_cache=/hull-cache/npm`.
- **python-toolchain**: both recipes set `PIP_CACHE_DIR=/hull-cache/pip`.
- **rust-toolchain**: both recipes set `CARGO_HOME=/hull-cache/cargo`.
- In each of the five kits, the smoke tests, `tests/test_build_sh.py`, the README (environment, prerequisites, notes) and the kit's own main spec follow the new values. The README prerequisites and the smoke tests state the minimum Hull: a release whose sessions set `HULL_CACHE_DIR` and `HULL_SCRATCH_DIR`, which starts with `hull-ref-18`. The README names no `hull-ref-N` tag, as decided in `align-toolchain-docs-and-pssa-pin`, and names the Hull product release once it exists. The `CHANGELOG.md` `[Unreleased]` section records the change and the requirement.
- **BREAKING** for operators: the new recipes need a Hull release that includes `hull-ref-18`. On an older wrapper, the tools fail to create their cache directories, because `/hull-cache` and `/hull-scratch` do not exist and the container root is read-only. The kits' next release therefore follows the next Hull product release.
- The rename residue `` `hull-ref-1+` / `hull-ref-1+` `` is removed from the main specs of node, rust and rocky9-systemd, where the rename collapsed two different reference tags into one.
- `hull-core` gains the family capability `toolchain-kit-storage`. Its shared code, rendered documentation and tags do not change.

## Capabilities

### New Capabilities

- `toolchain-kit-storage`: where the family's toolchain kit recipes put package caches (`/hull-cache`) and data the tools execute (`/hull-scratch`), that recipe check commands need neither mount, and how a kit states and tests the minimum Hull that provides them.

### Modified Capabilities

None in `hull-core`. The kits' own main specs (`go-toolchain`, `jvm-toolchain`, `node-toolchain`, `python-toolchain`, `rust-toolchain`, and `rocky9-systemd-toolchain` for the residue only) change in their repositories, as in earlier family changes that touched kits.

## Impact

- **Kit repositories** (`go-toolchain`, `jvm-toolchain`, `node-toolchain`, `python-toolchain`, `rust-toolchain`): `recipes/*.json` (both architectures), `tests/test_build_sh.py`, `tests/smoke-*.sh`, `README.md`, `CHANGELOG.md` and `openspec/specs/<kit>/spec.md`. Each kit is changed on a branch and merged into its local `main`.
- **rocky9-systemd-toolchain**: `openspec/specs/rocky9-systemd-toolchain/spec.md` only.
- **hull-core**: the new main spec `openspec/specs/toolchain-kit-storage/spec.md` (when archived) and a `docs/validation.md` record. No change to `launcher/`, `network/`, `setup/`, the templates or the parity table, so no tag and no propagation.
- **Not changed**: `openspec-toolchain` (its state paths stay valid), and the image toolchains `docgen`, `powershell`, `al2023-systemd` and `rocky9-systemd`, which run in the session engine on the engine's own storage volume.
- **Release sequencing**: kit releases (tag `v1.1.0`, `release-smoke.json`) are out of scope. They follow the next Hull product release, which is not scheduled.
