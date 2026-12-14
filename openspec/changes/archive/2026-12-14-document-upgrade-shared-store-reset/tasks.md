# Tasks

## 1. Templated Toolchain, Mirror, and ACL Upgrade Notes

- [x] 1.1 Add an upgrade reset note under `## Managing the Library` in `docs/templates/toolchains.md.tmpl` stating that shared toolchain storage is not guaranteed backward-compatible across Hull upgrades and instructing operators to remove installed toolchains (`{{NAME}} --hull-toolchain remove <name>`) before upgrading and add them again afterward (preserving persistent toolchain state); re-render with `python3 tools/render_docs.py` and verify `docs/toolchains.md` matches the template via `python3 tools/render_docs.py --check`.
- [x] 1.2 Add upgrade reset notes under `### Managing mirror profiles` and `### Managing project ACLs` in `docs/templates/mirrors.md.tmpl` instructing operators to remove mirror profiles (`{{NAME}} --hull-mirror remove <name>`) and project ACLs (`{{NAME}} --hull-acl remove <id>`) before upgrading and reload them with `add` afterward; re-render with `python3 tools/render_docs.py` and verify `python3 -m unittest tests.test_render_docs` passes.

## 2. Setup Guide, Propagation Guide, and Changelog

- [x] 2.1 Add the consolidated shared-store upgrade reset checklist to `docs/setup.md` (under `## Managed installation and launch`) covering toolchains, mirror profiles, and project ACLs with exact `list`/`remove`/`add` commands and noting that wrapper credentials and persistent toolchain state are kept; verify `docs/setup.md` passes `python3 tools/legacy-names.py` and contains no wrapper-specific assumptions outside `hull-core`.
- [x] 2.2 Add a brief adoption section in `docs/propagation.md` instructing wrappers to copy the upgrade reset paragraph into their own `docs/setup.md` on adoption, and add an entry under `## [Unreleased]` in `CHANGELOG.md`; verify `git diff CHANGELOG.md` leaves released sections untouched.

## 3. Documentation & Spec Validation

- [x] 3.1 Run `python3 tools/render_docs.py --check`, `python3 tools/legacy-names.py`, and `python3 -m unittest tests.test_render_docs tests.test_alignment tests.test_legacy_names` inside `hull-core` and confirm all checks pass.
- [x] 3.2 Run `openspec validate "document-upgrade-shared-store-reset" --strict` inside `hull-core` and confirm zero errors or warnings.

## Workflow follow-up

- Archive `document-upgrade-shared-store-reset` once documentation edits and verification are complete.
- Propagate the rendered `docs/toolchains.md` and `docs/mirrors.md` updates (and copy the `docs/setup.md` note) to the six agent wrappers with the next `hull-ref-N` tag.
