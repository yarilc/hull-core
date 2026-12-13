## Why

The rules for releasing the Hull family live in three places that disagree:

- `github-releases` in hull-core still describes "the six Hull repositories" and "five wrapper repositories", and keeps a requirement that only applied to `v1.0.0`.
- Five family-wide capabilities live in the workspace root `openspec/specs/`. The workspace root is not a Git repository, so their history is not versioned. Family changes have kept landing there although family-wide work belongs in hull-core.
- `family-product-release` and `shared-runtime-base` embed one release's values in their scenarios: `v1.1.0`, "seven products", Opal's first release and the base digest `sha256:bb1bfa8e…`. The next product release or base update makes them false.

Fixing this before the release-archive and kit-installation changes gives those changes one versioned place to modify.

## What Changes

- Move the five workspace capabilities into hull-core, under their current names: `family-product-release`, `reference-release-adoption`, `shared-runtime-base`, `product-naming` and `provider-mode-guidance`. Their requirements keep their meaning.
- Replace the release-specific values in their scenarios with durable wording:
  - the coordinated release version instead of `v1.1.0`;
  - every Hull product instead of "seven";
  - a product's first public release instead of Opal at `v1.1.0`;
  - the pinned base digest instead of a literal digest.
- In `github-releases`:
  - **BREAKING (spec only)** remove "Coordinated v1.0.0 repository hygiene";
  - add a durable "Repository release hygiene" requirement covering every Hull repository and every product release;
  - correct the Purpose to cover every Hull repository.
- Keep verbatim copies of the five original workspace specs in this change, so the archive records the text that was moved. Then remove `openspec/specs/` from the workspace root, and add a short README there that points to hull-core.

## Capabilities

### New Capabilities

- `family-product-release`: release metadata, candidate evidence, tag eligibility and published-asset verification for a coordinated Hull product release, moved from the workspace root.
- `reference-release-adoption`: what a family-wide adoption of a `hull-ref-N` tag requires and how it is verified, moved from the workspace root.
- `shared-runtime-base`: the single digest-pinned `node:22-bookworm-slim` base shared by every Hull repository and how it is updated, moved from the workspace root.
- `product-naming`: the family's product names, prefixes, options, paths, tags and third-party name limits, moved from the workspace root.
- `provider-mode-guidance`: how setup and documentation present provider connectivity for hosted inference, moved from the workspace root.

### Modified Capabilities

- `github-releases`: the v1.0.0-only hygiene requirement is replaced by a release hygiene requirement for every Hull repository and release.

## Impact

- **hull-core:**
  - five new main specs under `openspec/specs/`;
  - `openspec/specs/github-releases/spec.md`;
  - this change's archive, with the original workspace specs.
- **Workspace root:**
  - `openspec/specs/` is removed;
  - `openspec/README.md` is added;
  - the root's archived changes and `config.yaml` stay as unversioned history.
- **No code, test, wrapper or kit changes,** and no release. The wrappers carry no copy of these specs, and no versioned file refers to the workspace paths.
