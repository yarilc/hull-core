# Status

Updated: 2026-12-20

- **Two-cycle process:** `define-two-cycle-process` is merged and archived
  locally; its spec is `release-cycles`.
  The `main` branches awaiting the user's push and hosted CI are
  `hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`,
  `hull-quartz`, `hull-slate`, `al2023-systemd-toolchain`,
  `docgen-toolchain`, `go-toolchain`, `jvm-toolchain`, `node-toolchain`,
  `openspec-toolchain`, `powershell-toolchain`, `python-toolchain`,
  `rocky9-systemd-toolchain` and `rust-toolchain`. The branch and merged
  refs passed the privacy check, and family parity is aligned.
  [Validation record](../../../docs/validation.md#change-define-two-cycle-process-2026-12-20).
- **Reference release:** `hull-ref-20` (`1c28598`, 2026-12-19). It carries
  the guard compiler on Alpine 3.25.1, the proxy base and session engine
  refresh, and the privacy gate to the wrappers. The user reported its push on
  2026-12-19, before the proxy base's emergency recheck, which is due at or
  after 2026-12-20T23:07:22Z and still pending. Record: `hull-core`
  `docs/validation.md`, "Release `hull-ref-20`".
- **Wrappers:** all six adopted `hull-ref-20` on 2026-12-19, and their
  `main` was pushed the same day. Each record is "Adoption of `hull-ref-20`" in the wrapper's
  `docs/validation.md`; the `hull-opal` and `hull-quartz` records name runtime
  test defects that also fail before the adoption (see `open-items.md`). On
  2026-12-18 `hull-opal` moved to the Rovo Dev policy `rovodev-2026-12-18-v4`.
  Record: "Change: allow-opal-acli-plugin-download (2026-12-18)" in its
  `docs/validation.md`. On 2026-12-20 four wrappers moved their agent CLI pins
  (Claude Code 2.1.352, Codex 0.179.0, ACLI 1.3.43-stable, Pi 1.10.0); record
  "Agent CLI update (2026-12-20)" in each wrapper's `docs/validation.md`.
  Their push passed hosted CI the same day. OpenCode and Antigravity are held
  (see `open-items.md`).
- **Product release:** the seven Hull products are at version 1.1.0, published
  on 2026-12-11.
- **Toolchain kits:** the ten kits are released at v1.0.0, except
  `openspec-toolchain` at v1.0.1. All ten published `main` branches pin the
  published kit reference `kit-ref-6` (`cff7736`, Node.js 24 GitHub Actions).
  Records: `hull-core` `docs/validation.md`, "Kit reference `kit-ref-6`" and
  [Change `fix-wrapper-image-pin-tests`](../../../docs/validation.md#change-fix-wrapper-image-pin-tests-2026-12-19).
- **Published refs and CI:** GitHub's `hull-ref-20`, `kit-ref-6`,
  `hull-ref-19` and `hull-ref-18` match their local tags. GitHub's
  `hull-ref-12^{}` still peels to `48fa126e…`. CI passed at the ten kits'
  published commits. The adoption pushes of 2026-12-19 failed at "Host unit
  tests" in five wrappers. On 2026-12-20 the push of the
  `fix-wrapper-image-pin-tests` change passed CI in `hull-core` and all six
  wrappers. The earlier reference, adoption, shared memory, update policy,
  privacy and Opal plugin CI results are recorded. Record: [Change `fix-wrapper-image-pin-tests`](../../../docs/validation.md#change-fix-wrapper-image-pin-tests-2026-12-19).
- **Public GitHub evidence in a session:** `git ls-remote https://github.com/<owner>/<repo>.git`
  reads public refs over HTTPS. The public GitHub Actions API endpoint
  `repos/<owner>/<repo>/actions/workflows/ci.yml/runs?head_sha=<full-commit>`
  reads the result for a commit. Its `actions/runs/<id>/jobs` endpoint lists
  step outcomes. Job log downloads require authentication. Record:
  [Change `fix-wrapper-image-pin-tests`](../../../docs/validation.md#change-fix-wrapper-image-pin-tests-2026-12-19).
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
