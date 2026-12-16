# Tasks

The operator steps at the end gate some groups: the GitHub renames come before group 2 is pushed, and the pushes follow groups 3 to 5.

## 1. Prepare the workspace (P0)

- [x] 1.1 In `sandbox-container`, check that the two worktrees under `.release-ref59.n4UzRZ/` have no uncommitted changes. Remove them with `git worktree remove`, delete the merged branch `docs/sandbox-ref-59-validation`, and remove the scratch directories `.release-ref59.n4UzRZ/` and `.claude-setup-baseline.*/` after confirming they hold no tracked work. Verify that `git worktree list` shows only the main checkout.
- [x] 1.2 Confirm that the six product repositories are on a clean `main` with no commits ahead of `origin/main`, so the move starts from pushed history. Verify with `git status --porcelain` and `git rev-list --count origin/main..main` in each.

## 2. Move the checkouts (P1)

- [x] 2.1 Rename the six checkout directories in the workspace (`sandbox-container` to `hull-core`, `claude-container` to `hull-amber`, `codex-container` to `hull-jade`, `antigravity-container` to `hull-cobalt`, `opencode-container` to `hull-slate`, `pi-container` to `hull-quartz`). Set each `origin` to `git@github.com:yarilc/<new-name>.git`. Verify that no `*-container` directory remains, that `git -C <new-name> remote get-url origin` prints the new URL, and that `git -C <new-name> status` is clean.

## 3. Rename hull-core and release hull-ref-1 (P2)

- [x] 3.1 In `hull-core`, propose the change `rename-to-hull` from this change's spec and decisions D2 to D6. Its deltas cover every requirement that names an old identifier. Its design lists the exact tokens it renames. Its tasks include the legacy-name check, the alignment checks of D4 and D2, the harness metadata and template titles of D5, and the sibling names in `tools/` and `tests/`. Verify with `openspec validate rename-to-hull --strict` in `hull-core`.
- [x] 3.2 Apply, validate and close the `hull-core` change under its own rules. Record what `python3 -I tools/select-tests.py --full` selects and the results in its `docs/validation.md`. Then archive, commit and merge it. Verify that the legacy-name check passes and that `openspec list --json` shows no active change.
- [x] 3.3 Create the annotated tag `hull-ref-1` on the merge commit, update the reference row of the parity table, and record the tag commit. Verify with `git -C hull-core cat-file -t hull-ref-1` (prints `tag`) and `git -C hull-core rev-parse hull-ref-1^{commit}`.

## 4. Adopt hull-ref-1 and rename each wrapper (P3)

For each wrapper, the change `adopt-hull-ref-1`:

- runs `tools/propagate.py` from `hull-core` with the wrapper's current pin, then `--apply`;
- renames the wrapper's identity with the D2 map: profile, `agent/launcher.sh`, entry scripts, `Containerfile` labels, wrapper-owned variables, docs and per-wrapper tests;
- carries the delta specs for the requirements it renames;
- runs the printed checklist and records it in `docs/validation.md`.

Each wrapper is verified by its reference-copy test pinning `hull-ref-1`, its legacy-name check, and `openspec validate --strict` before archiving, committing and merging.

- [x] 4.1 `hull-amber` (from `sandbox-ref-58`): `HULL_AMBER_YOLO` replaces `CLAUDE_YOLO`, the agent image `localhost/claude-code` becomes `localhost/hull-amber`, and `CLAUDE_CONFIG_DIR` and `.claude` stay native.
- [x] 4.2 `hull-jade` (from `sandbox-ref-58`): `HULL_JADE_YOLO` replaces `CODEX_YOLO`, and `CODEX_HOME` and `.codex` stay native.
- [x] 4.3 `hull-cobalt` (from `sandbox-ref-58`): `HULL_COBALT_YOLO` and `HULL_COBALT_CONFIG_DIR` replace the Antigravity-named variables, the in-image entrypoint takes a hull name, and `.gemini` stays native.
- [x] 4.4 `hull-slate` (from `sandbox-ref-59`): `HULL_SLATE_*` replaces `OPENCODE_CONTAINER_*`, and the OpenCode XDG directories stay native.
- [x] 4.5 `hull-quartz` (from `sandbox-ref-59`): `HULL_QUARTZ_*` replaces `PI_CONTAINER_*` and `PI_NPM_CACHE_SIZE`, `pi-container` leaves `identifiers`, and Pi's own variables such as `PI_OFFLINE` stay native.
- [x] 4.6 After the five adoptions, align the parity table across the six repositories as in `docs/propagation.md` (the core's row reads `Hull core (reference)`). Verify that the six rows are byte-identical in every repository, then commit and merge the alignment in each.

## 5. Update the toolchain repositories (P4)

Each toolchain repository gets its own change. It moves core discovery to `hull-core` with `HULL_REFERENCE_DIR` and `HULL_REFERENCE_CHECKOUT`, moves `SANDBOX_*` to `HULL_*`, the in-container paths to `/opt/hull-egress`, and `.sandbox-mirrors.json` to `.hull-mirrors.json`. It updates the docs and tests and adds the legacy-name check. Each is verified by its own tests, its legacy-name check and `openspec validate --strict`, then archived, committed and merged.

- [x] 5.1 `al2023-systemd-toolchain`
- [x] 5.2 `rocky9-systemd-toolchain`
- [x] 5.3 `docgen-toolchain`
- [x] 5.4 `go-toolchain`
- [x] 5.5 `jvm-toolchain`
- [x] 5.6 `node-toolchain`
- [x] 5.7 `python-toolchain`
- [x] 5.8 `rust-toolchain`

## 6. Close the family rename

- [x] 6.1 Run the D6 token list over the current-state files of all 14 repositories from the workspace root. Verify zero hits outside the excluded history and that every repository's own legacy-name check passes.
- [x] 6.2 Check the `product-naming` scenarios against the renamed repositories:
  - the managed command and installation paths;
  - the `--hull-` options and an unrecognized `--container-setup`;
  - the shared namespace names;
  - `/hull-home`;
  - toolchain refusal of `HULL_*`;
  - the `hull-ref-1` pins;
  - the README titles and non-affiliation notices.

  Use synthetic runs where no host is available, and record each result or its unavailability in this change's notes before archiving.

## Operator steps

- Before group 2: push `main` and tags of the six product repositories, then rename them on GitHub (`yarilc/<old>` to `yarilc/<new>`).
- After 3.3, 4.6 and each item of group 5: push `main`, and the `hull-ref-1` tag from `hull-core`.
- After groups 3 to 5, P5 local cleanup:
  - remove `~/.local/bin/*-container` and `~/.local/lib/*-container`, the `sandboxes` Podman Machine, `~/.config/sandboxes`, `~/.local/state/sandboxes`, and the old `localhost/*` images (on Windows, `%LOCALAPPDATA%\Programs\*-container` and `%LOCALAPPDATA%\sandboxes`);
  - rename the workspace's `.sandbox-mirrors.json` to `.hull-mirrors.json`, and remove the stale `.sandbox-macos-share-*` marker;
  - run `--hull-setup` for each product.

## Follow-up after closure

- Host runner modes of `hull-ref-1` on WSL and on the native Linux host, and `tools/adoption-run.sh` for each wrapper, as listed by the repository changes.
- First setup and a session of each product on Apple Silicon and on Windows PowerShell 5.1.

## Workflow follow-up

- Archive this change after every tracked task is complete. Its spec becomes the workspace's `product-naming` capability.
