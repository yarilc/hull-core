# Changelog

All notable changes to `hull-core` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- **Session engine on kernel overlay (breaking for image toolchains).** The session engine and the toolchain store helper run nested containers and image builds on the kernel's overlay file system instead of fuse-overlayfs, and no longer get the FUSE device; the engine's hardening exceptions and its qualification follow. Two parallel systemd test targets ran 2.8 times faster in the measurements. An image store written by an earlier release must be rebuilt once: setup deletes it when no toolchain lists an image, and otherwise stops with the steps for macOS and Windows (recreate the machine and restore) or native Linux (remove, rerun setup, add). Until then, `--hull-toolchain add`, `restore` and `verify` refuse image toolchains, and sessions start without an engine. Nested containers started with `--userns=keep-id` take about 1.5 s longer to start. See `docs/setup.md`.
- On macOS and Windows, the guidance for an image store written by an earlier release also names the toolchains with local images, which the restore after the machine recreation cannot bring back, with their rebuild: build the image again in the new machine, for example with its kit, and add the recipe that build writes. `--hull-toolchain restore` reports a saved recipe whose local image is missing from the machine before it fetches anything, instead of failing after the download with a step that cannot work. See `docs/setup.md` and `docs/toolchains.md`.
- Documented in `docs/setup.md`, `docs/toolchains.md`, and `docs/mirrors.md` (via `docs/templates/`) that shared host stores (`hull-toolchains` and host-saved recipe snapshots, `hull-mirrors`, and `hull-acl`) are not guaranteed backward-compatible across Hull upgrades, with pre-upgrade removal and post-upgrade reload instructions using `--hull-toolchain`, `--hull-mirror`, and `--hull-acl` while preserving wrapper credentials and persistent toolchain state.
- Setup labels every session engine, egress proxy, and guard toolchain image it builds with `io.hull.product=<wrapper>` and requires a matching product label before reusing an existing image. Different wrappers on the same Podman engine therefore get distinct immutable image IDs while sharing filesystem layers on disk, so `podman ps` lists each session under its own wrapper's tags and rerunning `--hull-advanced-setup` without refresh migrates off pre-existing unlabeled shared images.
- Setup tags a reused proxy image, and an existing toolchain image that compiles the guard, with the release's `setup-<release>` tag, as it already did for the runtime and engine images. The tags of a release now name every image it uses, and a setup that does not activate its candidate removes these tags too.

### Fixed

- The setup guide's manual removal of old `setup-*` tags no longer untags images that installations still use. The proxy, engine and toolchain images are shared by every wrapper whose build inputs are identical, and setup records them by ID, which the previous steps did not check. The new commands keep every tag that a release names or whose image ID a release records, in every installation root of every wrapper on the same engine, and only print the removable tags. The guide also explains why `podman ps` can show another wrapper's tag for the egress and engine containers.

## [1.1.0]

### Changed

- Update the shared runtime base to Node.js 22.24.0, which includes security fixes.
  Rebuild the runtime image under maintenance to use the updated base.
- **OpenSpec migration (breaking).** The runtime image drops the bundled OpenSpec CLI and the session drops the automatic mount of the host's `~/.config/openspec`. Register the recipe from the [standalone OpenSpec kit](https://github.com/yarilc/openspec-toolchain) with `hull-core --hull-toolchain add <recipe.json>`. Copy the contents of your existing configuration manually into `openspec/.config/openspec/` under the toolchain state root. That root defaults to `~/.config/hull-toolchain-state/` on Linux and WSL and to `.config/hull/shared/.config/hull-toolchain-state/` under the desktop host home on macOS and Windows. See [toolchain state](docs/toolchains.md#toolchain-state) for the layouts. The runtime keeps Node.js and the change to build inputs requires an image rebuild.

- `--hull-help` prints the same common help on Linux/WSL, macOS and Windows. The macOS and Windows entries print their platform part and then the common help of the checkout or installed copy, without contacting Podman, WSL or the machine, whether the machine runs, is stopped or is missing. The option list is grouped (session options, installation, management commands, information); the environment section, setup guidance and security notes are unchanged.
- The macOS entry no longer treats a bare `--help` as wrapper help: it reaches the session command like on Linux and Windows. Use `--hull-help` for the wrapper help.
- Help text has one source: `tools/render_docs.py` renders `docs/templates/help/<topic>.txt.tmpl` into the per-wrapper files `help/*.txt`, which every entry prints unchanged and which are part of the installation inputs. `render_docs.py --check` reports stale help files.

### Added

- Project egress ACLs (`--hull-acl`) grant read-only HTTPS access to explicitly approved paths. `hull-fetch` uses those grants, and `--hull-netlog` shows the project's session traffic log.
- Toolchain state: a schema 3 recipe can declare `state`, home paths below `.config/`, `.local/share/`, `.local/state/` or `.cache/` that persist between sessions. In shared state mode each path is mounted at its native home path from a private host directory. Isolated state keeps the paths in the isolated home, and read-only state mounts the existing directories read-only. `--hull-toolchain remove` keeps the data. A state path that overlaps the wrapper's configuration, shared directories or mounts stops the launch with an error naming every conflict and its remedies.
- `--hull-toolchain check <recipe.json>` validates a recipe offline, against the state rules and the family reserved-path table `setup/family-paths.json`, without fetching anything. `add` runs the same check before fetching, prints the declared state paths, and keeps the recipe's schema and `state` in host snapshots.
- `--hull-toolchain help`, `--hull-mirror help`, `--hull-acl help` and `--hull-netlog help` (or `--help`) print the detailed help of each management command without Python, Podman, a machine or saved state. Their usage errors mention `help`.

### Fixed

- `--hull-netlog --follow` emits the selected session's final complete records exactly once, in order, even when retention moves the log between reads.
- The release packager includes the guides linked from the README and checks local paths and headings in both `.tar.gz` and `.zip` archives. Repository-only links point to the source revision of the build.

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
