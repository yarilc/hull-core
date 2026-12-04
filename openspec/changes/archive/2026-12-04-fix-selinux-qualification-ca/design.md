# Design

## Context

The identity probe runs through the verified rootless engine in a confined container and mounts the CA file directly at `/qualification-ca`. Setup builds and sessions already stage an SELinux-readable copy before handing the bundle to a confined container.

## Decisions

- Stage the selected bytes in a private directory beside the protected release for each SELinux probe. This location follows the gate's existing native scratch layout and is visible at the same path to the engine.
- Label the empty owned directory with `container_file_t:s0`, write a private `0400` file and mount the copy read-only. Labeling the source directly would alter the operator's trust store.
- Use the probe's in-container hash for the identity and scope the copy to the duration of the probe. Disabled host CA trust omits the mount. On engines without SELinux the existing read-only probe mount suffices.

## Risks and trade-offs

- Qualification fingerprints may be recomputed several times. Use a fresh directory per probe and clean it up on normal and exceptional exits.
- The working session has an SELinux-disabled engine. Verify the staging and mount contract with simulated engine replies and repeat setup with host CA import on the enforcing macOS guest after adoption.
