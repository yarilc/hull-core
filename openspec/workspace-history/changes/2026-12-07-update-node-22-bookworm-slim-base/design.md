# Design

## Context

See `proposal.md` for motivation and scope.

All six Hull repositories (`hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`) maintain an independent root `Containerfile` because each wrapper installs a different agent CLI and environment layout. Shared files under `hull-core` are synced to wrappers via `tools/propagate.py` against a `hull-ref-*` tag, but the root `Containerfile` is intentionally per-repository and not copied by `propagate.py`.

Every repository's `runtime-image` specification and `tests/test_image_pins.py` enforce:
- digest-pinned `FROM docker.io/library/node:22-bookworm-slim@sha256:<64-hex>`;
- HTTPS-only Debian package bootstrap using `node -e 'process.stdout.write(require("tls").rootCertificates.join("\n") + "\n")'` and the optional `build-ca` secret before `ca-certificates` is installed;
- exact package version pinning (`OPENSPEC_VERSION=2.3.0` and each agent's pinned CLI artifact/version);
- lockstep alignment of the base image digest across `hull-core` and all five wrappers.

Upstream manifest inspection against `registry-1.docker.io/v2/library/node/manifests/22-bookworm-slim` confirmed:
- Previous digest: `sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da` (`NODE_VERSION=22.23.4`, created `2026-10-28T01:43:58Z`, `linux/amd64` + `linux/arm64`)
- Target digest: `sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb` (`NODE_VERSION=22.23.5`, created `2026-11-24T04:43:18Z`, `linux/amd64` `sha256:d20a7b8b4184...` + `linux/arm64` `sha256:dbfc182a6fa7...`)

## Goals / Non-Goals

**Goals:**
- Advance all six Hull root `Containerfile`s in lockstep to the verified multi-arch `node:22-bookworm-slim` digest `sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb`.
- Verify every repository's static, unit, image-pin, and alignment tests remain green with zero regressions.
- Execute maintenance-gated container builds (and smoke checks of `node --version`, `openspec --version`, `python3 --version`, `bwrap --version`, `nano --version`, HTTPS apt sources, and absence of `/tmp/apt-bootstrap-ca.pem`) where registry/build access is available, or explicitly document any host-side rebuild/requalification step in `docs/validation.md`.

**Non-Goals:**
- Minting a new `hull-ref-*` reference tag or running `tools/propagate.py` (no shared reference file changes).
- Modifying any agent CLI version (`CLAUDE_CODE_VERSION`, `AGY_VERSION`, `CODEX_VERSION`, `hull-quartz/.version`, `OPENCODE_VERSION`) or `@fission-ai/openspec`.
- Updating helper image bases (`network/Containerfile`, `network/guard-build.Containerfile`, `launcher/engine/Containerfile`, `tools/powershell.Containerfile`, `tests/systemd-sample.Containerfile`) or standalone `*-toolchain` repositories.

## Decisions

### 1. Update all six repositories directly without a `hull-ref-*` tag bump
Because `Containerfile` is per-repository rather than a `SHARED_CODE` file managed by `tools/propagate.py`, updating `hull-core/Containerfile` and the five wrapper `Containerfile`s directly under one workspace-level OpenSpec change avoids an unnecessary reference-tag churn while preserving exact byte-for-byte parity on all shared files (`tests/test_reference_copy.py`).

*Alternative considered:* Creating a new `hull-ref-6` tag in `hull-core` and running `propagate.py` across wrappers. Rejected because `propagate.py` would produce zero shared-file diffs and still require manual edits to each wrapper's `Containerfile`.

### 2. Keep the Node.js TLS bootstrap sequence unchanged
The target image moves from Node.js `22.23.4` to `22.23.5` on the same Debian Bookworm slim lineage, so `require("tls").rootCertificates` and `/etc/apt/sources.list.d/debian.sources` remain structurally identical. No changes to the bootstrap `RUN` step are needed unless live build verification reveals a Debian packaging shift.

*Alternative considered:* Pre-emptively modifying apt flags or package lists. Rejected to keep the diff strictly minimal and isolated to the pinned digest.

### 3. Separate base image maintenance from agent CLI bumps
Pinning only the shared base image in this change isolates OS/Node.js layer changes from agent CLI upgrades (`agy 1.5.25`, `pi 1.8.0`, `codex 0.174.0`, `claude-code 2.1.337`, `opencode 2.4.5`). If an image build or runtime regression appears, root cause attribution is unambiguous.

### 4. Validate each repository cleanly and record exact build/test coverage
Every repository receives:
- credential-free unit & image-pin checks (`tests.test_image_pins`, `tests.test_alignment`, `tests.test_reference_copy` on wrappers);
- live `--hull-build` verification under `<PREFIX>_MAINTENANCE=1` (starting with `hull-core` and continuing across the wrappers if network/registry access is available during apply, ensuring all temporary images/containers are cleaned up or left only as intended);
- a dated entry in `docs/validation.md` recording the new digest, exact commands run, observed `node --version` (`v22.23.5`), and any host-side rebuild or restricted-mode requalification remaining for existing user installations.

## Risks / Trade-offs

- **[Stale local images on existing installations]** Updating `Containerfile` changes `build-inputs-hash`, so existing installations will refuse to start until rebuilt. -> **Mitigation:** Expected behavior per `runtime-image` spec; document the exact `<PREFIX>_MAINTENANCE=1` rebuild and setup/requalification steps in `docs/validation.md`.
- **[Upstream Debian Bookworm package drift during live build]** Because apt packages are fetched from Bookworm at build time, a live build verifies that `python3`, `bubblewrap`, `podman`, `git`, `ripgrep`, `nano`, `jq`, and `ca-certificates` still install cleanly over the new base. -> **Mitigation:** Perform a live maintenance build during implementation (at minimum for `hull-core` and, when registry access is available, all wrappers) and verify runtime binaries and HTTPS apt sources before archiving.
- **[Network/sandbox constraints during apply]** If outbound registry access is revoked before apply runs, live container builds cannot pull `sha256:be979e55...`. -> **Mitigation:** Run all credential-free unit/image-pin/alignment tests locally in every repo, explicitly note any skipped live build in `docs/validation.md`, and flag host-side rebuild verification to the operator.

## Migration Plan

1. Edit `Containerfile` in `hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, and `hull-slate` to replace `@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da` with `@sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb`.
2. Run credential-free test suites across all six repositories to verify image pinning, HTTPS transport rules, alignment, and reference-copy parity.
3. Where network/Podman build access is available, run maintenance-gated builds and verify image invariants (`node --version` reports `v22.23.5`, `openspec --version` reports `2.3.0`, HTTPS apt sources, no `/tmp/apt-bootstrap-ca.pem` residue).
4. Record dated validation entries in each repository's `docs/validation.md`.
5. **Rollback:** Revert the single `FROM` line in the six `Containerfile`s back to `sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da` and rebuild under `<PREFIX>_MAINTENANCE=1`.
