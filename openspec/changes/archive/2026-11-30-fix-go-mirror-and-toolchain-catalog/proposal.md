# Proposal

## Why

Live validation of `sandbox-ref-37` with the shipped Go toolchain revealed two defects in Go dependency mirroring and an operator/agent discoverability gap across the shipped toolchain catalog:

1. **Public Go checksum verification fails:** `https://proxy.golang.org/sumdb/sum.golang.org/supported` returns HTTP `404` because Google hosts the public checksum database separately at `https://sum.golang.org/`. Go therefore falls back to connecting directly to `https://sum.golang.org/lookup/...`, which fails closed (`502 Bad Gateway` in `provider` mode or unreachable in `mirror` mode) even after the module download itself succeeds through the mirror.
2. **Narrow Go `module_prefixes` break `go get` parent-prefix probes:** When `go get` resolves a package under a narrow approved prefix (such as `golang.org/x/text`), Go queries parent module candidates (`golang.org/x/@v/list`, `golang.org/@v/list`). Returning HTTP `403` for strict ancestors of an approved prefix causes Go to abort resolution as a fatal error instead of continuing to the approved child module.
3. **Toolchain catalog recipes lack mirror references and operator guidance:** All five language toolchain recipes (`go`, `maven3.9`, `python3.13`, `node24`, `rust`) still carry pre-`ref-37` notes claiming dependency downloads are blocked without mentioning `--container-mirror`, `--container-toolchain add` does not print recipe `registries`/`notes`, and `setup/mirror-catalog/` ships only RPM profiles (`rocky9`, `al2023`) with no opt-in public catalog entries for Maven Central, PyPI, npm, or crates.io.

## What Changes

- **Support an optional separate `sumdb` origin on Go mirror upstreams (`network/mirror_policy.py`, `network/mirror.py`):**
  - Accept an optional `"sumdb": {"base_url": "https://sum.golang.org/", "addresses": [...]}` object on `ecosystem: "go"` upstreams, validated with the same HTTPS, credential-free, and LAN address-scope rules (and rejecting LAN `addresses` in catalog entries).
  - When `"sumdb"` is configured, answer `/sumdb/sum.golang.org/supported` locally with HTTP `200` (no request to `proxy.golang.org`) and forward `/sumdb/sum.golang.org/latest`, `/sumdb/sum.golang.org/lookup/<approved-module>@<version>` (still enforced against `module_prefixes`), and `/sumdb/sum.golang.org/tile/...` over verified HTTPS to the approved `sumdb` origin, preserving `GOSUMDB=sum.golang.org` end-to-end.
  - Keep existing single-origin `/sumdb/sum.golang.org/...` forwarding unchanged when `"sumdb"` is absent (backward-compatible with corporate Go proxies).
  - Extend `--container-mirror verify` (`Client.verify`) on Go upstreams with `"sumdb"` to probe `sumdb.base_url + "latest"` and validate a `go.sum database tree` header in addition to the primary module index probe.
- **Return local HTTP `404` for Go parent-prefix discovery probes (`network/mirror.py`):**
  - For `@v/list` and `@latest` requests whose decoded module path is a strict path-segment ancestor of at least one approved `module_prefixes` entry, return a local HTTP `404` without contacting any upstream. Keep HTTP `403` for all unapproved modules, non-ancestors, `.info`/`.mod`/`.zip` downloads, and `sumdb/lookup` requests outside `module_prefixes`.
- **Add opt-in public language mirror catalog profiles (`setup/mirror-catalog/`, `setup/common.py`):**
  - Ship four reviewed public opt-in (`"default": false`) mirror profiles: `maven-central.json`, `pypi.json`, `npm.json`, and `crates-io.json`, and include them in `MIRROR_CATALOG` / `MANIFEST`.
  - Keep Go as an explicit operator profile (no wildcard Go catalog entry) because `module_prefixes` must be explicitly chosen by the operator; document a complete `proxy.golang.org` + `sum.golang.org` example in `docs/setup.md`.
- **Connect shipped toolchain recipes to dependency mirror guidance and profiles (`setup/toolchain-catalog/`, `setup/toolchains.py`, `setup/mirrors.py`):**
  - Update `maven3.9.json`, `python3.13.json`, `node24.json`, `rust.json`, and `go.json` with `registries` (`maven-central`, `pypi`, `npm`, `crates-io`, `go`) and accurate per-ecosystem dependency mirror `notes`.
  - Update `GUIDE` in `setup/toolchains.py` (`/toolchains/toolchains.md`) to summarize the active mirror client environment variables and `/opt/sandbox-egress/client/` configuration files.
  - Print declared `registries` and `notes` to stdout at the end of `--container-toolchain add <name|recipe.json>`.
  - In `setup/mirrors.py` `selection_snapshot()`, keep warning on stderr for uninstalled profiles named in workspace `.sandbox-mirrors.json`, while silently omitting uninstalled profiles declared only by default toolchain `registries`.
- **Extend end-to-end mirror validation (`tools/mirror-validate.sh`, `tools/mirror-validate.ps1`, `tests/test_mirror_validate.py`):**
  - Add `"sumdb": {"base_url": "https://sum.golang.org/"}` to `validate-mirror-langs`'s Go upstream so `verify` exercises both `proxy.golang.org` and `sum.golang.org`.
  - Add an adaptive live `go get golang.org/x/text@v0.21.0` check with `GOSUMDB=sum.golang.org` (skipped cleanly when `go` is absent from session `PATH` or under `--no-live`/`-NoLive`), proving both separate-origin `sumdb` verification and strict-ancestor `404` handling under a narrow prefix.

## Capabilities

### New Capabilities

*(None — extends existing durable capabilities.)*

### Modified Capabilities

- `dependency-mirror`: Add optional separate `sumdb` origin for Go upstreams (including local `/sumdb/sum.golang.org/supported` `200`, verified HTTPS forwarding for `latest`/`lookup`/`tile`, and dual-origin `verify`), local `404` for strict-ancestor Go discovery probes (`@v/list`, `@latest`), reviewed public opt-in catalog profiles for Maven Central, PyPI, npm, and crates.io, and silent omission of uninstalled toolchain-suggested `registries` (while preserving warnings for `.sandbox-mirrors.json`).
- `toolchain-library`: Declare optional mirror profile names (`registries`) and mirror-aware `notes` in the shipped language catalog recipes, document mirror client settings in `toolchains.md`, and print declared `registries` and `notes` to the operator upon `--container-toolchain add`.
- `mirror-validation`: Include Go `sumdb` verification in `validate-mirror-langs` and add an adaptive live `go get` checksum-verified session check in `tools/mirror-validate.sh` and `tools/mirror-validate.ps1`.

## Impact

- **Shared files (will produce a new reference tag `sandbox-ref-38` for wrapper propagation):** `network/mirror.py`, `network/mirror_policy.py`, `setup/common.py`, `setup/mirrors.py`, `setup/toolchains.py`, `setup/toolchain-catalog/{go,maven3.9,node24,python3.13,rust}.json`, `setup/mirror-catalog/{maven-central,pypi,npm,crates-io}.json` (added), `tests/test_dependency_mirror.py`, `tests/test_mirror_profiles.py`, `tests/test_toolchains.py`.
- **Reference-only files:** `tools/mirror-validate.sh`, `tools/mirror-validate.ps1`, `tests/test_mirror_validate.py`, `docs/setup.md`, `docs/validation.md`, `docs/network-contract.md`.
- **Compatibility & operator impact:** Backward-compatible with existing Go mirror profiles (no `sumdb` keeps single-origin behavior), existing `.sandbox-mirrors.json` files, and existing toolchain libraries. Because `network/mirror.py` and `network/mirror_policy.py` are copied into the proxy image and digested by qualification, operators adopting `sandbox-ref-38` will rerun `--container-setup` (with proxy image refresh) and re-add catalog toolchains if they want the updated `notes`/`registries` in `toolchains.md`.
