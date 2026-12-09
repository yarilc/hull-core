# Tasks

## 1. Toolchain documentation

- [x] 1.1 In `docs/templates/toolchains.md.tmpl`, rewrite the `openspec-toolchain` row of the repository table. It lists:
  - the state `.config/openspec` and `.local/share/openspec`;
  - `OPENSPEC_NO_UPDATE_CHECK=1`, `OPENSPEC_TELEMETRY=0`, `OPENSPEC_SKILLS_SCOPE=project` and `OPENSPEC_NO_COMPLETIONS=1`, with one clause on why skills go into the project (the session home does not persist);
  - that the kit builds the bundle locally.

  Verify that `grep -n 'local/state/openspec' docs/templates/toolchains.md.tmpl` finds nothing and that the row matches the kit's committed `recipes/openspec.aarch64.json`.
- [x] 1.2 In the same template, align the schema 3 example in "Toolchain State" with the kit's recipe: two state paths and the four `env` entries. Verify that the example's `env` and `state` equal those of `openspec-toolchain/recipes/openspec.aarch64.json`, compared with a short Python check.
- [x] 1.3 In the "Host recipe snapshots & restore" bullet of the same template, add the mixed-release caveat. Until every wrapper on the host has adopted the release with toolchain state:
  - an older wrapper refuses schema 3 recipes at `add`;
  - its `restore`, including the restore that setup offers after the machine is recreated, refuses the whole snapshot directory while it holds a schema 3 snapshot (`schema must be 1 or 2`);
  - run `restore` from an adopted wrapper.

  Use the same wording as `docs/propagation.md`. Verify that both documents state the same behavior and error text.
- [x] 1.4 In `docs/templates/README.md.tmpl`, make the OpenSpec migration paragraph name the host location on every platform: link to the "Host layout" of the "Toolchain State" section in `docs/toolchains.md`, and keep the native Linux path as the example. Verify that the link's anchor exists in the rendered `docs/toolchains.md`.
- [x] 1.5 Regenerate the rendered files with `python3 -I tools/render_docs.py`. Verify that `python3 -I tools/render_docs.py --check` passes and that `git diff --stat` touches only the two templates, `docs/toolchains.md`, `README.md` and this change.

## 2. Validation

- [x] 2.1 Run the checks that `python3 -I tools/select-tests.py` prints for the change's files, including `test_render_docs` and the `render` check, plus `python3 -I tools/legacy-names.py .`, `git diff --check` and `openspec validate align-openspec-toolchain-docs --strict`. Run the unit modules with Haiku sub-agents in parallel. Verify that every check passes.
- [x] 2.2 Add a section for this change to `docs/validation.md` with the `select-tests.py` output, its `map sha256` and every result. Verify that every check from 2.1 appears there.

## Workflow follow-up

- Archive the change. It declares `skip_specs`, so there is nothing to sync.
- Commit on branch `align-openspec-toolchain-docs` and merge into `main` with `--no-ff`. Then push `main`, which also publishes the merge of `move-openspec-to-toolchain`.
- Tag the next reference release after `hull-ref-12`, and propagate it to the wrappers (`docs/propagation.md`, "First adoption with toolchain state"), hull-amber first.
- In the `openspec-toolchain` kit, name that tag in `README.md` as the required wrapper release.
