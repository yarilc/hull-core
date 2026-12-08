## Why

Work that needs a few online resources, such as reading the documentation of
`github.com/yarilc/hull-core`, currently requires an `unrestricted` session.
That opens the whole network to the sandbox for a read-only need and leaves no
record of what the sandbox fetched. Operators need a least-privilege
alternative: persistent, per-project, read-only grants for exact web
locations, plus an inspectable log of the traffic a session generates.

## What Changes

- Add operator-managed, read-only **project egress ACLs**. They are stored on
  the host outside every session-writable mount and keyed by the canonical
  project path. A Git worktree resolves to its main repository. Operators
  manage them with `--hull-acl add|list|remove` run from the project
  directory.
- An ACL grants bodyless `GET`/`HEAD` reads under an exact HTTPS host and
  path prefix. No wildcards, IP literals, plain HTTP or credentials are
  allowed. A built-in GitHub preset expands `github.com/<owner>/<repo>` into
  routes for raw files and repository archives.
- Enforce ACLs in the trusted mirror through a new generic `web` route kind on
  the existing loopback endpoint. Upstream connections use the existing
  verified HTTPS, trusted DNS, address validation and redirect checks.
- ACLs are active only in mirror-enabled modes (`mirror`, and `provider` on
  agent wrappers). `offline` stays without any external channel. An offline
  launch in a project with ACLs prints a notice that they are inactive.
- Add an in-session helper `hull-fetch <https-url>` that rewrites an approved
  HTTPS URL to its local ACL route. HTTPS requests that bypass the gateway
  stay denied.
- The startup banner lists the active project ACLs next to the active mirror
  profiles.
- Add a **session traffic log** written by the trusted proxy. It records
  allowed and denied mirror, ACL and provider requests with method, host,
  sanitized path, outcome, bytes, duration and reason. It never records
  headers, credentials, query strings or bodies. The log is retained per
  project after the session ends, with bounded history.
- Add `--hull-netlog [--follow] [--session <n>]`, a host command that shows
  the current or a retained session log of the current project.
- Denial records keep their current content (destination, port, session and
  reason, without a path). Only allowed mirror and ACL reads record their
  normalized path, which the approved upstream sees anyway.

Out of scope: release assets and `api.github.com` (they need query strings
in redirects or requests), private resources, `git clone`, write methods,
host-wide CONNECT grants, and logging in `unrestricted` mode, which has no
trusted proxy.

## Capabilities

### New Capabilities

- `project-egress-acl`: operator-managed, per-project read-only web grants.
  Covers storage and project identity, the `--hull-acl` command, rule and
  preset validation, launch-time snapshot and announcement, enforcement as
  `web` routes in the trusted mirror, and the `hull-fetch` helper.
- `egress-traffic-log`: the per-session traffic log written by the trusted
  proxy. Covers record content and redaction, bounded size, per-project
  retention and the `--hull-netlog` command.

### Modified Capabilities

- `dependency-mirror`: read-only route admission also accepts active project
  ACL `web` routes.

## Impact

- Shared code, copied to every wrapper:
  - `network/proxy.py`, `network/mirror.py`, `network/mirror_policy.py` and
    `network/session.py`;
  - a new ACL library module under `setup/`;
  - `launcher/core.sh`: options, help, snapshot, banner, log retention and
    `--hull-netlog`;
  - the macOS and Windows entries: forwarding the new host commands;
  - `docs/templates/`, `docs/network-contract.md` and `docs/mirrors.md`.
- Runtime image: the `hull-fetch` helper under `/opt/hull-egress/client/`.
- Tests: mirror policy and proxy unit tests, launcher tests, and the network
  runtime modes. `tools/test-areas.json` must cover the new modules.
- Qualification: ACLs are a per-session snapshot like mirror profiles. They
  are not part of the qualification identity, but the new protected code is.
- Propagation: a new `hull-ref` tag, then adoption by `hull-amber`,
  `hull-jade`, `hull-slate`, `hull-quartz` and `hull-cobalt`.
