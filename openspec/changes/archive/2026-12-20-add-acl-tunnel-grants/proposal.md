## Why

Project ACLs grant only bodyless `GET`/`HEAD` reads through the loopback
gateway, so ordinary tools that need a whole host, such as `git clone
https://github.com/...` (smart HTTP uses `POST` and query strings) or an API
client, still need an `unrestricted` session. The operator wants to open one
exact host per project instead, and to find the hosts a task needs from the
session traffic log rather than by guessing.

`add-project-egress-acls` (design D1) rejected host-level CONNECT grants
because a host grant is a bidirectional channel to everything that host
serves. This change revisits that decision: the only alternative available
today is `unrestricted`, which opens every host. A tunnel grant opens one exact
host, chosen by the operator, recorded in the traffic log and announced at
every launch, with its risk stated when it is added.

## What Changes

- Add a second ACL kind, the **tunnel grant**:
  `--hull-acl add --tunnel <host>`. It lets the session open CONNECT tunnels to
  `<host>:443` through the trusted proxy, with every method, path and body
  passing end to end inside TLS. It uses the existing per-project host store,
  launch snapshot, worktree resolution, 64-entry limit, IDs, `list` and
  `remove`. It is never read from the workspace.
- A tunnel grant names an exact DNS hostname only: no scheme, path, port,
  wildcard, IP literal or userinfo. Port 443 only, as `network/policy.py`
  already requires an exact-address local exception for other ports.
- Tunnel CONNECT uses the provider CONNECT enforcement unchanged: exact
  destination match, mandatory TLS ClientHello and SNI binding (including the
  retried ClientHello), ECH rejection, trusted DNS and connection-time
  address validation. No LAN exception applies to a tunnel grant.
- `add`, `list` and the startup banner mark tunnel grants as full access,
  separate from read ACLs. `add` states that methods, paths and bodies are not
  inspected and that client credentials are not removed.
- **Mirror sessions always start the CONNECT frontend** and set the
  uppercase and lowercase HTTP/HTTPS proxy variables with the loopback bypass,
  as provider sessions do. Without tunnel grants the allowlist is empty: every
  CONNECT is denied and recorded in the traffic log. **BREAKING** for the
  documented mirror guarantee: a mirror session is no longer limited to
  read-only routes once the project has tunnel grants, and clients that
  honor proxy variables now get a CONNECT denial instead of a name
  resolution failure.
- In provider sessions the CONNECT allowlist is the union of the selected
  provider profile's destinations and the project's tunnel grants. Offline
  sessions keep no external channel; tunnel grants count in the existing
  inactive-ACL notice.
- Mirror qualification changes from "no CONNECT listener" to "the CONNECT
  frontend denies destinations outside the session allowlist", and it
  exercises a tunnel through an isolated fixture grant. The qualified code
  changes, so every installation requalifies once after upgrading.
- Add `--hull-netlog --denied`: a summary of the denied destinations of the
  selected log, grouped by kind, host and port, with count, first and last
  time and reason. Each denied CONNECT to a valid hostname on port 443 shows
  the matching `--hull-acl add --tunnel <host>` command. The other denials
  state why a tunnel grant cannot help.
- `hull-fetch` stays the read ACL helper. For a URL outside every read ACL
  whose host has a tunnel grant, it fails with guidance to use the URL
  directly.

Out of scope: a monitoring mode, network profiles kept in a workspace file,
ports other than 443, wildcard or suffix hosts, non-TLS tunnels (for example
Git over SSH), LAN destinations, path filtering inside tunnels and TLS
interception.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `project-egress-acl`: adds tunnel grants (rule shape, management output,
  announcement, CONNECT enforcement and the `hull-fetch` guidance); the
  management command accepts `--tunnel`.
- `network-egress`: mirror-enabled sessions reach approved CONNECT
  destinations; mirror sessions get the proxy variables; mirror qualification
  checks the CONNECT frontend instead of its absence.
- `egress-traffic-log`: CONNECT records name the tunnel grant that admitted
  them, and `--hull-netlog --denied` summarizes denials.

## Impact

- Shared code, copied to every wrapper:
  - `setup/acl.py` and `network/mirror_policy.py`: tunnel rule, storage,
    snapshot, `list`, banner and inactive count;
  - `network/session.py`, `network/relay.py`, `network/control.py` and
    `network/proxy.py`: CONNECT frontend and proxy variables in mirror mode,
    allowlist from profile destinations and tunnel grants;
  - `network/qualification_probe.py` and `network/qualify.py`: mirror
    CONNECT checks with a fixture grant;
  - `setup/netlog.py`: `--denied`;
  - `network/hull-fetch`: tunnel guidance;
  - `docs/templates/` (help for `acl` and `netlog`, README, mirrors and
    security guides) and `docs/network-contract.md`.
- Tests: `test_acl`, `test_netlog`, `test_session`, `test_launcher`, proxy
  and TLS proxy tests, qualification tests and the `--network` and
  `--qualification` runner modes.
- Qualification: protected code changes, so every installation requalifies
  once. Tunnel grants are session data bound into the session readiness
  identity, like read ACLs, and never into the qualification report.
- Propagation: a new `hull-ref` tag after product release `v1.2.0`, then
  adoption by the six wrappers.
