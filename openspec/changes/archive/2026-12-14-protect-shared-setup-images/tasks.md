# Tasks

## 1. Setup tags the images it reuses

- [x] 1.1 Create the branch `protect-shared-setup-images` from hull-core `main`. In `prepare_artifacts()` (`setup/setup.py`), tag a reused proxy image as in design D1: native check, owned tag, then `podman tag` with the maintenance environment. Report "Prepared proxy image tag: <tag>" for a built or reused proxy. Add cases to `tests/test_setup.py`:
  - a mirror or provider candidate that reuses the proxy runs `podman tag <id> <proxy>:setup-<release>`, lists the tag in `owned_tags` and reports the line;
  - a built proxy reports the line;
  - a refresh builds and does not tag the old ID;
  - a non-native reused proxy fails before any `podman tag`;
  - offline and unrestricted candidates tag no proxy.

  Verify with `python3 -B tools/parallel_tests.py test_setup`.
- [x] 1.2 Tag an existing toolchain image that compiles the guard in the same way, and report "Prepared toolchain image tag: <tag>" for a built or existing toolchain (design D1). Add cases to `tests/test_setup.py`:
  - an existing toolchain (the previous one or the `:development` image) gets `<toolchain>:setup-<release>` and the tag is owned;
  - a reused guard binary runs and tags no toolchain image, as the existing guard-reuse case shows.

  Verify with `python3 -B tools/parallel_tests.py test_setup`.
- [x] 1.3 Cover "Candidate with reused images is not activated". The case drives `prepare_artifacts()` with reused runtime, engine, proxy and toolchain images. Every candidate tag reaches `release_owned_tags()`. With the fake Podman, `release_owned_tags()` untags exactly those tags, keeps the images' other names, and drops their "Prepared … image tag" lines from the reported changes. Verify with `python3 -B tools/parallel_tests.py test_setup`.
- [x] 1.4 Update `docs/setup.md`:
  - the image preparation text: reused proxy and toolchain images get the candidate's tag, like the engine;
  - the abandoned-candidate paragraph: it lists all four kinds (runtime, engine, proxy, toolchain) and the tags added to reused images.

  Add a `## [Unreleased]` "Changed" entry to `CHANGELOG.md`. Verify that every image kind and output line named in the text matches the code of 1.1 and 1.2.

## 2. Setup guide: manual removal and shared images

- [x] 2.1 In `docs/setup.md`:
  - replace the manual removal steps with the rule and the read-only commands of design D2. Cover the default roots, the `installation=` line of each managed command for other roots, and running in the `hull` machine on macOS and Windows;
  - add the shared-image paragraph of design D3.

  Add a `## [Unreleased]` "Fixed" entry to `CHANGELOG.md`.

  Verify the commands as written, in the session's container engine:
  - Use a scratch `HOME` on the workspace mount with two fake installation roots `~/.local/lib/hull-a` and `~/.local/lib/hull-b`. Build a small image `FROM scratch` and give it three `setup-*` tags. Record its ID in a `proxy_image` of `hull-b` (once bare, once with `sha256:`). Name a second scratch image's tag in an `image` field. Give a third scratch image one unrecorded tag.
  - The commands list only the unrecorded tag. After `podman untag` of that tag, its image still exists by ID.
  - `podman ps --format '{{.Names}}  {{.ImageID}}'` and `podman image inspect --format '{{.RepoTags}}' <id>` run as written.
  - Remove the scratch images and the scratch directory.

## 3. Adoptions carry the guide

- [x] 3.1 In `tools/propagate.py`, make `migration_notes()` add a note while the target's `docs/setup.md` contains `only for a tag that no setup.json names` (design D4). The note names the file and the reference section to copy. Add cases to `tests/test_propagate.py`:
  - a guide with the old line yields the note;
  - a guide with the new steps, or a target without `docs/setup.md`, yields none;
  - the dry-run output prints it as a `migration:` line.

  Verify with `python3 -B tools/parallel_tests.py test_propagate`. Also run `migration_notes()` on the six sibling checkouts. It must report hull-amber, hull-cobalt, hull-jade, hull-quartz and hull-slate. It must not report hull-opal: its short guide has no manual removal steps and links to the reference's guide.
- [x] 3.2 Add the section "First adoption after `protect-shared-setup-images`" to `docs/propagation.md`. It says to replace the wrapper's manual removal steps and shared-image note with the reference's text, keeping the wrapper's name, and that the `migration:` line disappears once the step is done. Verify that the section names the same text and file as the note of 3.1.

## 4. Integration and record

- [x] 4.1 Run `python3 -I tools/select-tests.py main HEAD` and every check it prints. For full unit runs, keep `/usr/local/bin` out of `PATH`, and set `HULL_TEST_TMPDIR` to a new directory on the workspace mount, removed afterwards. Run independent checks in parallel on Haiku sub-agents, each with its own scratch directory, and check every report against its log. Verify that every printed check passes or is recorded as unavailable in the session with its reason. A check that fails on `main` too is recorded as a pre-existing failure.
- [x] 4.2 Add an entry at the top of `docs/validation.md` with:
  - the selector output and its `map sha256`;
  - the results of 4.1, naming the checks that shared an engine;
  - the command check of 2.1 and the sibling check of 3.1;
  - the checks unavailable in the session;
  - the follow-up items below as pending.

  Verify with `openspec validate protect-shared-setup-images --strict`, `python3 -I tools/legacy-names.py` and `git diff --check`.

## Follow-up after closure

- On the `hull` machine (`podman machine ssh hull`), run the guide's commands. Check that no tag of an in-use proxy or engine image (for example `02d78285…`) is listed. Then run a hull-amber setup and check that its proxy image gains `hull-amber-egress:setup-<release>`.
- Tag the release as `hull-ref-N` and push hull-core. Adopt it in all six wrappers. hull-amber, hull-cobalt, hull-jade, hull-quartz and hull-slate copy the guide steps until their `migration:` line disappears; hull-opal adopts the setup change only.
- Host runner modes on WSL and native Linux for the release that includes this tag.

## Workflow follow-up

- Archive the change after review, sync the `container-setup` spec, then commit and merge hull-core into `main`.
