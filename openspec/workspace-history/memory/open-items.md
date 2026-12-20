# Open items

Updated: 2026-12-20

Open follow-ups and backlog. Each item names the record or change it comes
from. When an item closes, record the result there, then remove the item here.

## `add-acl-tunnel-grants` archived on its branch

The `hull-core` change is implemented, validated and archived on the branch
`add-acl-tunnel-grants`, which is not merged into `main`. Record: `hull-core`
`docs/validation.md` on that branch, "Change `add-acl-tunnel-grants`".
- The merge into `main` waits for the user's request: product release
  `v1.2.0` is in preparation without the change.
- The branch also carries the maintenance update "Privacy check:
  placeholder example address": the checker treats the bare local part
  `user` as synthetic, so the example `user@github.com` passes. The
  wrappers take it with the next `hull-ref-*`; the kits need a new
  `kit-ref-N` and their copy and manifest updates.
- After the merge and `v1.2.0`, tag a new `hull-ref-*` and propagate the
  shared files to the six wrappers with `tools/propagate.py` (dry run first).
- Host follow-up: the `--qualification` and `--network` runner modes first
  (mirror CONNECT gate checks and the new mirror runtime case), then the
  other modes, on WSL and the native Linux host; `tools/windows-validate.ps1`
  on Windows PowerShell 5.1 and the Apple Silicon checklist.
- A review of `develop` found a defect in this change, not yet
  reproduced: in a project's shared ACL store, a sibling wrapper still at an
  earlier reference can leave more than 64 ACLs and tunnel grants together.
  `network/mirror_policy.py` `acl_snapshot` then refuses the snapshot, and the
  project's mirror and provider launches fail. The fix, a maintenance update
  before the propagation, waits for the user's request. Record: "Review fix"
  of "Change `always-start-session-engine`" in `docs/validation.md`.

## `always-start-session-engine` archived on `develop`

The `hull-core` change is implemented, validated and archived on the branch
`develop`, which starts from the tip of `add-acl-tunnel-grants` and is not
merged into `main`. Record: `hull-core` `docs/validation.md` on `develop`,
"Change `always-start-session-engine`".
- The merge into `main` waits for the user's request, with or after
  `add-acl-tunnel-grants`.
- The record's "Follow-up after closure" lists the host runs that wait for a
  release carrying the change: the runner modes on WSL and the native Linux
  host, the first image added during a macOS session, the Windows sessions
  and the startup times.
- Each wrapper adoption sets `<P>_ENGINE=0` as the default of its own
  `test_wrapper.py`, `test_runtime.py` and `test_network_runtime.py`.

## `hull-ref-20` release

Record: `hull-core` `docs/validation.md`, "Release `hull-ref-20`". The user
reported the push on 2026-12-19, before the recheck below.
- **Proxy base recheck:** at or after 2026-12-20T23:07:22Z, run the proxy
  base's emergency recheck (next section), with scripts under
  `.scratch/proxy-recheck/`, and record it in both records named there. If
  `239247b4474b` was withdrawn or superseded by a fix of its own, a new
  emergency check opens its own change, and the corrected pin needs a new tag
  (design D7 of `release-hull-ref-20`, after the push).
- Reference and wrapper host runs resolve to the next product release under
  `define-two-cycle-process`. Run `tools/release-run.sh` on WSL and the
  native Linux host at that release's reference, and `tools/adoption-run.sh`
  for each wrapper from the previous product release's reference. Those
  runs cover the pending kernel and engine checks of the guard, proxy base
  and session engine.
- Rerun `--hull-setup` for every installed wrapper on each host, because the
  proxy, engine and guard images change.

## `hull-ref-20` adoption defects

Found by the runner modes of the adoptions; each also fails before the
adoption. Records: the adoption records named below, and the "Adoption"
paragraph of "Release `hull-ref-20`".
- `hull-opal` ("Adoption of `hull-ref-20`"): `--version` asks for ACLI
  authentication; the image's `HULL_OPAL_CONFIG_DIR` reaches `test_runtime.py`
  through the runner; `test_owned_cleanup_leaves_no_session` counts the
  runner's container. A `hull-opal` change fixes them, then reruns
  `--setup-runtime` and the default mode.
- `hull-quartz` ("Adoption of `hull-ref-20`"): `test_setup_runtime.py` answers
  `n` to a `yes`/`no` prompt, and
  `test_build_context_excludes_sensitive_and_unknown_inputs` fails under the
  image's `pipefail` shell. A `hull-quartz` change fixes them.
- `hull-core`: `setup/setup.py` prints the characters of `'no other'` when a
  profile has no `shared_dirs`. A change after the release fixes it.

## Changes of 2026-12-19 follow-up

Records: the "Change" sections of 2026-12-19 in `hull-core`
`docs/validation.md`.
- **Proxy base emergency recheck:** at or after 2026-12-20T23:07:22Z, recheck
  `python:3.11-slim-bookworm` `239247b4474b`, admitted before 36 hours for
  glibc DLA 4975-1. `hull-ref-20` was pushed before it. If it was withdrawn
  or a younger fix superseded it, a new change decides. Record: "Change
  `refresh-proxy-python-base`".
- **.NET base of the PowerShell image:** `dotnet/runtime-deps:10.0-noble`
  `77715ec065db` reaches 36 hours at 2026-12-19T20:27:24Z. The
  `powershell-toolchain` change `refresh-powershell-dotnet-base` admits it;
  the `hull-core` lint image, which pins the kit's base, then needs a change of
  its own. Record: "Change `migrate-powershell-lint-lts`".
- **Host checks:** the amd64 build of the PowerShell lint image on an x86_64
  host (QEMU cannot run .NET 10); `tools/windows-validate.ps1` on Windows
  PowerShell 5.1 with the Node.js 24.24.0 recipe; the Rocky fixtures natively
  on amd64. The release runs cover the guard, proxy and engine checks.

## `fix-non-dumpable-guard-tests` follow-up

Record: `hull-core` `docs/validation.md`, "Change
`fix-non-dumpable-guard-tests`". The two guard tests that failed the
`hull-ref-19` release run now read the non-dumpable guard's descriptors
through a `podman exec --privileged --user 0` observer.
- Run `bash tests/run-runtime.sh --guard`, the whole mode, on WSL, on the
  native Linux host and in the macOS and Windows Podman machines. The two
  rewritten tests must pass. In the SELinux-enabled macOS machine, check
  that the observer works; if an engine refuses it, a new change decides.
  On 2026-12-19 both rewritten tests passed in an `aarch64` session engine,
  and failed there at `hull-ref-19` (record "Release `hull-ref-20`").
- The six wrappers took `tests/test_guard.py`, `network/README.md` and the
  `network-egress` delta with their adoption of `hull-ref-20` on 2026-12-19.
- Separate changes: a test of the relay's `/proc/<pid>/mem` denial, which no
  test covers.

## `define-update-admission-policy` follow-up

Record: `hull-core` `docs/validation.md`, "Family-wide update check" (the
dry run of 2026-12-18), and the change's own record "Update admission
policy". The decisions hold for the check time, 2026-12-18T15:23Z: each
change runs the check again for its inputs before it moves a pin.
- Done on 2026-12-19: the reference's auxiliary pins, the GitHub Actions on
  their `node24` majors (in the kits through `kit-ref-6`), and both lines out
  of support (the guard compiler and the PowerShell lint image). See
  `status.md`.
- Planned on 2026-12-19, not applied. Each change runs the check again first:
  - Node.js 22, which loses support on 2027-04-30: `hull-core`
    `migrate-hull-runtime-node24`, for the release after `hull-ref-20`;
  - the kit refresh before the kits' next release:
    `refresh-al2023-image-and-mirror`, `refresh-docgen-ubuntu-base`,
    `upgrade-docgen-pypdf`, `upgrade-docgen-ruff`, `upgrade-docgen-uv`,
    `upgrade-openspec-bundle`, `refresh-powershell-dotnet-base`,
    `refresh-python-standalone-build` and `refresh-rocky-systemd-images`.
- On 2026-12-20 the user set the pin-only plans aside. See the decisions in
  "Two-cycle process" below.
- Watches: an
  OpenSpec release on `skills` 1.11.0 or later moves the bundle off the
  vulnerable `tar` 7.

## Agent CLI update of 2026-12-20

One check at 2026-12-20T01:29Z covered the six agent CLIs. Records: "Agent
CLI update (2026-12-20)" in each wrapper's `docs/validation.md`.
- Pinned and merged into `main` on 2026-12-20: Claude Code 2.1.352
  (`hull-amber`), Codex 0.179.0 (`hull-jade`), ACLI 1.3.43-stable
  (`hull-opal`) and Pi 1.10.0 (`hull-quartz`). The superseded
  `upgrade-claude-code`, `upgrade-codex-cli`, `upgrade-acli` and
  `upgrade-pi-coding-agent` plans were removed. The user pushed them on
  2026-12-20, and hosted CI passed in the four wrappers and in `hull-core`.
- Held, each with a younger release under 36 hours whose fixes may touch the
  candidate:
  - OpenCode (`hull-slate`, pin 2.4.4): at or after 2026-12-21T09:22Z,
    recheck 2.6.5 (2.6.0 to 2.6.5 came out in three days; 2.6.4 was the
    candidate). 2.6.6 (2026-12-20T07:28Z) fixes only Desktop and Web. The
    pin tests and runtime assertions read the version from `Containerfile`
    after `define-two-cycle-process`. The pin update removes
    `upgrade-opencode`.
- Antigravity 1.6.1 (`hull-cobalt`) was admitted at the 2026-12-20T11:05Z
  check and merged into local `main` the same day, with the
  `upgrade-antigravity-cli` plan removed. Record: "Antigravity CLI update
  (2026-12-20)" in `hull-cobalt` `docs/validation.md`. Not pushed yet.
- `hull-opal`: the ACLI 1.3.43 help announces that Atlassian will deprecate
  ACLI in favor of the Teamwork Graph CLI (`twg`). A later change evaluates
  the move.
- Host follow-up: rebuild each updated wrapper with `--hull-build` and rerun
  `--hull-setup`; a provider session with a real account.

## Product release v1.2.0 in progress

The user asked on 2026-12-20 for product release `v1.2.0`, chose to wait for
the pending rechecks, and to ship `migrate-hull-runtime-node24` in it. That
change edits only the root `Containerfile` of each product, so `v1.2.0` keeps
`hull-ref-20`. Done locally on 2026-12-20, not pushed: the family update check
(`hull-core` `docs/validation.md`, "Family update check for product release
v1.2.0"), Antigravity 1.6.1, the `hull-core` changelog completion and the
carried reference entries in each wrapper's changelog. Next:
- at or after 2026-12-20T20:40Z, recheck `node:24-bookworm-slim`
  `57701ab7c5e9` and apply `migrate-hull-runtime-node24` in the seven
  products. The `node:22-bookworm-slim` rebuild with DLA 4975-1
  (`c88745c2d38b`) is superseded by it. Its branches are ready and tested in
  the seven repositories. On 2026-12-20 the user approved archiving the change
  after the merge;
- at or after 2026-12-20T23:07:22Z, the proxy base's emergency recheck;
- at or after 2026-12-21T09:22Z, OpenCode 2.6.5; the Rocky sample
  `e24bdae399e3` at 2026-12-21T17:57Z;
- then step 3 of `docs/release-cycles.md` (`VERSION`, changelog sections),
  the candidates, and the user's steps: push, smoke tests on x86_64 and
  aarch64, CI, tags.

## Two-cycle process follow-up

The `hull-core` change `define-two-cycle-process` is merged and archived
locally. Next are the family update check tool and product release
`v1.2.0`. Its push passed hosted CI in the 17 repositories on 2026-12-20.
The next product release's record takes the pending host runs. See the
[release cycles guide](../../../docs/release-cycles.md).

The change also decides the twelve set-aside plans.
- The maintenance update that applies the input removes its superseded plan:
  - `hull-slate` `upgrade-opencode`;
  - `hull-cobalt` `upgrade-antigravity-cli`;
  - `al2023-systemd-toolchain` `refresh-al2023-image-and-mirror`;
  - `docgen-toolchain` `refresh-docgen-ubuntu-base`,
    `upgrade-docgen-pypdf`, `upgrade-docgen-ruff` and `upgrade-docgen-uv`;
  - `openspec-toolchain` `upgrade-openspec-bundle`;
  - `powershell-toolchain` `refresh-powershell-dotnet-base`;
  - `python-toolchain` `refresh-python-standalone-build`;
  - `rocky9-systemd-toolchain` `refresh-rocky-systemd-images`.
- Drop the requirement rewordings in `upgrade-antigravity-cli` and
  `refresh-al2023-image-and-mirror`. Edit the pinned or measured versions
  in place and name the spec lines in the maintenance records.
- Keep `hull-core` `migrate-hull-runtime-node24` planned. It moves to a
  Node.js line named by `shared-runtime-base`.

## `allow-opal-acli-plugin-download` follow-up

- On the Windows host, the operator smoke test passed. Still pending:
  `hull-opal --hull-netlog` showing `acli.atlassian.com:443` allowed, and a
  second session that reuses the plugin cache without a download.
- On WSL and on the native Linux host: the `hull-opal` runner qualification
  and network modes against the new policy identity.
- With separate operator authorization: authenticated Rovo Dev use in provider
  mode.
- Record: `hull-opal` `docs/validation.md`, "Change:
  allow-opal-acli-plugin-download (2026-12-18)".

## `hull-ref-19` follow-up

- `bash tools/release-run.sh hull-ref-19` ran on the native Linux host (the
  Rocky 9 lab host) on 2026-12-18. It failed only in `--guard`, from two tests
  that cannot pass since `d86e0c6`. Record: `hull-core` `docs/validation.md`,
  "Native Linux release run of `hull-ref-19`".
  - `fix-non-dumpable-guard-tests` fixed the two guard tests in `hull-core`;
    its follow-up is above.
  - On that host, prepare the Rocky Linux 9 UBI Init sample in the engine
    and run `test_systemd_runs_in_nested_containers`.
- On WSL, from a clean `hull-core` clone detached at the tag, run
  `bash tools/release-run.sh hull-ref-19`.
- On WSL and on the native Linux host, from `hull-core`, run
  `bash tools/adoption-run.sh ../<wrapper> hull-ref-18 hull-ref-19` for each
  of the six wrappers.
- Rerun `--hull-setup` for every installed wrapper. Until the last one has,
  run `--hull-toolchain add`, `restore` and `remove` only from `hull-core` or
  from an adopted wrapper. On Windows, the first setup stops on the
  old-format store: recreate the machine and restore.
- Records: the follow-up list of "Release `hull-ref-19`" in `hull-core`, and
  each wrapper's adoption record.
- `hull-ref-20` is the next release, so its host runs cover `hull-ref-19`:
  the WSL release run and the adoption runs above resolve to those of
  `hull-ref-20` (`AGENTS.md`, "After closure").

## Session engine performance (not started; start only when the user asks)

- **Task cliff:** at about six parallel systemd targets, the engine API stopped
  answering when it reached its limit of 921 tasks.
- **CPU budget:** the engine gets the sandbox's CPU limit minus 2. In the macOS
  benchmark, the CPU-bound write step doubled at four targets.
- Sources: the Non-Goals of the archived change
  `2026-12-16-use-native-overlay-in-session-engine`, which leaves both budgets
  to separate changes, and `hull-core` `docs/validation.md`, "macOS upgrade
  with hull-core as the canary".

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

## Kit caches host follow-up (parked by the user)

- On a host with a wrapper at `hull-ref-18` or later, on x86_64 and aarch64:
  - register the five language kits' new recipes;
  - run their offline and mirror smoke tests;
  - record the results in each kit's `release-smoke.json`.
- The kits release v1.1.0 after the next Hull product release.
- Record: `hull-core` `docs/validation.md`, section of
  `move-kit-caches-to-hull-cache`.

## Finer image removal rule (candidate change, not started)

- Since the `hull-core` change `always-start-session-engine`, every open
  session has an engine that reads the image store, so `--hull-toolchain
  remove`, and an `add` that drops an image, wait until every session of
  every wrapper is closed. A finer rule would refuse only while an engine has
  containers of the removed image. Sources: that change's proposal (out of
  scope) and design (Risks).

## Small cleanups

- `powershell-toolchain/README.md` is the only kit README that does not list
  `hull-opal` among the wrappers.
- `hull-core` `tests/test_alignment.py` `ADOPTION_PENDING` still holds the
  `hull-amber` OpenSpec entry (`hull-ref-12`) and ten `hull-ref-17` entries.
  Their products have moved on, so the entries no longer apply, and the stale
  check skips them silently.
- `hull-cobalt`: the `gemini-api` profile with a real key is pending in its
  `docs/validation.md`.
