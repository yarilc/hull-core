## MODIFIED Requirements

### Requirement: Restricted sessions have no direct external path
Offline sessions SHALL have only their own loopback services. Mirror-enabled sessions SHALL reach approved read-only upstreams through the trusted mirror and approved CONNECT destinations through the trusted proxy frontend. Restricted sessions SHALL have no direct Internet route or secondary unrestricted attachment and SHALL deny host, LAN, metadata, other sessions, and proxy administration access. Unsupported enforcement SHALL stop startup before the agent runs.

#### Scenario: Direct connection attempts
- **WHEN** a restricted session tries direct IPv4/IPv6 sockets, host aliases, host gateway, private destinations, or a second session
- **THEN** those connections fail independently of client proxy settings

#### Scenario: Host or shared namespace defaults
- **WHEN** engine defaults would share host PID/IPC namespaces or those of another container
- **THEN** the restricted launch explicitly selects private namespaces and exposes no host process or IPC handles
- **AND** the proxy remains outside the agent's PID/IPC domains

#### Scenario: Backend cannot enforce isolation
- **WHEN** the selected rootless backend/version or resource setup cannot establish the required boundary
- **THEN** startup fails with a diagnostic and cleans up owned resources without starting the agent

#### Scenario: Mirror session with no provider
- **WHEN** a qualified mirror session starts with an approved upstream profile in a project without tunnel grants
- **THEN** approved dependency reads are reachable through the mirror
- **AND** the CONNECT frontend denies and records every CONNECT, and direct external connections and proxy administration are unavailable

#### Scenario: Mirror session with a tunnel grant
- **WHEN** a qualified mirror session starts in a project with a tunnel grant for `github.com`
- **THEN** a CONNECT to `github.com:443` with a matching TLS server name is admitted
- **AND** a CONNECT to any other destination is denied, and direct external connections still fail

### Requirement: Client compatibility does not establish enforcement
In mirror and provider modes, the shared session helper SHALL set consistent uppercase/lowercase HTTP/HTTPS proxy values and narrowly scoped loopback bypasses, clearing conflicting inherited and image defaults including alternate proxy variables. Unsetting or ignoring them SHALL NOT create a direct route. TLS trust SHALL preserve the existing single-file opt-in host CA contract in every mode.

#### Scenario: Client bypass and incompatible transport
- **WHEN** a command clears proxy variables, uses a wildcard bypass, or requires an unsupported transport
- **THEN** direct egress still fails and no automatic direct fallback or TLS relaxation occurs

#### Scenario: Mirror session client settings
- **WHEN** a mirror session starts
- **THEN** the HTTP and HTTPS proxy variables point at the CONNECT frontend
- **AND** the loopback bypass keeps the mirror routes and `hull-fetch` on the local endpoint

#### Scenario: Offline session client settings
- **WHEN** an offline session starts
- **THEN** no proxy variable is set and inherited or image proxy variables are cleared

#### Scenario: Host CA off and on
- **WHEN** an offline session runs with host CA trust unset and then enabled with `1`
- **THEN** the first run has no host CA mount or wrapper CA variables
- **AND** the second has only the read-only bundle at `/hull-home/ca/bundle.pem` and the four existing CA variables pointing there

### Requirement: Credential-free local enforcement qualification
Each restricted installation SHALL pass a bounded credential-free gate through its production launch and guard path before ordinary use. The qualified code identity SHALL include the shared launcher core and the agent launcher part, so a change to either invalidates the report. Required denial checks SHALL have controlled positive controls or demonstrate explicit enforcing syscall rejection. Missing fixtures, unrelated connectivity failure, skipped required checks and unavailable transport evidence SHALL fail qualification.

#### Scenario: Mandatory IP and IPC controls
- **WHEN** offline, mirror or provider mode is qualified
- **THEN** the gate verifies direct IPv4/IPv6 denial, no external DNS/UDP path, denial of existing and late external Unix endpoints and host-bind socket publication, and denial of alternate socket families and pair retargeting
- **AND** actual loopback and permitted connected-pair data exchange, descendant enforcement and ordinary caller-owned file persistence succeed
- **AND** controlled host endpoints are reachable by an unconfined positive control when the denial depends on a listening peer

#### Scenario: Provider boundary qualification
- **WHEN** provider mode is qualified
- **THEN** controlled TLS endpoints exercise matching CONNECT/SNI with certificate verification, mismatched-SNI zero-byte rejection, denied authority and fail-closed channel/proxy loss through the production guard, relay and proxy
- **AND** isolated fixture policy and certificates never modify production host inventories, private-address exclusions or CA defaults

#### Scenario: Probe or ordinary smoke is insufficient
- **WHEN** only an ABI query, socket creation result, version query or the previous smoke check succeeds
- **THEN** no successful qualification report is issued
- **AND** ordinary restricted startup remains blocked

#### Scenario: Host kernel without IPv6
- **WHEN** the engine host has no IPv6 support, observed as a missing `/proc/sys/net/ipv6` and `EAFNOSUPPORT` on `AF_INET6` socket creation
- **THEN** the gate uses an IPv4-only positive-control network and peer
- **AND** the IPv6 denial is evidenced by `EAFNOSUPPORT` on `AF_INET6` socket creation in both the unconfined control and the guarded probe
- **AND** every other required check, including the IPv4 positive controls and denials, runs unchanged

#### Scenario: Inconsistent IPv6 evidence
- **WHEN** the detected IPv6 state is neither clearly present nor clearly absent, or the fixture network, peer addresses, control or guarded probe contradict it
- **THEN** qualification fails without a report and without falling back to the other path

#### Scenario: IPv6 state is bound to the report
- **WHEN** a report was issued for one IPv6 state and the host later runs with the other state
- **THEN** the report is stale and restricted startup requires requalification

#### Scenario: Launcher core changed after qualification
- **WHEN** `launcher/core.sh` or `agent/launcher.sh` differs from the one recorded in the report
- **THEN** ordinary restricted startup requires requalification

#### Scenario: Mirror boundary qualification
- **WHEN** mirror or provider mode is qualified
- **THEN** a protected fixture independently demonstrates an approved read through the production guard, relay and trusted service, and denial of writes, disallowed routes and client credentials at the upstream
- **AND** fixture policy and trust inputs remain isolated from production inputs, offline mode has no CONNECT frontend, and loss of the trusted peer fails closed
- **AND** reports bind the installed mirror implementation, protocol and fixture revisions

#### Scenario: Mirror CONNECT qualification
- **WHEN** mirror mode is qualified
- **THEN** controlled TLS endpoints exercise a CONNECT admitted by an isolated fixture destination in the session allowlist with matching SNI and certificate verification, mismatched-SNI zero-byte rejection and denial of an authority outside the allowlist, through the production guard, relay and proxy
- **AND** the fixture destination never enters a project ACL store, and production tunnel grants never enter the report
