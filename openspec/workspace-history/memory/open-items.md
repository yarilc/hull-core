# Open items

Updated: 2026-12-24

Open follow-ups and backlog. Each item names the record or change it comes
from. When an item closes, record the result there, then remove the item here.
The user reviewed every item on 2026-12-22 and dropped those that serve no
Windows or macOS use or add no information: record "Open items review
(2026-12-22)" in `hull-core` `docs/validation.md`.

## Next reference tag

`hull-ref-23` follows `align-wrapper-specs`, which the user decided on 2026-12-23
("Change `check-wrapper-spec-alignment`"). The sequence (design D9):
1. `check-wrapper-spec-alignment` merged and was archived on 2026-12-23;
   `python3 -I tools/parity.py check specs` recorded each wrapper's baseline
   against `hull-ref-22`.
2. `align-wrapper-specs` is merged locally in `hull-core` and the six wrappers
   on 2026-12-23: each wrapper is aligned with the reference's `main` (the
   candidate for `hull-ref-23`), its exception file is written, and the
   missing capabilities and requirements are added. Its fixes after
   verification merged locally in all seven repositories on 2026-12-24; its
   warning fixes of 2026-12-24 add the image home/toolset and ownership-label
   requirements, remove the default-editor requirement, narrow the wrapper
   entrypoints and remove the remaining restatements. The change was archived
   on 2026-12-24, and the user pushed the seven `main` branches the same day;
   hosted CI passed.
   [Change record](../../../docs/validation.md#change-align-wrapper-specs-2026-12-23).
   [Fixes after verification](../../../docs/validation.md#fixes-after-verification-2026-12-24).
   [Warning fixes after verification](../../../docs/validation.md#warning-fixes-after-verification-2026-12-24).
   [Archive](../../../docs/validation.md#archive-2026-12-24).
   The gate of design D8 runs again on the commit to tag. `check specs` stays
   red against `hull-ref-22` until each wrapper adopts `hull-ref-23`; its
   `--apply` writes the manifest. No defect found by the wrapper groups
   remains open except `hull-jade`'s missing `nano`, recorded under Candidate
   changes; the `tools/legacy-names.py` old-option citation fix is in that
   record.
3. `share-runtime-cases` is merged into `hull-core` `main` with
   `--no-ff` on 2026-12-24 (`fd55357`, `bca29e5`, memory commit). Its
   verification fixes merged as `8db9a08`, and it was archived the same day
   (`3495eca`, merged as `19f6377`). The user pushed `hull-core` `main` at
   `19f6377` the same day, and hosted CI passed. After each wrapper's
   `hull-ref-23`
   adoption merges, a `hull-core` commit moves that wrapper's Alpine sample
   locations in `tools/update-inputs.json` from `tests/test_runtime.py` to
   `tests/engine_runtime_cases.py` and adds its copies of the two systemd
   recipe locations (`hull-opal` adds both kinds), so
   `python3 -I tools/update-check.py inventory` passes again.
   [Change record](../../../docs/validation.md#change-share-runtime-cases-2026-12-24).
   [Verification fixes](../../../docs/validation.md#verification-fixes-2026-12-24).
   [Change archive](../../../docs/validation.md#change-archive-2026-12-24).
   [Hosted CI](../../../docs/validation.md#hosted-ci-after-the-archive-push-2026-12-24).
4. `hull-ref-23` carries `check-wrapper-spec-alignment`,
   `share-runtime-cases`, `align-nested-task-limit` and
   `drop-unguarded-vsock-control`.
5. Each wrapper's adoption writes its `openspec/reference-requirements.json`
   manifest, and `tests/test_alignment.py` turns the spec check on green in
   wrapper CI.

## Host runs of the next product release

They resolve every pending host follow-up from `hull-ref-19` to the new
reference ("Open items review (2026-12-22)"). Record them in the new release
record.
- `tools/release-run.sh <new reference>` on WSL and on the macOS Podman
  Machine, all modes in full. Follow the [host run procedure](../../../docs/propagation.md#releases).
  They cover the whole `--guard` mode
  (`fix-non-dumpable-guard-tests`, `add-relay-memory-denial-test`,
  `drop-unguarded-vsock-control`), the mirror
  CONNECT gate and mirror runtime case (`add-acl-tunnel-grants`) and the
  engine cases (`always-start-session-engine`,
  `tune-session-engine-capacity`,
  [`align-nested-task-limit`](../../../docs/validation.md#change-align-nested-task-limit-2026-12-23)).
  - On the macOS Podman Machine (SELinux), check that the guard tests'
    privileged observer works. If an engine refuses it, a new change decides.
  - `test_existing_late_sockets_and_aliases_across_bind_roots` must pass in
    `--guard`; on the macOS Podman Machine it is its first run under SELinux
    past the control.
  - Follow the procedure's image pull step on each host and record the
    images it pulled ("Mac host run procedure fixes (2026-12-22)", "Host
    run follow-ups review (2026-12-23)").
  - [Host and harness validation](../../../docs/validation.md#change-host-runs-on-wsl-and-macos-2026-12-22).
- `tools/adoption-run.sh` for each wrapper from `hull-ref-15` to the new
  reference, on WSL or the macOS Podman Machine. It covers the
  `hull-ref-21` adoptions' unavailable cases:
  `SessionEngineTests`, the full `--setup-runtime`, `--qualification` and
  `--network`, and the `RuntimeTests` cases that need three containers. They cover the `hull-opal` qualification and network modes
  against its current Rovo Dev policy and the `hull-cobalt` cases of
  "Antigravity CLI update (2026-12-20)".
- Windows: `tools/windows-validate.ps1` on Windows PowerShell 5.1 from `main`
  (the Node.js 24.24.0 recipe and the renamed `tests/windows/shim_tests.ps1`
  labels). For `hull-quartz`, refresh a managed Windows installation to confirm
  warning-free provider startup (`hull-quartz` `docs/validation.md`, "Change:
  `fix-quartz-fd-warning` (2026-12-24)").
- Mac: the Apple Silicon checklist, and the candidate self-check and
  published-release verifier for the seven products (`verify-archives-on-macos`).
- Engine sessions on Windows and on the Mac (`always-start-session-engine`),
  in one pass per host with the installed release: a default session and
  one with `<P>_ENGINE=0` (`$env:<P>_ENGINE='0'` on Windows), each timed,
  unrestricted and offline, next to the S2 results. On the Mac, also add
  the first image toolchain from another shell during a session and run it
  there without a restart. Record: "Host run follow-ups review
  (2026-12-23)".

## Candidate changes

- **ACLI deprecation** (`hull-opal`): the ACLI 1.3.43 help announces that
  Atlassian will deprecate ACLI in favor of the Teamwork Graph CLI (`twg`). A
  later change evaluates the move.
- **`hull-jade` image editor** (`hull-jade`): its `Containerfile` does not
  install `nano`, so `runtime-image` "A terminal editor is available in the
  runtime image" is declared `omitted` in
  `openspec/reference-exceptions.json` (digest
  `7e215bdaae5e7594dfbc9ae00933a8acca73048ea682644ccc024dd526233dca`). A
  maintenance change adds `nano` to the image recipe and removes the
  exception. Record:
  [Warning fixes after verification](../../../docs/validation.md#warning-fixes-after-verification-2026-12-24).
- **Shared `RuntimeTests` cases** (`hull-core`): the 74 `RuntimeTests` case
  names across the seven repositories are classified in
  [the runtime case map](../../../docs/launcher-test-map.md#runtime-cases)
  (28 `shared`, 29 `shared (profile)`, 8 `image`, 9 `agent`). A later change
  judges and moves the shared cases before the next product release; no case
  moves in `share-runtime-cases`. Record:
  [Change `share-runtime-cases`](../../../docs/validation.md#change-share-runtime-cases-2026-12-24).
- **`hull-quartz` `netlog` cleanup test** (`hull-quartz`):
  `test_cli_credentials_and_optional_controls_both_state_modes` fails at its
  final `self.assertFalse(list(self.runtime.iterdir()))` check because the
  launcher retains provider traffic logs in `<runtime>/netlog/`. Update the
  pre-existing expectation and rerun the case on a host that permits the full
  `--network` mode. Record: `hull-quartz` `docs/validation.md`, "Change:
  `fix-quartz-fd-warning` (2026-12-24)".
