# Tasks

## 1. Main specs in hull-core

- [x] 1.1 Edit the Purpose of `openspec/specs/github-releases/spec.md` to cover every Hull repository instead of "the six Hull repositories". Verify that `grep -n "six" openspec/specs/github-releases/spec.md` returns nothing.
- [x] 1.2 Sync this change's six deltas into `openspec/specs/`:
  - create `family-product-release`, `reference-release-adoption`, `shared-runtime-base`, `product-naming` and `provider-mode-guidance`, with a `# <name> Specification` title, the delta Purpose and the requirements under `## Requirements`;
  - in `github-releases`, add "Repository release hygiene" and remove "Coordinated v1.0.0 repository hygiene".

  Verify with `openspec validate --specs`, and with `openspec list --specs`, which shows the five new capabilities.
- [x] 1.3 Compare each new main spec with its `root-specs/<name>/spec.md` copy. Verify with `diff` that `product-naming`, `provider-mode-guidance` and `reference-release-adoption` are identical, and that `family-product-release` and `shared-runtime-base` differ only by the edits listed in design D2. Verify also that `grep -nE 'v1\.1\.0|seven|sha256:[0-9a-f]{64}' openspec/specs/{family-product-release,shared-runtime-base}/spec.md` returns nothing.

## 2. Workspace root

- [x] 2.1 Remove `/Volumes/SSD1/Workspace/sandboxes/openspec/specs/`, after task 1.3 has passed. Add `/Volumes/SSD1/Workspace/sandboxes/openspec/README.md`, which says that family-wide specs and changes live in `hull-core/openspec/`, that the archived changes there are read-only history, and that the moved specs are recorded in this change's `root-specs/`. Verify that the root `openspec/` holds only `README.md`, `config.yaml` and `changes/archive/`.

## 3. Validation record

- [x] 3.1 Add an entry for this change to `docs/validation.md`, with:
  - the `python3 -I tools/select-tests.py main HEAD` output and its `map sha256`;
  - `git diff --check`;
  - `openspec validate consolidate-family-release-specs --strict`;
  - `openspec validate --specs`;
  - the diff results of task 1.3.

  Verify that every listed command passes as recorded.

## Workflow follow-up

- Archive with `openspec archive consolidate-family-release-specs --skip-specs`, because task 1.2 already synced the main specs (design, Risks), then commit and merge into `main`.
- The following changes, `verify-hull-release-archives` and `install-kits-from-releases`, modify these specs in hull-core.
