# Proposal

## Why

The `openspec-toolchain` kit closed on 2026-12-09 (its change
`add-openspec-toolchain`) with a different recipe from the one
`move-openspec-to-toolchain` sketched. Its state is only `.config/openspec` and
`.local/share/openspec`: OpenSpec 2.3.0 uses `XDG_STATE_HOME` only for a path
of the `skills` package. It also sets `OPENSPEC_TELEMETRY=0`,
`OPENSPEC_SKILLS_SCOPE=project` and `OPENSPEC_NO_COMPLETIONS=1`. Without the
skills setting, `openspec init` in a session writes skills to the ephemeral
home.

hull-core's operator documentation still describes the sketch. It also leaves
out two facts that operators need before this release is tagged and adopted:
- where to copy an existing OpenSpec configuration on macOS and Windows;
- what an older wrapper does with a schema 3 recipe snapshot. The caveat is
  documented only for maintainers, in `docs/propagation.md`.

## What Changes

- **`docs/toolchains.md`**, through its template
  `docs/templates/toolchains.md.tmpl`:
  - The `openspec-toolchain` row of the repository table lists the kit's two
    state paths and its four environment settings, and says why skills go
    into the project.
  - The schema 3 example recipe in "Toolchain state" matches the kit's
    recipe: two state paths and four `env` entries.
  - The "Host recipe snapshots & restore" bullet adds the mixed-release
    caveat from `docs/propagation.md`. Until every wrapper on the host has
    adopted this release, an older wrapper's `restore`, including the restore
    that setup offers after the machine is recreated, refuses the whole
    snapshot directory while it holds a schema 3 snapshot. The fix is to run
    `restore` from an adopted wrapper.
- **`README.md`**, through `docs/templates/README.md.tmpl`: the OpenSpec
  migration paragraph names the host location for a copied configuration on
  every platform. It links to the host layout in `docs/toolchains.md`
  instead of giving only the native Linux path.
- The rendered files are regenerated with `tools/render_docs.py`.
- No code, test or spec change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: behavior is unchanged, so the change declares `skip_specs`.
- The `toolchain-state` scenario "Valid declaration", which uses three
  OpenSpec paths, stays as it is. It shows a valid declaration, not the
  kit's recipe.
- The unit test in `tests/test_toolchains.py` that uses the same three paths
  also stays.

## Impact

- **Files:**
  - `docs/templates/toolchains.md.tmpl` and its rendered `docs/toolchains.md`;
  - `docs/templates/README.md.tmpl` and its rendered `README.md`;
  - `docs/validation.md`.
- **Wrappers:** the templates are shared documentation, so the wrappers get
  the text when they adopt the next reference tag. That tag is the same
  release as `move-openspec-to-toolchain`, which is not yet tagged.
- **Publication:** `main` is three commits ahead of `origin/main`, with the
  unpushed merge of `move-openspec-to-toolchain`. This change lands on top of
  it, before the tag.
