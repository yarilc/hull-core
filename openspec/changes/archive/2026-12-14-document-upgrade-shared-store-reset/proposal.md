# Proposal

## Why

All Hull wrappers on a host share operator-managed stores for toolchains (`hull-toolchains` and host-saved recipe snapshots), dependency mirror profiles (`hull-mirrors`), and project egress ACLs (`hull-acl`). These stores enforce strict schema validation and single-base toolchain verification, and backward compatibility across Hull versions is not guaranteed. Operators need clear upgrade guidance so they remove these shared entries before upgrading and reload them afterward rather than running into schema rejections or base-verification mismatches across wrappers.

## What Changes

- Document in `docs/setup.md` (under managed installation updates) that shared host stores are not guaranteed backward-compatible across Hull upgrades and instruct operators to remove installed toolchains, mirror profiles, and project ACLs before upgrading, then reload them after upgrading.
- Add matching upgrade notes to the templated guides `docs/templates/toolchains.md.tmpl` (rendered into `docs/toolchains.md`) and `docs/templates/mirrors.md.tmpl` (rendered into `docs/mirrors.md`, covering both mirror profiles and project ACLs), showing the exact `--hull-toolchain remove`/`add`, `--hull-mirror remove`/`add`, and `--hull-acl remove`/`add` workflow.
- Re-render `hull-core`'s generated guides via `tools/render_docs.py` so every wrapper inherits the `docs/toolchains.md` and `docs/mirrors.md` guidance automatically on the next `hull-ref-N` adoption.
- Add an adoption note in `docs/propagation.md` for carrying the `docs/setup.md` upgrade paragraph to each wrapper's own setup guide, and record the change in `CHANGELOG.md` (`## [Unreleased]`).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `container-setup`:
  - Add a requirement (`Upgrade documentation covers shared-store reset`) specifying that the setup, toolchain, and mirror/ACL guides state that backward compatibility across Hull upgrades is not guaranteed for shared stores and instruct operators to remove toolchains, mirror profiles, and project ACLs before upgrading and reload them afterward.

## Impact

- `docs/templates/toolchains.md.tmpl` and `docs/templates/mirrors.md.tmpl`, plus their rendered outputs `docs/toolchains.md` and `docs/mirrors.md` (propagated automatically via `tools/propagate.py` on the next `hull-ref-N` tag).
- `docs/setup.md` and `docs/propagation.md` in `hull-core`, plus each wrapper's `docs/setup.md` at next adoption.
- `CHANGELOG.md`.
- No code, schema, parser, or backward-compatibility-layer changes in `setup/toolchains.py`, `setup/mirrors.py`, `setup/acl.py`, or `network/mirror_policy.py`.
