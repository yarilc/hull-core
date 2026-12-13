# Design

## Context

`tools/legacy-names.py` scans every file Git tracks. It skips history (`openspec/changes/`, `docs/validation.md`, released changelog sections and the parity table) and the lines listed in `CITATIONS`. Each citation entry has three parts: a path, the prefix of an old name, and text that the line must contain.

Three specs already use citations: `container-launcher`, `reference-propagation` and `container-session`. CI runs the tool with no argument on every push.

`tools/areas.py` starts each selection with the `diff` check. The `legacy` check is selected only by the `legacy-names` area, which covers the tool itself. The `openspec` area (`openspec/`) and the `docs` area (`docs/`, `README.md`, `AGENTS.md`, `CLAUDE.md`) select no check except `render` for docs.

The flagged lines of `openspec/specs/product-naming/spec.md`:

| Line | Old name | Line-specific text |
| --- | --- | --- |
| 61 | `CODEX_CONTAINER` | ``and `CODEX_CONTAINER_NETWORK` has no effect`` |
| 66 | `localhost/claude-code` | ``not `localhost/claude-code` `` |
| 80 | `CLAUDE_YOLO` | ``and `CLAUDE_YOLO` has no effect`` |
| 93 | `--container-` | ``give `--container-*` arguments no special meaning`` |
| 102 | `--container-` | ``runs `hull-amber --container-setup` `` |
| 122 | `sandbox-mirrors` | ``and `.sandbox-mirrors.json` is ignored`` |
| 144 | `sandbox-ref` | ``Existing `sandbox-ref-N` tags SHALL remain as history`` |
| 182 | `claude-container` | ``who used `claude-container` runs`` |
| 191 | `SANDBOX_CONTAINER` and `sandbox-ref` | ``adds `SANDBOX_CONTAINER_NETWORK` or `sandbox-ref-` to a current-state file`` |

## Goals / Non-Goals

**Goals:**
- The scan of hull-core passes without hiding any other old name in the naming spec.
- A spec or docs change runs the same legacy scan in its session that CI runs.

**Non-Goals:**
- Changing the old-name patterns, the history rules or the wrappers' adoption checklist.
- Selecting the legacy check for code areas. Their current-state text rarely changes and CI still catches it.

## Decisions

### D1. Cite the nine lines one by one

Each entry names its old name, and text that only that line contains. Line 191 names two old names and uses an empty name prefix, like the two multi-name entries of `reference-propagation`.

Alternatives considered:
- Adding the whole file to `SKIPPED_FILES` would also hide an old name added later to the spec by mistake, against the requirement.
- Rewording the scenarios so that they avoid the old names would weaken them, because the old names are what they test.

### D2. Give the `openspec` and `docs` areas the `legacy` check

The map stays the single place that decides the checks. `tools/areas.py` does not change.

Alternative considered: always select `legacy`, like `diff`. That would need a new map key, or a check hard-coded in `areas.py`, and a change to the "One map of source areas" contract. The two areas cover every current-state text file that names products in prose: specs, docs, the README and AGENTS.md. That is where the old names are cited.

## Risks / Trade-offs

- [A cited line is edited and no longer contains its text] → The scan reports the line again, which is the intended fail-closed behavior. The fix then updates the citation.
- [The map digest changes] → Records after this change cite the new digest. Earlier records keep the digest they were run with.
