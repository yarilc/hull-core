# Design

## Context

See `proposal.md` ("Why") for motivation. Relevant current state:

- **Three operator-managed stores are shared across every Hull wrapper on the same host:**
  - Toolchains: `${XDG_DATA_HOME:-~/.local/share}/hull-toolchains` (plus host-saved recipe snapshots under `${HOME}/.config/hull/shared/toolchains/` on macOS and Windows).
  - Dependency mirror profiles: `${XDG_DATA_HOME:-~/.local/share}/hull-mirrors` (or `${HOME}/.config/hull/shared/mirrors/` on macOS and Windows).
  - Project egress ACLs: `${XDG_DATA_HOME:-~/.local/share}/hull-acl` (or `${HOME}/.config/hull/shared/acl/` on macOS and Windows).
- **Strict fail-closed validation:** `setup/mirrors.py` (`profiles()`), `setup/acl.py` (`load_file()`), and `setup/toolchains.py` (`load_saved_recipes()`) validate stored files strictly against the current wrapper's schema and allowlists, and `setup/toolchains.py` (`launch_env()`) checks a single `verified.base` digest.
- **Documentation delivery:** `docs/toolchains.md` and `docs/mirrors.md` are rendered across all seven repositories from `hull-core/docs/templates/{toolchains,mirrors}.md.tmpl` via `tools/render_docs.py` and `tools/propagate.py`. `docs/setup.md` is owned individually by each wrapper and synced manually using `docs/propagation.md` guidance.

## Goals / Non-Goals

**Goals:**
- State explicitly in operator documentation that backward compatibility for shared stores across Hull version upgrades is not guaranteed.
- Provide a consistent, concise pre-upgrade removal and post-upgrade reload checklist covering toolchains, mirror profiles, and project ACLs using existing CLI commands (`--hull-toolchain`, `--hull-mirror`, `--hull-acl`).
- Clarify that removing toolchains via `--hull-toolchain remove` preserves user toolchain state under `~/.config/hull-toolchain-state/` and never touches wrapper credentials or project files.
- Deliver the toolchain and mirror/ACL upgrade notes automatically to every wrapper through `docs/templates/`, while documenting the `docs/setup.md` sync in `docs/propagation.md`.

**Non-Goals:**
- Implementing backward- or forward-compatibility layers, schema migrations, multi-base `verified_bases` tracking, or partial skipping in `setup/toolchains.py`, `setup/mirrors.py`, `setup/acl.py`, or `network/mirror_policy.py`.
- Adding new CLI subcommands (for example `--hull-toolchain remove --all` or automated reset hooks during `--hull-setup`).
- Modifying `machine.json` schema handling.

## Decisions

### D1. Put the canonical upgrade checklist in `docs/setup.md` and targeted notes in the two rendered templates

- **`docs/setup.md` (under `## Managed installation and launch`, right next to the existing "To install updated source..." paragraph):** add a concise upgrade checklist explaining that backward compatibility across Hull versions is not guaranteed for the shared stores and listing the three pre-upgrade removal commands (`--hull-toolchain list`/`remove`, `--hull-mirror list`/`remove`, `--hull-acl list`/`remove`) and post-upgrade `add` reload steps, noting that user toolchain state and wrapper credentials are preserved.
- **`docs/templates/toolchains.md.tmpl` (under `## Managing the Library`):** add a brief upgrade note instructing operators to remove installed toolchains (`{{NAME}} --hull-toolchain remove <name>`) before upgrading Hull and add them again afterward (noting that `remove` also deletes the matching host-saved recipe snapshot on macOS/Windows while keeping persistent toolchain state intact).
- **`docs/templates/mirrors.md.tmpl` (under `### Managing mirror profiles` and `### Managing project ACLs`):** add matching brief upgrade notes instructing operators to remove installed mirror profiles (`{{NAME}} --hull-mirror remove <name>`) and project ACLs (`{{NAME}} --hull-acl remove <id>`) before upgrading Hull and add them again afterward.

Alternatives considered:
- **Document only in `docs/setup.md`:** Operators consulting the shorter rendered `docs/toolchains.md` or `docs/mirrors.md` guides (which auto-propagate to all wrappers) would miss the upgrade rule.
- **Add code-level backward compatibility (multi-base `verified_bases`, tolerant parsers):** Explicitly out of scope; backward compatibility is not required at this stage, and keeping strict fail-closed validation avoids weakening security checks.

### D2. Keep propagation lightweight in `docs/propagation.md`

- `docs/toolchains.md` and `docs/mirrors.md` propagate automatically via `docs/templates/` when `tools/propagate.py` applies the next `hull-ref-N` tag.
- Add a short adoption section in `docs/propagation.md` pointing to the new upgrade paragraph in `hull-core/docs/setup.md` so wrappers copy it into their own `docs/setup.md` at adoption time. No new gating check in `tools/propagate.py` is required for this documentation note.

## Risks / Trade-offs

- [Manual `docs/setup.md` copy per wrapper could drift if overlooked during adoption.] -> Mitigated by placing the concrete command-level notes in `docs/templates/toolchains.md.tmpl` and `docs/templates/mirrors.md.tmpl` (which `tools/propagate.py` renders automatically into all wrappers) and documenting the `docs/setup.md` step in `docs/propagation.md`.
- [Operators on macOS/Windows might wonder whether `remove` also clears host-saved recipe snapshots in `~/.config/hull/shared/toolchains/`.] -> Explicitly note in `docs/templates/toolchains.md.tmpl` and `docs/setup.md` that `--hull-toolchain remove <name>` deletes the saved recipe snapshot too, while keeping persistent toolchain state untouched.

## Migration Plan

1. Edit `docs/setup.md`, `docs/templates/toolchains.md.tmpl`, `docs/templates/mirrors.md.tmpl`, `docs/propagation.md`, and `CHANGELOG.md` in `hull-core`.
2. Re-render `docs/toolchains.md` and `docs/mirrors.md` with `python3 tools/render_docs.py` and verify with `python3 tools/render_docs.py --check`, `python3 tools/legacy-names.py`, and `tests/test_render_docs.py`.
3. Propagate through the next `hull-ref-N` tag (which renders `docs/toolchains.md` and `docs/mirrors.md` automatically in every wrapper) and copy the `docs/setup.md` paragraph into each wrapper's setup guide.
