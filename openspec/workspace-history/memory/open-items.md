# Open items

Updated: 2026-12-26

Open follow-ups and backlog. Each item names the record or change it comes
from. When an item closes, record the result there, then remove the item here.
The user reviewed every item on 2026-12-22 and dropped those that serve no
Windows or macOS use or add no information: record "Open items review
(2026-12-22)" in `hull-core` `docs/validation.md`.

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
  `--network`, and the `RuntimeTests` cases that need three containers. They
  cover the `hull-opal` qualification and network modes against its current
  Rovo Dev policy, the `hull-cobalt` cases of "Antigravity CLI update
  (2026-12-20)", and the eight updated provider cleanup cases of
  [Change `fix-wrapper-netlog-runtime-cleanup`](../../../docs/validation.md#change-fix-wrapper-netlog-runtime-cleanup-2026-12-24)
  across `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and
  `hull-slate`.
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
  there without a restart. For `hull-jade`, open a session after rebuilding
  and run `git commit` without `-m` in a disposable repository to confirm
  `nano` opens with no history-directory warning (`hull-jade`
  `docs/validation.md`, "Change: `add-jade-nano-editor` (2026-12-24)").
  Record: "Host run follow-ups review (2026-12-23)".

## bbrelay and its kit

- **Public baselines added locally under `kit-ref-8`, awaiting push.**
  `bbrelay` is an independent repository next to the family, packaged by the
  kit `bbrelay-toolchain`. Its change `add-bbrelay` is archived and merged
  locally on `main`, and not pushed. On 2026-12-26 `hull-core` added the
  public baseline commits of `bbrelay`
  (`daa8aa4badc7e2c3b81d318cbe818fb7dffa4bc8`) and `bbrelay-toolchain`
  (`049c1060ca53208f1d9f1c411d680b6a3ab0be7e`) to `BOUNDARIES` in both copies
  of `.github/scripts/privacy.py`, merged `add-bbrelay-privacy-baselines`
  locally into `hull-core` `main` (`adea130e855e41f600bbe25c4538470ad65245a7`)
  and tagged annotated `kit-ref-8`
  (`aac83f7e0f0901f27f78ed0c190e8c385660cfae`, peeling to
  `adea130e855e41f600bbe25c4538470ad65245a7`). This awaits the user's push of
  `hull-core` `main` and `kit-ref-8`, followed by the user's push of `bbrelay`
  and its `v0.1.0` release, then the `add-bbrelay-toolchain` apply of
  `kit-ref-8` and the `hull-core` family admission change, which adds
  `bbrelay` and `bbrelay-toolchain` to the family, with the rest of its list:
  `bbrelay-toolchain` `openspec/changes/add-bbrelay-toolchain/tasks.md`,
  "Workflow follow-up", and `bbrelay` design D17
  (`openspec/changes/archive/2026-12-26-add-bbrelay/design.md`). Record:
  `hull-core` `docs/validation.md`, "Kit reference `kit-ref-8` (2026-12-26)".

## Candidate changes

- **ACLI deprecation** (`hull-opal`): the ACLI 1.3.43 help announces that
  Atlassian will deprecate ACLI in favor of the Teamwork Graph CLI (`twg`).
  Read-only check (2026-12-24): Atlassian shipped `twg` GA and introduced a
  unified Rovo CLI (`rovo`, currently Beta, bundling `twg`) as the direct
  successor to `acli rovodev`, while `acli` stays supported with no EOL date.
  Under the update admission policy (no Beta admissions), `hull-opal` remains
  on `acli` `1.3.43-stable` until `rovo` reaches stable GA and a dedicated
  change evaluates the move.
- **Low-priority polish deferred from `polish-align-wrapper-specs-followups`**:
  drop redundant `ENV EDITOR=nano` / `VISUAL=nano` lines from the four
  `Containerfile`s (`hull-core`, `hull-amber`, `hull-cobalt`, `hull-opal`) and
  corresponding `AGENTS.md` sentences at the next routine image maintenance
  rebuild; review `hull-slate` `container-session` "Physical bind paths and
  integration boundaries" against the four storage classes (guest cache and
  scratch) and its generic "YOLO switch" title. Record:
  [Change `polish-align-wrapper-specs-followups`](../../../docs/validation.md#change-polish-align-wrapper-specs-followups-2026-12-24).
