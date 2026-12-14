# Proposal

## Why

Setup records the proxy, engine and toolchain images by immutable image ID. Their build inputs are shared files that are byte-identical in every wrapper, so the setups of different wrappers produce the same image. One image therefore carries the `setup-<release>` tags of every wrapper and release that built it. An operator saw this on the `hull` machine. First, `podman ps` listed the egress and engine containers of a hull-amber session under hull-slate tags. Then one proxy image, `02d78285…`, turned out to be named `hull-amber-egress:setup-a184…`, `hull-core-egress:setup-99c5…` and `hull-amber-egress:setup-2dcb…`.

Launches are correct, but two gaps put a working installation at risk:

- **The documented manual removal deletes in-use images.** `docs/setup.md` keeps only the tags that a `setup.json` names in its `image` field. Proxy, engine and toolchain images are recorded by ID, so no `setup.json` names their tags. An operator who follows the steps untags every name of the proxy and engine images that every installation still uses. A later `podman image prune` deletes them, and every affected wrapper stops at launch ("proxy image is absent", "the container engine image … is missing") until setup runs again.
- **Reused images keep only old tags.** When setup reuses the runtime or engine image, it tags it for the new release; when it reuses the proxy or toolchain image, it does not. An in-use proxy image can carry only tags of earlier releases, which look like the first ones to remove.

## What Changes

- Setup tags a reused proxy image `setup-<release>` for its candidate release, as it already does for the runtime and engine images. It does the same for a reused toolchain image when it compiles the guard with it. Like every other candidate tag, these tags belong to the candidate and are removed when the candidate is not activated. The plan reports them as "Prepared proxy image tag" and "Prepared toolchain image tag".
- `docs/setup.md` replaces the manual removal steps with the following rule. A `setup-*` tag may be untagged only when no release names it and none records its image ID. This covers every installation root of every wrapper that uses the same Podman engine. The guide gives commands that list the tags matching the rule. It also explains why images are shared across wrappers, and why `podman ps` can show another wrapper's tag for the egress and engine containers. To see the actual ID, use `podman ps --format '{{.Names}} {{.ImageID}}'`.
- `docs/propagation.md` adds a "First adoption after `protect-shared-setup-images`" section. `docs/setup.md` belongs to each wrapper, so each adoption copies the corrected removal steps into its own guide.

## Non-goals

- Keeping images per wrapper (for example with a profile label). Identical inputs keep producing one shared image.
- Automatic pruning of tags or images, or a command that lists unused tags. Setup still never removes another release's tags.
- Tagging the recorded toolchain image when setup reuses the guard binary and does not run the toolchain.
- Changing how launches select images: they keep using the recorded immutable IDs.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `container-setup`: two added requirements; "Repeatable setup with owned recovery" and its abandoned-candidate cleanup stay as they are.
  - "Release tags on reused images": every image a candidate release uses carries its `setup-<release>` tag.
  - "Manual tag removal keeps in-use images": the setup guide's manual removal keeps every tag that a release of any family installation on the same engine names, and every tag of an image such a release records by ID.

## Impact

- `setup/setup.py` (`prepare_artifacts`): a shared file, adopted by every wrapper with the next reference tag.
- `tests/test_setup.py`: reuse and abandoned-candidate cases for the proxy and toolchain tags.
- `docs/setup.md` and `docs/propagation.md` in hull-core. Each wrapper's `docs/setup.md` changes at its next adoption.
- `CHANGELOG.md` (`## [Unreleased]`).
- No change to launches, profiles, image contents or qualification identities.
