# Proposal

## Why

`tests/test_render_docs.py` (`test_render_preview_against_sibling_wrappers`)
caps each wrapper's rendered `README.md` at 160 lines. Four wrappers exceed
it because their `agent/readme-notes.md` is long:

| Wrapper | Notes lines | Rendered README lines |
| --- | --- | --- |
| `hull-amber` | 56 | 177 |
| `hull-cobalt` | 208 | 329 |
| `hull-jade` | 122 | 243 |
| `hull-slate` | 69 | 189 |

The failures also exist without any reference change, so they block every
change whose validation runs `test_render_docs`, currently task 2.1 of
`align-openspec-toolchain-docs`.

## What Changes

- In `hull-amber`, `hull-cobalt`, `hull-jade` and `hull-slate`, move the
  detailed sections of `agent/readme-notes.md` into a wrapper-owned document
  `docs/<agent>.md` (for example `docs/codex.md`). `hull-slate` already uses
  this pattern with `docs/providers.md`.
- Each `agent/readme-notes.md` keeps a short summary and links to the new
  document. No content is lost: every moved section appears in the new
  document.
- Each wrapper's `README.md` is regenerated with the reference's
  `tools/render_docs.py` and stays at most 150 lines (10 lines of margin
  below the cap).
- No hull-core code, test or spec change: the change declares `skip_specs`.
  The 160-line cap stays.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: behavior is unchanged.

## Impact

- **Files:** in each of the four wrappers, `agent/readme-notes.md`, the new
  `docs/<agent>.md` and the rendered `README.md`; in hull-core,
  `docs/validation.md`.
- **Repositories:** each wrapper gets its own branch
  `trim-wrapper-readme-notes`, merged into its `main`. `hull-quartz` (28
  lines of notes) is unchanged.
- **Unblocks:** task 2.1 of `align-openspec-toolchain-docs`.
