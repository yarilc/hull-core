# Tasks

## 1. ACL Library and Host Command

- [x] 1.1 Add `setup/acl.py` with rule parsing and validation (HTTPS only, exact DNS host, optional port, normalized segment-bounded prefix; no wildcard, IP literal, userinfo, query string, fragment, dot segment or unsafe encoding; at most 64 ACLs). Include the `github.com/<owner>/<repo>` preset expanding to the three repository routes. Verify with a new `tests/test_acl.py` covering every rejected shape and the exact preset expansion, run with `python3 -B tools/parallel_tests.py test_acl`.
- [x] 1.2 Implement storage in `setup/acl.py`:
  - root at `XDG_DATA_HOME/hull-acl`, or `<host_root>/shared/acl` with a macOS or Windows host root;
  - files keyed by the SHA-256 of the canonical project path;
  - the main repository resolved for Git worktrees;
  - private modes and symlink and ownership refusals, without recursive repair.

  Verify with `tests/test_acl.py` cases for the worktree key, unsafe store refusal and orphan detection.
- [x] 1.3 Add the `add`, `list`, `remove`, `snapshot` and `count` operations, and wire `--hull-acl` as a first-argument launcher option in `launcher/core.sh`, with help text. Verify with `tests/test_launcher.py` cases for dispatch without engine queries and for the "must be the first argument" refusal, and with `tests/test_acl.py` for the `add` output listing the granted routes.
- [x] 1.4 Forward `--hull-acl` through the macOS (`launcher/macos/entry.py`) and Windows (`launcher/windows/core.ps1`) entries in the same way as `--hull-mirror`. Verify with the existing macOS entry tests, `tests/windows/shim_tests.ps1` via `bash tools/powershell.sh .`, and `bash tools/shellcheck.sh .`.
- [x] 1.5 Register `setup/acl.py` and `tests/test_acl.py` in `tools/test-areas.json` and `SHARED_CODE`. Verify with `python3 -B tools/parallel_tests.py test_areas test_alignment`.

## 2. Enforcement in the Trusted Mirror

- [x] 2.1 Add the validated ACL snapshot type to `network/mirror_policy.py` and the `/acl/<host>/<path>` route family to `network/mirror.py`:
  - only bodyless `GET`/`HEAD`, with no query string;
  - exact host and port match, and prefix match on segment boundaries;
  - the existing header allowlist, credential stripping, verified HTTPS connector and response bounds;
  - an ACL-only redirect check that accepts only active ACL routes without `?`.

  Verify with new cases in `tests/test_mirror_profiles.py` and the mirror proxy tests for approved reads, `POST`, an out-of-prefix path, a `hull-core-evil` sibling prefix, query strings, and redirects inside and outside the ACL set.
- [x] 2.2 Pass the launch snapshot from `<session>/acl.json` read-only to the proxy through `network/session.py start`, next to `mirror.json`, and stage the read-only `acl-routes` client file. Verify with `tests/test_session.py` cases asserting the proxy mount options and that no ACL input is writable from the agent container.
- [x] 2.3 In `launcher/core.sh`:
  - write the ACL snapshot for mirror-enabled launches;
  - print the project ACL banner after the mirror profile names;
  - print the inactive-ACL notice for offline launches, without starting a gateway.

  Verify with `tests/test_launcher.py` cases for the banner, the offline notice and an unchanged snapshot after a mid-session `add`.
- [x] 2.4 Add the `hull-fetch` POSIX script under the client files mounted at `/opt/hull-egress/client/`, put it on `PATH` in mirror-enabled sessions, and update `Containerfile` and `.containerignore` if needed. Verify with unit tests of URL rewriting and refusal guidance, `bash -n`, `bash tools/shellcheck.sh .`, and `tests/test_image_pins.py` if the `Containerfile` changes.
- [x] 2.5 Update the docs:
  - `docs/templates/` sources for README, mirrors and security, with the ACL section, the `hull-fetch` usage, and the disclosure of request path visibility and the residual path channel;
  - `docs/network-contract.md`.

  Verify with `python3 -I tools/render_docs.py --check` and by checking that `--hull-help` lists `--hull-acl`.

## 3. Traffic Log

- [x] 3.1 Replace `Audit` in `network/proxy.py` with a traffic recorder:
  - one append-only `traffic.jsonl` with the fields required by the `egress-traffic-log` spec;
  - CONNECT open and close records, and mirror and ACL per-request records;
  - paths taken only from normalized routes, and reason codes only for rejected input;
  - a 5 MiB cap with a truncation marker;
  - denials still written to `denials.jsonl`.

  Verify with proxy unit tests for allowed and denied records, injection attempts (control characters, encoded newlines, token-like queries) and the size cap.
- [x] 3.2 In `launcher/core.sh`:
  - write the private `<state>/netlog/<key>/active` pointer at session start;
  - at shutdown, within the existing 20-second budget, move the log to `<state>/netlog/<key>/<UTC-timestamp>-<session>.jsonl` (`0600`) and keep the 10 most recent;
  - warn without changing the exit status if retention fails.

  Verify with `tests/test_launcher.py` shutdown-phase cases for retention, the rotation limit, the stale pointer and a failure that keeps the exit status.
- [x] 3.3 Add `--hull-netlog [--follow] [--session <n>] [--json]` as a first-argument host command:
  - readable one-line output, polling-based follow, and guidance when no log exists;
  - forwarded through the macOS and Windows entries;
  - documented in help and in the docs templates.

  Verify with `tests/test_launcher.py` cases for running and retained session selection, follow stopping at session end, and the no-log message, and with `python3 -I tools/render_docs.py --check`.

## 4. Integration Verification

- [x] 4.1 Extend the `--network` runtime mode (`tests/test_network_runtime.py`) with a mirror session using a controlled TLS fixture upstream as an ACL target. It must cover:
  - an approved `hull-fetch` read;
  - a denied `POST`, a denied out-of-prefix read and a denied direct HTTPS connection;
  - an ACL redirect;
  - the expected `traffic.jsonl` records;
  - a retained log readable through `--hull-netlog`.

  Verify by running `bash tests/run-runtime.sh --network` and recording the result, or its unavailability with the reason, in `docs/validation.md`.
- [x] 4.2 Run what `python3 -I tools/select-tests.py` prints for the changed files, with independent checks in parallel subagents. Also run `git diff --check`, `python3 -I tools/legacy-names.py .` and `python3 -B tools/parallel_tests.py` with `HULL_TEST_TMPDIR` on the workspace mount. Record the selection output, its `map sha256` and every result or unavailable check in `docs/validation.md`, and confirm zero failures caused by the change.

## Workflow follow-up

- Archive the change in `hull-core` once implemented and verified.
- Tag a new `hull-ref-*` release and propagate the shared files to `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate` with `tools/propagate.py` (dry run first, then `--apply`).

## Follow-up after closure

- Runner modes on WSL and on the native Linux host, including `--network`, with a live `hull-fetch` of `raw.githubusercontent.com/yarilc/hull-core` and a `codeload.github.com` archive.
- `--hull-acl` and `--hull-netlog` on a macOS host and on a Windows host (PowerShell 5.1) through the managed commands.
