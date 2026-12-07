# network-egress Spec Delta

## ADDED Requirements

### Requirement: Profile-declared forwarded environment variables and symmetric limits
`agent/profile.json` SHALL support up to 64 `native.protected_env` entries, 16 `auth` methods, 128 hosts per method (matching `policy.py`), and an optional `native.forwarded_env` list (up to 64 exact names or `PREFIX_` prefixes) declaring host variables that macOS and Windows entries may forward. Neutral protected variables and transport prefixes SHALL be rejected in `native.forwarded_env`.

#### Scenario: Profile declares forwarded_env and more than 32 protected variables
- **WHEN** `agent/profile.json` declares 40 entries in `native.protected_env`, 40 hosts in an `auth` method, and `OPENCODE_` in `native.forwarded_env`
- **THEN** `agent_profile.load()` accepts the profile and exposes `forwarded_env` and `forwarded_env_prefixes`

#### Scenario: Neutral or transport variable rejected in forwarded_env
- **WHEN** `agent/profile.json` includes `PATH`, `LD_`, `PODMAN_`, or `CONTAINERS_` in `native.forwarded_env`
- **THEN** `agent_profile.load()` fails naming `native.forwarded_env`
