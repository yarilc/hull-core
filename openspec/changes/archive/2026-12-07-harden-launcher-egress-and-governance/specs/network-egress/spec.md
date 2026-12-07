# network-egress Spec Delta

## MODIFIED Requirements

### Requirement: Trusted bootstrap and descriptor hygiene
Restricted startup SHALL use a protected native bootstrap that establishes confinement before untrusted loaders, interpreters, or hooks execute, closing unrelated descriptors and leaving no unconfined supervisor. Only validated standard I/O and the confined relay's verified preconnected egress channel SHALL survive preparation. The relay process SHALL run non-dumpable (`PR_SET_DUMPABLE=0`) and not as a direct child of the untrusted application so `/proc/<pid>/mem` cannot hijack its descriptor.

#### Scenario: Early execution or descriptor injection
- **WHEN** image/workspace/state settings attempt pre-policy execution, an unexpected descriptor is inherited, or bootstrap identity/rule installation is invalid
- **THEN** startup rejects the condition or closes the unauthorized descriptor before any agent-controlled sentinel executes
- **AND** connected host sockets cannot bypass the policy through inherited handles, descriptor transfer, or asynchronous I/O paths

#### Scenario: Relay channel for mirror or provider mode
- **WHEN** a restricted startup in mirror or provider mode establishes an egress relay
- **THEN** only ordinary validated standard I/O and the confined relay's verified preconnected egress data channel survive preparation
- **AND** the confined application cannot open `/proc/<relay_pid>/mem` to inspect or modify the relay process

### Requirement: Trusted DNS and connection-time address validation
Only trusted infrastructure SHALL resolve approved upstream names. Each connection SHALL use an address validated against denied IPv4/IPv6 special, private, loopback, link-local, site-local (`fec0::/10`), and metadata ranges without a second unchecked resolution. An approved mirror LAN exception SHALL apply only to its exact upstream scope. Restricted agents SHALL have no external DNS, UDP/QUIC, or alternate direct transport path.

#### Scenario: Rebinding and mixed address records
- **WHEN** an approved name resolves or changes to a forbidden IPv4/IPv6 address, including mapped IPv4, deprecated site-local `fec0::/10`, or a mixed public/private answer
- **THEN** the proxy refuses that connection without connecting to the forbidden address

#### Scenario: Arbitrary DNS and alternate transports
- **WHEN** a tool sends DNS queries, UDP, QUIC, or traffic to a resolver or unapproved HTTPS destination
- **THEN** the traffic cannot leave the restricted session
- **AND** necessary local name handling does not forward arbitrary agent-selected names upstream
