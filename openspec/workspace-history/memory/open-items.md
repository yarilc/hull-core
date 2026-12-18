# Open items

Updated: 2026-12-18

Open follow-ups and backlog. Each item names the record or change it comes
from. When an item closes, record the result there, then remove the item here.

## `fix-non-dumpable-guard-tests` follow-up

Record: `hull-core` `docs/validation.md`, "Change
`fix-non-dumpable-guard-tests`". The two guard tests that failed the
`hull-ref-19` release run now read the non-dumpable guard's descriptors
through a `podman exec --privileged --user 0` observer.
- Run `bash tests/run-runtime.sh --guard`, the whole mode, on WSL, on the
  native Linux host and in the macOS and Windows Podman machines. The two
  rewritten tests must pass. In the SELinux-enabled macOS machine, check
  that the observer works; if an engine refuses it, a new change decides.
- The next reference release carries `tests/test_guard.py`,
  `network/README.md` and the `network-egress` delta to the six wrappers.
  Until their adoption, expect the wrappers' `--guard` to fail with those
  two tests.
- Separate changes: a test of the relay's `/proc/<pid>/mem` denial, which no
  test covers.

## `define-update-admission-policy` follow-up

Record: `hull-core` `docs/validation.md`, "Family-wide update check" (the
dry run of 2026-12-18), and the change's own record "Update admission
policy". The decisions hold for the check time, 2026-12-18T15:23Z: each
change runs the check again for its inputs before it moves a pin.
- The user pushed the merges: on 2026-12-18 the 11 repositories in this
  workspace had them on `origin`. The six kits absent from it were not
  checked. Report the hosted CI.
- The agent CLI pins, one change per wrapper. Each adds to the wrapper's
  "Updating pinned image inputs" section a line that points to the policy.
- The reference's auxiliary pins: the proxy base, the session engine,
  ShellCheck, the Rocky test sample and the Node.js recipe of
  `tools/windows-validate.ps1`.
- The kit refresh before the kits' next release.
- The GitHub Actions on their `node24` majors: the `node20` runtime is no
  longer available on GitHub-hosted runners.
- Lines out of support: move the guard compiler off Alpine 3.20, and the
  PowerShell lint image from PowerShell 7.4 to the 7.6 LTS line.
- A plan for Node.js 22, which loses support on 2027-04-30.
- Watches: a rebuild of `node:22-bookworm-slim` or
  `python:3.11-slim-bookworm` that carries glibc DLA 4975-1 enters the
  emergency path; an OpenSpec release on `skills` 1.11.0 or later moves the
  bundle off the vulnerable `tar` 7.

## `share-agent-memory` follow-up

- The user pushed the merges (seen on 2026-12-18). Report their hosted CI.
  Record: `hull-core` `docs/validation.md`, "Shared agent memory".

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

## Privacy check on the wrappers

- `privacy.py check --ref refs/heads/main` fails on all six wrappers, at a
  profile path in the shared `tests/test_launcher.py` that they carry from
  `hull-ref-19`. `hull-core` fixed it after the tag (`a379773`), so the fix
  reaches the wrappers with the next reference tag and adoption. Until then,
  confirm that a new wrapper commit leaves that file untouched. Record:
  `hull-core` `docs/validation.md`, change
  `protect-git-and-documentation-privacy`.

## `hull-ref-19` follow-up

- Report the hosted CI of the 2026-12-17 push. Then confirm on `origin` that
  `hull-ref-12^{}` still peels to `48fa126e…` and that `hull-ref-18` and
  `hull-ref-19` are published. Sessions have no SSH, so the check needs a
  host.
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

These were found on the `aarch64` SELinux Podman Machine. Source: `hull-core`
`docs/validation.md`, "Runtime modes on the macOS Podman Machine".
- The pinned samples `alpine c64c687c` and `rocky 99cbe0f1` are
  `linux/amd64`.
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

## Small cleanups

- `powershell-toolchain/README.md` is the only kit README that does not list
  `hull-opal` among the wrappers.
- `hull-core` `tests/test_alignment.py` `ADOPTION_PENDING` still holds the
  `hull-amber` OpenSpec entry (`hull-ref-12`) and ten `hull-ref-17` entries.
  Their products have moved on, so the entries no longer apply, and the stale
  check skips them silently.
- `hull-cobalt`: the `gemini-api` profile with a real key is pending in its
  `docs/validation.md`.
