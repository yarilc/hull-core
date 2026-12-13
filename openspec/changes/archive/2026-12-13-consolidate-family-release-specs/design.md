# Design

## Context

- The workspace root `/Volumes/SSD1/Workspace/sandboxes/openspec/` holds:
  - five main specs;
  - eleven archived changes, among them `rename-to-hull` and `publish-hull-v1-1-0`;
  - a `config.yaml`.

  It is not a Git repository. Hull-core's `openspec/` is versioned and already owns `github-releases`, `reference-propagation`, `toolchain-releases` and the other family-wide capabilities.
- No wrapper or kit has a copy of the five workspace specs, and no versioned file links to their paths.
- In `tools/test-areas.json`, `openspec/` maps to the `openspec` area, which selects no unit test. The checks are `git diff --check` and `openspec validate`.

## Goals / Non-Goals

**Goals:**
- One versioned home for every family-wide capability.
- Scenarios that stay true across product releases and base updates.
- A record of the text that was moved.

**Non-Goals:**
- Changing what any requirement demands. The only edits replace literals of one release with the durable rule they illustrate.
- Merging `reference-release-adoption` into `reference-propagation`. They overlap, but they describe different things: the family-wide adoption evidence, and the tooling and procedure. Merging them is a separate decision.
- Moving the workspace's archived changes into hull-core. Some repeat hull-core archives under another date, for example `rename-to-hull`, and their links point at workspace paths. They stay where they are, as unversioned history.
- Release-archive verification and kit installation docs. Those are the following changes, which build on these specs.

## Decisions

**D1. Move each capability as a new hull-core capability with the same name.** Each delta adds the full requirement set under `## ADDED Requirements` with the original Purpose. Keeping the names means the workspace archives still name the right capability. Alternative rejected: folding them into existing hull-core specs. That would rename requirements that archived records cite, and mix independent rules into large specs.

**D2. Generalize only release-specific literals.** These scenarios change:

| Spec | Before | After |
| --- | --- | --- |
| `family-product-release` | "Coordinated v1.1.0 candidates", "seven Hull products", "Opal … first public release at `1.1.0`" | "Coordinated release candidates" for version `X.Y.Z` and "every Hull product"; a first release describes its capabilities |
| `family-product-release` | "Upgrade from a release with bundled OpenSpec" | "Upgrade across a breaking change", keeping OpenSpec as the example |
| `family-product-release` | "Coordinated release is complete" for `v1.1.0` and Opal | every product for the coordinated version |
| `shared-runtime-base` | literal current and previous digests, "six agent wrappers", "seven repositories", Node.js 22.24.0 | the digest `hull-core` pins; every wrapper and repository; the Node.js 22 release the update records |

The scenario `product-naming` "Release tags", which starts at `hull-ref-1`, is history, not a release-specific claim, and stays as written. Examples like a `v1.0.0` tag in `github-releases` illustrate a rule and stay as well.

**D3. Replace, rather than modify, the v1.0.0 hygiene requirement.** Its name carries the version, so the delta removes "Coordinated v1.0.0 repository hygiene" with a migration note and adds "Repository release hygiene". The latter keeps the same four obligations and checks for every repository and release, and adds a scenario for a product joining the family. The `github-releases` Purpose ("the six Hull repositories") is edited directly in the main spec, because a delta cannot change a Purpose.

**D4. Keep verbatim copies under `root-specs/` in this change.** The five original files are copied unchanged into `root-specs/<name>/spec.md`. When the change is archived they become versioned in hull-core, and a reviewer can compare them with the main specs. `root-specs/` sits outside `specs/`, so `openspec validate` and the sync ignore it.

**D5. Sync before removing the workspace specs, and leave a pointer.** During apply:
1. sync the deltas into hull-core's main specs;
2. check that `openspec validate --specs` passes;
3. check that each new main spec differs from its `root-specs/` copy only by the D2 edits and the title;
4. only then remove `openspec/specs/` from the workspace root.

A short `openspec/README.md` in the root then says that family-wide specs and changes live in `hull-core/openspec/`, and that the root archive is read-only history.

## Risks / Trade-offs

- **[The workspace files are deleted outside version control]** → The verbatim copies in this change and the synced main specs hold the complete text before anything is deleted. The removal comes last.
- **[Someone opens a new change at the workspace root out of habit]** → The README points to hull-core, and the root `openspec/specs/` no longer exists to attract updates.
- **[The archive step re-applies ADDED requirements already synced during apply]** → Archive with sync skipped (`openspec archive --skip-specs`) after checking that the main specs already match. The archive notes that the sync happened during apply.

## Migration Plan

Rollback:
1. restore the five workspace files from `root-specs/`;
2. delete the five hull-core main specs;
3. revert the `github-releases` edits.

None of these steps affects code or releases.
