# Status

Updated: 2026-12-19

- **Reference release:** `hull-ref-20` (`1c28598`, 2026-12-19), tagged
  locally and not pushed. It carries the guard compiler on Alpine 3.25.1, the
  proxy base and session engine refresh, and the privacy gate to the wrappers.
  Nothing is pushed before the proxy base's emergency recheck, due at or after
  2026-12-20T23:07:22Z, holds. Record: `hull-core` `docs/validation.md`,
  "Release `hull-ref-20`". The last pushed release is `hull-ref-19`
  (`7d06d4e`, 2026-12-17).
- **Wrappers:** all six adopted `hull-ref-20` on 2026-12-19 in their local
  `main`, unpushed. Each record is "Adoption of `hull-ref-20`" in the wrapper's
  `docs/validation.md`; the `hull-opal` and `hull-quartz` records name runtime
  test defects that also fail before the adoption (see `open-items.md`). On
  2026-12-18 `hull-opal` moved to the Rovo Dev policy `rovodev-2026-12-18-v4`.
  Record: "Change: allow-opal-acli-plugin-download (2026-12-18)" in its
  `docs/validation.md`.
- **Product release:** the seven Hull products are at version 1.1.0, published
  on 2026-12-11.
- **Toolchain kits:** the ten kits are released at v1.0.0, except
  `openspec-toolchain` at v1.0.1. On local `main` they pin the kit reference
  `kit-ref-6` (`cff7736`, Node.js 24 GitHub Actions), tagged on 2026-12-19
  (unpushed; `origin/main` still carries `kit-ref-5`). Record: `hull-core`
  `docs/validation.md`, "Kit reference `kit-ref-6`".
- **Push:** on 2026-12-17 the user pushed the 17 `main` branches and the tag
  `hull-ref-19`. Later pushes published `share-agent-memory` across the
  family, `protect-git-and-documentation-privacy` in `hull-core`, and
  `allow-opal-acli-plugin-download` in `hull-opal`. On 2026-12-19 `hull-core`
  `origin/main` reached `a0107a6`, which holds every change of that day. No
  hosted CI result has been reported. The `hull-ref-20` release merge, its tag
  and the parity sync in `hull-core`, and the six adoptions with their parity
  sync, are local only: their push waits for the proxy base recheck.
- **Update admission policy:** `define-update-admission-policy` was merged
  into `main` in the 17 repositories on 2026-12-18 and archived in `hull-core`.
  On 2026-12-18 the 11 repositories in this workspace had them on `origin`;
  the six kits absent from it were not checked. Pinned upstream inputs now
  change only under the policy in `hull-core` `docs/propagation.md`. Its first
  family-wide check is the `hull-core` `docs/validation.md` record
  "Family-wide update check". On 2026-12-19 `hull-core` applied its reference
  follow-ups: the three GitHub Actions, ShellCheck v0.12.0, the guard compiler
  on Alpine 3.25.1, the proxy base, Podman 6.2.1 for the session engine,
  PowerShell 7.6.11 for the lint image, Node.js 24.24.0 in
  `tools/windows-validate.ps1` and the Rocky test sample. Each has a "Change"
  record in `hull-core` `docs/validation.md`.
- **Operator hosts:**
  - an Apple Silicon Mac, with the wrappers installed in the `hull` Podman
    Machine;
  - a Windows host with a Podman machine, to which the user moves code with Git
    bundles;
  - WSL and a native Linux host for the release and adoption runs;
  - a Rocky Linux 9 lab host with Python 3.9.
