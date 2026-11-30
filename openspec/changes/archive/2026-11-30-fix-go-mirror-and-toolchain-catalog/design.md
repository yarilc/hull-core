# Design

## Context

See [proposal.md](proposal.md) for the defects observed during live Go validation of `sandbox-ref-37` and the toolchain catalog discoverability gap.

Today in `sandbox-container`:
- `network/mirror.py` already validates `/sumdb/sum.golang.org/{supported,latest,lookup/<module>@<version>,tile/...}` routes in `go_route()`, but always attaches them to `upstream['base_url']`. Public `https://proxy.golang.org/` returns `404` on `/sumdb/sum.golang.org/supported`, causing `go` to fall back to a direct `https://sum.golang.org/lookup/...` connection that fails closed in restricted sessions.
- `network/mirror.py` rejects any Go path whose decoded module does not match `module == prefix or module.startswith(prefix + '/')` with `Rejected('go-module-denied')` (HTTP `403`). Real `go get` sends parallel `@v/list` / `@latest` probes for every parent path segment of a target package; Go treats HTTP `403` on a parent probe as fatal rather than skipping that candidate as it does on HTTP `404`.
- `setup/common.py` exports `MIRROR_CATALOG = ('setup/mirror-catalog/rocky9.json', 'setup/mirror-catalog/al2023.json')`, and `setup/toolchain-catalog/{go,maven3.9,python3.13,node24,rust}.json` carry pre-`ref-37` notes without `registries`.
- `setup/mirrors.py` `selection_snapshot()` treats uninstalled workspace names and uninstalled toolchain `registries` identically, printing a missing-profile warning to stderr for both.
- `setup/toolchains.py` `main()` prints only `Added toolchain <name> to <library>` after `add`, without echoing declared `registries` or `notes`.

## Goals / Non-Goals

**Goals:**
- Make real `go get` with full `GOSUMDB=sum.golang.org` verification work through the dependency mirror against public `https://proxy.golang.org/` + `https://sum.golang.org/`, including under narrow `module_prefixes` such as `["golang.org/x/text"]`.
- Preserve 100% backward compatibility with existing single-origin Go mirror profiles (e.g., corporate Athens/Artifactory proxies serving `/sumdb/sum.golang.org/` natively).
- Ship reviewed opt-in (`default: false`) public mirror catalog profiles for Maven Central, PyPI, npm, and crates.io, and surface clear mirror guidance and profile links from every language toolchain recipe both to the operator (`--container-toolchain add`) and to the agent (`/toolchains/toolchains.md`).
- Keep sessions quiet when operators install default language toolchains without installing their optional mirror profiles, while still warning on uninstalled names explicitly requested in `.sandbox-mirrors.json`.
- Cover live `go get` + `GOSUMDB=sum.golang.org` end-to-end in `tools/mirror-validate.sh` and `tools/mirror-validate.ps1`.

**Non-Goals:**
- Shipping a wildcard public Go catalog profile (Go `module_prefixes` remain an explicit operator decision).
- Allowing toolchain recipes to declare upstream URLs, credentials, or network modes.
- Changing `MUX_PROTOCOL`, `GUARD_REVISION`, `TLS_ENFORCEMENT`, `Containerfile`, `network/guard.c`, or Windows shim scripts (`launcher/windows/`).

## Decisions

### D1: Dedicated optional `sumdb` object on Go upstreams (rather than overloading `artifact_bases`)
- **Choice:** Allow an optional `"sumdb": {"base_url": "https://sum.golang.org/", "addresses": [...]}` field on `ecosystem: "go"` upstreams in `network/mirror_policy.py`, validated via the existing `prefix_config(entry, catalog=catalog)` helper and `fields(entry, ('base_url',), ('addresses',))`. Reject `"sumdb"` on non-Go ecosystems.
- **Rationale:** `sum.golang.org` is a checksum database with its own route contract (`latest`, `lookup/<module>@<version>`, `tile/...`), distinct from package artifact prefixes used by PyPI/npm/Cargo/RPM (`artifact_bases`). A named `"sumdb"` field is unambiguous in operator JSON, prevents accidental mixing with `artifacts/<n>/` routes, and cleanly supports optional LAN `addresses` for private Go sumdb mirrors.
- **Alternative considered:** Reusing `artifact_bases[0]` for Go `sumdb`. Rejected because `artifact_bases` implies rewritten download links under `/artifacts/0/`, whereas Go clients address sumdb under the fixed `GOPROXY` protocol path `/sumdb/sum.golang.org/...`.

### D2: Local synthetic `Route.local_status` for `/sumdb/sum.golang.org/supported` and Go strict-ancestor discovery probes
- **Choice:** Add an optional `local_status: int | None = None` field to `mirror.Route`:
  1. When `upstream` declares `'sumdb'`:
     - `sumdb/sum.golang.org/supported` returns `Route(..., local_status=200)`.
     - `sumdb/sum.golang.org/{latest, lookup/..., tile/...}` still passes `go_route` (enforcing `module_prefixes` on `lookup`), strips `'sumdb/sum.golang.org/'`, and returns a `Route` targeting `{**upstream, 'base_url': sumdb['base_url'], 'addresses': sumdb.get('addresses'), 'sumdb_origin': True}`.
     - In `redirect_route()`, if `destination.upstream.get('sumdb_origin')`, redirect targets on the `sumdb` origin are re-validated through `go_route(['sumdb', 'sum.golang.org', *suffix], destination.upstream)` and stripped back to the `sumdb` path (never permitting redirects off the approved `sumdb` origin or outside `module_prefixes`).
  2. For Go `@v/list` and `@latest` requests only:
     - If `go_module(module_parts, upstream)` fails because the module is not approved, check `is_go_module_ancestor(module_parts, upstream)` (`all(GO_MODULE_SEGMENT)` and `any(prefix.startswith(module + '/') for prefix in upstream['module_prefixes'])`).
     - If true, return `Route(..., local_status=404)`.
     - `.info`, `.mod`, `.zip`, `sumdb/lookup`, and all non-ancestor unapproved modules still raise `Rejected('go-module-denied')` (HTTP `403`).
  3. In `Client.transfer()`: if `destination.local_status is not None`, immediately write `response_head((destination.local_status, {}, 0, False))` and return without DNS lookup, TCP connect, or cache interaction.
- **Rationale:** Zero upstream traffic for `supported` and ancestor probes; zero changes to `network/proxy.py` or `network/relay.py` wire framing; `Client.transfer()` already owns response generation once `mirror.route()` authorizes the request.
- **Alternative considered:** Handling `404`/`200` inside `network/proxy.py` via custom exception subclasses. Rejected because keeping all HTTP mirror semantics inside `network/mirror.py` preserves single-module unit testability (`RequestTests`, `UpstreamTests`, `ConfinedTransportTests`) and leaves `network/proxy.py` untouched.

### D3: Dual-origin host verification for Go upstreams with `sumdb`
- **Choice:** In `Client.verify()` (`network/mirror.py`), after verifying the primary Go module index probe (`probe_path` or `module_prefixes[0]/@v/list`), if `'sumdb'` is present on the Go upstream, fetch `sumdb['base_url'] + 'latest'` using the same verified HTTPS/DNS/`addresses` client and verify HTTP `200` with an ASCII body starting with `'go.sum database tree\n'` (bounded by `MAX_INDEX`).
- **Rationale:** Confirms both `proxy.golang.org` and `sum.golang.org` reachability and TLS trust on host Python 3.9+ during `--container-mirror verify`, catching proxy/CA/firewall failures before a session starts.

### D4: Four reviewed opt-in language mirror catalog profiles (`default: false`); Go remains operator-defined
- **Choice:** Add four files under `setup/mirror-catalog/` and register them in `setup/common.py` `MIRROR_CATALOG`:
  - `maven-central.json`: `central` (`maven`, `https://repo1.maven.org/maven2/`)
  - `pypi.json`: `pypi` (`pypi`, `https://pypi.org/`, `artifact_bases: [{"base_url": "https://files.pythonhosted.org/packages/"}]`)
  - `npm.json`: `registry` (`npm`, `https://registry.npmjs.org/`, `probe_path: "ms"`)
  - `crates-io.json`: `crates` (`cargo`, `https://index.crates.io/`, `artifact_bases: [{"base_url": "https://static.crates.io/crates/"}]`)
- **Rationale:** All four have canonical, single-origin (or fixed split-origin) public registries already verified live during `sandbox-ref-37` across Rocky 9, WSL, and Windows. Go is excluded from the public catalog because `module_prefixes` is an explicit operator trust decision; `docs/setup.md` provides a complete copy-ready operator example including `"sumdb": {"base_url": "https://sum.golang.org/"}`.

### D5: Separate warning behavior for `.sandbox-mirrors.json` vs. toolchain `registries`
- **Choice:** In `setup/mirrors.py` `selection_snapshot(workspace, mounts, toolchains, env)`:
  - Iterate `defaults` and `requested` (from `.sandbox-mirrors.json`): keep printing `Mirror profile <name> is not installed.` to stderr for any uninstalled profile named in `requested`.
  - Iterate `toolchains` (from eligible default toolchain `registries`): if installed and not already selected, activate and log `mirror profile=<name> revision=<rev>`; if not installed, omit silently without stderr warning.
- **Rationale:** Shipped default toolchains (`maven3.9`, `rust`, `go`) will now declare `registries` (`maven-central`, `crates-io`, `go`). Operators who use those toolchains offline or with vendored dependencies must not see noisy missing-profile warnings on every launch, whereas a workspace `.sandbox-mirrors.json` naming a missing profile is an explicit project request that should still warn.

### D6: Toolchain recipe `notes`, `registries`, `GUIDE`, and `--container-toolchain add` output
- **Choice:**
  - Update `setup/toolchain-catalog/{go,maven3.9,python3.13,node24,rust}.json` to declare `"registries"` and replace the pre-`ref-37` note with concise (<= 300 chars) mirror instructions naming the exact profile/client setting.
  - Update `GUIDE` in `setup/toolchains.py` so `/toolchains/toolchains.md` lists active mirror client env vars and `/opt/sandbox-egress/client/` paths.
  - After `add(library, args[0], env)` succeeds in `setup/toolchains.py` `main()`, read the installed manifest (`library / path.name / 'toolchain.json'`) and print `Mirror profiles: ...` (when `registries` is non-empty) and `Note: ...` lines to stdout.
- **Rationale:** Closes both sides of the discoverability gap: the operator sees the exact `--container-mirror add ...` instruction immediately upon adding a toolchain, and the agent sees the exact mirror client instructions in `/toolchains/toolchains.md`.

### D7: Adaptive live `go get` check in `tools/mirror-validate.{sh,ps1}`
- **Choice:** Add `"sumdb": {"base_url": "https://sum.golang.org/"}` to `validate-mirror-langs` in both validators, and add `CHECK_LIVE_GO` inside `check-mirror.sh`:
  - Under `--no-live` / `-NoLive`: `SKIP`.
  - When `command -v go` succeeds in the `mirror` session: create a scratch directory inside `$workspace`, run `go mod init example.com/validate && go get golang.org/x/text@v0.21.0` with `GOSUMDB=sum.golang.org` and `GOTMPDIR` in the scratch dir (no `GOSUMDB=off`), assert exit `0` and `golang.org/x/text v0.21.0` in `go.sum`, then remove the scratch dir.
  - When `go` is absent from session `PATH`: `SKIP` (`go unavailable in session PATH`).
- **Rationale:** Exercises BOTH the separate `sum.golang.org` origin and strict-ancestor `404` probes (since `validate-mirror-langs` approves only the narrow 3-segment prefix `golang.org/x/text`) against real Google endpoints whenever the `go` toolchain is installed, without breaking hosts that have not installed `go`.

## Risks / Trade-offs

- **Risk:** Strict-ancestor `404` handling might accidentally mask an unauthorized fetch if applied too broadly.
  → **Mitigation:** Restrict local `404` strictly to Go `@v/list` and `@latest` routes whose segment-validated module path is a strict prefix of at least one approved `module_prefixes` entry (`prefix.startswith(module + '/')`); keep HTTP `403` for `.info`, `.mod`, `.zip`, `sumdb/lookup`, and all non-ancestor paths, and assert all of these in `tests/test_dependency_mirror.py`.
- **Risk:** Existing tests (`tests/test_mirror_profiles.py`, `tests/test_toolchains.py`, `tests/test_mirror_validate.py`) assert the exact 2-entry `MIRROR_CATALOG` set (`rocky9`, `al2023`) or specific `add` stdout / stub markers.
  → **Mitigation:** Update those test expectations explicitly in the same change and run host Python 3.11, `docgen` Python 3.12, and Rocky 9 Python 3.9 suites before tagging.
- **Risk:** Updating `setup/toolchain-catalog/*.json` does not automatically rewrite already-installed entries in operators' `~/.local/share/sandbox-toolchains/`.
  → **Mitigation:** Document in `docs/setup.md` / release notes that existing installations can refresh catalog metadata by rerunning `--container-toolchain add <name>` (atomic replacement).

## Migration Plan

1. Implement and validate all changes in `sandbox-container`, merge to `main`, and cut annotated tag `sandbox-ref-38`.
2. Propagate `sandbox-ref-37 -> sandbox-ref-38` to the five sibling wrappers via `tools/propagate.py` (no wrapper-specific `Containerfile` or `network/guard.c` changes needed; proxy image refresh via `--container-setup` picks up the updated `network/mirror.py` and `network/mirror_policy.py` and new `setup/mirror-catalog/` files).
3. Rollback: keep the previous release under `~/.local/lib/<wrapper>/releases/` (standard managed setup rollback) or revert to `sandbox-ref-37` if a regression is found before propagation.
