# Open items

Updated: 2026-12-22

Open follow-ups and backlog. Each item names the record or change it comes
from. When an item closes, record the result there, then remove the item here.

## `add-acl-tunnel-grants` follow-up

Merged into `main` on 2026-12-21 via `develop`, pushed at `eb49313` and
archived as `openspec/changes/archive/2026-12-20-add-acl-tunnel-grants`.
Record: `hull-core` `docs/validation.md`, "Change `add-acl-tunnel-grants`".
- The merged history also carries the maintenance update "Privacy check:
  placeholder example address": the checker treats the bare local part
  `user` as synthetic, so the example `user@github.com` passes. The
  wrappers take it with the next `hull-ref-*`; the kits need a new
  `kit-ref-N` and their copy and manifest updates.
- Include `separate-acl-and-tunnel-grant-limits` (archived on 2026-12-21,
  pushed at `eb49313`) in the next `hull-ref-*` and propagate the shared
  files to the six wrappers with `tools/propagate.py` (dry run first).
- Host follow-up: the `--qualification` and `--network` runner modes first
  (mirror CONNECT gate checks and the new mirror runtime case), then the
  other modes, on WSL and the native Linux host; `tools/windows-validate.ps1`
  on Windows PowerShell 5.1 and the Apple Silicon checklist. The release run
  of the next product release covers these runner modes and those of
  `always-start-session-engine`. A single `tools/windows-validate.ps1` run from
  `main` also covers the Node.js 24.24.0 recipe of "Changes of 2026-12-19
  follow-up".

## `always-start-session-engine` follow-up

Merged into `main` on 2026-12-21 via `develop`, pushed at `eb49313` and
archived as `openspec/changes/archive/2026-12-20-always-start-session-engine`.
Record: `hull-core` `docs/validation.md`, "Change
`always-start-session-engine`".
- The record's "Follow-up after closure" lists the host runs that wait for a
  release carrying the change: the runner modes on WSL and the native Linux
  host, the first image added during a macOS session, the Windows sessions
  and the startup times.
- Each wrapper adoption sets `<P>_ENGINE=0` as the default of its own
  `test_wrapper.py`, `test_runtime.py` and `test_network_runtime.py`.

## `hull-ref-20` release

Record: `hull-core` `docs/validation.md`, "Release `hull-ref-20`". The user
reported the push on 2026-12-19. The proxy base's emergency recheck at
2026-12-20T23:31Z kept `239247b4474b`, recorded there and in "Change
`refresh-proxy-python-base`".
- Reference and wrapper host runs: those of "Product release v1.2.0
  follow-up" below. They cover the pending kernel and engine checks of the
  guard, proxy base and session engine.
- Include the corrected advanced setup explanation and its shared regression
  test in the next `hull-ref-*`. The adoption checklist verifies the corrected
  output in the four wrappers with empty `shared_dirs`. The full host runs
  also cover the updated `hull-opal` provider setup case.
  [Change `fix-hull-ref-20-adoption-defects`](../../../docs/validation.md#change-fix-hull-ref-20-adoption-defects-2026-12-22).

## Changes of 2026-12-19 follow-up

Records: the "Change" sections of 2026-12-19 in `hull-core`
`docs/validation.md`.
- **PowerShell lint image:** the amd64 build on an x86_64
  host (QEMU cannot run .NET 10; `tools/powershell.Containerfile` moved to
  `77715ec065db` on 2026-12-21, pushed at `57322312d942`, CI `50851909969`,
  record "PowerShell lint image base refresh (2026-12-21)", after
  `powershell-toolchain` passed CI on `4fa2fe25a397`). Hosted CI does not
  build this image, and the `hull-ref-20` release runs build the older base.
- `tools/windows-validate.ps1` on Windows PowerShell 5.1 with the Node.js
  24.24.0 recipe. The same run covers `add-acl-tunnel-grants`.
- The RPM mirror fixture run natively on amd64:
  `test_mirror_repository_refresh_in_nested_systemd_and_builds` in
  `--network`. It runs only with `HULL_TEST_MIRROR_RPM_RUNTIME=1` and
  registered RPM targets, so the release runs skip it.
- The `hull-ref-20` release runs on WSL and on the native Linux host, both
  `x86_64`, cover the guard, proxy and engine checks and the systemd fixture
  natively on amd64 (see "Product release v1.2.0 follow-up").

## `fix-non-dumpable-guard-tests` follow-up

Record: `hull-core` `docs/validation.md`, "Change
`fix-non-dumpable-guard-tests`". The two guard tests that failed the
`hull-ref-19` release run now read the non-dumpable guard's descriptors
through a `podman exec --privileged --user 0` observer.
- Run `bash tests/run-runtime.sh --guard`, the whole mode, in the macOS and
  Windows Podman machines. The two rewritten tests must pass. In the
  SELinux-enabled macOS machine, check that the observer works; if an engine
  refuses it, a new change decides. On WSL and on the native Linux host, the
  `hull-ref-20` release runs of "Product release v1.2.0 follow-up" run the
  whole mode, and `hull-ref-20` carries the fix.
  On 2026-12-19 both rewritten tests passed in an `aarch64` session engine,
  and failed there at `hull-ref-19` (record "Release `hull-ref-20`").
- The six wrappers took `tests/test_guard.py`, `network/README.md` and the
  `network-egress` delta with their adoption of `hull-ref-20` on 2026-12-19.
- `add-relay-memory-denial-test` covers the relay's `/proc/<pid>/mem` denial
  under the production guard. It was merged into `hull-core` `main`,
  archived and pushed at `d594ba7` on 2026-12-22 (hosted CI passed, run
  `51076686265`). The complete `--guard` mode
  remains pending on WSL, native Linux and the macOS and Windows Podman
  machines. The next reference release carries the test and documentation
  to the wrappers.
  See its [validation record](../../../docs/validation.md#change-add-relay-memory-denial-test-2026-12-22).

## `define-update-admission-policy` follow-up

Record: `hull-core` `docs/validation.md`, "Family-wide update check" (the
dry run of 2026-12-18), and the change's own record "Update admission
policy". The decisions hold for the check time, 2026-12-18T15:23Z: each
change runs the check again for its inputs before it moves a pin.
- Done on 2026-12-19: the reference's auxiliary pins, the GitHub Actions on
  their `node24` majors (in the kits through `kit-ref-6`), and both lines out
  of support (the guard compiler and the PowerShell lint image). See
  `status.md`.
- Done on 2026-12-20: the runtime base left Node.js 22 with `hull-core`
  `migrate-hull-runtime-node24`, archived and shipped in `v1.2.0`.
- Done on 2026-12-21: the ten kits' maintenance refresh and `hull-core`
  record ("Kit update check (2026-12-21)" in `hull-core` `docs/validation.md`),
  removing all nine superseded kit plans; pushed, passed hosted CI across all
  eleven repositories, and shipped in kit release `v1.1.0` ("Kit release
  v1.1.0 (2026-12-21)").
- Watches: an OpenSpec release on `skills` 1.11.0 or later moves the bundle
  off the vulnerable `tar` 7 (OpenSpec 2.4.1 still uses `skills` 1.9.1 and
  `tar` 7.5.24, outside the family's use).

## Agent CLI update of 2026-12-20

One check at 2026-12-20T01:29Z covered the six agent CLIs. Records: "Agent
CLI update (2026-12-20)" in each wrapper's `docs/validation.md`.
- Pinned and merged into `main` on 2026-12-20: Claude Code 2.1.352
  (`hull-amber`), Codex 0.179.0 (`hull-jade`), ACLI 1.3.43-stable
  (`hull-opal`) and Pi 1.10.0 (`hull-quartz`). The superseded
  `upgrade-claude-code`, `upgrade-codex-cli`, `upgrade-acli` and
  `upgrade-pi-coding-agent` plans were removed. The user pushed them on
  2026-12-20, and hosted CI passed in the four wrappers and in `hull-core`.
- OpenCode (`hull-slate`): the check of 2026-12-21T10:27Z admitted 2.6.5,
  merged into `main` the same day with the user's agreement. The user pushed it
  that day, and hosted CI passed on `76e99357dcb6`. Record: "OpenCode
  update (2026-12-21)" in `hull-slate` `docs/validation.md`. It ships in a
  later patch release when the user asks; `v1.2.0` ships 2.4.4. 2.6.6 reached
  the 36-hour window at 2026-12-21T19:28Z; its notes hold no fix for the
  family's use.
- Antigravity 1.6.1 (`hull-cobalt`) was admitted at the 2026-12-20T11:05Z
  check and merged into `main` the same day, with the
  `upgrade-antigravity-cli` plan removed. Record: "Antigravity CLI update
  (2026-12-20)" in `hull-cobalt` `docs/validation.md`. `v1.2.0` ships it.
- `hull-opal`: the ACLI 1.3.43 help announces that Atlassian will deprecate
  ACLI in favor of the Teamwork Graph CLI (`twg`). A later change evaluates
  the move.
- Host follow-up: a provider session with a real account for each updated CLI.
  For ACLI, this is also the authenticated Rovo Dev use pending in
  `allow-opal-acli-plugin-download`. OpenCode 2.6.5 is not in `v1.2.0`. It
  also needs the rebuild and setup named in its record. Its runner modes wait
  for the product release that ships it. If the next update check admits
  2.6.6, these checks apply to 2.6.6. The setup of `v1.2.0` is in the next
  section.

## Product release v1.2.0 follow-up

Published on 2026-12-21 for the seven products. Record: `hull-core`
`docs/validation.md`, "Product release v1.2.0 (2026-12-21)".
- **Packager on macOS:** `verify-archives-on-macos` was merged into
  `hull-core` `main`, archived and pushed at `d594ba7` on 2026-12-22, syncing
  `github-releases` (hosted CI passed, run `51076686265`). Include the archive
  help fix and its shared test in the next `hull-ref-*` adoption for all six
  wrappers. On a real Mac, run the candidate self-check and the
  published-release verifier on `v1.2.0` for all seven products.
  [Validation record](../../../docs/validation.md#change-verify-archives-on-macos-2026-12-22)
- **Host runs, deferred:** on 2026-12-21 the user had no time for them and left
  them as follow-up. They block nothing. Record a result when the user brings
  it. They are `tools/release-run.sh hull-ref-20`
  on WSL and on the native Linux host, and `tools/adoption-run.sh` for each
  wrapper from `hull-ref-15` (the reference of `v1.1.0`) to `hull-ref-20`. They
  cover the older pending release and adoption runs. A defect they find is
  fixed in the continuous cycle and ships in a patch release when the user
  asks.
  - The release runs also cover the whole `--guard` mode of
    `fix-non-dumpable-guard-tests` on these two hosts, and the systemd
    fixture natively on amd64. Before the native run, prepare
    `docker.io/rockylinux/rockylinux:9-ubi-init@sha256:0e02ee0d2051…` (the
    base of `tests/systemd-sample.Containerfile`) in the engine. Without it,
    `test_systemd_runs_in_nested_containers` skips and the run exits 1.
  - The adoption checklists include `--qualification` and `--network`. They
    cover the `hull-opal` modes against `rovodev-2026-12-18-v4`, which
    `v1.2.0` ships. They also cover the `hull-cobalt` cases that the
    "Antigravity CLI update (2026-12-20)" record leaves to an adoption run.
- **Setup:** the user reran `--hull-setup` for the installed wrappers on macOS
  and on Windows with WSL, and it passed (2026-12-21). The native Linux host is
  pending, if a wrapper is installed there.
- **OpenCode:** `hull-slate` ships the held 2.4.4. Its `main` moved to 2.6.5
  after the release; see "Agent CLI update of 2026-12-20".
- **Rocky 9 test sample:** `9-ubi-init` `e24bdae399e3` reached the 36-hour
  window at 2026-12-21T17:57Z (outside `v1.2.0`; the 2026-12-21 kit update
  check confirmed 161 identical RPMs to the Dec 13 pin).

## Two-cycle process follow-up

The `hull-core` change `define-two-cycle-process` is merged and archived.
Its push passed hosted CI in the 17 repositories on 2026-12-20. The `v1.2.0`
record holds the pending host runs. See the
[release cycles guide](../../../docs/release-cycles.md).

Its next step, the family update check tool (`add-update-check-tool`), was
merged into `hull-core` `main` on 2026-12-22, archived with its new spec
`upstream-update-check`, and pushed at `361c266` (hosted CI passed, run
`51013116450`). Start the next family update check, for a
product release or for the kits, from `python3 -I tools/update-check.py check`
("Running a check" in `docs/propagation.md`). The trial in
[its record](../../../docs/validation.md#change-add-update-check-tool-2026-12-22)
names candidates and pending releases as of 2026-12-22T08:32Z, which that
check reviews.

The change also decided the twelve set-aside plans: all twelve are now closed
(the three product plans on 2026-12-20 and 2026-12-21; the nine kit plans
removed by the 2026-12-21 kit maintenance refresh, dropping the requirement
rewordings in `refresh-al2023-image-and-mirror` and naming every edited spec
line in each kit's `docs/validation.md`).

## `allow-opal-acli-plugin-download` follow-up

- On the Windows host, the operator smoke test passed. Still pending:
  `hull-opal --hull-netlog` showing `acli.atlassian.com:443` allowed, and a
  second session that reuses the plugin cache without a download.
- The `hull-opal` adoption run resolves the runner qualification and network
  modes on WSL and the native Linux host ("Product release v1.2.0
  follow-up"). The ACLI provider session in "Agent CLI update of 2026-12-20"
  covers the authenticated Rovo Dev use, which needs separate operator
  authorization.
- Record: `hull-opal` `docs/validation.md`, "Change:
  allow-opal-acli-plugin-download (2026-12-18)".

## `hull-ref-19` follow-up

- `bash tools/release-run.sh hull-ref-19` ran on the native Linux host (the
  Rocky 9 lab host) on 2026-12-18. It failed only in `--guard`, from two tests
  that cannot pass since `d86e0c6`. Record: `hull-core` `docs/validation.md`,
  "Native Linux release run of `hull-ref-19`".
  - `fix-non-dumpable-guard-tests` fixed the two guard tests in `hull-core`;
    its follow-up is above.
  - `test_systemd_runs_in_nested_containers` was unavailable there, because
    its sample `99cbe0f1…` was not prepared. `refresh-rocky-test-sample`, in
    `hull-ref-20`, replaced that sample, so the case resolves to the native
    release run of `hull-ref-20` ("Product release v1.2.0 follow-up").
- The WSL release run and the adoption runs of `hull-ref-19` resolve to the host
  runs of "Product release v1.2.0 follow-up". Do not run them at this tag.
- `--hull-setup` was rerun on macOS and on Windows with WSL at `v1.2.0`. On the
  native Linux host, if a wrapper is installed there, run `--hull-toolchain
  add`, `restore` and `remove` only from `hull-core` or from an adopted wrapper
  until the last one has rerun it.
- Records: the follow-up list of "Release `hull-ref-19`" in `hull-core`, and
  each wrapper's adoption record.

## `tune-session-engine-capacity` follow-up

- Merged into `hull-core` `main` and archived on 2026-12-22 as
  `openspec/changes/archive/2026-12-22-tune-session-engine-capacity`,
  syncing `session-container-engine`, and pushed at `ee0a304` (hosted CI
  passed, run `51095611095`).
- The [validation record](../../../docs/validation.md#change-tune-session-engine-capacity-2026-12-22)
  tracks the before-and-after exec test, the macOS canary and sustained exec
  runs, Docker-compatible exec status, the WSL and native Linux release runs,
  and adoption by the wrappers.

## Default task limit for nested containers (candidate change)

- Spike S4 in the [session engine capacity record](../../../docs/validation.md#change-tune-session-engine-capacity-2026-12-22)
  found that the nested `pids_limit = 512` default did not apply. This conflicts
  with "Nested engine defaults and PID-namespace-safe reconciliation" in the
  `session-container-engine` capability. An explicit `--pids-limit=512`
  applied on the same engine.

## macOS runtime harness defects (candidate change, not started)

These were found on `aarch64`, mostly on the SELinux Podman Machine. Source,
unless an entry names another: `hull-core` `docs/validation.md`, "Runtime
modes on the macOS Podman Machine".
- The runtime tests' default samples: since `migrate-guard-compiler-alpine`
  the Alpine sample follows the architecture. The Rocky runner default and the
  Molecule target are still `linux/amd64`; `refresh-rocky-test-sample`
  documents an `arm64` digest in `docs/setup.md`.
- `test_production_filter_and_landlock_on_real_rootless_kernel` runs an
  x86_64-only fixture (`tests/guard_runtime_fixture.py`: syscall 41 as
  `socket`, an i386 `int 0x80`). On `aarch64` it fails with `(41, 14)` with
  either guard. Source: "Release `hull-ref-20`".
- `tests/run-runtime.sh` needs `label=false` for its runner container to reach
  the socket, and does not forward the `HULL_TEST_*_SAMPLE` overrides.
- `test_setup_runtime` expects an unchanged report, but `reusable` is false
  under SELinux.
- `--setup` hits the known `amd64` fixture errors.

## Finer image removal rule (candidate change, not started)

- Since the `hull-core` change `always-start-session-engine`, every open
  session has an engine that reads the image store, so `--hull-toolchain
  remove`, and an `add` that drops an image, wait until every session of
  every wrapper is closed. A finer rule would refuse only while an engine has
  containers of the removed image. Sources: that change's proposal (out of
  scope) and design (Risks).

## Git clone on macOS workspace mounts (candidate investigation)

- Check how the `virtiofs` clone defect affects Hull sessions on macOS.
  The clone's `.git/config` can become invisible by path until its `.git`
  directory is listed. [Validation record](../../../docs/validation.md#change-clean-alignment-pending-and-privacy-clone-2026-12-22)

## Small cleanups

- `hull-cobalt`: the `gemini-api` profile with a real key is pending in its
  `docs/validation.md`.
