# Design

## Context

The six wrappers adopt `hull-ref-14`, which includes the schema 3 toolchain support introduced in `hull-ref-13`. The current Cobalt and Slate Containerfiles have no OpenSpec input, and their image-pin tests already check for its absence. Amber's current profile has no OpenSpec shared directory. The shared launcher mounts declared toolchain state from its own host area. See the [proposal](proposal.md) and [adoption contract delta](specs/reference-release-adoption/spec.md).

## Goals / Non-Goals

**Goals**

- Make each corrected maintenance procedure and state scenario match the current wrapper behavior.
- Keep operator guidance about installation, state and migration reachable from the existing toolchain documentation.

**Non-Goals**

- The queued changes own archive contents and link handling, `--hull-netlog --follow`, and product versioning and changelogs.

## Decisions

### Fix the wrapper specifications at the existing adoption

Cobalt's `runtime-image` specification already requires the CLI's absence from the image. Align the tool inventory with that requirement and point the maintenance requirement to `docs/antigravity.md`, the current home of the pinned image update procedure. Keep the optional kit in the separate toolchain guidance.

Slate's `runtime-image` specification already requires the verified OpenCode tarball and checks for the absence of `openspec`. Align the generic inventory, update procedure and HTTPS build scenario with those requirements. The build verification should report the recorded OpenCode version and confirm the absence of a bundled OpenSpec command in the base runtime image.

Amber's `persistent-state` specification already says the old shared host OpenSpec directory is omitted. Retain that scenario and remove the old directory from the required accessibility and read-only mounts. Document state declared by the registered kit using the same mode rules as other toolchains. Shared mode uses the toolchain state area, a writable isolated home keeps its own data, and read-only mode mounts existing declared paths without creating missing ones. On macOS and Windows the shared-mode area is `<host_root>/shared/.config/hull-toolchain-state`. Link to the existing state guide for the operator's manual migration.

### Review the meaning of each reference

Use the family-wide search to find positive claims of bundled availability and automatic host state. The migration notes, the standalone kit catalog, the development workflow and regression assertions each explain a separate valid use of the name. Historical material records the behavior of the release it describes. If a stale claim comes from a generated document, correct the source template or per-wrapper notes and check the rendered copies.

## Risks / Trade-offs

- Mixed image and session terminology can make the opt-in CLI appear to be installed in the base image. Check claims against the Containerfile and image-pin assertions first, then compare the operator guidance with the kit registration flow.
- Old host state and persistent toolchain state use distinct directories. Verify the source and destination against the adopted launcher and toolchain guide when documenting an upgrade.

## Migration Plan

Apply the current-state corrections in the affected wrapper repositories and verify the workspace adoption delta. Operators who want OpenSpec can use the existing kit and manual migration workflow. The documentation and specification edits can be reverted independently of the deployed wrappers.
