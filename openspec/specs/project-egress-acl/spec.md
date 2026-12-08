# project-egress-acl Specification

## Purpose

Give restricted sessions least-privilege, read-only access to exact web locations
that the operator grants per project, without opening general network access.

## Requirements

### Requirement: Host-managed project ACL storage
Project ACLs SHALL be stored on the host in the shared hull data root (`acl/` next to `mirrors/`), one private file per project, outside every session-writable mount. The project key SHALL be the canonical absolute project path; a Git worktree SHALL resolve to its main repository. Storage SHALL use the same ownership, mode and symlink checks as the mirror library.

#### Scenario: ACL file is unreachable from the session
- **WHEN** a session runs in a project with ACLs
- **THEN** the ACL store is not mounted writable in the session and the session cannot change the ACLs for later launches

#### Scenario: Worktrees share the main repository's ACLs
- **WHEN** the operator launches with `--hull-git-worktree` from a worktree of a repository with ACLs
- **THEN** the session uses the ACLs of the main repository

#### Scenario: Unsafe store is refused
- **WHEN** the ACL store or a project file has the wrong owner, group/other access, or is a symlink
- **THEN** the command or launch fails with an actionable message and does not repair permissions recursively

### Requirement: ACL management command
The host SHALL provide `--hull-acl add <rule>`, `list` and `remove <id>` as the first argument, acting on the project of the current directory. `add` SHALL show the routes the rule grants before storing it. `list` SHALL print each ACL with its ID, rule and expanded routes. It SHALL also report stored ACL files whose project path no longer exists. The command SHALL need no engine.

#### Scenario: Add a rule
- **WHEN** the operator runs `--hull-acl add https://docs.example.org/v2/` in a project
- **THEN** the rule is validated, its routes are printed and it is stored for that project

#### Scenario: List orphaned ACLs
- **WHEN** a stored ACL file names a project path that no longer exists
- **THEN** `list` reports it as orphaned without deleting it

#### Scenario: Command is not the first argument
- **WHEN** `--hull-acl` appears after another argument
- **THEN** the launcher fails with the message that it must be the first argument

### Requirement: ACL rule validation
An ACL rule SHALL name an `https` origin with an exact DNS hostname, optional port and a normalized path prefix ending at a segment boundary. Wildcards, IP literals, userinfo, query strings, fragments, `.`/`..` segments, unsafe encoding and non-HTTPS schemes SHALL be rejected. A project SHALL hold at most 64 ACLs.

#### Scenario: Rejected rule shapes
- **WHEN** the operator adds `*.github.com`, `http://example.org/`, `https://10.0.0.1/` or `https://user@example.org/a?b`
- **THEN** the command fails naming the violated rule and stores nothing

#### Scenario: Prefix is matched on segment boundaries
- **WHEN** an ACL grants `https://raw.githubusercontent.com/yarilc/hull-core/`
- **THEN** a request under `/yarilc/hull-core-evil/` is denied

### Requirement: GitHub repository preset
A rule of the form `github.com/<owner>/<repo>` SHALL expand to read routes for that repository's raw files (`raw.githubusercontent.com/<owner>/<repo>/`) and archives (`github.com/<owner>/<repo>/archive/`, `codeload.github.com/<owner>/<repo>/`). No other GitHub path, host or API SHALL be granted by the preset.

#### Scenario: Preset expansion
- **WHEN** the operator adds `github.com/yarilc/hull-core`
- **THEN** exactly the three repository-scoped routes are stored and listed

#### Scenario: Archive redirect stays inside the preset
- **WHEN** a request for `github.com/yarilc/hull-core/archive/refs/heads/main.tar.gz` redirects to `codeload.github.com/yarilc/hull-core/...`
- **THEN** the redirect is followed and the archive is returned

### Requirement: ACL activation by network mode
ACLs SHALL be active only in mirror-enabled modes. The launcher SHALL snapshot the project's ACLs at launch; changes during a session SHALL NOT affect it. An `offline` launch in a project with ACLs SHALL print one notice with the inactive ACL count and the mode that enables them, and SHALL open no external channel.

#### Scenario: Offline launch with ACLs
- **WHEN** the operator launches offline in a project with two ACLs
- **THEN** a notice states that 2 project ACLs are inactive and names `mirror` mode, and the session has no loopback gateway

#### Scenario: Change during a session
- **WHEN** the operator adds an ACL while a mirror session of that project runs
- **THEN** the running session keeps its launch snapshot and the next launch uses the new ACL

### Requirement: ACL startup announcement
Mirror-enabled launches SHALL print the active project ACLs after the active mirror profiles, giving each rule and its route count, or state that the project has no ACLs.

#### Scenario: Banner lists ACLs
- **WHEN** a mirror session starts in a project with the GitHub preset ACL
- **THEN** startup prints `github.com/yarilc/hull-core` with its 3 routes under the project ACL heading

### Requirement: Read-only enforcement of ACL routes
The trusted mirror SHALL serve active ACL routes at the loopback endpoint under `/acl/<host>/<path>`. It SHALL accept only bodyless `GET`/`HEAD` within an active route, with no query string. It SHALL use the existing verified HTTPS, trusted resolution, address validation, header filtering and credential stripping. Redirects SHALL be followed only to another active ACL route.

#### Scenario: Approved read
- **WHEN** the session requests `http://127.0.0.1:18081/acl/raw.githubusercontent.com/yarilc/hull-core/main/README.md`
- **THEN** the mirror fetches it over verified HTTPS and returns it without forwarding client credentials

#### Scenario: Write method or unapproved path
- **WHEN** the session sends `POST` to an ACL route, or `GET` for a path outside every active route
- **THEN** the mirror rejects it and the upstream receives no request

#### Scenario: Direct HTTPS stays denied
- **WHEN** a session process opens an HTTPS connection to an ACL host without the gateway
- **THEN** the connection is denied as for any other unapproved destination

### Requirement: In-session fetch helper
Mirror-enabled sessions SHALL provide `hull-fetch <https-url> [curl options]` on `PATH`, which rewrites an HTTPS URL to its local ACL route and performs the read. A URL outside every active ACL SHALL fail with a message naming `--hull-acl add` on the host.

#### Scenario: Helper reads an approved URL
- **WHEN** the session runs `hull-fetch https://raw.githubusercontent.com/yarilc/hull-core/main/README.md`
- **THEN** the file is printed through the gateway route

#### Scenario: Helper refuses an unapproved URL
- **WHEN** the session runs `hull-fetch https://example.com/`
- **THEN** it exits non-zero with guidance to add an ACL on the host and makes no request
