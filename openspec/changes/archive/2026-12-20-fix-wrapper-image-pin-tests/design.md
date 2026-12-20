# Design

## Context

See `proposal.md` for the motivation.

**State on 2026-12-19 at 23:40Z:**

- `hull-core` local `main` is `d2ee433`, three commits ahead of `origin/main` `c6ff2f1`: the push record and the archive of `release-hull-ref-20`. Its only other active change is `migrate-hull-runtime-node24`.
- The six wrappers are clean on `main`, equal to GitHub: `hull-amber` `7824711`, `hull-cobalt` `f842c8e`, `hull-jade` `6c424ea`, `hull-opal` `7080f1f`, `hull-quartz` `9597412` and `hull-slate` `ee0d504`.
- **Published state, checked over HTTPS** (`git ls-remote` and the GitHub API, without authentication; the job logs need authentication):
  - the tags `hull-ref-20`, `kit-ref-6`, `hull-ref-19` and `hull-ref-18` match the local objects, and `hull-ref-12^{}` is `48fa126e…`;
  - the ten kits' `main` equals their local `main`, which pins `kit-ref-6`;
  - hosted CI passed at `hull-core` `c6ff2f1`, at `hull-opal` and in the ten kits. It failed in the other five wrappers at "Host unit tests". At their commits before the adoption it had passed.
- **Reproduction.** `.scratch/ci-units/run.sh` ran CI's host unit list in clones with no sibling `hull-core`, as on GitHub, at the adopted `main` and at the commit before the adoption:
  - in `hull-amber` and `hull-slate`, the only new failure is the `unpinned package` case;
  - `hull-opal`, run as a control, has none;
  - the failures common to both commits come from the session: SELinux, the undelegated `pids` controller, and a virtiofs path in `hull-slate`'s `test_wrapper`.
- **The test.** In the five wrappers, `tests/test_image_pins.py` carries the literal `gcc=13.2.1_git20240309-r1`. `hull-core` carries `gcc=15.2.0-r9`. `hull-opal`'s test reads only its `Containerfile` and policy. The other version literals in the wrappers' tests are their own agent CLI pins, in their own `Containerfile`.
- **The checklist.** `tools/propagate.py` `checklist()` builds the host unit command from three fixed modules. The map `tools/test-areas.json` names, for each area, unit modules for `select-tests.py`:
  - for `network/guard-build.Containerfile`: `test_guard`, `test_setup` and `test_image_pins`;
  - for `network/Containerfile`: `test_image_pins` and `test_setup`;
  - for `launcher/engine/`: `test_engine` and `test_image_pins`.

  The map's `modes` runs `test_wrapper` through `--wrapper`. No mode runs `test_image_pins` or `test_setup_wrapper`.

## Goals / Non-Goals

**Goals:**

- Hosted CI passes again in the five wrappers.
- A compiler update in the shared recipe no longer breaks the wrappers' own test.
- An adoption's checklist runs the wrapper's own unit modules that check the changed shared files, so the next case of this kind fails in the session, not in CI.

**Non-Goals:**

- No change to the shared inventory, and no new reference tag.
- Not moving `ToolchainRecipeTests` into a shared test. That would remove the duplication, but it changes the shared inventory and needs its own release.
- Not running every CI module in the checklist.

## Decisions

### D1. Take the gcc specification from the recipe

The `unpinned package` case finds the pinned `gcc=<version>` token on the recipe's `apk add` line and replaces that token with `gcc`. The test's existing `assertNotEqual(mutated, recipe)` still guards against a pattern that matches nothing.

**Alternative:** replace the literal with `gcc=15.2.0-r9`. That is the smallest edit, but the wrappers' file never propagates, so the next compiler update would break CI again.

### D2. The same form in `hull-core`

`hull-core`'s own `tests/test_image_pins.py` takes the same form, so the six copies of the case stay alike. Its literal is current today, but the reference's next compiler change would otherwise update one copy and leave five behind.

### D3. Which modules the checklist adds

For each changed file, the checklist takes the unit modules that the map's matching areas name. It keeps a module when all three hold:
- the target has `tests/<module>.py`;
- the module is not in the release's shared inventory, as the tool already computes it for the plan;
- the map's `modes` does not run it.

The modules follow the three fixed ones, in the order the areas name them, each named once.

This keeps the adoption perimeter: fixture-only shared modules stay the reference's evidence, and modules that a mode runs stay in that mode. Today it adds `tests.test_image_pins` for the shared `Containerfile`s and the engine, and `tests.test_setup_wrapper` for the setup modules. Each takes seconds.

**Alternatives:**
- Run CI's whole host unit list. It would rerun fixture-only shared modules such as `test_launcher`, which the perimeter leaves to the reference's record, and it takes minutes.
- Name `test_image_pins` in the code. The map already names modules per area, so the general rule also covers `test_setup_wrapper` and future own modules without a code change.

### D4. Delivery in the wrappers

Each of the five wrappers gets a branch `fix-wrapper-image-pin-tests`, one commit and a local merge, as `upgrade-shellcheck` did for `tests/image-smoke.sh`. No wrapper OpenSpec change is needed, because no requirement of a wrapper changes. `hull-core`'s record holds the per-wrapper evidence.

Each wrapper's "Adoption of `hull-ref-20`" record still says the push waits for the proxy recheck. The same commit corrects that follow-up line to the actual push and the hosted CI result. `hull-opal` gets only that record correction, on the same branch name.

### D5. Verification

**`hull-core`.**
- Run `python3 -I tools/select-tests.py` for the working tree's changes, and run what it prints.
- New `tests/test_propagate.py` cases cover the scenarios of the delta, with fixture targets that have or lack `tests/test_image_pins.py`. The `hull-ref-36` case gains the two modules, through a fixture target that has them.
- `python3 -I tools/propagate.py --checklist ../<wrapper> hull-ref-19 hull-ref-20` lists `tests.test_image_pins` for all six wrappers, because each has the module. `hull-opal`'s version only reads its own files, and it passes.

**Wrappers.** One Haiku subagent per wrapper runs a prepared script, with its own directory and log under `.scratch/ci-units/`. The script runs CI's host unit list in a clone with no sibling, at the fix commit and at the current `main`. Every report is checked against its log. The result must show:
- the `unpinned package` case failing only at `main`;
- no failure at the fix commit that `main` does not have.

Each branch also passes:
- `legacy-names.py`;
- `git diff --check`;
- `privacy.py check --ref refs/heads/fix-wrapper-image-pin-tests`.

The release archive does not ship `tests/`. The packager does read `docs/validation.md` as a source document, though, and CI runs the packaging dry-run after the unit tests. So each wrapper's script also runs the CI-equivalent dry-run at the fix commit.

### D6. Scratch

The reproduction logs under `.scratch/ci-units/` are this change's evidence of the failure. They stay until the record cites them, and are removed at closure.

## Risks / Trade-offs

- **[The token search matches a line other than gcc's pin]** → It is anchored to the `apk add` line. `assertNotEqual` and the violation check fail if the replacement misses.
- **[The rule adds a module that fails for session reasons]** → `test_image_pins` and `test_setup_wrapper` passed in the session at both commits, apart from the case this change fixes. A session failure goes into the adoption record as unavailable, as for other checks.
- **[The local reproduction misses a CI-only failure]** → The job logs are not readable without authentication. Hosted CI after the push is the final evidence, and it is the first follow-up.
- **[The agent CLI upgrade changes break the same tests]** → Their literals are their own pins, and each `upgrade-*` change updates them with the `Containerfile`. Out of scope here.

## Migration Plan

1. `hull-core`, branch `fix-wrapper-image-pin-tests`:
   - change `tools/propagate.py`, `tests/test_propagate.py`, `docs/propagation.md` and `tests/test_image_pins.py`;
   - run the selected checks, and commit without the change directory.
2. In the five wrappers, on `fix-wrapper-image-pin-tests`: the test edit and the adoption record line. In `hull-opal`, the record line only. Verify (D5), commit, and merge into the local `main`.
3. Record "Change `fix-wrapper-image-pin-tests`" in `hull-core` `docs/validation.md`, update the shared memory, and merge into `main`.
4. Archive, syncing `reference-propagation`.
5. Follow-up: the user pushes `hull-core` and the six wrappers, then hosted CI is checked.

**Rollback before push:** delete the branches, or reset each `main` to its commit above.
