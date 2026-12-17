# Workspace history

This directory keeps artifacts that matter to the whole Hull family, as history
or as shared reference, but are not specs or changes of `hull-core`. The
workspace root that holds the sibling checkouts is not a Git repository, so
anything kept only there can be lost. It belongs here, added through a
`hull-core` commit.

The OpenSpec CLI does not read this directory, `tools/propagate.py` does not
list it among the reference's changes, and release archives do not include it.
`tools/legacy-names.py` treats it as history.

Each kind of artifact has its own subdirectory:

- `changes/` holds the OpenSpec changes that were archived in the workspace
  root's `openspec/` before family-wide changes moved to `hull-core`
  (2026-12-06 to 2026-12-11). They were moved unchanged, so they still use the
  names of their time, and their links may point to workspace paths that no
  longer exist. `rename-to-hull` exists twice with different dates and content:
  the umbrella change here (`2026-12-06-rename-to-hull`) and the `hull-core`
  change in `openspec/changes/archive/2026-12-05-rename-to-hull/`.
- `memory/` is the shared agent memory: what every agent of the family should
  know about the workspace and no repository records. It holds the current
  state, open items, working practices and the session environment. Unlike
  `changes/`, it is kept current: its `README.md` states the rules for reading
  and updating it, and indexes its files.
