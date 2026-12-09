# Tasks

Each wrapper task: create branch `trim-wrapper-readme-notes` in the wrapper, move the detailed sections of `agent/readme-notes.md` into the named document with a title and the same text, leave a short summary with links in the notes, update relative links that move, and regenerate the README with `python3 -I ../hull-core/tools/render_docs.py` run against the wrapper (as its propagation does). Verify that every heading and paragraph of the old notes appears in the notes or the new document, that the wrapper's own `render_docs.py --check` passes, and that `wc -l README.md` is at most 150.

## 1. Wrappers

- [x] 1.1 `hull-amber`: move the notes into `docs/claude.md`.
- [x] 1.2 `hull-cobalt`: move the notes into `docs/antigravity.md`.
- [x] 1.3 `hull-jade`: move the notes into `docs/codex.md`.
- [x] 1.4 `hull-slate`: move the notes into `docs/opencode.md`; keep `docs/providers.md` and its links.
- [x] 1.5 In each wrapper, run the checks that its `tools/select-tests.py` prints for the changed files, plus `git diff --check`. Run the unit modules with Haiku sub-agents in parallel. Verify that every check passes, then commit on the branch and merge into `main` with `--no-ff` (no push).

## 2. Validation

- [x] 2.1 In hull-core, run `python3 -B tools/parallel_tests.py test_render_docs` with a Haiku sub-agent and verify that `test_render_preview_against_sibling_wrappers` passes for every sibling. Run `openspec validate trim-wrapper-readme-notes --strict` and `git diff --check`.
- [x] 2.2 Add a section for this change to hull-core `docs/validation.md` with each wrapper's README line count before and after and every result from 1.5 and 2.1.

## Workflow follow-up

- Archive this change, then resume task 2.1 of `align-openspec-toolchain-docs`.
- Push the wrapper `main` branches together with the next reference adoption.
