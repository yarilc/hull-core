# Design

## Context

See proposal.md for motivation. Relevant current state:

- **Store:** `setup/acl.py` keeps one private file per project,
  `<store>/<key>.json` with `{schema, project, acls}`. Entries are
  `{id, rule, routes}`, and `mirror_policy.acl_list()` validates each entry
  against its own rule. The store (`XDG_DATA_HOME/hull-acl`, or
  `<host_root>/shared/acl`) is shared by every wrapper on the host, so
  wrappers at different `hull-ref` tags read the same files.
- **Snapshot:** at a mirror-enabled launch, `launcher/core.sh` writes
  `<session>/acl.json`. `network/control.py snapshot` validates it, passes it
  to the proxy and binds its SHA-256 into the session readiness identity
  (`acl=<sha>`). It is session data, never part of the qualification report.
- **Relay:** `network/relay.py` runs `--mirror-only` in mirror sessions,
  with the loopback listener `18081` only, and `--mirror-with-provider` in
  provider sessions with mirror profiles, with `18080` (CONNECT) and
  `18081`. `network/session.py` sets the proxy variables
  (`HTTP(S)_PROXY`, `NO_PROXY=localhost,127.0.0.1,::1`) only in provider
  mode and clears inherited ones in every mode.
- **Proxy:** `Proxy.provider` (`profile is not None`) decides whether the
  channel accepts CONNECT. `Proxy.rules` maps `(host, port)` to an optional
  address exception from the provider profile. `connect()` rejects anything
  outside `rules` with `policy-denied` before any TLS parsing. Then
  `tunnel()` applies ClientHello and SNI binding, the HelloRetryRequest gate,
  trusted resolution and address validation.
- **Qualification:** `network/qualification_probe.py` asserts that mirror
  mode has no listener on `18080`. Provider qualification runs the TLS
  CONNECT checks against `qualification.invalid:8443`, with a fixture policy
  whose destination carries an address exception for the controlled peer.
- **Traffic log:** CONNECT records are written with an empty `id`. Denials
  keep only kind, host, port, session and a fixed reason code: `policy-denied`,
  `invalid-request`, `dns-unavailable`, `upstream-unavailable`,
  `connection-failure` and the `tls-*` codes.
- `add-project-egress-acls` D1 rejected host-level CONNECT grants. This
  design keeps that change's gateway for read ACLs unchanged and adds tunnel
  grants as a separate, explicitly labeled kind (proposal, "Why").

## Goals / Non-Goals

**Goals:**
- Reuse the provider CONNECT path end to end: no new transport, frame type,
  network mode, mux protocol revision or TLS logic.
- Keep tunnel grants as host-only data that the session cannot write, with
  the read ACLs' snapshot, activation and identity rules.
- Keep wrappers at older `hull-ref` tags working against a shared store that
  holds tunnel grants.

**Non-Goals:**
- No change to read ACL routes, the GitHub preset or the mirror's protocol
  handling.
- No new qualification mode; mirror qualification gains CONNECT checks only.
- No automatic grant from the traffic log: `--denied` only prints commands.

## Decisions

### D1. Tunnel grants live in a separate file of the ACL store
Each project with tunnel grants gets `<store>/tunnel/<key>.json` with
`{schema: 1, project, tunnels: [{id, host}]}`. It uses the same key, the same
library lock and the same ownership, mode and symlink checks as
`<store>/<key>.json`. The ID is derived like a read ACL ID, from the canonical
text `tunnel:<host>`, so it never equals a read ACL ID. The 64-entry limit
counts both files, and `list` and the orphan scan cover both.
- **Why a separate file:** releases before this change validate every entry
  of `<key>.json` against the read-rule grammar and glob only `<store>/*.json`.
  An entry of a new kind in that file would make every older wrapper's
  mirror and provider launches fail for that project, and its `list` would
  report the file as unreadable. In `tunnel/`, older wrappers keep their read
  ACLs and never see the grants, which only gives them less access.
- **Alternative: a new entry kind in `<key>.json`.** Rejected because of the
  staggered adoption above, and because a rollback would fail in the same
  way.
- **Alternative: destinations in the provider policy file.** Rejected. The
  file belongs to the protected installation and to the qualification
  identity, and it applies to every project.

### D2. Command shape: `--hull-acl add --tunnel <host>`
`add` gains an option instead of a new rule grammar. The option keeps the
capability visible in shell history and help. It also avoids reading a bare
`github.com` next to the `github.com/<owner>/<repo>` preset, or a typo of a
read URL, as a tunnel. The host goes through `policy.hostname()`, the
validator of provider destinations, plus explicit refusals that name the
violated rule: scheme, path, port, wildcard and userinfo. `add` prints the
destination and the disclosure before it stores the grant. `remove <id>`
accepts the ID of either kind.

### D3. Every mirror-enabled session runs the CONNECT frontend
Agreed in exploration (option a).
- `network/session.py` starts the relay with the mode that opens both
  listeners in every mirror-enabled session. `--mirror-only` goes away. The
  proxy variables and the loopback bypass are set as in provider mode.
- The proxy enables CONNECT whenever it serves a mirror-enabled session,
  with an empty allowlist in mirror mode without grants. Every CONNECT is
  then denied with `policy-denied` and recorded. Clients that honor proxy
  variables get a CONNECT error instead of a resolution failure.
- `NO_PROXY` keeps `127.0.0.1`, so npm, pip, Go, Cargo, DNF and `hull-fetch`
  keep using the loopback mirror routes directly. Provider sessions with
  mirror profiles have used this combination since `add-project-egress-acls`.
- **Alternative (b): a frontend only when the project has grants.** Rejected
  in exploration: the traffic log could not show the first host a task needs.

### D4. The allowlist is the provider destinations plus the tunnel grants
The ACL snapshot gains a `tunnels` list next to `acls`. `control.py` validates
it with the same code as the store, and the existing `acl=<sha>` readiness
binding covers it with no new identity field. The proxy builds `rules` from
the selected provider profile's destinations (none in mirror mode) and adds
`(host, 443)` for each tunnel grant without an address exception, so
`resolved_addresses()` applies every special-range denial. When a grant names
a destination the provider profile already holds, the profile entry is kept
with its address scope, and the tunnel is recorded as a provider tunnel.
`connect()`, `tunnel()`, the SNI and retry gates and the address-family
fallback are unchanged. The proxy keeps a map from destination to grant ID
for the traffic records (D6).

### D5. Mirror qualification exercises the CONNECT frontend
The mirror probe replaces "no listener on `18080`" with the provider tunnel
checks: a CONNECT to the fixture destination with matching SNI and
certificate verification, mismatched-SNI zero-byte rejection and an
authority outside the allowlist denied. The gate gives the mirror proxy the
destination of the provider fixture policy (`qualification.invalid:8443` with
its controlled-peer address exception) as the session allowlist. This needs
an exception scope that a production grant can never have, so it is not
expressed as a tunnel grant and never touches a project store. Production
mirror sessions still accept no policy file. The offline probe keeps
asserting that no CONNECT listener exists. The probe and gate are protected
code, so the change invalidates existing reports once, as any release does.

### D6. Traffic records and the `--denied` summary
- **Records:** `audit.request('connect', ident=...)` receives the grant ID
  for a tunnel admitted only by a grant, and the empty ID as today
  otherwise. Denial records are unchanged, so no field or reason code is
  added.
- **Summary:** `setup/netlog.py` selects the log as the record view does
  (running session or latest retained, `--session <n>`). It reads the
  complete lines, keeps `outcome: denied`, and groups by `(kind, host, port)`
  with count, first and last `time` and the set of reasons. Groups are
  sorted by count, then host.
- **Classification:** a fixed table in `netlog.py` maps every reason code the
  proxy writes:

  | Group | Shown |
  |---|---|
  | `connect`, `policy-denied`, valid host, port 443 | `--hull-acl add --tunnel <host>`, or `granted` if the project's current tunnel grants hold it |
  | `connect`, `policy-denied`, another port | not grantable: port other than 443 |
  | `connect`, `invalid-request` | not grantable: invalid or IP-literal authority |
  | `connect`, `tls-*` | TLS rejection: a grant does not change TLS checks |
  | `connect`, `dns-unavailable`, `upstream-unavailable`, `connection-failure` | upstream unavailable, not a policy denial |
  | `mirror` or `acl` | mirror or read ACL route: see `--hull-mirror` or `--hull-acl add <rule>` |
  | any other code | unclassified, no command |

  The host of a suggested command goes through the D2 validator, so a printed
  command always passes `add`. The `granted` mark reads the current store
  read-only and changes nothing. `--json` prints one object per group.
  `--denied --follow` is a usage error.

### D7. Banner, list, inactive notice and `hull-fetch`
- **`acl.py banner`:** after the read ACLs, prints each grant as
  `tunnel <host>:443 (full access: methods, paths and bodies not inspected)`.
- **`list`:** prints `read` or `tunnel` after the ID.
- **`count`:** the offline inactive notice adds both kinds.
- **`hull-fetch`:** `session.py` stages a second read-only client file,
  `acl-tunnels`, with the granted hosts. When no read route matches and the
  host is listed there, `hull-fetch` exits non-zero without a request and
  says to use the URL directly. The file only shapes messages: the proxy
  enforces every request.

### D8. Documentation
- **Help:** `docs/templates/help/acl.txt.tmpl` and `netlog.txt.tmpl` describe
  `--tunnel`, `--denied` and the disclosure.
- **Guides:** the README, mirrors and security guide templates describe the
  discovery loop: a session, then `--hull-netlog --denied`, then
  `--hull-acl add --tunnel`, then the next launch.
- **Network contract:** the `mirror` row of the mode table in
  `docs/network-contract.md` changes to "read-only mirror and ACL routes,
  CONNECT only to project tunnel grants". The contract states that a tunnel
  grant is a destination boundary only, with the same limits as provider
  tunnels: encrypted HTTP Host, shared services and domain fronting with a
  matching SNI stay out of reach.

## Risks / Trade-offs

- **A tunnel grant to a multi-tenant host (for example `github.com`) can carry
  session data to any account on it, including one named by a prompt
  injection.** → Explicit per-host operator choice, a disclosure in `add`,
  `list`, the banner and help, and a `connect` record with bytes for every
  tunnel. This is the residual risk of provider tunnels, now chosen per
  project.
- **Mirror sessions change behavior for every project:** clients now reach a
  CONNECT frontend, and the traffic log gains denials of telemetry and update
  checks that used to fail at name resolution. → Each record keeps only host,
  port and reason, and its size stays within the 5 MiB cap and its truncation
  marker. `--denied` groups the denials.
- **Tools that ignore proxy variables, Git over SSH and non-443 services
  still fail.** → `--denied` cannot show what never reached the proxy. The
  guides say that a tool failing without a record does not use the proxy.
- **Exact hosts only, and services spread over several hosts.** For example,
  GitHub needs `github.com`, `codeload.github.com` and others. → The
  discovery loop finds them one launch at a time. Wildcards stay out of
  scope, as the `network-egress` destination rules require.
- **A wrapper at an older tag ignores tunnel grants (D1).** → Its sessions
  have less access, never more, and it gains the grants when it adopts the
  new tag.

## Migration Plan

- **Additive store:** existing read ACL files are unchanged, and the
  `tunnel/` directory appears only after the first `add --tunnel`.
- **Requalification:** every installation requalifies once after upgrading,
  because the probe, the gate and the relay change.
- **Mirror sessions:** they gain the proxy variables. A project without
  tunnel grants admits no new destination.
- **Rollback:** restores the previous protected release. It ignores
  `<store>/tunnel/` (D1), so mirror sessions lose their tunnels and their
  CONNECT frontend. The files can be removed by hand.
- **Propagation:** follows `docs/propagation.md`. The change closes and is
  tagged in `hull-core` after product release `v1.2.0`, then the shared
  files go to the six wrappers with `tools/propagate.py`. Until a wrapper
  adopts the tag, it ignores tunnel grants (D1).
