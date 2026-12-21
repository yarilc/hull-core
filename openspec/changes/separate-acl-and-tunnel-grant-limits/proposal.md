# Proposal

## Why

Read ACLs (`<store>/<key>.json`) and tunnel grants (`<store>/tunnel/<key>.json`) live in separate files of the host's shared `hull-acl` store so sibling wrappers at earlier `hull-ref` tags ignore tunnel grants and keep working (design D1 of `add-acl-tunnel-grants`). Because `add-acl-tunnel-grants` enforced a single combined limit of 64 entries across both files, an older wrapper that only reads `<store>/<key>.json` can legitimately add read ACLs up to 64 while tunnel grants exist in `tunnel/`, pushing the combined total above 64. When a newer wrapper then starts a mirror or provider session for that project, `network/mirror_policy.py` `acl_snapshot()` refuses the launch snapshot and the session fails. Separating the limits before tagging `hull-ref-21` eliminates this mixed-version failure before propagation to the six wrappers.

## What Changes

- Enforce independent per-kind limits of 64 entries per project: at most 64 read ACLs (`MAX_ACLS = 64`) and at most 64 tunnel grants (`MAX_TUNNELS = 64`).
- Remove the combined `len(acls) + len(tunnels) > MAX_ACLS` rejection in `network/mirror_policy.py` `acl_snapshot()` and `setup/acl.py` `check_capacity()`, keeping the independent 64-entry validation for each list (`acl_list()` and `tunnel_list()`), the cross-kind duplicate ID check, and the 256 KiB `MAX_ACL_SNAPSHOT` size bound.
- Make capacity error messages name the kind that reached its limit (`at most 64 read ACLs` vs `at most 64 tunnel grants`).
- Update `tests/test_acl.py` to cover independent 64-entry limits per kind, mixed-version stores with more than 64 combined entries, and the worst-case 64+64 snapshot size bound.
- Update `docs/templates/mirrors.md.tmpl` (and rendered `docs/mirrors.md`), `docs/network-contract.md`, and the unreleased `Tunnel grants` bullet in `CHANGELOG.md` to state the separate 64-entry limits.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `project-egress-acl`: Change the project capacity rules in `ACL rule validation` and `Tunnel grant validation` from a shared 64-entry combined limit to independent limits of at most 64 read ACLs and at most 64 tunnel grants per project.

## Impact

- **Shared code and tests:** `network/mirror_policy.py`, `setup/acl.py`, `tests/test_acl.py`. Because these are shared files (`SHARED_CODE` / `SHARED_TESTS`), the fix ships with the next `hull-ref-*` tag and propagates to the six wrappers together with `add-acl-tunnel-grants` and `always-start-session-engine`.
- **Documentation and release notes:** `docs/templates/mirrors.md.tmpl`, rendered `docs/mirrors.md`, `docs/network-contract.md`, `CHANGELOG.md` (`## [Unreleased]`).
- **Compatibility:** No change to the on-disk ACL file format, launch snapshot schema (`schema: 1`), `acl=<sha>` readiness identity, `MAX_ACL_SNAPSHOT` (256 KiB), proxy TLS/CONNECT enforcement, or older wrappers.
