## MODIFIED Requirements

### Requirement: ACL rule validation
An ACL rule SHALL name an `https` origin with an exact DNS hostname, optional port and a normalized path prefix ending at a segment boundary. Wildcards, IP literals, userinfo, query strings, fragments, `.`/`..` segments, unsafe encoding and non-HTTPS schemes SHALL be rejected. A project SHALL hold at most 64 read ACLs, counted separately from its tunnel grants.

#### Scenario: Rejected rule shapes
- **WHEN** the operator adds `*.github.com`, `http://example.org/`, `https://10.0.0.1/` or `https://user@example.org/a?b`
- **THEN** the command fails naming the violated rule and stores nothing

#### Scenario: Prefix is matched on segment boundaries
- **WHEN** an ACL grants `https://raw.githubusercontent.com/yarilc/hull-core/`
- **THEN** a request under `/yarilc/hull-core-evil/` is denied

#### Scenario: Read ACL limit is independent of tunnel grants
- **WHEN** a project holds 64 read ACLs
- **THEN** adding a 65th read ACL fails naming the 64-read-ACL limit and stores nothing
- **AND** adding a tunnel grant for that project still succeeds while the project holds fewer than 64 tunnel grants

### Requirement: Tunnel grant validation
A tunnel grant SHALL name one exact DNS hostname, normalized to lower case without a trailing dot, and SHALL grant CONNECT to that host on port 443 only. Schemes, paths, ports, wildcards, IP literals, userinfo and invalid hostnames SHALL be rejected. A project SHALL hold at most 64 tunnel grants, counted separately from its read ACLs, and a grant the project already holds SHALL be refused.

#### Scenario: Rejected tunnel shapes
- **WHEN** the operator runs `--hull-acl add --tunnel` with `https://github.com`, `github.com:8443`, `*.github.com`, `140.82.112.3`, `github.com/owner` or `user@github.com`
- **THEN** the command fails naming the violated rule and stores nothing

#### Scenario: Hostname is normalized
- **WHEN** the operator adds the tunnel grant `GitHub.com.`
- **THEN** the stored grant names `github.com` on port 443

#### Scenario: Duplicate tunnel grant
- **WHEN** the operator adds a tunnel grant for `github.com` to a project that already holds one
- **THEN** the command fails stating that the grant is already stored, and the project's ACLs are unchanged

#### Scenario: Read ACL and tunnel grant for the same host
- **WHEN** a project holds the read ACL `https://github.com/` and the operator adds a tunnel grant for `github.com`
- **THEN** both are stored with different IDs and each can be removed alone

#### Scenario: Tunnel grant limit is independent of read ACLs
- **WHEN** a project holds 64 tunnel grants
- **THEN** adding a 65th tunnel grant fails naming the 64-tunnel-grant limit and stores nothing
- **AND** adding a read ACL for that project still succeeds while the project holds fewer than 64 read ACLs

#### Scenario: Launch snapshot accepts full limits of both kinds
- **WHEN** a project holds 64 read ACLs (including entries written by a sibling wrapper at an earlier reference) and up to 64 tunnel grants
- **THEN** mirror and provider launches accept the launch snapshot and activate all stored read ACLs and tunnel grants
