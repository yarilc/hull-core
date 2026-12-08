# Changelog

All notable changes to `hull-core` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
