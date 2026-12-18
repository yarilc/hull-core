# Status

Updated: 2026-12-18

- **Reference release:** `hull-ref-19` (`7d06d4e`, 2026-12-17). Its session
  engine runs nested containers on kernel overlay, without the FUSE device, and
  setup guides the one-time image store rebuild. Record: `hull-core`
  `docs/validation.md`, "Release `hull-ref-19`".
- **Wrappers:** all six adopted `hull-ref-19` on 2026-12-17. Each record is
  "Adoption of `hull-ref-19`" in the wrapper's `docs/validation.md`. On
  2026-12-18 `hull-opal` moved to the Rovo Dev policy `rovodev-2026-12-18-v4`.
  Record: "Change: allow-opal-acli-plugin-download (2026-12-18)" in its
  `docs/validation.md`.
- **Product release:** the seven Hull products are at version 1.1.0, published
  on 2026-12-11.
- **Toolchain kits:** the ten kits are released at v1.0.0, except
  `openspec-toolchain` at v1.0.1. They pin the kit reference `kit-ref-4`.
- **Push:** on 2026-12-17 the user pushed the 17 `main` branches and the tag
  `hull-ref-19`. The later merges are pushed too: on 2026-12-18 each of the 12
  checkouts in the session's workspace had `main` equal to its `origin/main`
  tracking ref. That covers `share-agent-memory`, the applied and archived
  `protect-git-and-documentation-privacy` in `hull-core`, and
  `allow-opal-acli-plugin-download` in `hull-opal`. The five kits missing from
  that workspace were not checked. No hosted CI result has been reported.
- **Operator hosts:**
  - an Apple Silicon Mac, with the wrappers installed in the `hull` Podman
    Machine;
  - a Windows host with a Podman machine, to which the user moves code with Git
    bundles;
  - WSL and a native Linux host for the release and adoption runs;
  - a Rocky Linux 9 lab host with Python 3.9.
