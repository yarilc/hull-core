# Proposal

## Why

The standalone toolchain repository table in `docs/templates/toolchains.md.tmpl` (rendered to `docs/toolchains.md` across `sandbox-container` and the five wrappers) lists the nine toolchain kit names as plain inline code without links, forcing users to hunt for each repository manually on GitHub.

## What Changes

- Turn all nine entries in the "Standalone Toolchain Repositories" table in `docs/templates/toolchains.md.tmpl` into direct GitHub links (`https://github.com/yarilc/<repo>`):
  - [`go-toolchain`](https://github.com/yarilc/go-toolchain)
  - [`jvm-toolchain`](https://github.com/yarilc/jvm-toolchain)
  - [`python-toolchain`](https://github.com/yarilc/python-toolchain)
  - [`rust-toolchain`](https://github.com/yarilc/rust-toolchain)
  - [`node-toolchain`](https://github.com/yarilc/node-toolchain)
  - [`rocky9-systemd-toolchain`](https://github.com/yarilc/rocky9-systemd-toolchain)
  - [`al2023-systemd-toolchain`](https://github.com/yarilc/al2023-systemd-toolchain)
  - [`ubuntu-24.04-systemd-toolchain`](https://github.com/yarilc/ubuntu-24.04-systemd-toolchain)
  - [`docgen-toolchain`](https://github.com/yarilc/docgen-toolchain)
- Regenerate `docs/toolchains.md` via `python3 -I tools/render_docs.py` (docs-only update; no test changes requested).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No spec-level behavior changes (`skip_specs: true` in `.openspec.yaml`).

## Impact

- Modified files: `docs/templates/toolchains.md.tmpl`, `docs/toolchains.md` (rendered), `docs/validation.md`, and `docs/network-contract.md` (reference parity cell for `sandbox-ref-51`).
- Zero changes to `launcher/`, `network/`, `setup/`, or `tests/`.
