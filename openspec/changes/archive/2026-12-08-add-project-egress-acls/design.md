# Design

## Context

See proposal.md for motivation. Relevant current state:

- Restricted sessions run with `--network=none`, under the guard's Landlock and
  seccomp layers. Their only external channel is FD 3 to the session proxy,
  which carries multiplex protocol v2.
- Mirror mode carries `MIRROR_OPEN` streams. The session sends plain HTTP to
  `127.0.0.1:18081/mirror/...`, and `network/mirror.py` validates each route
  against ecosystem-typed profiles (`network/mirror_policy.py`). The proxy then
  performs verified HTTPS with trusted DNS and address validation. Redirects go
  through `redirect_route()`, which refuses a `Location` containing `?`.
- Provider mode carries `CONNECT` streams with exact `host:port` destinations
  and SNI binding. TLS stays end-to-end, so the proxy never sees paths.
- Mirror profiles live on the host: under `XDG_DATA_HOME/hull-mirrors`, or
  under `<host_root>/shared/mirrors` on macOS and Windows. The launcher writes
  a per-session snapshot (`mirror.json`) into the session directory. A
  workspace `.hull-mirrors.json` can only select profiles that are already
  installed.
- The proxy writes `denials.jsonl` (denials only, capped at 1 MiB) into
  `<session>/logs`, which is mounted `rw` only into the proxy container. The
  session directory is removed at shutdown.

## Goals / Non-Goals

**Goals:**
- Reuse the mirror path end to end: no new transport, frame type, network
  mode or qualification fixture.
- Keep ACLs and the traffic log entirely under host and trusted-proxy control.
- Keep the shared code free of agent identifiers, as required for propagation.

**Non-Goals:**
- No TLS interception, and no path filtering of CONNECT tunnels.
- No change to `offline` or `unrestricted` behaviour beyond the inactive-ACL
  notice.
- No response caching for ACL routes in this change.

## Decisions

### D1. ACLs are a `web` route kind in the trusted mirror, not CONNECT grants
Read-only path-level control requires the proxy to see the path. Only the
loopback HTTP to verified-HTTPS gateway can see it without decrypting
traffic.
- **Alternative: host-level CONNECT ACLs, reusing provider destinations.**
  Rejected. It grants every path and method on the host. For `github.com`
  that includes pushes, gists and API writes, which makes it an exfiltration
  channel.
- **Alternative: TLS interception.** Rejected. The network contract forbids
  decryption.

`mirror_policy.py` gains a validated ACL snapshot type: a list of
`{id, rule, routes: [{host, port, prefix}]}`. `mirror.py` gains an `/acl/`
route family that matches routes by exact host and port, then by path
prefix on segment boundaries. It reuses the existing request parser, header
allowlist, credential stripping, connector and response bounds. ACL routes
use their own redirect check: the target must be an active ACL route and
must not contain `?`. This keeps the existing ecosystem-specific
`redirect_route()` unchanged.

### D2. Mode composition: ACLs ride on mirror-enabled modes
Agreed in exploration (option 1). `mirror` mode effectively becomes
"approved read-only network". No fourth mode is added, which avoids extra
setup choices, qualification identities and wrapper help variants. In
provider mode on agent wrappers, ACL routes are added next to the provider
policy. They never extend the CONNECT destinations.

### D3. Storage and project identity
- **Location:** `setup/acl.py` (a new shared host module, structured like
  `setup/mirrors.py`) stores `<root>/acl/<key>.json`. The root is
  `XDG_DATA_HOME/hull-acl` on native Linux and `<host_root>/shared/acl` with
  a macOS or Windows host root. Mode, ownership and symlink checks match the
  mirror library.
- **Key:** the SHA-256 of the canonical project path. The file also records
  the path itself, so `list` can report orphans.
- **Project path:** the launcher's workspace path. With
  `--hull-git-worktree`, it is the main repository's top level, resolved from
  `git rev-parse --git-common-dir`. Resolution runs on the host before any
  container exists.
- **Not a workspace file:** a file such as `.hull-acl.json` would be writable
  by the session and could broaden the next session's grants, so ACLs are
  never read from the workspace. Unlike mirror profiles, ACLs need no
  workspace selector, because each project's ACLs are already separate.

### D4. Snapshot, announcement and helper
- **Snapshot:** at launch, `launcher/core.sh` runs
  `python3 -I setup/acl.py snapshot --project P` into `<session>/acl.json`,
  next to `mirror.json`. `session.py start` passes it read-only to the proxy,
  in the same way as the mirror snapshot.
- **Banner:** printed after the mirror profile names. An offline launch runs
  only `acl.py count`, for the inactive notice.
- **`hull-fetch`:** a POSIX shell script under `/opt/hull-egress/client/`,
  staged and mounted like the other client files and linked on `PATH`. It
  rejects URLs that are not plain `https://host[:port]/path`, matches them
  against a read-only copy of the session's route list
  (`/opt/hull-egress/client/acl-routes`), and runs `curl` on the
  `127.0.0.1:18081/acl/...` URL. The route list is a convenience for clear
  error messages only: enforcement stays in the proxy.

### D5. Traffic log
- **Writer:** `Audit` in `network/proxy.py` becomes a traffic recorder with
  one append-only writer and fixed reason codes. It writes `traffic.jsonl` in
  `<session>/logs`. `denials.jsonl` remains as a denial-only view for existing
  diagnostics; denials are written to both.
- **Record points:**
  - CONNECT: one record at OPEN_OK or OPEN_ERR, plus a close record with
    bytes and duration.
  - Mirror and ACL: one record per request, with status and bytes.
- **Paths:** recorded only for allowed reads, taken from the normalized route,
  never from the raw request line. Denied requests keep the existing denial
  record content (destination, port, session, reason), so a path chosen by
  the session never reaches the log and `network-egress` needs no change.
- **Limits:** 5 MiB per session, then one truncation marker.
- **Retention:** during shutdown, after `session.py stop`, the launcher moves
  `traffic.jsonl` to `<state>/netlog/<key>/<UTC-timestamp>-<session>.jsonl`
  with mode `0600`, and removes the oldest files beyond 10. It does this
  within the existing 20-second budget, and a failure only warns.
- **Running sessions:** `--hull-netlog` finds a running session through a
  private `<state>/netlog/<key>/active` pointer that points to the session
  directory's log. The launcher writes the pointer at start and removes it at
  shutdown; a stale pointer whose directory is gone is ignored.
- **Reading:** `--follow` tails the file with polling, with no inotify
  dependency, for portability to macOS and Windows entries.

### D6. Host commands on macOS and Windows
`--hull-acl` and `--hull-netlog` are host-data commands like `--hull-mirror`.
The macOS and Windows entries forward them the same way, so the operator runs
them on the Mac or Windows host and the guest sees the same shared root.

### D7. Qualification
The ACL snapshot is session data, like `mirror.json`, so it is not part of
the qualification fingerprint. `setup/acl.py`, `hull-fetch` and the modified
`network/` modules are protected code. They join `SHARED_CODE` and therefore
the code identity, so one requalification happens after an upgrade, as with
any release.

## Risks / Trade-offs

- **An approved upstream sees the paths and timing of ACL reads, and can
  serve arbitrary content.** → This is already disclosed for mirrors; the
  disclosure is extended to ACLs in help and in the network contract.
- **Read-only GET can still leak data through the path, for example
  `/yarilc/hull-core/<secret>`.** → The prefix bounds the leak to hosts and
  prefixes the operator chose. This is the same residual channel as mirrors
  and is documented, not solved.
- **Tools that use HTTPS directly (agent web-fetch tools, plain `curl
  https://`) still fail.** → `hull-fetch` and a clear denial message; the
  limitation is documented.
- **The GitHub preset depends on GitHub's current URL layout** (archive
  redirects to codeload without a query string). → Runtime acceptance covers
  it; a layout change breaks reads but never widens access.
- **Retained logs reveal the project's reading history on the host.** →
  Private `0600` state with bounded retention; nothing is uploaded.
- **Moving a project directory orphans its ACLs.** → `list` reports orphans;
  no automatic re-association, so a moved path cannot inherit grants
  silently.

## Migration Plan

The change is additive. Existing mirror profiles, modes and saved preferences
are unchanged, and projects without ACLs behave as before, apart from the
banner line that states the project has no ACLs. Rollback restores the
previous protected release. Stored ACL files and retained logs are then
ignored and can be removed by hand.

Propagation follows `docs/propagation.md`: close and tag in `hull-core`, then
copy the shared files to the five wrappers with `tools/propagate.py`.

## Open Questions

- Should the GitHub preset later add `github.com/<owner>/<repo>/releases/download/`
  once redirects with signed query strings can be bounded safely? This does not
  affect this change.
