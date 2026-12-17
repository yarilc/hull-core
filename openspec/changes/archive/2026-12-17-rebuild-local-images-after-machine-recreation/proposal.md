# Proposal

## Why

On macOS and Windows, a local image lives only in the dedicated Podman machine. Recreating the machine therefore loses the image, and the host-saved recipe still pins its old image ID.

`use-native-overlay-in-session-engine` makes this the normal upgrade path for every image toolchain: setup tells the operator to remove the machine, rerun setup and accept the restore. For a toolchain with a local image, though, that restore fails with `The host engine has no local image sha256:…; build or load it, then add the recipe again`. Building the image again yields a new image ID, so the saved recipe cannot work again: the operator has to add the recipe that the new build writes. The kits that ship local images (`al2023-systemd`, `docgen` and `powershell`) all work this way: they build the image and write a recipe bound to the new ID.

Today neither the guidance nor the documentation says so. On the reference host, three of the four image toolchains would fail the restore this way.

## What Changes

- **Rebuild guidance on machine hosts:** the guidance that setup, the toolchain commands and `launch-env` give for an old-format store names the installed toolchains with local images. It says that the restore cannot bring them back, and that each one is built again in the new machine (for example with the kit that built it), after which the operator adds the recipe that build writes.
- **`--hull-toolchain restore`:** a saved recipe whose local image is missing from the machine's engine fails before anything is fetched. The message says that the image did not survive the machine, and gives the same rebuild step. Independent recipes are still restored, as they already are for a missing local archive.
- **Documentation:**
  - `docs/toolchains.md`, through its template: the restore bullet and the "Local images on macOS and Windows" section state that a machine recreation loses local images, so their toolchains are built and added again rather than restored;
  - `docs/setup.md`: the machine-host step of the store rebuild gains the kit rebuild;
  - `CHANGELOG.md`: an `[Unreleased]` entry.
- **No change** to recipes, the store, the kits or `add`, which already reports a missing local image.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `toolchain-library`:
  - restore reports a missing local image with the rebuild step;
  - the local-image documentation covers machine recreation.
- `container-setup`: the machine-host guidance for an old-format store names the toolchains with local images and their rebuild.

## Impact

- **Code:** `setup/toolchains.py`, in `old_store_guidance()` and the pre-check of `restore()`.
- **Tests:** `tests/test_toolchains.py`.
- **Documents:** `docs/templates/toolchains.md.tmpl`, then `docs/toolchains.md` through `tools/render_docs.py`, plus `docs/setup.md`, `CHANGELOG.md` and the `docs/validation.md` record.
- **Release and wrappers:** the change is a shared module and a template, so it reaches the wrappers with the next reference release, together with `use-native-overlay-in-session-engine`.
- **Operators:** only the messages and documents change.
