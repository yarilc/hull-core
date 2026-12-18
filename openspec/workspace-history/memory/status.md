# Status

Updated: 2026-12-18

- **Reference release:** `hull-ref-19` (`7d06d4e`, 2026-12-17). Its session
  engine runs nested containers on kernel overlay, without the FUSE device, and
  setup guides the one-time image store rebuild. Record: `hull-core`
  `docs/validation.md`, "Release `hull-ref-19`".
- **Wrappers:** all six adopted `hull-ref-19` on 2026-12-17. Each record is
  "Adoption of `hull-ref-19`" in the wrapper's `docs/validation.md`.
- **Product release:** the seven Hull products are at version 1.1.0, published
  on 2026-12-11.
- **Toolchain kits:** the ten kits are released at v1.0.0, except
  `openspec-toolchain` at v1.0.1. On `main` they pin the kit reference
  `kit-ref-5` (`tests/test_reference_copy.py`), tagged by
  `protect-git-and-documentation-privacy`.
- **Push:** on 2026-12-17 the user pushed the 17 `main` branches and the tag
  `hull-ref-19`. Later pushes published the merges of `share-agent-memory` and
  `protect-git-and-documentation-privacy`: on 2026-12-18 `origin/main` of the
  17 repositories was the `main` before `define-update-admission-policy`.
  Both changes are archived. The hosted CI of these pushes has not been
  reported yet.
- **Update admission policy:** `define-update-admission-policy` was merged
  into `main` in the 17 repositories on 2026-12-18. The merges are local and
  not pushed, and the change is not archived yet. Pinned upstream inputs now
  change only under the policy in `hull-core` `docs/propagation.md`, and its
  first family-wide check is the `hull-core` `docs/validation.md` record
  "Family-wide update check".
- **Operator hosts:**
  - an Apple Silicon Mac, with the wrappers installed in the `hull` Podman
    Machine;
  - a Windows host with a Podman machine, to which the user moves code with Git
    bundles;
  - WSL and a native Linux host for the release and adoption runs;
  - a Rocky Linux 9 lab host with Python 3.9.
