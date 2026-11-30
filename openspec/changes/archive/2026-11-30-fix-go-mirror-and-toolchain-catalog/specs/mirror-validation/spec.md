# Spec Delta

## MODIFIED Requirements

### Requirement: Live mirror session validation
Both validators SHALL qualify and launch a `mirror` session verifying `CapEff=0`, `NoNewPrivs=1`, client settings (`PIP_INDEX_URL`, `npm_config_registry`, `GOPROXY`, `/opt/sandbox-egress/client/*`), direct egress denial, HTTP `403` controls, live `repomd.xml` HTTP `200` reads, clean-cache `npm install`, and adaptive live `go get` with `GOSUMDB=sum.golang.org` against `validate-mirror-langs` (`sumdb` `https://sum.golang.org/`). `--no-live`/`-NoLive` SHALL skip live fetches.

#### Scenario: Live mirror checks pass
- **WHEN** a validator runs against a prepared installation in `mirror` or `provider` mode with network access
- **THEN** mirror hardening, HTTP `403`/`200`, and fresh-cache `npm install` cases report `RESULT PASS`

#### Scenario: Adaptive live Go verification when Go is available
- **WHEN** a validator runs with live checks enabled and `go` is available on the session `PATH` (for example through the default `go` toolchain)
- **THEN** the session runs `go get golang.org/x/text@v0.21.0` with `GOSUMDB=sum.golang.org` against the narrow `golang.org/x/text` prefix and `https://sum.golang.org/` `sumdb`, confirming checksum-verified resolution and `RESULT PASS`
- **AND** when `go` is absent from the session `PATH`, the check reports `RESULT SKIP` cleanly

#### Scenario: Offline-only invocation skips live network checks
- **WHEN** the operator passes `--no-live` (or `-NoLive` on PowerShell)
- **THEN** live upstream verification, `repomd.xml` fetch, `npm install`, live `go get`, and nested DNF downloads report `RESULT SKIP` with an explicit reason while local preflight, boundary, hardening, HTTP `403`, and `offline` checks still run
