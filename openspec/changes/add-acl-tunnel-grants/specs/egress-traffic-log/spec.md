## ADDED Requirements

### Requirement: Denied destination summary
`--hull-netlog --denied` SHALL summarize the denied records of the log the command selects, with `--session <n>` and `--json` as for the record view and `--follow` refused. Groups SHALL be by kind, host and port, with count, first and last time and reason codes. A group of CONNECT denials by policy for a valid hostname on port 443 SHALL show `--hull-acl add --tunnel <host>`; any other group SHALL state why a tunnel grant cannot admit it. The command SHALL change no ACL.

#### Scenario: Summary with a suggested grant
- **WHEN** the selected log holds 14 CONNECT denials of `github.com:443` with `policy-denied`
- **THEN** the summary prints one group for `github.com:443` with count 14, its first and last time, the reason and `--hull-acl add --tunnel github.com`

#### Scenario: Denials a tunnel grant cannot admit
- **WHEN** the selected log holds a CONNECT denial with `unsafe-address`, a CONNECT denial of `example.org:8443` with `policy-denied`, a TLS server-name rejection and a denied mirror route
- **THEN** each group states its reason (private address, port other than 443, TLS rejection, or a mirror or ACL route) and none shows a grant command

#### Scenario: Host granted after the session
- **WHEN** a summarized host already has a tunnel grant in the project's current ACLs
- **THEN** its group is marked as granted and shows no grant command

#### Scenario: Log without denials
- **WHEN** the selected log holds no denied record
- **THEN** the command states that the log has no denials and exits successfully

#### Scenario: Machine-readable summary
- **WHEN** the operator runs `--hull-netlog --denied --json`
- **THEN** each group is printed as one JSON object with its kind, host, port, count, first and last time, reasons and suggested command or explanation

#### Scenario: Follow is refused
- **WHEN** the operator runs `--hull-netlog --denied --follow`
- **THEN** the command fails with usage guidance and reads no log

## MODIFIED Requirements

### Requirement: Trusted session traffic records
In mirror-enabled modes the trusted proxy SHALL append one JSON record per mirror or ACL request and per CONNECT tunnel to a session traffic log on host storage that the session cannot write. A record SHALL give time, kind (`mirror`, `acl`, `connect`), profile or ACL ID, method, host, port, sanitized path, outcome, status, bytes in each direction, duration and reason code. A CONNECT admitted by a tunnel grant SHALL carry that grant's ACL ID.

#### Scenario: Allowed and denied reads are recorded
- **WHEN** a session reads an approved ACL path and then requests a path outside every ACL
- **THEN** the log holds an allowed record with status and bytes and a denied record with its reason code

#### Scenario: Tunnel record names its grant
- **WHEN** a mirror session opens and closes a tunnel to a host through its tunnel grant
- **THEN** the log holds `connect` records with that grant's ACL ID, the host, port 443, the outcome, bytes in each direction and duration, and no path

#### Scenario: Denied CONNECT in a mirror session
- **WHEN** a mirror session of a project without tunnel grants runs a client that honors the proxy variables against `https://example.com/`
- **THEN** the log holds a denied `connect` record with host `example.com`, port 443 and `policy-denied`

#### Scenario: Session cannot alter the log
- **WHEN** a session process tries to write or truncate the traffic log
- **THEN** no path to the log is writable from the session
