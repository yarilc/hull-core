# Tasks

## 1. Tunnel Grant Store and Host Command

- [x] 1.1 Add the tunnel grant validator, shared by `setup/acl.py` and the snapshot code (`network/mirror_policy.py`), as described in design D2:
  - an exact hostname through `policy.hostname()`, normalized to lower case without a trailing dot;
  - port 443 only;
  - explicit refusals naming the violated rule for a scheme, path, port, wildcard, IP literal or userinfo;
  - the ID derived from the canonical text `tunnel:<host>`.

  Verify with new `tests/test_acl.py` cases for every shape in the "Rejected tunnel shapes" scenario and for normalization of `GitHub.com.`, run with `python3 -B tools/parallel_tests.py test_acl test_mirror_profiles`.
- [x] 1.2 Store tunnel grants in `<store>/tunnel/<key>.json` (design D1), with the project key, the library lock, and the ownership, mode and symlink checks of `<key>.json`:
  - a 64-entry limit counted over both files;
  - refusal of a duplicate grant;
  - deletion of the file when its last grant is removed.

  Verify with `tests/test_acl.py` cases for the worktree key, the shared limit, the duplicate refusal, an unsafe `tunnel/` file and a symlink refusal. Add a case showing that `<store>/*.json` globbing (the read-only view of older releases) never yields a tunnel file.
- [x] 1.3 Extend the `add`, `list`, `remove`, `snapshot`, `count` and `banner` operations of `setup/acl.py` and the `--hull-acl` dispatch in `launcher/core.sh`:
  - `add --tunnel <host>` prints the destination and the disclosure before storing it;
  - `list` prints `read` or `tunnel` with each ID and scans orphans in both files;
  - `remove` accepts either kind;
  - `snapshot` adds a validated `tunnels` list;
  - `count` adds both kinds;
  - the banner marks tunnel grants as full access.

  Verify with `tests/test_acl.py` cases for the add output, the kinds in `list`, orphans, removal and the snapshot shape. Verify with `tests/test_launcher.py` cases for the banner and for the offline notice counting a read ACL and a tunnel grant as 2. Verify forwarding with a `tests/test_macos_launcher.py` case and a `tests/windows/shim_tests.ps1` case (through `bash tools/powershell.sh .`), each passing `--hull-acl add --tunnel <host>` through unchanged.
- [x] 1.4 Update `docs/templates/help/acl.txt.tmpl` with `add --tunnel <host>` and the disclosure required by "Tunnel grant risk disclosure", then run `python3 -I tools/render_docs.py`. Verify with `python3 -I tools/render_docs.py --check` and by checking that `help/acl.txt` describes the tunnel kind separately from read rules.

## 2. CONNECT Frontend in Mirror Sessions

- [x] 2.1 In `network/session.py` and `network/relay.py`, start every mirror-enabled session with both relay listeners (`18080` and `18081`), retire `--mirror-only`, and set the uppercase and lowercase HTTP/HTTPS proxy variables and `NO_PROXY=localhost,127.0.0.1,::1` in mirror mode as in provider mode. Offline sessions keep clearing every proxy variable. Verify with `tests/test_session.py` cases for the mirror container arguments, the offline arguments and the relay mode. Update the `--mirror-only` assertion in `tests/test_launcher.py`.
- [x] 2.2 In `network/control.py`, validate the snapshot's `tunnels` list with the store's validator and keep it covered by the existing `acl=<sha>` readiness binding. In `network/proxy.py`, enable CONNECT for every mirror-enabled session and build `rules` from the provider profile's destinations plus `(host, 443)` for each grant, without an address exception. Keep a profile destination's entry when a grant names it too, and map grant-only destinations to their grant ID (design D4). Verify with proxy unit tests and `tests/test_tls_proxy.py` cases:
  - a mirror proxy without grants denies every CONNECT with `policy-denied`;
  - a granted host is admitted with matching SNI;
  - a mismatched SNI inside a granted tunnel is rejected with zero bytes forwarded;
  - a granted host resolving only to private or metadata addresses is refused;
  - a provider proxy admits its profile destinations and a grant;
  - a malformed `tunnels` snapshot fails readiness.
- [x] 2.3 Record the grant ID in `connect` records of tunnels admitted only by a grant, and keep the denial records unchanged (design D6). Verify with proxy unit tests for the "Tunnel record names its grant" and "Denied CONNECT in a mirror session" scenarios.
- [x] 2.4 Stage the read-only `acl-tunnels` client file in `network/session.py`. Make `network/hull-fetch` exit non-zero without a request, with guidance to use the URL directly, when no read route matches and the host is a granted tunnel. Verify with `tests/test_acl.py` helper cases, `bash -n network/hull-fetch` and `bash tools/shellcheck.sh .`.
- [x] 2.5 Update the docs for the new mirror behavior and the discovery loop (design D8):
  - the README, mirrors and security guide templates in `docs/templates/`;
  - the mode table and the tunnel grant limits in `docs/network-contract.md`.

  Verify with `python3 -I tools/render_docs.py --check`, and check that the contract's `mirror` row names CONNECT only to project tunnel grants.

## 3. Mirror Qualification

- [x] 3.1 In `network/qualification_probe.py`, replace the "no CONNECT listener in mirror mode" assertion with the tunnel checks of the "Mirror CONNECT qualification" scenario: matching SNI with certificate verification, mismatched-SNI zero-byte rejection and an authority outside the allowlist denied. Keep the offline probe's listener refusal. In `network/qualify.py` and `network/session.py`, give the mirror qualification proxy the provider fixture destination as its session allowlist without accepting a policy file for production mirror sessions (design D5). Verify with `tests/test_qualification.py` cases for the mirror probe configuration, the isolated fixture allowlist, the refusal of a policy file in a production mirror session and an unchanged offline probe.
- [x] 3.2 Run `bash tests/run-runtime.sh --qualification` for mirror and offline gates, and record the result in `docs/validation.md`. If the session cannot run it, record it as unavailable with the reason.

## 4. Denied Destination Summary

- [x] 4.1 Add `--hull-netlog --denied` to `setup/netlog.py` (design D6):
  - log selection as in the record view, with `--session <n>` and `--json`;
  - groups by kind, host and port, with count, first and last time and reasons;
  - the fixed classification table, with an `unclassified` fallback;
  - suggested commands that pass the D2 validator;
  - a `granted` mark read from the current tunnel grants;
  - a "no denials" message and a usage error with `--follow`.

  Verify with `tests/test_netlog.py` cases for every scenario of "Denied destination summary", including a running session, a retained log and a truncated log.
- [x] 4.2 Update `docs/templates/help/netlog.txt.tmpl` with `--denied` and its classification, then run `python3 -I tools/render_docs.py`. Verify with `python3 -I tools/render_docs.py --check`, and with a `tests/test_launcher.py` case showing that `--hull-netlog --denied` needs no engine.

## 5. Integration Verification

- [x] 5.1 Extend the `--network` runtime mode (`tests/test_network_runtime.py`) with a mirror session against the controlled TLS fixture. Cover:
  - a CONNECT denied and recorded without tunnel grants;
  - a fixture tunnel admitted through the production guard, relay and proxy, with its `connect` record;
  - a direct socket to the fixture still denied;
  - `--hull-netlog --denied` on the retained log showing the suggested command.

  The fixture destination uses the qualification fixture's isolation and never a project store of the host. Run `bash tests/run-runtime.sh --network` and record the result, or its unavailability with the reason, in `docs/validation.md`.
- [x] 5.2 Run what `python3 -I tools/select-tests.py` prints for the changed files, with independent checks in parallel Haiku subagents, each with its own prepared script, scratch directory and log under `.scratch/add-acl-tunnel-grants/`. Also run `git diff --check`, `python3 -I tools/legacy-names.py .` and `openspec validate add-acl-tunnel-grants --strict`. Record the selection output, its `map sha256` and every result or unavailable check in `docs/validation.md`, after checking each report against its log. Confirm that no failure is caused by the change.

## Workflow follow-up

- At archive, update the Purpose of `openspec/specs/project-egress-acl/spec.md`, which still says "read-only access to exact web locations", to cover tunnel grants.
- Archive the change in `hull-core` once implemented and verified.
- After product release `v1.2.0`, tag a new `hull-ref-*` release and propagate the shared files to `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz` and `hull-slate` with `tools/propagate.py` (dry run first, then `--apply`).

## Follow-up after closure

- Runner modes on WSL and on the native Linux host, including `--network` and `--qualification`, at the product release that carries the new reference tag.
- Operator check on a host: a mirror session in a project with `--hull-acl add --tunnel github.com` and the related hosts found through `--hull-netlog --denied`, running `git clone https://github.com/yarilc/hull-core`.
- `--hull-acl add --tunnel` and `--hull-netlog --denied` on a macOS host and on a Windows host (PowerShell 5.1) through the managed commands.
- In an agent wrapper, a provider session with a tunnel grant next to the provider profile's destinations.
