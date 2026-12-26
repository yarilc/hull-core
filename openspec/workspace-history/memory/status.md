# Status

Updated: 2026-12-26

- **`kit-ref-8` and `bbrelay-toolchain`:** the user pushed `hull-core` `main`
  and annotated tag `kit-ref-8` (hosted CI passed), and on 2026-12-26 pushed
  all 18 family `main` branches; hosted CI passed (`success`) at every
  published commit (18/18). Independent `bbrelay` `v0.1.0` was published on
  GitHub at `2026-12-26T18:24:20Z` (`yarilc/bbrelay`). `bbrelay-toolchain`
  completed, verified, archived and merged `add-bbrelay-toolchain` locally;
  `admit-bbrelay-toolchain` was verified (`PASS`), merged `--no-ff` across
  all 18 family repositories (the ten existing kits adopted `kit-ref-8`, and
  all 18 repositories and the workspace root synced the 11-kit family block),
  and archived in `hull-core`, syncing `family-alignment`,
  `family-workspace`, `upstream-update-admission` and
  `upstream-update-check`. The merged local branches were deleted at the
  user's request. Apple Silicon macOS (`aarch64`) installation, live 5-role
  `bbrelay` smoke, and offline `tests/smoke-bbrelay.sh` passed
  (`bbrelay-toolchain/docs/validation.md`). Records: `hull-core`
  `docs/validation.md`, "Change: `admit-bbrelay-toolchain` (2026-12-26)", and
  `bbrelay-toolchain` `docs/validation.md`.

- **Two-cycle process:** `define-two-cycle-process` is merged and archived
  locally; its spec is `release-cycles`.
  The user pushed the 17 `main` branches on 2026-12-20, and hosted CI
  passed at every published commit. Family parity is aligned.
  [Validation record](../../../docs/validation.md#change-define-two-cycle-process-2026-12-20).
- **Update check tool:** `add-update-check-tool` was merged into `hull-core`
  `main` on 2026-12-22, archived and pushed at `361c266`; hosted CI passed
  (run `51013116450`). Its spec is `upstream-update-check`:
  `tools/update-check.py` and the inventory `tools/update-inputs.json` (now
  42 inputs of the 18 repositories).
  [Validation record](../../../docs/validation.md#change-add-update-check-tool-2026-12-22).
- **Reference release:** `hull-ref-23` (annotated tag on the merge `b9ec8a27`,
  2026-12-24) carries `check-wrapper-spec-alignment`, `align-wrapper-specs`,
  `share-runtime-cases`, `polish-align-wrapper-specs-followups`,
  `share-common-runtime-tests`, `align-nested-task-limit` and
  `drop-unguarded-vsock-control`. All six wrappers adopted `hull-ref-23` on
  2026-12-24 (`hull-amber` record `11c9f47` / merge `bbff350`, `hull-cobalt`
  record `71a72ea` / merge `4afcc60`, `hull-jade` record `e09eb11` / merge
  `e7f8f43`, `hull-opal` record `fe05001` / merge `4e7331a`, `hull-quartz`
  record `70d9008` / merge `81eac11`, `hull-slate` record `94f25c5` / merge
  `11dc4b5`), the pin inventory (`tools/update-inputs.json`) was updated with
  zero gaps and zero differing copies (`tools/update-check.py inventory`), and
  family parity was synchronized across all seven products with
  `tools/parity.py check` reporting `table`, `block`, `section`, `specs` and
  `claude` all aligned. The user pushed the annotated tag `hull-ref-23`
  (`f70a698f`, peeling to `b9ec8a27`) and the seven `main` branches on
  2026-12-25; hosted CI passed (12/12 steps) at every published commit
  (`hull-core` `f9a91f4` run `51700089471`, `hull-amber` `8395fca` run
  `51700068053`, `hull-cobalt` `cd4742e` run `51700077934`, `hull-jade`
  `d4fddfd` run `51700101746`, `hull-opal` `23309dc` run `51700112807`,
  `hull-quartz` `03e4849` run `51700123720`, `hull-slate` `550b3a5` run
  `51700134406`), and the merged local branches were deleted. Record:
  `hull-core` `docs/validation.md`, "Tag `hull-ref-23` (2026-12-24)" /
  "Adoption push (2026-12-25)", and each wrapper's "Adoption of `hull-ref-23`:
  2026-12-24".
  Before it, `hull-ref-22` (annotated tag on the merge `439f740`,
  2026-12-22) carries the shared test changes of `host-runs-on-wsl-and-macos`.
  The user pushed it on 2026-12-23. All six wrappers adopted it on
  2026-12-23, with the family parity sync; the user pushed the seven `main`
  branches the same day, and hosted CI passed at each published commit
  ("Adoption push"). Record: "Change `host-runs-on-wsl-and-macos`
  (2026-12-22)", "Tag `hull-ref-22`", and each wrapper's "Adoption of
  `hull-ref-22`". Before it, `hull-ref-21` (annotated tag on the merge
  `ac7cbfe`, 2026-12-22) was pushed by the user the same day. It carries
  tunnel grants, the engine in every session, the engine capacity tuning and
  the other changes merged after `hull-ref-20`. Record: `hull-core`
  `docs/validation.md`, "Release `hull-ref-21` (2026-12-22)". `hull-ref-20`
  (`1c28598`, 2026-12-19) is published; its record is "Release
  `hull-ref-20`".
- **Wrappers:** all six adopted `hull-ref-23` on 2026-12-24 ("Adoption of
  `hull-ref-23`: 2026-12-24"), migrating `tests/test_runtime.py` to import both
  `SessionEngineTests` and `CommonRuntimeTests`, transcribing
  `align-nested-task-limit` into `session-container-engine`, writing
  `openspec/reference-requirements.json` with `tests/test_alignment.py` spec
  checks green, rendering the updated `docs/security.md` and
  `docs/toolchains.md`, and synchronizing family parity; the user pushed the
  seven `main` branches on 2026-12-25, hosted CI passed at each published
  commit (`hull-core` `docs/validation.md`, "Tag `hull-ref-23`", "Adoption push
  (2026-12-25)"), and the merged local branches were deleted. Before it, all
  six adopted `hull-ref-22` on 2026-12-23
  ("Adoption of `hull-ref-22`"). The user pushed their `main` the same day,
  and hosted CI passed at each published commit: `hull-core` `docs/validation.md`,
  "Tag `hull-ref-22`", "Adoption push".
  Before, all six adopted `hull-ref-21` on 2026-12-22, with the family
  parity sync. Each record is "Adoption of `hull-ref-21`" in the wrapper's
  `docs/validation.md`. The user pushed the tag, `hull-core` `main`
  (`7c2867b`) and the six wrappers' `main` the same day, and hosted CI passed
  at each published commit: "Release `hull-ref-21` (2026-12-22)", "Push".
  Before, all six adopted `hull-ref-20` on 2026-12-19, and their `main` was
  pushed the same day ("Adoption of `hull-ref-20`"). The `hull-opal` (`9753efc`, run `50938926093`) and
  `hull-quartz` (`3e094c3`, run `50938937982`) runtime test fixes were pushed
  on 2026-12-22 and passed hosted CI.
  [Adoption defect validation](../../../docs/validation.md#change-fix-hull-ref-20-adoption-defects-2026-12-22).
  On 2026-12-18 `hull-opal` moved to the Rovo Dev policy `rovodev-2026-12-18-v4`.
  Record: "Change: allow-opal-acli-plugin-download (2026-12-18)" in its
  `docs/validation.md`. On 2026-12-20 four wrappers moved their agent CLI pins
  (Claude Code 2.1.352, Codex 0.179.0, ACLI 1.3.43-stable, Pi 1.10.0); record
  "Agent CLI update (2026-12-20)" in each wrapper's `docs/validation.md`.
  Their push passed hosted CI the same day. Antigravity 1.6.1 followed in
  `hull-cobalt`. `hull-slate` moved to OpenCode 2.6.5 on 2026-12-21, after
  `v1.2.0`. The operator tested every pushed version of the six wrappers
  with real accounts on the Mac and on Windows: `hull-core`
  `docs/validation.md`, "Real-account checks (2026-12-23)".
- **Host runs on WSL and macOS:** `host-runs-on-wsl-and-macos` was merged
  locally into `hull-core` and the six wrappers on 2026-12-22, then archived.
  The Mac procedure fixes from its verification followed in `hull-core`,
  `hull-quartz` and `hull-slate`. Its shared test changes are tagged
  `hull-ref-22`. The user pushed the seven `main` branches and the tag on
  2026-12-23, and hosted CI passed at each published commit.
  [Change record](../../../docs/validation.md#change-host-runs-on-wsl-and-macos-2026-12-22),
  [procedure fixes](../../../docs/validation.md#mac-host-run-procedure-fixes-2026-12-22).
- **Nested task limit:** `align-nested-task-limit` was merged into
  `hull-core` `main` on 2026-12-23, then archived, syncing
  `session-container-engine`. The user pushed `main` at `6db618d` the same
  day, and hosted CI passed (run `51219143263`). It awaits the next
  `hull-ref-*`.
  [Change record](../../../docs/validation.md#change-align-nested-task-limit-2026-12-23).
- **Stale engine wording:** the maintenance update that says every session
  starts the engine unless `<P>_ENGINE=0` was merged locally into the seven
  `main` branches on 2026-12-23. It also fixed nine wrapper spec scenarios
  that the `hull-ref-21` adoptions had not transcribed. The user pushed the
  seven `main` branches the same day, and hosted CI passed at each published
  merge; the merged branches were deleted. No tag is needed.
  [Record](../../../docs/validation.md#stale-engine-wording-2026-12-23).
- **Host run records:** the real-account checks, the `hull-cobalt`
  `gemini-api` and `hull-opal` netlog records, the Windows Podman Machine
  `--guard` run and the WSL image pull step of the release procedure were
  merged locally on 2026-12-23. The user pushed the seven `main` branches
  the same day, and hosted CI passed at each published commit; the merged
  branches were deleted. No tag is needed.
  [Record](../../../docs/validation.md#host-run-follow-ups-review-2026-12-23).
- **Spec alignment check:** `check-wrapper-spec-alignment` was merged into
  `hull-core` `main` on 2026-12-23, with its verification and test follow-ups
  (`check-wrapper-spec-alignment-fixes`, `check-wrapper-spec-alignment-tests`),
  and archived the same day, syncing `wrapper-spec-alignment` (new),
  `family-alignment` and `reference-propagation`. Its merges were first
  published with the `align-wrapper-specs` push of 2026-12-24, whose hosted CI
  passed. No tag is created;
  `hull-ref-23` waits for `align-wrapper-specs`, as the user decided on
  2026-12-23, then carries this change with `share-runtime-cases`,
  `align-nested-task-limit` and `drop-unguarded-vsock-control` to the six
  wrappers.
  [Change record](../../../docs/validation.md#change-check-wrapper-spec-alignment-2026-12-23).
- **Spec alignment:** `align-wrapper-specs` was merged locally into
  `hull-core` `main` and the six wrappers' `main` on 2026-12-23, and its
  verification fixes were merged into the same seven `main` branches on
  2026-12-24. It makes the reference product texts agent-neutral, adds
  eighteen shared requirements, sets the four product Purposes directly, and
  aligns each wrapper by creating its missing capabilities and writing its
  `openspec/reference-exceptions.json`. The fixes remove restatements from the
  wrappers' own capabilities, add the interrupted-creation and identity rules,
  state each wrapper's image entrypoint and home, and record the wrapper
  records. Its warning fixes of 2026-12-24 were merged into the same seven
  `main` branches: they add the image home/toolset and ownership-label
  requirements, remove the default-editor requirement, narrow the wrapper
  entrypoint requirements, remove the remaining restatements, and declare
  `hull-jade`'s missing `nano` omitted with an open item. All six final
  dry-run plans contain only the two `range` items of
  `align-nested-task-limit`; `check specs` stays red against `hull-ref-22`
  until each wrapper adopts `hull-ref-23`. The change was archived on
  2026-12-24, with its deltas already synced. The user pushed the seven
  `main` branches the same day (`hull-core` at `92c4a77`), and hosted CI
  passed at each published commit; the merged branches were deleted. No tag
  is created; the tag gate of `docs/propagation.md` runs again on the commit
  to tag.
  [Change record](../../../docs/validation.md#change-align-wrapper-specs-2026-12-23).
  [Fixes after verification](../../../docs/validation.md#fixes-after-verification-2026-12-24).
  [Warning fixes after verification](../../../docs/validation.md#warning-fixes-after-verification-2026-12-24).
  [Archive](../../../docs/validation.md#archive-2026-12-24).
  [Hosted CI](../../../docs/validation.md#hosted-ci-after-the-push-2026-12-24).
- **Shared engine cases:** `share-runtime-cases` was merged locally into
  `hull-core` `main` with `--no-ff` on 2026-12-24 (`fd55357`, `bca29e5`,
  memory commit). Its verification fixes merged as `8db9a08`, and it was
  archived the same day (`3495eca`, merged as `19f6377`); it awaits
  `hull-ref-23`. The user pushed `hull-core` `main` at `19f6377` the same day,
  and hosted CI passed (run `51604904528`); the merged local branches were
  deleted. It shares `SessionEngineTests` in `tests/engine_runtime_cases.py`,
  adds the checkout check and migration lines, moves the `hull-core` sample
  pins and maps the 74 `RuntimeTests` cases. No wrapper is edited.
  `SessionEngineTests` host runs and the reference inventory commits after each
  `hull-ref-23` adoption remain in `open-items.md`.
  [Change record](../../../docs/validation.md#change-share-runtime-cases-2026-12-24).
  [Change archive](../../../docs/validation.md#change-archive-2026-12-24).
  [Hosted CI](../../../docs/validation.md#hosted-ci-after-the-archive-push-2026-12-24).
- **`hull-cobalt` GREASE ECH:** `disable-grease-ech-in-restricted-sessions`
  was merged locally into `hull-cobalt` `main` with `--no-ff` on 2026-12-25
  (`56e08c7`), verified with `openspec-verify-change`, synced
  (`agent-authentication` "Restricted sessions disable Go GREASE ECH", 4
  scenarios), archived (`a5dd712`, merged with `--no-ff` as `1f01fba`), and
  pushed by the user at `1f01fba` the same day. `agent/launcher.sh` sets
  `AGENT_RESTRICTED_ENV=(GODEBUG=tlsechgrease=0)` so `agy` 1.6.1 (compiled
  with Go 1.28 RC) does not send TLS 1.3 GREASE ECH (`0xfe0d`) rejected by
  the trusted proxy with `tls-ech`, while `unrestricted` stays untouched and
  proxy ECH enforcement is unchanged (no runtime image rebuild needed, only
  protected-installation refresh and requalification). The operator confirmed
  a live `google-account` provider session with `agy` 1.6.1 without passing
  `GODEBUG` manually, hosted CI passed on `1f01fba` (run `51718326717`,
  12/12 steps on attempt 1), and the merged local branch was deleted.
  Deferred `--network`, `--qualification` runtime, `--setup-runtime` and
  default/engine host runner modes remain pending.
  Record: `hull-cobalt` `docs/validation.md`, "Change:
  `disable-grease-ech-in-restricted-sessions` (2026-12-25)".
- **`hull-quartz` fd warning:** `fix-quartz-fd-warning` was merged locally
  into `hull-quartz` `main` with `--no-ff` on 2026-12-24 (`baf1728`, from
  `085eef3`). The runtime image installs Debian `fd-find` and exposes
  `/usr/bin/fdfind` as `/usr/local/bin/fd`, so restricted Pi sessions no
  longer warn that `fd` is missing. It was archived on `main` the same day
  (`076c413`), syncing "Pi finds fd in the image" into `container-session`. The
  user pushed `hull-quartz` `main` at `076c413` the same day, and hosted CI
  passed (run `51604936486`); the merged local branch was deleted. Its
  validation records a pre-existing
  `test_cli_credentials_and_optional_controls_both_state_modes` cleanup
  assertion failure for retained `netlog` (tracked in `open-items.md`) and
  unavailable `SessionEngineTests` (`newuidmap`); the next host runs cover
  `SessionEngineTests`, the full `--network` mode and a managed Windows
  refresh.
  Record: `hull-quartz` `docs/validation.md`, "Change: `fix-quartz-fd-warning`
  (2026-12-24)".
- **`hull-jade` image editor:** `add-jade-nano-editor` was verified with
  `openspec-verify-change`, synced (`runtime-image` "A terminal editor is
  available in the runtime image"), archived (`b5a5905`) and merged locally
  into `hull-jade` `main` with `--no-ff` (`9124c58`, from `a8932c7`) on
  2026-12-24. `Containerfile` installs Debian `nano` and appends
  `unset historylog` to `/etc/nanorc`; the `omitted` exception is removed
  from `openspec/reference-exceptions.json`; `tests/test_image_pins.py` adds
  the `TOOLSET` and `nanorc` checks with mutations; and `tests/test_runtime.py`
  checks `nano`, `EDITOR`/`VISUAL`, `/etc/nanorc` and the mapped UID.
  `tools/propagate.py ../hull-jade hull-ref-22 HEAD` returns to only the two
  `range` items of `align-nested-task-limit`. Published with `hull-jade` `main`
  (`d4fddfd`, CI run `51700101746` passed on 2026-12-25) and the merged branch
  `add-jade-nano-editor` was deleted; the next host runs cover
  `SessionEngineTests`, 3-container runtime cases and the bare `bwrap` check.
  Record: `hull-jade` `docs/validation.md`, "Change: `add-jade-nano-editor`
  (2026-12-24)".
- **Wrapper netlog cleanup checks:** `fix-wrapper-netlog-runtime-cleanup`
  (`skip_specs: true`) was verified with `openspec-verify-change`, archived
  (`b8108f7`) and merged locally with `--no-ff` on 2026-12-24 into `hull-core`
  (`3d1bcf2`), `hull-amber` (`a10c33b`), `hull-cobalt` (`d7e80ab`),
  `hull-jade` (`27292a0`), `hull-quartz` (`29ef2c3`) and `hull-slate`
  (`229fe14`); `hull-opal` stayed untouched on `main` (`d11c68e`). Each of the
  five wrappers' `tests/test_network_runtime.py` now defines `hull-core`'s
  `sessions()` helper (ignoring `netlog/`) and uses it across all 11 cleanup
  sites. No tag is needed. Published with the `hull-ref-23` push on 2026-12-25
  (hosted CI passed across all seven products) and the six merged branches were
  deleted; the eight affected provider cases rerun during the next product
  release's `tools/adoption-run.sh` host runs.
  [Change record](../../../docs/validation.md#change-fix-wrapper-netlog-runtime-cleanup-2026-12-24).
- **`align-wrapper-specs` follow-ups:** `polish-align-wrapper-specs-followups`
  (`skip_specs: true`) was verified with `openspec-verify-change`, archived
  (`28dc2c9`) and merged locally with `--no-ff` on 2026-12-24 into `hull-core`
  (`c4ed373`), `hull-cobalt` (`ae3ae82`), `hull-jade` (`857e4a2`) and
  `hull-slate` (`d52a0f6`); `hull-amber`, `hull-opal` and `hull-quartz` stayed
  untouched. `hull-core` corrects `docs/templates/security.md.tmpl` (and
  re-renders `docs/security.md` with a `CHANGELOG.md` entry and a 7-checkout
  verification test in `tests/test_render_docs.py`), adds `FAKE_NAME_LABELS`
  and `test_container_under_a_pre_rename_prefix_is_left_untouched` in
  `tests/fake_podman.py` / `tests/test_launcher.py` (with `docs/launcher-contract.md`
  updated), renames the `container-session` YOLO titles in `hull-cobalt`
  ("Antigravity YOLO flag") and `hull-jade` ("Codex YOLO flag"), and removes
  stale service-socket and delegation wording in `hull-slate`
  `container-session`. Every wrapper will render the fixed `docs/security.md`
  when adopting `hull-ref-23`. Published with the `hull-ref-23` push on
  2026-12-25 (hosted CI passed across all seven products) and the four merged
  branches were deleted.
  [Change record](../../../docs/validation.md#change-polish-align-wrapper-specs-followups-2026-12-24).
- **Shared common runtime cases:** `share-common-runtime-tests` was verified
  with `openspec-verify-change`, synced (`reference-propagation`: two ADDED
  and three MODIFIED requirements), archived (`fe0c26d`) and merged locally
  into `hull-core` `main` with `--no-ff` (`9c529fb`) on 2026-12-24. It shares
  25 profile-parameterized `CommonRuntimeTests` cases in
  `tests/common_runtime_cases.py`, leaves 3 image cases in `hull-core`'s
  `tests/test_runtime.py`, generalizes the `tests/test_alignment.py` checkout
  check and `tools/propagate.py` migration line with agreement tests, adds the
  `common-runtime-cases` test area, documents "First adoption with the shared
  runtime cases" in `docs/propagation.md` and updates the 74-row runtime case
  map in `docs/launcher-test-map.md`. No wrapper is edited; all six wrappers
  adopt both `SessionEngineTests` and `CommonRuntimeTests` with `hull-ref-23`.
  Published with the `hull-ref-23` push on 2026-12-25 (`hull-core` `f9a91f4`,
  CI run `51700089471` passed) and the merged branch was deleted; host runs of
  the unavailable 3-container/Unix-socket cases remain pending.
  [Change record](../../../docs/validation.md#change-share-common-runtime-tests-2026-12-24).
- **Guard control:** `drop-unguarded-vsock-control` was merged into
  `hull-core` `main` on 2026-12-23 and archived, syncing `release-cycles`.
  The user pushed `main` at `fcc5f79` the same day, and hosted CI passed
  (run `51359453134`); the merged branch was deleted. It awaits the next
  `hull-ref-*`, which carries `tests/test_guard.py` to the six wrappers.
  [Change record](../../../docs/validation.md#change-drop-unguarded-vsock-control-2026-12-23).
- **`hull-opal` nested systemd guide:** the maintenance update that removes
  the "ARM64 nested systemd check" section from `hull-opal` `docs/setup.md`,
  which ran a test the wrapper does not define, was merged into
  `hull-opal` `main` at `38e475a` on 2026-12-23. The user pushed it the same
  day with `hull-core` `main` at `3478408`, and hosted CI passed (runs
  `51364178603` and `51364148779`); the merged branch was deleted. Its CI
  record `49db041` was pushed on 2026-12-23 and is contained in the published
  `main` (`d11c68e`). No tag is needed.
  Record: "Nested systemd guide (2026-12-23)" in `hull-opal`.
- **Product release:** the seven Hull products are at version 1.2.0, published
  on 2026-12-21 on `hull-ref-20`, with the runtime base on Node.js 24.24.0
  (`node:24-bookworm-slim`). The published assets are verified, with their
  attestation signatures, and `--hull-setup` passed on the Mac and on Windows
  with WSL. The user deferred the other host runs (see `open-items.md`).
  Record: `hull-core` `docs/validation.md`, "Product release v1.2.0
  (2026-12-21)".
- **After `v1.2.0`:** the pushed `main` of `hull-slate` (`76e99357dcb6`) and
  of `hull-core` (`4c38055`, `c173a516d0af` run `50848545994`,
  `57322312d942` run `50851909969` moving `tools/powershell.Containerfile`
  to `77715ec065db`, `0ca44b190edc` run `50903494739`, `588115714ad4` run
  `50906907255`, and `16d4846f300c` run `50913783237`) passed hosted CI on
  2026-12-21. `hull-core` `main` then took `develop` (`add-acl-tunnel-grants`,
  the privacy placeholder fix and `always-start-session-engine`) and
  `separate-acl-and-tunnel-grant-limits`, pushed at `eb49313` (run
  `50926413015`), followed by the record update at `1eb7b33` (run
  `50931802655`), `fix-hull-ref-20-adoption-defects` at `501c5d2` (run
  `50938903551`), the open-items cleanup at `fabf8ca` (run `50940869457`),
  `clean-alignment-pending-and-privacy-clone` at `370a822` (run `50945911155`
  failed at `Host unit tests`; job logs require authentication),
  `add-update-check-tool` at `361c266` (run `51013116450` passed `verify` in
  full on attempt 1 with `tests/test_alignment.py` and `tests/test_privacy.py`
  unchanged), `verify-archives-on-macos` and `add-relay-memory-denial-test`
  at `d594ba7` (run `51076686265`) and `tune-session-engine-capacity` at
  `ee0a304` (run `51095611095`). Earlier record pushes also passed hosted CI:
  `openspec-toolchain` `1f1ab4d` (run `50931873048`), `hull-opal` `168b5c2`
  (run `50940891859`) and `hull-quartz` `f221f0b` (run `50940902951`).
  Records: `hull-core` `docs/validation.md`, "Push of `main` at `eb49313`
  (2026-12-21)", "Change `fix-hull-ref-20-adoption-defects` (2026-12-22)",
  "Change `clean-alignment-pending-and-privacy-clone` (2026-12-22)",
  "Change `add-update-check-tool` (2026-12-22)", "Change
  `verify-archives-on-macos` (2026-12-22)", "Change
  `add-relay-memory-denial-test` (2026-12-22)" and "Change
  `tune-session-engine-capacity` (2026-12-22)". The open items review and
  `kit-ref-7` were pushed at `aa4dc72` (run `51156722551` passed). Record
  "Open items review (2026-12-22)". The `hull-ref-21` release and adoptions
  followed, pushed at `7c2867b` (run `51173149808` passed).
- **Toolchain kits:** all ten kits are published at `v1.1.0` on 2026-12-21,
  pinning `kit-ref-6` (`cff7736`, Node.js 24 GitHub Actions), with all
  required offline and optional mirror smoke tests confirmed on `x86_64`
  (Windows 11 with WSL) and `aarch64` (Apple Silicon macOS) under Hull
  `v1.2.0`. The published assets are verified, with their attestation
  signatures (`tools/verify-published-release.py --kit v1.1.0`). Records:
  `hull-core` `docs/validation.md`, "Kit release v1.1.0 (2026-12-21)", "Kit
  update check (2026-12-21)", "Kit reference `kit-ref-6`", each kit's
  `docs/validation.md`, and
  [Change `fix-wrapper-image-pin-tests`](../../../docs/validation.md#change-fix-wrapper-image-pin-tests-2026-12-19).
  On 2026-12-22 the ten kits adopted `kit-ref-7` (`acf00e1`, the privacy
  placeholder fix). The user pushed the tag and the ten `main` branches, and
  hosted CI passed at each published commit. No kit release ships it yet.
  Record: "Kit reference `kit-ref-7` (2026-12-22)".
- **Published refs and CI:** GitHub's `kit-ref-7`, `hull-ref-20`, `kit-ref-6`,
  `hull-ref-19` and `hull-ref-18` match their local tags, and so does
  `hull-ref-21` (`cfa98a2`, peeling to `ac7cbfe`), `hull-ref-22` (`d77f13a`,
  peeling to `439f740`) and `hull-ref-23` (`f70a698`, peeling to `b9ec8a2`).
  Every repository publishes only `main`; the merged local branches were
  deleted on 2026-12-25 after hosted CI passed at each published commit. GitHub's
  `hull-ref-12^{}` still peels to `48fa126e…`. CI passed at the ten kits'
  published commits. The adoption pushes of 2026-12-19 failed at "Host unit
  tests" in five wrappers. On 2026-12-20 the push of the
  `fix-wrapper-image-pin-tests` change passed CI in `hull-core` and all six
  wrappers. The earlier reference, adoption, shared memory, update policy,
  privacy and Opal plugin CI results are recorded. Record: [Change `fix-wrapper-image-pin-tests`](../../../docs/validation.md#change-fix-wrapper-image-pin-tests-2026-12-19).
- **Public GitHub evidence in a session:** the user pushes and reports the CI
  result; confirm it on the exact commit before you record it.
  `git ls-remote https://github.com/<owner>/<repo>.git`
  reads public refs over HTTPS. The public GitHub Actions API endpoint
  `repos/<owner>/<repo>/actions/workflows/ci.yml/runs?head_sha=<full-commit>`
  reads the result for a commit. Its `actions/runs/<id>/jobs` endpoint lists
  step outcomes. Job log downloads require authentication. The anonymous API
  allows 60 requests an hour; past it, `https://github.com/<owner>/<repo>/commit/<full-commit>/status-details`
  links the commit's run, and the run page shows its result. Record:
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
  - WSL and the macOS Podman Machine for release runs. Each adoption runs
    on either host. [Host and harness validation](../../../docs/validation.md#change-host-runs-on-wsl-and-macos-2026-12-22).
  - a native Linux host and a Rocky Linux 9 lab host with Python 3.9, which
    serve no priority use case.
