## Context

`collect_release_files` in `toolchain-kit/.github/scripts/package_kit.py` builds the payload from the tracked files. It removes the default exclusions (`tests/`, `openspec/`, `.github/`, `tools/`, `.claude/`) and the `release.json` excludes, then adds back the `release.json` includes. Nothing checked the payload against what the build scripts load. `openspec-toolchain` v1.0.0 shipped without `tools/bundle.py`.

## Goals / Non-Goals

**Goals:**
- Fail packaging, in CI and in the release workflow, when an excluded tracked file is referenced by `build.sh` or `build.ps1`.
- Keep the check deterministic and free of false positives on the ten current kits.

**Non-Goals:**
- Running the build from the extracted archive in CI. Builds need Podman, a Hull installation and network access.
- Following references transitively (files that the referenced files load).

## Decisions

- **Reference detection.** An excluded tracked file `dir/.../name` is referenced if either holds:
  - its path, with `/` or `\` separators, appears in a build script;
  - the last directory component and the file name both appear as quoted strings, or the file name appears after a `/` or `\`.

  The second form covers `Join-Path 'tools' 'bundle.py'` and `kit / 'tools'`. The rule is textual, so a reference in a comment also counts; a kit can still ship the file with `include`. On the ten current kits it finds nothing. On `openspec-toolchain` at v1.0.0 it finds `tools/bundle.py`.
  - *Alternative:* a `build_files` list in `release.json`. Rejected: it depends on the maintainer remembering the same thing that was forgotten here.
- **Place.** The check runs inside `collect_release_files`, so every caller enforces it: `--output-dir` packaging in CI and in the release workflow.
- **Distribution.** The check ships as `kit-ref-2`, following `docs/propagation.md`.

## Risks / Trade-offs

- A file loaded only through a computed name escapes the check. The kit test in `openspec-toolchain` covers its own build files explicitly.
- A comment that names an excluded maintenance file forces an `include`. Such a file is cheap to ship, so this is acceptable.

## Spike

- **Question:** does the rule flag any file in the current kits, and does it catch the v1.0.0 omission?
- **Environment:** this session, the ten kit checkouts at their `main`.
- **Command:** a script that applies the rule to `collect_release_files` output.
- **Result:** no file flagged in the ten kits. `openspec-toolchain` with its v1.0.0 `release.json` flags `tools/bundle.py`.
