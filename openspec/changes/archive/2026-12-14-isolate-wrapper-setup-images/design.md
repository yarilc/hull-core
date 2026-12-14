# Design

## Context

See `proposal.md` ("Why") for motivation. Currently:

- `setup/setup.py`'s `build_image()` invokes `podman build --pull=never --tag <tag> --file <recipe_path> <context>` for `launcher/engine/Containerfile`, `network/Containerfile`, and `network/guard-build.Containerfile`. None of those builds carries any wrapper-specific metadata.
- Because the inputs are byte-identical shared files across all Hull wrappers, Podman produces one image ID across wrappers on the same engine and appends each wrapper's `setup-<release>` tag to it.
- Launches record and pass immutable image IDs (`engine_image`, `proxy_image`), so Podman resolves those IDs back to the most recently added `RepoTag` when rendering `podman ps`.
- `tools/propagate.py` (`migration_notes()`) currently checks each wrapper's `docs/setup.md` for `UNSAFE_TAG_RULE` and `SHARED_IMAGES_NOTE` (`"Wrappers share images."`), introduced by the archived change `2026-12-14-protect-shared-setup-images`.

## Goals / Non-Goals

**Goals:**
- Give each wrapper distinct immutable image IDs for setup-built engine, egress proxy, and guard toolchain images while preserving Podman filesystem layer sharing on disk.
- Ensure `--hull-advanced-setup` with `refresh=no` automatically migrates away from pre-existing unlabeled cross-wrapper shared images.
- Keep the ID-safe manual `setup-*` tag removal procedure intact across all installation roots (still needed for multiple releases of the same wrapper and pre-migration installations).
- Keep `tools/propagate.py` and `docs/propagation.md` coherent with the updated `docs/setup.md`.

**Non-Goals:**
- Changing image repository names (`product-naming` stays `localhost/<name>-engine`, `localhost/<name>-egress`, `localhost/<name>-guard-toolchain`).
- Changing the agent runtime image build (`build_runtime()` already builds per-wrapper `Containerfile`s with distinct IDs).
- Changing container names (for example `<workspace>-engine-session.<token>`) or `setup.json` schema.
- Adding a product label to manual non-setup `podman build` commands outside `setup/setup.py`.

## Decisions

### D1. Pass `--label io.hull.product=<PROFILE.name>` in `build_image()`

In `setup/setup.py`'s `build_image()`:
- Add `--label`, `'io.hull.product=' + PROFILE.name` to the `podman build` command line.
- Keep `launcher/engine/Containerfile`, `network/Containerfile`, and `network/guard-build.Containerfile` completely agent-neutral (no wrapper identifiers in shared recipes, preserving `tests/test_alignment.py` identifier scan rules).
- Podman/Buildah caches every `FROM`, `COPY`, and `RUN` filesystem layer identically across wrappers; only the final OCI config JSON differs by one label (~1-2 KiB), yielding a distinct image ID per wrapper.
- For the engine image, `--label io.hull.product=<name>` coexists cleanly alongside the recipe's `LABEL io.containers.capabilities="SETUID,SETGID,SYS_CHROOT,CHOWN"`.

Alternatives considered:
- **Neutral shared repository names (`localhost/hull-engine:id-<short>`, `localhost/hull-egress:id-<short>`, `localhost/hull-guard-toolchain:id-<short>`):** Would declutter `podman images`, but requires modifying `product-naming`, `agent/profile.json`, `agent/launcher.sh`, `launcher/core.sh`, `setup/toolchains.py`, `network/qualification_records.py`, and complicating abandoned-candidate cleanup (`release_owned_tags()`) for shared tags. Rejected in favor of lower blast radius and complete per-wrapper isolation.
- **Keep shared IDs and only document the `podman ps` quirk:** Leaves confusing cross-wrapper tags in `podman ps` and keeps manual `podman image rm` coupled across wrappers.

### D2. Verify `io.hull.product == PROFILE.name` before reusing engine, proxy, or toolchain images

Add a small helper in `setup/setup.py` (e.g., `image_product_label(name, env)` via `podman image inspect --format '{{index .Labels "io.hull.product"}}' <name>`, returning `''` when absent):
- In `main()` (when populating `images['engine']`, `images['proxy']`, and `images['toolchain']`), treat an existing image as reusable only if `image_product_label(identity, env) == PROFILE.name`.
- If the label is missing (pre-migration image) or belongs to another wrapper, `images[kind]` is left empty so `prepare_engine()` / `prepare_artifacts()` rebuilds it with `io.hull.product=<PROFILE.name>` (hitting all cached filesystem layers and adding only the labeled config).
- For basic setup (`--hull-setup`), `refresh` is already `True`, so migration happens automatically there as well.

Alternatives considered:
- **Skip label verification on reuse (rely on `--hull-setup` refresh):** Would leave operators who use `--hull-advanced-setup` with `refresh=no` stuck on the old shared unlabeled ID until inputs happen to change.

### D3. Update `docs/setup.md`, `docs/propagation.md`, and `tools/propagate.py`

- In `hull-core/docs/setup.md`:
  - Replace the `"Wrappers share images."` paragraph with a concise explanation that each wrapper builds its own setup images labeled with `io.hull.product=<wrapper>` (distinct image IDs per wrapper while sharing filesystem layers on disk), that multiple releases of the same wrapper can still share an image ID, and how to inspect container image IDs and `RepoTags`.
  - Retain the family-wide ID-safe manual `setup-*` tag removal snippet unchanged in logic, because it still protects retained releases of each wrapper and any pre-migration shared images.
- In `tools/propagate.py`:
  - Keep `UNSAFE_TAG_RULE` detection so pre-`hull-ref-16` guides are still flagged.
  - Update the `SHARED_IMAGES_NOTE` check (and `docs/propagation.md`) to recognize the new per-wrapper image-identity wording (for example `"Each wrapper owns its setup image IDs."` or checking the updated section heading/sentence) so wrappers that adopt this change are not nagged to keep `"Wrappers share images."`, while wrappers still carrying `"Wrappers share images."` receive a clear migration note to update `docs/setup.md`.

## Risks / Trade-offs

- [More top-level image entries in `podman images` (one per wrapper per kind).] -> Filesystem layers remain deduplicated by Podman storage; disk overhead is negligible (only OCI config JSON metadata).
- [Existing installations upgrading via `--hull-advanced-setup` with `refresh=no` trigger a fast layer-cached rebuild once.] -> Expected one-time migration; cached layers keep the build near-instant and ensure clean per-wrapper image IDs.
- [Older `tests/fake_podman.py` / `tests/test_setup.py` mocks may not return `io.hull.product` on `image inspect`.] -> Update test fixtures in `tests/test_setup.py` and `tests/fake_podman.py` (if used) so label inspection works cleanly in unit tests and real Podman.

## Migration Plan

1. Implement in `hull-core`, run unit and runtime setup/qualification tests, and tag the next `hull-ref-N`.
2. Propagate `setup/setup.py` to all six agent wrappers with `tools/propagate.py` and update each wrapper's `docs/setup.md` following the migration note.
3. On existing hosts, the next `--hull-setup` (or `--hull-advanced-setup`) produces wrapper-labeled image IDs automatically; old unlabeled images can be cleaned up afterward using the ID-safe steps in `docs/setup.md`.
4. Rollback is a revert; `setup.json` schema and launch behavior are unchanged.
