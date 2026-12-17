# Design

## Context

See proposal.md, "Why". The code paths involved, in `setup/toolchains.py`, as of hull-core `main` 7731cfb:

- `old_store_guidance(library, env, names=())` builds the old-format store message. On a machine host (`host_sandbox_dir(env)` is set) it returns the machine removal steps and ignores `names`; on native Linux it lists `names`. It has four callers:
  - `_install_recipe()` and `verify()`, which pass `image_toolchains()` of the installed manifests;
  - `old_store_check()`, which does the same;
  - `launch_env()`, which passes names taken from the library index.
- The index entries of `launch_env()` carry only `reference` and `image_id` for each image, so they cannot tell a local image from a pulled one. The manifests can: a local image record has a `local` key, a pulled one an `image` key.
- `restore()` already pre-checks each saved recipe for missing local archives and records a failure per recipe. Recipes whose dependencies failed are skipped with `required toolchain failed to restore`, and the command exits 1 when anything failed.
- `_install_recipe()` runs `extract_sources()`, which downloads and extracts the sources, before `store_images()`. `store_images()` is where a missing local image surfaces today, with `The host engine has no local image <id>; build or load it, then add the recipe again.` A restore therefore downloads a toolchain's sources before it finds that the image is gone.
- `store_images()` checks a local image with `run(['image', 'inspect', '--format', '{{.Id}}', local])` against the host engine, which on a machine host is the dedicated machine's rootless engine.

## Goals / Non-Goals

**Goals:**

- On a machine host, every form of the old-format store message names the installed toolchains with local images and the rebuild step.
- `restore` fails a saved recipe with a missing local image before any fetch, with the rebuild step.

**Non-Goals:**

- Rebuilding or exporting local images automatically, or saving them on the host.
- Changing recipes, the store, the kits, or what `add` reports.
- Changing the native Linux guidance: there the local images stay in the host engine, so removing and adding the toolchains again needs no rebuild.

## Decisions

### D1. The guidance takes the installed manifests

`old_store_guidance(library, env, toolchains)` receives the installed toolchain mapping instead of a list of names. It derives two lists:

- the image toolchains, through `image_toolchains()`;
- the local-image toolchains, through a new `local_image_toolchains(toolchains)`, which returns the sorted names whose `images` include a record with a `local` key.

The callers change as follows:

- `_install_recipe()`, `verify()` and `old_store_check()` pass the mapping they already read.
- `launch_env()` reads `installed(library)` only in its old-store branch, because the index does not record which images are local. That branch runs once per launch on an old store, until the operator rebuilds it.

On a machine host, when the local-image list is not empty, the message appends one sentence after the restore step. The sentence names those toolchains and says that the restore cannot bring them back, because their images live only in the machine. It then says to build each image again in the new machine, for example with the kit that built it, and to add the recipe that build writes with `--hull-toolchain add <recipe.json>`. The native Linux text is unchanged.

Alternatives considered:

- *Read `installed(library)` inside the guidance.* This keeps the signature, but hides manifest I/O in a message builder that three of its callers already did under the library lock. It would also raise from inside an error path on a corrupt manifest.
- *Add `local` to the index entries.* This would change the index schema that older wrappers read, for a message only.

### D2. Restore pre-checks local images

In `restore()`, next to the missing-archive check and before `_install_recipe()`, every recipe image with a `local` key is inspected with the same `run(['image', 'inspect', '--format', '{{.Id}}', local])` that `store_images()` uses. A failed inspect, or a different ID, records the recipe as failed. The reason is `local image <id> (<name>) is not in the machine's engine: recreating the machine loses local images; build it again there, for example with the kit that built it, and add the recipe that build writes`. Dependents fail through the existing `required toolchain failed to restore` path. Other recipes are unaffected.

The check reuses the engine query of `add` rather than a new helper, so `add` and `restore` agree on what "present" means.

Alternatives considered:

- *Rely on the error of `store_images()`.* It fires only after `extract_sources()` has downloaded the sources, and its text says "add the recipe again", which does not work with an old saved recipe.
- *Skip local-image recipes silently.* The operator would not learn why a saved toolchain is missing.

### D3. Documentation

- In `docs/templates/toolchains.md.tmpl`, the restore bullet states that recipes with local images are not restored after a machine recreation, and that toolchains requiring them are restored by running `restore` again once the rebuilt ones are added. The "Local images on macOS and Windows" section gains a "Machine recreated" bullet: rebuild with the kit in the new machine, then add the recipe it writes. Then render `docs/toolchains.md`.
- In `docs/setup.md`, the macOS and Windows bullet of the store rebuild adds the step for local-image toolchains after the restore.
- `CHANGELOG.md` gets a line under `[Unreleased]`, next to the kernel overlay entry.

### D4. Validation in the session

- **Checks:** the checks that `python3 -I tools/select-tests.py main HEAD` prints for the changed files, with its `map sha256` recorded. Expected: `test_toolchains`, the setup modules it selects, `tools/render_docs.py --check`, `git diff --check`, and `openspec validate --strict`.
- **How they run:** each check runs from a prepared script under `.scratch/rebuild-local-images-after-machine-recreation/` that writes its own log, with `HULL_TEST_TMPDIR` on the workspace. Independent checks run on Haiku subagents, and every report is checked against its log.
- **Baseline:** failures that also occur on `main` are recorded as environment failures, as in the record of `use-native-overlay-in-session-engine`.
- **Not run in the session:** a real machine recreation with a kit rebuild. It is follow-up after closure, together with the host test of the kernel overlay change.

## Risks / Trade-offs

- [A toolchain that requires a local-image toolchain fails the first restore] → The existing dependency failure reports it. The `docs/toolchains.md` bullet says to run `restore` again after adding the rebuilt toolchains.
- [The inspect query starts the engine path once per local image during restore] → Restore already talks to the same engine for each image it stores, and the reference host has three local images.
- [A kit image rebuilt from the same inputs could reproduce the same ID] → In that case the pre-check passes and the restore proceeds. That is correct behavior, not a failure.

## Migration Plan

The change ships with the next reference release, together with `use-native-overlay-in-session-engine`. Only messages and documents change. Rollback restores the earlier messages.
