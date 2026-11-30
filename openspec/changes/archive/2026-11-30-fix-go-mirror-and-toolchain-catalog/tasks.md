# Tasks

## 1. Go Separate Sumdb Origin and Parent-Prefix Discovery Probes

- [x] 1.1 Extend `network/mirror_policy.py` to accept an optional `sumdb` object (`base_url`, optional LAN `addresses`) on `ecosystem: "go"` upstreams using `prefix_config(..., catalog=catalog)` and reject `sumdb` on non-Go ecosystems; add unit tests in `tests/test_mirror_profiles.py` covering valid public/LAN `sumdb`, catalog LAN refusal, and non-Go rejection, and verify `python3 -m unittest tests.test_mirror_profiles` passes.
- [x] 1.2 Extend `network/mirror.py` (`Route.local_status`, `route()`, `go_route()`, `redirect_route()`, `Client.transfer()`, `Client.verify()`) so that when a Go upstream declares `sumdb`: `/sumdb/sum.golang.org/supported` returns local HTTP `200` with zero upstream calls, `/sumdb/sum.golang.org/{latest,lookup/<approved>@<ver>,tile/...}` forwards over verified HTTPS to the approved `sumdb` origin (still enforcing `module_prefixes` on `lookup` and keeping redirects pinned to `sumdb`), and `Client.verify()` probes both the Go module index and `sumdb` `latest` (`go.sum database tree\n`). Verify backward compatibility when `sumdb` is absent via unit and confined-transport tests in `tests/test_dependency_mirror.py`.
- [x] 1.3 Extend `network/mirror.py` so Go `@v/list` and `@latest` requests whose segment-validated module path is a strict path-segment ancestor of an approved `module_prefixes` entry return local HTTP `404` with zero upstream calls, while `.info`, `.mod`, `.zip`, `sumdb/lookup`, and non-ancestor unapproved paths remain rejected with HTTP `403`. Add positive and negative unit/transfer tests in `tests/test_dependency_mirror.py` and verify `PYTHONPATH=tests python3 -m unittest tests.test_dependency_mirror` passes.

## 2. Public Language Mirror Catalog Profiles and Quiet Toolchain Selection

- [x] 2.1 Add reviewed public opt-in (`default: false`) mirror profiles `setup/mirror-catalog/maven-central.json`, `setup/mirror-catalog/pypi.json`, `setup/mirror-catalog/npm.json`, and `setup/mirror-catalog/crates-io.json`, and add them to `MIRROR_CATALOG` in `setup/common.py`. Update `tests/test_mirror_profiles.py::LibraryTests.test_release_catalog_uses_reviewed_public_rpm_prefixes` (and add assertions for all 6 catalog entries, split `artifact_bases`, and `probe_path`) and verify `tests.test_mirror_profiles` passes.
- [x] 2.2 Update `setup/mirrors.py::selection_snapshot()` so uninstalled names from workspace `.sandbox-mirrors.json` continue warning on stderr while uninstalled names declared only by default toolchain `registries` are omitted silently. Add unit tests in `tests/test_mirror_profiles.py` confirming both paths (warning for `.sandbox-mirrors.json`, silent omission for uninstalled toolchain `registries`, activation when installed) and verify `tests.test_mirror_profiles` passes.

## 3. Toolchain Catalog Mirror Guidance and Operator Output

- [x] 3.1 Update `setup/toolchain-catalog/{go,maven3.9,python3.13,node24,rust}.json` to declare optional `registries` (`go`, `maven-central`, `pypi`, `npm`, `crates-io`) and replace the pre-`ref-37` note with concise (<= 300 chars) mirror usage notes for both operator and agent. Verify all catalog recipes pass `tests/test_toolchains.py::ToolchainTests.test_release_catalog_is_pinned_and_installed` and schema/length validation.
- [x] 3.2 Update `setup/toolchains.py` (`GUIDE` in `toolchains.md` and `main()` after `add`) so `/toolchains/toolchains.md` summarizes active mirror client env vars and `/opt/sandbox-egress/client/` paths, and `--container-toolchain add <name|recipe.json>` prints declared `Mirror profiles:` and `Note:` lines to stdout. Add unit tests in `tests/test_toolchains.py` verifying `toolchains.md` content and `add` stdout output, and verify `tests.test_toolchains` passes.
- [x] 3.3 Update `docs/setup.md` (Dependency mirror profiles section) to document the four new language catalog profiles (`maven-central`, `pypi`, `npm`, `crates-io`), the Go `sumdb` field with a complete `proxy.golang.org` + `sum.golang.org` operator profile example, quiet omission of uninstalled toolchain `registries`, and refreshing existing installed catalog toolchains via `--container-toolchain add <name>`. Verify `git diff --check` is clean.

## 4. End-to-End Mirror Validation Scripts

- [x] 4.1 Update `tools/mirror-validate.sh` and `tools/mirror-validate.ps1` to include `"sumdb": {"base_url": "https://sum.golang.org/"}` on `validate-mirror-langs`'s Go upstream and add an adaptive `CHECK_LIVE_GO` session check (`go get golang.org/x/text@v0.21.0` with `GOSUMDB=sum.golang.org` when `go` is on session `PATH`, else `SKIP`; also `SKIP` under `--no-live`/`-NoLive`). Keep `tools/mirror-validate.ps1` pure ASCII with LF line endings and verify `bash -n tools/mirror-validate.sh`.
- [x] 4.2 Update `tests/test_mirror_validate.py` to cover `sumdb` in `validate-mirror-langs` and the live/absent/`--no-live` branches of `CHECK_LIVE_GO` across both shell and PowerShell validators, and verify `python3 -m unittest tests.test_mirror_validate` passes.

## 5. Integration Verification and Documentation Record

- [x] 5.1 Run static checks (`bash -n` on tracked shell scripts, `py_compile`, `git diff --check`, `openspec validate fix-go-mirror-and-toolchain-catalog --strict`) and unit/contract suites on host Python 3.11, containerized `localhost/docgen:1.0.0` (Python 3.12.3, full discovery), and Rocky Linux 9 (`c7307cfbcff9`, Python 3.9.25 host-runnable sweep including `test_dependency_mirror`, `test_mirror_profiles`, `test_toolchains`, `test_mirror_validate`), confirming 0 failures.
- [x] 5.2 Record the working-session verification results and pending real-host follow-up items in `docs/validation.md`.

## Workflow follow-up

- After closure, archive the change, merge to `main`, update `docs/network-contract.md`, and cut annotated tag `sandbox-ref-38` in `sandbox-container`.
- On native Rocky Linux 9 (Python 3.9), WSL, and Windows Podman Machine (PowerShell 5.1 and 7), refresh setup images and run `tools/shellcheck.sh .`, `tools/powershell.sh .`, and `tools/mirror-validate.{sh,ps1}` (including live `go get golang.org/x/text@v0.21.0` with `GOSUMDB=sum.golang.org` when `go` toolchain is installed) and record results in `docs/validation.md`.
- Propagate `sandbox-ref-37` -> `sandbox-ref-38` to the five sibling wrappers (`claude-container`, `codex-container`, `antigravity-container`, `opencode-container`, `pi-container`) via `tools/propagate.py`.
