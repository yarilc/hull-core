# Changelog

All notable changes to `hull-core` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- `--hull-help` prints the same common help on Linux/WSL, macOS and Windows. The macOS and Windows entries print their platform part and then the common help of the checkout or installed copy, without contacting Podman, WSL or the machine, whether the machine runs, is stopped or is missing. The option list is grouped (session options, installation, management commands, information); the environment section, setup guidance and security notes are unchanged.
- The macOS entry no longer treats a bare `--help` as wrapper help: it reaches the session command like on Linux and Windows. Use `--hull-help` for the wrapper help.
- Help text has one source: `tools/render_docs.py` renders `docs/templates/help/<topic>.txt.tmpl` into the per-wrapper files `help/*.txt`, which every entry prints unchanged and which are part of the installation inputs. `render_docs.py --check` reports stale help files.

### Added

- `--hull-toolchain help`, `--hull-mirror help`, `--hull-acl help` and `--hull-netlog help` (or `--help`) print the detailed help of each management command without Python, Podman, a machine or saved state. Their usage errors mention `help`.

### Removed

- **Breaking for wrapper authors:** the `agent_help` launcher hook. Move its text verbatim into the static, ASCII, LF file `agent/help.txt`, delete the hook, and render `help/` with `tools/propagate.py`. `tests/test_alignment.py` fails when an agent part still defines `agent_help`. Operators see the same text as before.

## [1.0.0] - 2026-12-07

### Added

- Initial `1.0.0` release of `hull-core`, the reference offline-by-default Podman shell wrapper and source of shared components for the Hull wrapper family.
- Native Landlock ABI-3 and additive seccomp confinement (`hull-egress-guard`), local enforcement qualification (`--hull-qualify`), and read-only dependency mirror proxy (`mirror` mode via `--hull-mirror` and `.hull-mirrors.json`).
- Guided interactive setup (`--hull-setup`, `--hull-advanced-setup`) across Linux/WSL, Apple Silicon macOS (dedicated `hull` Podman Machine), and Windows (`--hull-install` / `--hull-uninstall` in `%LOCALAPPDATA%\Programs\hull-core`).
- Shared host toolchain library (`--hull-toolchain`), private session container engine (`launcher/engine/`) with nested systemd support, resource budgets, and opt-in host CA bundle trust.
- Product version file (`VERSION`) and `--hull-version` option on Linux/WSL, macOS, and Windows without starting Podman, WSL, or the Podman Machine.
- Shared GitHub Actions CI (`ci.yml`), tag-triggered release automation (`release.yml`) with deterministic `.tar.gz`/`.zip` archives, `SHA256SUMS`, and build provenance attestations, plus templated user guides (`docs/templates/`).

### Changed

- Pinned base runtime image to `docker.io/library/node:22-bookworm-slim` (Node.js 22.23.5 multi-arch) with OpenSpec CLI `2.3.0`.
