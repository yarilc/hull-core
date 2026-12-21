# Validation record

## Kit release v1.1.0 (2026-12-21)

All ten Hull toolchain kits are published at `v1.1.0` on `kit-ref-6`
(`cff7736`, Node.js 24 GitHub Actions). The `hull-core` smoke-record push
(`0ca44b190edc`) also passed hosted CI `ci.yml` (`verify`, run `50903494739`,
attempt 1).

- **Update check:** "Kit update check (2026-12-21)" (`2026-12-21T16:19Z`),
  which refreshed pins in seven kits (`al2023-systemd`, `docgen`, `go`,
  `openspec`, `powershell`, `python`, `rocky9-systemd`), removed all nine
  superseded kit plans, named Hull `v1.2.0` in the five language kits'
  prerequisites, fixed stale Node.js 22 wording in `node-toolchain`, and
  added `hull-opal` to `powershell-toolchain/README.md`.
- **Held candidates:** `rockylinux:9-ubi-init` `e24bdae399e3` (161 identical
  RPMs; 36 hours at `2026-12-21T17:57Z`) and `ubuntu:24.04` `541f4bc68ba6`
  (identical `amd64`/`arm64` manifests; 36 hours at `2026-12-22T07:04Z`)
  were under 36 hours at the check and stay outside `v1.1.0`.
- **Smoke:** on 2026-12-21 the operator registered all ten updated
  toolchains and confirmed every required offline smoke test and optional
  mirror smoke test on both `x86_64` (Windows 11 with WSL, Podman Machine)
  and `aarch64` (Apple Silicon macOS, Podman Machine) under Hull `v1.2.0`
  ("Kit release v1.1.0 smoke record (2026-12-21)").

### Candidates, gate and publication

The candidate is the commit the operator smoke ran on. The tagged commit is
the merge of its `release-smoke.json`, the only file changed after the
candidate. CI is the `main` `ci.yml` run on the tagged commit (`verify`,
attempt 1); Release run is the tag-triggered `release.yml` run (attempt 1).

| Kit | Candidate | Tagged commit | CI run | Release run | Release |
| --- | --- | --- | --- | --- | --- |
| `al2023-systemd-toolchain` | `fd1c25c8ff1e` | `45bf3277d362` | 50903428822 | 50904299416 | [v1.1.0](https://github.com/yarilc/al2023-systemd-toolchain/releases/tag/v1.1.0), 11 files |
| `docgen-toolchain` | `2bd504a7f0c1` | `1cb105c077bb` | 50903442178 | 50904313328 | [v1.1.0](https://github.com/yarilc/docgen-toolchain/releases/tag/v1.1.0), 27 files |
| `go-toolchain` | `2169d903fa89` | `a9581e2d742a` | 50903456513 | 50904326895 | [v1.1.0](https://github.com/yarilc/go-toolchain/releases/tag/v1.1.0), 9 files |
| `jvm-toolchain` | `1d62ac81080e` | `14533a66a68a` | 50903554501 | 50904420135 | [v1.1.0](https://github.com/yarilc/jvm-toolchain/releases/tag/v1.1.0), 11 files |
| `node-toolchain` | `afb250476513` | `4347759113f7` | 50903566739 | 50904432384 | [v1.1.0](https://github.com/yarilc/node-toolchain/releases/tag/v1.1.0), 9 files |
| `openspec-toolchain` | `8371d6d073b7` | `474e23c6779b` | 50903580693 | 50904448167 | [v1.1.0](https://github.com/yarilc/openspec-toolchain/releases/tag/v1.1.0), 12 files |
| `powershell-toolchain` | `202ae4178f36` | `83c4936857f4` | 50903593383 | 50904460906 | [v1.1.0](https://github.com/yarilc/powershell-toolchain/releases/tag/v1.1.0), 9 files |
| `python-toolchain` | `2651c00ed438` | `2c1f30e26bf9` | 50903608027 | 50904474849 | [v1.1.0](https://github.com/yarilc/python-toolchain/releases/tag/v1.1.0), 9 files |
| `rocky9-systemd-toolchain` | `039a714b4134` | `38d2314f4a22` | 50903623357 | 50904488025 | [v1.1.0](https://github.com/yarilc/rocky9-systemd-toolchain/releases/tag/v1.1.0), 10 files |
| `rust-toolchain` | `b9246a116abe` | `2320a00b17c9` | 50903639268 | 50904503853 | [v1.1.0](https://github.com/yarilc/rust-toolchain/releases/tag/v1.1.0), 9 files |

### Published-asset check

Run in the session on 2026-12-21, without `gh`, on the assets downloaded from
all ten releases. Every kit passed every line:

| Check | Result |
| --- | --- |
| Asset names | Exactly `<kit>-v1.1.0.tar.gz`, `<kit>-v1.1.0.zip` and `SHA256SUMS` |
| Tag | Remote annotated tag `v1.1.0` and its peeled commit match the local tag and commit |
| Release notes | Published release body matches `package_kit.py --extract-notes 1.1.0` |
| Checksums | Downloaded files match `SHA256SUMS` and the GitHub API `digest` |
| Rebuild | Both archives and `SHA256SUMS`, rebuilt from a clean clone at `v1.1.0` with `SOURCE_DATE_EPOCH` from the tagged commit, are byte-identical to the published ones |
| `package_release.verify_archives(product=False)` | Identical trees, bytes and modes across tar and ZIP; zero repository records; nothing executed |
| Attestation contents (public API, signature not verified) | One per archive (20 total), naming its SHA-256 digest, `.github/workflows/release.yml`, `refs/tags/v1.1.0` and the tagged commit |

The user then verified the attestation signatures on a Mac with `gh` logged
in, on 2026-12-21, with `tools/verify-published-release.py --kit v1.1.0` for
all ten toolchain kits. It ended with `All 10 releases verified`, which the
tool prints only when every check of every kit passes; the user reported this
line. In the session, the files that run downloaded matched `SHA256SUMS` and
the GitHub API digests / byte-identical clean-clone rebuilds at `v1.1.0`, and
each remote `v1.1.0` tag still peeled to the tagged commit above. The
previous `hull-core` publication-record push (`588115714ad4`) also passed
hosted CI (`ci.yml`, run `50906907255`, attempt 1).

### Follow-up

None. All ten kit `v1.1.0` releases and their attestation signatures are
verified.

## Kit release v1.1.0 smoke record (2026-12-21)

Follow-up to "Kit release v1.1.0 candidates (2026-12-21)" and "PowerShell
lint image base refresh (2026-12-21)".

### Candidate push and hosted CI confirmation

Confirmed against public GitHub refs (`git ls-remote`) and the GitHub Actions
API (`actions/workflows/ci.yml/runs?head_sha=<commit>`) on 2026-12-21: all
eleven `main` commits matched `origin/main` and passed `verify` on attempt 1.

| Repository | Pushed `main` commit | CI run (`ci.yml`) | Conclusion |
| --- | --- | --- | --- |
| `hull-core` | `57322312d942` | 50851909969 | success (attempt 1) |
| `al2023-systemd-toolchain` | `fd1c25c8ff1e` | 50851845851 | success (attempt 1) |
| `docgen-toolchain` | `2bd504a7f0c1` | 50851858835 | success (attempt 1) |
| `go-toolchain` | `2169d903fa89` | 50851871592 | success (attempt 1) |
| `jvm-toolchain` | `1d62ac81080e` | 50851973241 | success (attempt 1) |
| `node-toolchain` | `afb250476513` | 50851986891 | success (attempt 1) |
| `openspec-toolchain` | `8371d6d073b7` | 50852000322 | success (attempt 1) |
| `powershell-toolchain` | `202ae4178f36` | 50852014430 | success (attempt 1) |
| `python-toolchain` | `2651c00ed438` | 50852026929 | success (attempt 1) |
| `rocky9-systemd-toolchain` | `039a714b4134` | 50852042851 | success (attempt 1) |
| `rust-toolchain` | `b9246a116abe` | 50852056442 | success (attempt 1) |

### Operator smoke confirmation and local `release-smoke.json` merges

On 2026-12-21 the operator registered all ten updated toolchains and ran all
required offline smoke tests (and optional mirror smoke tests, including the
five language kits' `/hull-cache` and `/hull-scratch` recipes from
`move-kit-caches-to-hull-cache`) on both `x86_64` (Windows 11 with WSL,
Podman Machine) and `aarch64` (Apple Silicon macOS, Podman Machine) under
Hull `v1.2.0`, reporting zero errors and zero failures on both platforms.

Each kit committed only `release-smoke.json` on branch `release-smoke-v1.1.0`
and merged it locally into `main` with `--no-ff`. Every merged commit passed
`git diff --name-only <candidate> HEAD` (only `release-smoke.json`),
`package_kit.py --check-smoke v1.1.0`, `package_kit.py --report-smoke`
(`release-smoke.json confirms v1.1.0`), `privacy.py check --ref refs/heads/main`,
and a reproducible `--tag v1.1.0` packaging dry-run.

| Kit | Candidate commit | Local `main` smoke-record merge (commit to tag `v1.1.0`) | Gate check |
| --- | --- | --- | --- |
| `al2023-systemd-toolchain` | `fd1c25c8ff1e` | `45bf3277d362` (`45bf3277d36274f836b2ab181a7ac8fa0a6550c5`) | `release-smoke.json confirms v1.1.0` |
| `docgen-toolchain` | `2bd504a7f0c1` | `1cb105c077bb` (`1cb105c077bb709857885c186fb6caa43d96ac37`) | `release-smoke.json confirms v1.1.0` |
| `go-toolchain` | `2169d903fa89` | `a9581e2d742a` (`a9581e2d742a87542d5df9f378d5867204639299`) | `release-smoke.json confirms v1.1.0` |
| `jvm-toolchain` | `1d62ac81080e` | `14533a66a68a` (`14533a66a68a027498895bbe0c2ba1e332d1a003`) | `release-smoke.json confirms v1.1.0` |
| `node-toolchain` | `afb250476513` | `4347759113f7` (`4347759113f741aebe6e7dce1bc8d4215223a513`) | `release-smoke.json confirms v1.1.0` |
| `openspec-toolchain` | `8371d6d073b7` | `474e23c6779b` (`474e23c6779bf030a3b4a3b8deda10ab8a697e35`) | `release-smoke.json confirms v1.1.0` |
| `powershell-toolchain` | `202ae4178f36` | `83c4936857f4` (`83c4936857f416a44f1b7facee7be7c0e2be7287`) | `release-smoke.json confirms v1.1.0` |
| `python-toolchain` | `2651c00ed438` | `2c1f30e26bf9` (`2c1f30e26bf9e16ac560726948313a186a7dab04`) | `release-smoke.json confirms v1.1.0` |
| `rocky9-systemd-toolchain` | `039a714b4134` | `38d2314f4a22` (`38d2314f4a2249cd371a65a0ff6c6fec5933e5a3`) | `release-smoke.json confirms v1.1.0` |
| `rust-toolchain` | `b9246a116abe` | `2320a00b17c9` (`2320a00b17c9521d95c8918728efd7abcbbc0043`) | `release-smoke.json confirms v1.1.0` |

### Follow-up

- Push the ten kit `main` branches (and this `hull-core` record) and confirm
  GitHub Actions `verify` passes on each smoke-record commit above (confirming
  `--report-smoke` prints `release-smoke.json confirms v1.1.0`).
- Once CI passes on every pushed smoke-record commit, create and push the
  annotated `v1.1.0` tags, wait for `release.yml`, and verify the published
  assets and attestations with `tools/verify-published-release.py`.

## Kit release v1.1.0 candidates (2026-12-21)

Preparation of the `v1.1.0` release candidates across all ten toolchain kits
after the 2026-12-21 kit pin and documentation refresh passed hosted CI.

### Prior refresh push and hosted CI confirmation

Confirmed against public GitHub refs (`git ls-remote`) and the GitHub Actions
API (`actions/workflows/ci.yml/runs?head_sha=<commit>`) on 2026-12-21: all
eleven `main` commits matched `origin/main` and passed `verify` on attempt 1
(including `x86_64` host tests for `al2023-systemd-toolchain` and
`rocky9-systemd-toolchain`, and `tests/windows/build_ps1_tests.ps1` for
`docgen-toolchain`).

| Repository | Pushed `main` commit | CI run (`ci.yml`) | Conclusion |
| --- | --- | --- | --- |
| `hull-core` | `c173a516d0af` | 50848545994 | success (attempt 1) |
| `al2023-systemd-toolchain` | `01b73ddbc431` | 50848474617 | success (attempt 1) |
| `docgen-toolchain` | `2027bb1ebaa4` | 50848490657 | success (attempt 1) |
| `go-toolchain` | `e53e9a44ab27` | 50848507991 | success (attempt 1) |
| `jvm-toolchain` | `2d7010ec1e81` | 50848605884 | success (attempt 1) |
| `node-toolchain` | `9f6d9e7e2d64` | 50848621610 | success (attempt 1) |
| `openspec-toolchain` | `d4a16a516c60` | 50848639439 | success (attempt 1) |
| `powershell-toolchain` | `4fa2fe25a397` | 50848655589 | success (attempt 1) |
| `python-toolchain` | `a367676e5002` | 50848670671 | success (attempt 1) |
| `rocky9-systemd-toolchain` | `cf6d70bc8838` | 50848687416 | success (attempt 1) |
| `rust-toolchain` | `9ba5d053f9e1` | 50848702661 | success (attempt 1) |

### Candidates merged locally

Each kit bumped `VERSION` to `1.1.0`, promoted `## [Unreleased]` in
`CHANGELOG.md` to `## [1.1.0] - 2026-12-21` with an explicit `### Pinned
components` list, updated `README.md` release archive names/URLs and
kit-versioned recipes/scripts/specs where applicable (`al2023-systemd`,
`docgen`, `powershell`, `rocky9-systemd`), recorded checks in
`docs/validation.md`, and merged branch `prepare-v1.1.0` into `main` with
`--no-ff`. `release-smoke.json` was left untouched in every kit pending real
operator smoke runs.

All ten candidate commits passed `package_kit.py --check-version`,
`--check-tag v1.1.0`, `--extract-notes 1.1.0`, reproducible `v1.1.0`
packaging dry-runs (twice + `sha256sum -c` + `cmp`), `legacy-names.py`, CRLF
checks, PSScriptAnalyzer 1.25.0 (0 findings), `openspec validate`, and
`privacy.py check --ref refs/heads/main`. Unit tests ran across parallel
`Gemini Hydrogen` subagents from prepared scripts with separate scratch
directories and logs, each verified directly against its log. ShellCheck
0.12.0 passed with 0 findings on the modified shell kits (`al2023-systemd`
and `rocky9-systemd`), and `docgen-toolchain` `tests/test_readme.py` passed
15/15 offline in `localhost/docgen:1.0.0`.

| Kit | Candidate `main` commit | Required offline smoke (`release.json`) | Status |
| --- | --- | --- | --- |
| `al2023-systemd-toolchain` | `fd1c25c8ff1e` (`fd1c25c8ff1e303f4bfc6b3915928379e7900a9a`) | `tests/smoke-systemd.sh` (`localhost/al2023-systemd:1.1.0`) | merged locally; awaiting push, CI, and operator smokes (`x86_64`, `aarch64`) |
| `docgen-toolchain` | `2bd504a7f0c1` (`2bd504a7f0c1a84a16da9026b2f52c735ea60a52`) | `README.md#linux-or-wsl-host-with-a-sandbox-installation` (`localhost/docgen:1.1.0`) | merged locally; awaiting push, CI, and operator smokes (`x86_64`, `aarch64`) |
| `go-toolchain` | `2169d903fa89` (`2169d903fa8968546af41a98e946dbfa342727b7`) | `tests/smoke-go.sh` | merged locally; awaiting push, CI, and operator smokes (`x86_64`, `aarch64`) |
| `jvm-toolchain` | `1d62ac81080e` (`1d62ac81080edb92fb99f43086fe1e58e5af053e`) | `tests/smoke-jvm.sh` | merged locally; awaiting push, CI, and operator smokes (`x86_64`, `aarch64`) |
| `node-toolchain` | `afb250476513` (`afb2504765134036d5e616bb13b7856f6a97f366`) | `tests/smoke-node.sh` | merged locally; awaiting push, CI, and operator smokes (`x86_64`, `aarch64`) |
| `openspec-toolchain` | `8371d6d073b7` (`8371d6d073b751977746b621f348ec67b2828296`) | `tests/smoke-openspec.sh` | merged locally; awaiting push, CI, and operator smokes (`x86_64`, `aarch64`) |
| `powershell-toolchain` | `202ae4178f36` (`202ae4178f3640913a2d1f76d1da601dce4dcaa5`) | `tests/smoke.sh` (`localhost/powershell:1.1.0`) | merged locally; awaiting push, CI, and operator smokes (`x86_64`, `aarch64`) |
| `python-toolchain` | `2651c00ed438` (`2651c00ed438e22e670fd750ef1efe221670890f`) | `tests/smoke-python.sh` | merged locally; awaiting push, CI, and operator smokes (`x86_64`, `aarch64`) |
| `rocky9-systemd-toolchain` | `039a714b4134` (`039a714b41342ac3773426a27d5f36f73022a298`) | `tests/smoke-systemd.sh` | merged locally; awaiting push, CI, and operator smokes (`x86_64`, `aarch64`) |
| `rust-toolchain` | `b9246a116abe` (`b9246a116abebecac047106b26ef4efc944a0240`) | `tests/smoke-rust.sh` | merged locally; awaiting push, CI, and operator smokes (`x86_64`, `aarch64`) |

### Follow-up

- Push the ten kit `main` branches and confirm hosted CI `verify` passes on
  each candidate commit above.
- Run the required offline smoke tests (plus optional mirror smoke tests for
  the language and systemd kits) on `x86_64` and `aarch64` hosts with Hull
  `v1.2.0` against the candidate commits above.
- Commit only `release-smoke.json` on top of each candidate, confirm
  `package_kit.py --check-smoke v1.1.0`, push, confirm CI `--report-smoke`,
  create and push annotated tags `v1.1.0`, and verify published assets with
  `tools/verify-published-release.py`.

## PowerShell lint image base refresh (2026-12-21)

Maintenance update on branch `refresh-powershell-lint-and-kit-v1.1.0-candidates`
(edit commit `fc247a6`), aligning `tools/powershell.Containerfile` with
`powershell-toolchain` by moving `mcr.microsoft.com/dotnet/runtime-deps:10.0-noble`
from `sha256:b1a0b1e81160…` to
`sha256:77715ec065db6f182bcccc57fe46b35d526b81d31c0bb0ff951ade2d2adcd414`
(admitted in "Kit update check (2026-12-21)"). `tools/powershell.Containerfile`
is reference-only, so the update needs no `hull-ref-*` tag and no changelog
entry.

`python3 -I tools/select-tests.py` (1 changed path, tier default):

```text
Unit tests:
  python3 -B tools/parallel_tests.py test_powershell_tool
Lint:
  bash tools/shellcheck.sh .
  bash tools/powershell.sh .
Checks:
  git diff --check
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

| Check | Result |
| --- | --- |
| `python3 -B tools/parallel_tests.py test_powershell_tool` (via `Gemini Hydrogen` subagent, verified against log) | Pass: 12 tests, OK |
| `HULL_TOOLCHAINS_INDEX=/dev/null bash tools/powershell.sh .` (`aarch64` fallback build + PSSA 1.25.0 + `shim_tests.ps1`) | Pass: built `localhost/hull-tools-powershell:e25bfd7ab405` (`2584cb809744`) offline from `77715ec065db`; PSSA 1.25.0 0 findings; `shim_tests.ps1` `78 cases, 0 failed` |
| `bash tools/shellcheck.sh .` (ShellCheck 0.12.0, warning level) | Pass: 0 findings |
| `git diff --check`, `render_docs.py --check`, `legacy-names.py`, `parity.py check`, `privacy.py` | Pass |

Unavailable in this session: the `linux/amd64` build of
`tools/powershell.Containerfile` (QEMU cannot run .NET 10); remains in host
follow-up. Merged locally into `main`, awaiting push and hosted CI.

## Kit update check (2026-12-21)

Formal upstream update check under the update admission policy ("Updating
pinned upstream inputs" in `docs/propagation.md`) covering every pinned
upstream input of the ten toolchain kits in the continuous cycle, before
preparing the next kit release (`v1.1.0`). No kit `VERSION`, tag, or
`release-smoke.json` changed in this batch.

- **Check time:** `2026-12-21T16:19Z`. A release counts as 36 hours old when
  published by `2026-12-20T04:19Z`. Times are 2026 UTC. Digests are shortened
  to 12 hexadecimal digits, except the admitted ones.
- **Queries:** Docker Hub tags and OCI manifests/layers, Public ECR tags and
  image configs, MCR image configs, GHCR manifests, GitHub Releases, npm
  registry `time`, PyPI JSON, PowerShell Gallery (`IsLatestVersion eq true`),
  `nodejs.org/dist/index.json`, `go.dev`, `static.rust-lang.org`, Adoptium
  API, `cdn.amazonlinux.com` (`mirror.list` and `repomd.xml`),
  `snapshot.ubuntu.com`, ALAS2023 RSS, Ubuntu Noble USNs, Rocky Linux 9 RLSA
  (Apollo v2 and errata v3), and OSV for all 89 locked packages (66 npm in
  `openspec-toolchain` and 23 PyPI in `docgen-toolchain`).

### Kit components and base images

| Input | Previous pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| Go (`go-toolchain`) | `golang:1.27.5` `x86_64` `6db9523eb7ed`, `aarch64` `415670ab4a30` | 12-19 rebuild: index `3e9fdd830830` (12-19T16:23Z, Docker Hub; amd64 `187ee4553ae5` 12-19T04:15Z, arm64 `18472be64fa4` 12-19T04:17Z). `go.dev` remains 1.27.5 | none; layer 4 (`/usr/local/go`) verified byte-identical on both architectures | admit `x86_64` `sha256:3e9fdd830830e9c6005d172aefd8a14aa1fd193c9975c6cb244b7810173f6d1a` and `aarch64` `sha256:18472be64fa41bf765d64a23f6e4098f52cc60f10bfb9e17fd217a08010a58ae` | none |
| Temurin 21 (`jvm-toolchain`) | `eclipse-temurin:21.0.13.1_2-jdk` (`x86_64` `e96f80a2a472`, `aarch64` `0495408e4437`) | none (`21.0.13.1+2` latest on Adoptium API; `x86_64` index resolves to the exact same `amd64` manifest `66219c4020fd` with all 6 layers identical) | none | keep | none |
| Maven 3.9 (`jvm-toolchain`) | `maven:3.9.16-eclipse-temurin-21` | none on 3.9 (`3.9.16`); `4.0.0-rc-*` pre-releases | `4.0.0-rc-*`: not general availability | keep | none |
| Node.js 24 (`node-toolchain`, `openspec-toolchain`) | `v24.24.0` | none (`nodejs.org/dist/index.json`) | none | keep | none |
| CPython 3.13 (`python-toolchain`) | `3.13.18+20261210` (12-10T18:35Z) | `20261211` (12-11T16:06Z), `20261215` (12-15T21:46Z); GitHub `published_at` | none; release notes read (`20261215` fixes `sys.exec_prefix` on Linux for 3.11–3.13; CPython stays `3.13.18`) | admit `3.13.18+20261215` (`x86_64` `f047c0214cc4…`, `aarch64` `afa942232391…`) | none |
| Rust stable (`rust-toolchain`) | `1.100.1` | none (`channel-rust-stable.toml`, 11-27) | none | keep | none |
| OpenSpec bundle (`openspec-toolchain`) | `2.3.0` (`42f0fcf7ade9`) | `2.4.0` (12-11T22:54Z), `2.4.1` (12-12T21:06Z); npm `time`, later than GitHub | none; GitHub release notes read. Transitive changes: `skills` `1.9.0` -> `1.9.1` (11-27T05:08Z), `brace-expansion` `5.1.4` -> `5.1.6` (12-17T09:29Z). OSV shows only the known `tar@7.5.24` 22 advisories outside family use | admit `2.4.1` (bundle SHA-256 `54c122cee8cf9346644608961824e10d09f94e576a0ebced8e2ad40127beebcb`) | none |
| PowerShell 7.6 LTS (`powershell-toolchain`) | `v7.6.11` | none (GitHub) | none | keep | none |
| PSScriptAnalyzer (`powershell-toolchain`) | `1.25.0` | none (PowerShell Gallery `IsLatestVersion eq true`, 2026-03-20) | none | keep | none |
| `dotnet/runtime-deps:10.0-noble` (`powershell-toolchain`) | `b1a0b1e81160` | `77715ec065db` (amd64 `008af12c19b7` 12-18T08:27:19Z, arm64 `03215cec9a7c` 12-18T08:27:24Z; MCR config `created`) | none; carries 19 Ubuntu 24.04 security updates including `USN-9730-1` (glibc), `USN-9755-1` (tar), `USN-9815-1` (dpkg), `USN-9867-1` (shadow), `USN-9884-1` (Perl) | admit `sha256:77715ec065db6f182bcccc57fe46b35d526b81d31c0bb0ff951ade2d2adcd414` | none |
| `amazonlinux:2023` and mirror (`al2023-systemd-toolchain`) | image `1c4790c50f55` (`2023.12.20261210`); GUID `f88b55b6ebc7` | `2023.12.20261217.0` (`fac8d9a44a3e`, 12-16T22:55Z), `2023.12.20261218.1` (`9285a494aa14`, 12-18T08:03Z), `2023.12.20261219.0` / `2023` (`9e9af0f76012`, amd64 12-19T06:03:06Z, arm64 12-19T06:03:23Z; Public ECR); mirror GUID `1440aede5294` (`mirror.list` 12-19T19:14Z–19:15Z, `repomd.xml` 12-19T06:09:55Z) | none; ALAS2023 read through `ALAS2023-2026-3671` (12-19T19:14Z) | admit image `sha256:9e9af0f7601231ecd771b27e649d6a6e857f3b527d269950c648cc5eaf4cfa1f` (`2023.12.20261219`) and GUID `1440aede52946ab4a3801f6faee38c3a0f7e631e4a475c437a9668e9dd2bda76` | none |
| `ubuntu:24.04` and archive snapshot (`docgen-toolchain`) | image `168a88cc61bd`; snapshot `20261211T000000Z` | image `b70dd3c4c010` (12-16T07:04Z), `541f4bc68ba6` (12-20T19:04Z, Docker Hub); snapshots through `20261221T000000Z` | `541f4bc68ba6` and `20261221T000000Z`: under 36 hours. `541f4bc68ba6` resolves to the exact same `amd64` (`2cdbdced2e49`) and `arm64` (`90aa95dc2dc1`) manifests as `b70dd3c4c010`. Ubuntu Noble USNs read through `USN-9888-1` | admit image `sha256:b70dd3c4c01054b2d52f59986b17a9b070612a0a8eee1bc8a8dde885bd120e18` and snapshot `20261220T000000Z` | `541f4bc68ba6` at `2026-12-22T07:04Z` |
| `uv` image (`docgen-toolchain/tools/lock.sh`) | `0.13.10-python3.12-trixie-slim` (`a3fdff607889`) | `0.13.11` (12-01T18:57Z) through `0.13.17` (12-16T21:39Z), `0.14.0` (12-17T22:59Z, GitHub `published_at`) | none; full `0.14.0` release notes read — none of the breaking changes affect `tools/lock.sh`, verified by byte-identical lockfile reproduction | admit `0.14.0-python3.12-trixie-slim` (`sha256:fd279291e8bc9a27f105c097ecb4827625ef874b142a214bad13304dbeaaab91`) | none |
| `docgen-toolchain/image/requirements.lock` (23 packages) | `pypdf 7.3.1`, `ruff 0.17.7`, 21 others | `pypdf` `7.4.0` (12-14T15:14Z), `7.4.1` (12-17T14:23Z), `7.4.2` (12-19T09:24Z); `ruff` `0.17.8` (12-17T17:08Z); PyPI and GitHub `published_at`. No other package has a newer release | none; release notes read; OSV reports 0 vulnerabilities across all 23 locked packages | admit `pypdf 7.4.2` and `ruff 0.17.8`; keep the other 21 packages | none |
| Rocky 9 (`rocky9-systemd-toolchain`) | `x86_64` `3e35859042c5`, `aarch64` `3ac11d4ef367` | 12-13 build (index `64a737ce96c4`: amd64 `0e02ee0d2051` 12-13T14:12Z, arm64 `583f3198533d` 12-13T14:13Z); 12-20 build (index `e24bdae399e3`: amd64 `74bdd96082e5` 12-20T05:56Z, arm64 `c4d308ca5b38` 12-20T05:57Z; Docker Hub) | `e24bdae399e3`: under 36 hours at check time; RLSA feeds read and full `rpm -qa` diff confirmed 161 identical RPMs between `3ac11d4ef367` and `c4d308ca5b38` | admit 12-13 build (`x86_64` `sha256:0e02ee0d20517b17de815092208d45182effb57465f5bb918e1b2c3a39bd208d`, `aarch64` `sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25`) | `e24bdae399e3` at `2026-12-21T17:57Z` |
| Rocky 9 mirror revision (`rocky9-systemd-toolchain`) | `9-<arch>-1` | not an upstream release (live Rocky 9 mirrors) | none | nothing to admit | none |
| Kit workflow Actions (`kit-ref-6`) | `checkout v7.0.1`, `setup-python v7.1.0`, `attest-build-provenance v4.2.2` | none | none | keep | none |

### Support windows past or within 180 days

None across the ten kits. Every dated line pinned by a kit (Ubuntu 24.04,
Amazon Linux 2023, Rocky Linux 9, .NET 10, PowerShell 7.6, Python 3.13,
Node.js 24, Temurin 21, Go 1.27) remains supported beyond 180 days.

### Emergencies

None admitted:

- **`tar@7.5.24` in `openspec-toolchain` 2.4.1:** OSV still reports the 22
  known advisories through `skills 1.9.1`. They remain outside the family's
  use (OpenSpec installs bundled local skills; `skills` is not placed on
  `PATH`). Watch remains open for an upstream OpenSpec release moving to
  `skills >= 1.11.0`.
- **Younger container rebuilds (`ubuntu:24.04` `541f4bc68ba6` and
  `rockylinux:9-ubi-init` `e24bdae399e3`):** both were verified against their
  older admitted builds (`ubuntu:24.04` has identical `amd64`/`arm64`
  manifests; Rocky 9 Dec 20 has 161 identical RPMs), so neither qualifies as
  an emergency.

### Kit merges applied locally

Each kit received one maintenance branch, one edit commit (including
`CHANGELOG.md`, in-place main spec version edits, and removal of its
superseded OpenSpec plans), one `docs/validation.md` commit, and a `--no-ff`
merge into `main`. All ten local `main` commits passed `privacy.py check
--ref refs/heads/main`, ShellCheck 0.12.0 (0 findings), PSScriptAnalyzer
1.25.0 (0 findings), `legacy-names.py`, CRLF checks, and reproducible
packaging dry-runs (`package_kit.py` twice + `sha256sum -c` + `cmp`). Unit
tests ran across four parallel `Gemini Hydrogen` subagents from prepared
scripts with separate scratch directories and logs, each verified directly
against its log. All ten kits are merged locally and await push and hosted CI.

| Kit | Branch | Edit commit | Local `main` merge | Summary (plans removed, builds/tests verified) |
| --- | --- | --- | --- | --- |
| `al2023-systemd-toolchain` | `refresh-kit-pins` | `03f2356` | `01b73dd` | AL2023 `2023.12.20261219` + mirror GUID `1440aede5294`; removed `refresh-al2023-image-and-mirror`; `aarch64` build & `smoke-systemd.sh` passed; unit & PS tests passed except known `aarch64`-host default-arch cases |
| `docgen-toolchain` | `refresh-kit-pins` | `cd646da` | `2027bb1` | Ubuntu `b70dd3c4c010`, snapshot `20261220T000000Z`, `uv 0.14.0`, `pypdf 7.4.2`, `ruff 0.17.8`; removed 4 plans (`refresh-docgen-ubuntu-base`, `upgrade-docgen-{pypdf,ruff,uv}`); 42 host tests, `aarch64` build, `selftest` (10/10), and `pytest test_readme.py` (15/15) passed |
| `go-toolchain` | `refresh-kit-pins` | `7393ca5` | `e53e9a4` | `golang:1.27.5` Dec 19 digests + Hull `v1.2.0` prereq; 29 unit tests, 13 PS tests, `validate_recipe` passed |
| `jvm-toolchain` | `refresh-kit-docs` | `226174e` | `2d7010e` | Pins kept; Hull `v1.2.0` prereq; 28 unit tests, 11 PS tests, `validate_recipe` passed |
| `node-toolchain` | `refresh-kit-docs` | `8beed62` | `9f6d9e7` | Pin kept; Hull `v1.2.0` prereq + removed stale "Node.js 22" runtime wording; 28 unit tests, 11 PS tests, `validate_recipe` passed |
| `openspec-toolchain` | `refresh-kit-pins` | `015f98e` | `d4a16a5` | OpenSpec `2.4.1` (`54c122cee8cf`); removed `upgrade-openspec-bundle`; `update-lock.sh` matched `npm ci`, 79 unit tests, 12 PS tests (2 Windows-only skips), real `build.sh` + offline `smoke-openspec.sh` passed |
| `powershell-toolchain` | `refresh-kit-pins` | `c54c955` | `4fa2fe2` | `.NET 10 runtime-deps` `77715ec065db` + listed `hull-opal` in `README.md`; removed `refresh-powershell-dotnet-base`; 37 unit tests, 3 PS tests, offline `aarch64` build & `smoke.sh` passed |
| `python-toolchain` | `refresh-kit-pins` | `302f31f` | `a367676` | CPython `3.13.18+20261215` + Hull `v1.2.0` prereq; removed `refresh-python-standalone-build`; 29 unit tests, 11 PS tests, `validate_recipe`, and real `aarch64` archive check passed |
| `rocky9-systemd-toolchain` | `refresh-kit-pins` | `ad90241` | `cf6d70b` | Rocky `9-ubi-init` Dec 13 digests; removed `refresh-rocky-systemd-images`; 11 PS tests and unit tests passed except 2 known `aarch64`-host default-arch cases |
| `rust-toolchain` | `refresh-kit-docs` | `7522178` | `9ba5d05` | Pin kept; Hull `v1.2.0` prereq; 28 unit tests, 11 PS tests, `validate_recipe` passed |

### Follow-up

- Push the ten kit `main` branches and this `hull-core` record, then confirm
  GitHub Actions `verify` passes on every pushed commit (including `x86_64`
  host unit tests for `al2023-systemd-toolchain` and `rocky9-systemd-toolchain`
  and `docgen-toolchain` `build_ps1_tests.ps1`).
- Pending candidates for a future check: `rockylinux:9-ubi-init` `e24bdae399e3`
  at `2026-12-21T17:57Z` and `ubuntu:24.04` `541f4bc68ba6` at
  `2026-12-22T07:04Z`.
- Update `hull-core` `tools/powershell.Containerfile` to `77715ec065db` in its
  own follow-up maintenance update.
- When the user starts the next kit release (`v1.1.0`), bump `VERSION`, move
  `## [Unreleased]` in each kit's `CHANGELOG.md`, run operator smokes on
  `x86_64` and `aarch64` against Hull `v1.2.0`, record `release-smoke.json`,
  and tag.

## Product release v1.2.0 (2026-12-21)

The seven Hull products are published at `v1.2.0`. The six wrappers were
published on 2026-12-21 between 01:06Z and 01:09Z, and `hull-core` at 09:44Z.
The published assets are verified, with their attestation signatures. The host
runs are pending (below).

- **Update check:** "Family update check for product release v1.2.0
  (2026-12-20)". It led to Antigravity 1.6.1 in `hull-cobalt` and, after the
  recheck of 2026-12-20T23:19Z, to the Node.js 24.24.0 runtime base in the
  seven products ("Change `migrate-hull-runtime-node24`"). The emergency
  recheck of 2026-12-20T23:31Z kept the proxy base ("Change
  `refresh-proxy-python-base`").
- **Held input:** `hull-slate` ships OpenCode 2.4.4. 2.6.5 reaches 36 hours at
  2026-12-21T09:22Z, and the user chose on 2026-12-20 not to wait for it. An
  admitted update merges through the continuous cycle and ships in a later
  release.
- **Agent CLIs:** Claude Code 2.1.352, Antigravity CLI 1.6.1, Codex 0.179.0,
  ACLI 1.3.43-stable, Pi 1.10.0 and OpenCode 2.4.4.
- **Reference:** `hull-ref-20`, adopted by the six wrappers. The previous
  product release, `v1.1.0`, was on `hull-ref-15`, so this release covers
  `hull-ref-16` to `hull-ref-20`.

### Candidates, gate and publication

The candidate is the commit the operator smoke ran on. The tagged commit is
the merge of its `release-smoke.json`, the only file changed after the
candidate. CI is the `main` run on the tagged commit: its `verify` job passed,
including "Release packaging dry-run".

| Product | Candidate | Tagged commit | CI run | Release run | Release |
| --- | --- | --- | --- | --- | --- |
| `hull-core` | `83c57eb5158f` | `b2db6651e792` | 50762184839 | 50772140988 | [v1.2.0](https://github.com/yarilc/hull-core/releases/tag/v1.2.0), 89 files |
| `hull-amber` | `bd8288eb26d5` | `91d5946c64c6` | 50702634211 | 50704675578 | [v1.2.0](https://github.com/yarilc/hull-amber/releases/tag/v1.2.0), 90 files |
| `hull-cobalt` | `fb89480444d3` | `fcc1e4b91230` | 50702642176 | 50704683516 | [v1.2.0](https://github.com/yarilc/hull-cobalt/releases/tag/v1.2.0), 91 files |
| `hull-jade` | `c56a31623f6f` | `ba41a0df5c59` | 50702658841 | 50704698934 | [v1.2.0](https://github.com/yarilc/hull-jade/releases/tag/v1.2.0), 90 files |
| `hull-opal` | `af0c834d9a19` | `826193d89e26` | 50702667126 | 50704706640 | [v1.2.0](https://github.com/yarilc/hull-opal/releases/tag/v1.2.0), 90 files |
| `hull-quartz` | `7f78ee1d8485` | `f3adae11dd54` | 50702675952, attempt 2 | 50704715083 | [v1.2.0](https://github.com/yarilc/hull-quartz/releases/tag/v1.2.0), 91 files |
| `hull-slate` | `39d7f4fe997c` | `3f803e491c56` | 50702684967 | 50704723352 | [v1.2.0](https://github.com/yarilc/hull-slate/releases/tag/v1.2.0), 91 files |

- **Smoke:** setup, version and an offline session passed for every product on
  `x86_64` (Windows, WSL2 distribution of the Podman Machine) and `aarch64`
  (Apple Silicon macOS, Podman Machine). The operator ran them on 2026-12-20
  for the wrappers and on 2026-12-21 for the `hull-core` candidate above.
- **`hull-quartz` CI retry:** the first attempt of run 50702675952 failed
  because the PowerShell Gallery answered HTTP 403 to the download of
  PSScriptAnalyzer 1.25.0. The pinned package was served again later with its
  pinned SHA-256, and the second attempt passed with no change.
- **`hull-core` tag move:** `v1.2.0` was first pushed at `a1fb08008587`, with a
  smoke of 2026-12-20 on candidate `f8869659c415`. Its release run
  50704690977 failed in the `verify` job, on a defect of `test_privacy`, before
  publishing anything ("Privacy test: runner variables (2026-12-21)"). The user
  chose to move the tag: the fix gave a new candidate, with a new smoke and CI
  run, and the tag was deleted and pushed again at `b2db6651e792`. No release
  existed at the first commit.

### Published-asset check

Run in the session on 2026-12-21, without `gh`, on the assets downloaded from
the seven releases. All seven products passed every line:

| Check | Result |
| --- | --- |
| Asset names | Exactly the `.tar.gz`, the `.zip` and `SHA256SUMS` |
| Tag | The remote annotated tag and its commit match the local ones |
| Checksums | The files match `SHA256SUMS` and the digests of the GitHub API |
| Rebuild | Both archives, rebuilt from a clean clone at the tag with the release workflow's inputs, are byte-identical to the published ones |
| `package_release.py --verify-archives` | Identical trees, manifest complete, `--hull-version` and `--hull-help` passed |
| Attestation contents (public API, signature not verified) | One per archive, naming its digest, `.github/workflows/release.yml`, `refs/tags/v1.2.0` and the tagged commit |

The user then verified the attestation signatures on a Mac with `gh` logged in,
on 2026-12-21 between 14:45Z and 14:47Z, with
`tools/verify-published-release.py v1.2.0` for the seven products. It ended
with `All 7 releases verified`, which the tool prints only when every check of
every product passes. The user reported this last line. In the session, the
files that run downloaded matched `SHA256SUMS` and the digests of the GitHub
API, and each remote tag still peeled to the tagged commit above.

### Follow-up

These host runs also resolve the pending release and adoption runs of
`hull-ref-16` to `hull-ref-20`.

- `bash tools/release-run.sh hull-ref-20` on WSL: pending.
- `bash tools/release-run.sh hull-ref-20` on the native Linux host: pending.
- From `hull-core`, on the host where each wrapper runs:
  `bash tools/adoption-run.sh ../<wrapper> hull-ref-15 hull-ref-20`:
  - `hull-amber`: pending;
  - `hull-cobalt`: pending;
  - `hull-jade`: pending;
  - `hull-opal`: pending; its known test defects are in "Release
    `hull-ref-20`", "Adoption";
  - `hull-quartz`: pending; its known test defects are in the same place;
  - `hull-slate`: pending.
- `--hull-setup` again for every installed wrapper on each host, because the
  runtime, proxy, engine and guard images change:
  - macOS: passed, reported by the user on 2026-12-21;
  - Windows with WSL: passed, reported by the user on 2026-12-21;
  - native Linux host, if a wrapper is installed there: pending.

## Published-release check on macOS (2026-12-21)

A maintenance update to the reference-only tool
`tools/verify-published-release.py`. The behavior the specs state does not
change.

- **Defect:** the tool's self-check failed on a Mac for every product, with
  `--hull-help did not print help/main.txt`. The user started it on a Mac for
  `v1.2.0` and interrupted it because of errors. The message itself was not
  seen here; the cause below was reproduced in the session.
- **Cause:** on a Mac `--hull-help` prints one macOS paragraph and a blank line
  before `help/main.txt` (`launcher/macos/entry.py`). The self-check requires
  exactly `help/main.txt`. The published archives are correct.
- **Fix:** on macOS the tool drops that paragraph, recognized by its
  `<name> on macOS ` start, and compares the rest with `help/main.txt` as
  before. On other hosts nothing changes.
- **Packager unchanged:** `.github/scripts/package_release.py` is a shared file
  that the workflows run on Linux only. Its own `--verify-archives` still
  refuses the macOS help, and `docs/propagation.md` now says to run it on
  Linux. The change needs no reference tag and no adoption. Tools and tests
  need no changelog entry.

`python3 -I tools/select-tests.py` (3 changed paths, tier default):

```text
Unit tests:
  python3 -B tools/parallel_tests.py test_verify_published_release
Lint:
  compile with Python 3.9 (Rocky 9 image): tests/test_verify_published_release.py tools/verify-published-release.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  python3 -I tools/legacy-names.py
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

The checks ran on `0c6e165` in two Haiku subagents from prepared scripts; each
report was checked against its log.

| Check | Result |
| --- | --- |
| `test_verify_published_release` | 10 tests, OK. One of the two new tests runs the product's own macOS entry |
| Mutation: the paragraph is dropped on every host | `test_macos_help_paragraph_passes_on_macos_only` fails, as it must |
| Mutation: any first paragraph is dropped | The `other-paragraph` case of `test_macos_self_check_still_compares_the_common_help` fails, as it must |
| Previous tool, macOS simulation | Exit 1: the seven products fail with the message above |
| Fixed tool, macOS simulation | Exit 0: the seven products pass |
| Python 3.9 compile (Rocky 9 image `b8e4494df188`, `--network=none`) | Passed under Python 3.9.25 |
| `git diff --check`, `render_docs.py --check`, `legacy-names.py`, `privacy.py check` | Passed |

The macOS simulation ran the tool on the seven published `v1.2.0` archives in
the `docgen` image without network, with a `uname` that prints `Darwin`,
`sys.platform` set to `darwin` and a fake `gh`. It covers the self-check, not
the attestation signatures.

Follow-up, done on 2026-12-21: the user pushed the fix, CI run 50824249591
passed on `4c38055`, and the tool then passed on a real Mac for the seven
products ("Product release v1.2.0 (2026-12-21)", "Published-asset check").

## Privacy test: runner variables (2026-12-21)

A maintenance update to a test, found by the release run of product release
`v1.2.0`. The checker's behavior does not change.

- **Defect:** the `Release` workflow run for the `hull-core` tag `v1.2.0`
  (`a1fb08008587426793cf904f3440345a4a99fa2e`) failed in the "Host unit tests"
  step of its `verify` job: 1188 tests, 1 failure, 128 skips. The failure was
  `test_privacy` `test_ci_pull_request_checks_history_and_the_tested_tree`:
  `'invalid pull request head' not found in 'Privacy check: Expected an
  existing object ID or an unambiguous Git ref.'`. Its `release` job did not
  run, so no `hull-core` release or asset was published. The CI run on `main`
  at the same commit had passed, and the six wrappers have no `test_privacy`.
- **Cause:** `setUp` copied the runner's environment except `GIT_*`. The
  case's second call sets no `GITHUB_REF`, so on a run started by a tag it
  received `GITHUB_REF=refs/tags/v1.2.0`, and `ci_findings` took the release
  tag path, which checks the tag before the pull request head. `v1.2.0` is the
  first `v*` tag since the privacy gate (`e5b6b04`, after `v1.1.0`), and
  `hull-ref-*` tags do not start `release.yml`.
- **Reproduction before the fix:** the case failed with the same message under
  `GITHUB_REF=refs/tags/v1.2.0` and passed under `refs/heads/main`.
- **Fix:** `setUp` also drops the runner's `GITHUB_*` and `HULL_PRIVACY_*`
  variables, so each case sets the ones it tests. `test_privacy.py` exists
  only here and is not a shared test, so no reference tag is needed. Tests
  need no changelog entry.

`python3 -I tools/select-tests.py` (1 changed path, tier default):

```text
Unit tests:
  python3 -B tools/parallel_tests.py test_privacy
Lint:
  compile with Python 3.9 (Rocky 9 image): tests/test_privacy.py
Checks:
  git diff --check
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

The checks ran on `4f69364` in Haiku subagents from prepared scripts; each
report was checked against its log.

| Check | Result |
| --- | --- |
| `test_privacy`, no GitHub variables | 34 tests, OK |
| `test_privacy`, tag push (`GITHUB_REF=refs/tags/v1.2.0`) | 34 tests, OK |
| `test_privacy`, branch push (`refs/heads/main`) | 34 tests, OK |
| `test_privacy`, pull request (`refs/pull/1/merge` with a head object ID) | 34 tests, OK |
| Python 3.9 compile (Rocky 9 image `b8e4494df188`, `--network=none`) | Passed under Python 3.9.25 |
| `git diff --check` | Passed |

**Session environment:** run alone, with `unittest` or with
`parallel_tests.py -k`, `test_documented_hook_commands_share_installation_with_linked_worktree`
fails in this session, on this branch and on an export of `main` alike: the
commit in the linked worktree stops with "Author identity unknown", because
Git cannot derive an address from the session's host name. It passed in the
module runs above and in GitHub's runs. It is not changed here; see the
shared memory's open items.

Follow-up: product release `v1.2.0` takes a new `hull-core` candidate with
this fix, a new operator smoke on `x86_64` and `aarch64`, and its `v1.2.0`
tag moved to the new commit, as the user chose on 2026-12-21. The release run
on the moved tag, 50772140988, passed on 2026-12-21 and confirms the fix; see
"Product release v1.2.0 (2026-12-21)".

## Change `migrate-hull-runtime-node24` (2026-12-20)

The planned change moves the shared runtime base of the seven products from
Node.js 22, supported until 2027-04-30, to Node.js 24 LTS, supported until the
end of April 2028. The user chose on 2026-12-20 to ship it in product release
`v1.2.0`. It changes only the root `Containerfile` of each product, so the
wrappers keep `hull-ref-20`.

### Admission (task 1.1)

- **Candidate:** `docker.io/library/node:24-bookworm-slim` index
  `sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202`,
  with the `linux/amd64` manifest
  `sha256:1e2a191da7ef812346099744c3eabe9206ad21fdde53e9c2f5d2eaa76aeb60e0`
  and the `linux/arm64` manifest
  `sha256:d7c0d0e26a08caae4633b9be54935402065f0fa12746fbeabc4ce59a2e19c365`.
  Docker Hub pushed `24-bookworm-slim` at 2026-12-19T08:39:45Z and the
  `24.24.0-bookworm-slim` alias at 08:40:29Z; the later time makes it a
  candidate at 2026-12-20T20:40:29Z.
- **Recheck:** at 2026-12-20T23:19Z, 38.6 hours after the later push,
  Docker Hub still served the same index for `24-bookworm-slim`,
  `24.24.0-bookworm-slim` and `24-slim`, with the same `linux/amd64` and
  `linux/arm64` manifests and no push after 2026-12-19T08:40:29Z.
  nodejs.org `index.json` listed no 24.x newer than v24.24.0. The release is
  not withdrawn and no younger fix supersedes it.
- **Contents** (arm64 image, `sha256:dae47219c5f0`): Node.js v24.24.0, npm
  11.21.3, Debian 12.15, `libc6` 2.36-9+deb12u15 (the glibc fix of
  DLA 4975-1), `libssl3` 3.0.22-1~deb12u2, `util-linux` 2.38.1-5+deb12u4,
  `zlib1g` 1:1.2.13.dfsg-1+deb12u1 and `tzdata` 2026f-0+deb12u1. Node.js
  24.24.0 is the newest 24.x on nodejs.org `index.json` and a security
  release: its page lists 16 CVEs and OpenSSL 3.5.10.
- **Node.js 22 to 24 notes** (nodejs.org "Node.js v22 to v24" migration
  guide): no 32-bit armv7 Linux binaries, outside the family's platforms;
  Linux arm64 and x64 binaries still need glibc 2.28 or later, and Bookworm
  has 2.36; OpenSSL 3.5 with default security level 2 refuses RSA, DSA and
  DH keys under 2048 bits, ECC keys under 224 bits and RC4. Debian's system
  OpenSSL already defaults to level 2, so a host CA that `apt` accepts in the
  build also meets Node's rule. The removed or deprecated APIs (for example
  `process.assert`, the `fs` access constant getters, `dirent.path`) concern
  code that runs on Node.js; the image runs only the agent CLIs on it.
- **Engine constraints of the CLI pins** (npm `engines`): Claude Code 2.1.352
  `>=18.0.0`, Codex 0.179.0 `>=16`, Pi 1.10.0 `>=22.19.0`. OpenCode,
  Antigravity and ACLI are native binaries, and the reference image runs no
  agent.
- **Debian glibc:** the 2026-12-19 rebuilds of both `node:22-bookworm-slim`
  and `node:24-bookworm-slim` carry DLA 4975-1, so the move needs no
  separate glibc decision.
- **Decision:** admitted: a stable LTS line, not withdrawn, public for more than
  36 hours at the recheck, with no younger fix, and reviewed above. The seven
  products move to this index in product release `v1.2.0`.

### Pin update (task 2.1)

- The seven root `Containerfile` `FROM` lines move from
  `node:22-bookworm-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070`
  to the admitted index above. The input diff of each product changes only
  that line in `Containerfile`.
- `openspec/specs/shared-runtime-base/spec.md` takes the delta: the three
  modified requirements match the delta text, and the Purpose names
  `node:24-bookworm-slim`. The `upstream-update-admission` scenario "Line
  ending soon" and the "Support" example in `docs/propagation.md` describe the
  2026-12-18 check, and stay as they are.
- `agent/policies/default.json` `tested.node` reads `24 (base image runtime)`.
- `CHANGELOG.md` names the previous and new lines.
- Each wrapper moves the same line and its own Node.js 22 mentions on a
  branch of the same name, with its own record.

### Verification (task 2.2)

`python3 -I tools/select-tests.py main HEAD` (4 changed paths, tier default):

```text
Images:
  localhost/hull-core:latest
  localhost/hull-core-guard-toolchain:development
Unit tests:
  python3 -B tools/parallel_tests.py test_agent_profile test_alignment test_image_pins test_launcher test_macos_launcher test_release_packaging test_render_docs test_setup test_setup_wrapper test_verify_published_release test_wrapper
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  python3 -I tools/legacy-names.py
  openspec validate shared-runtime-base --strict --type spec
Runner modes:
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh --wrapper
  bash tests/run-runtime.sh
  bash tests/run-runtime.sh --network
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

- **Image build:** `podman build --pull=never` of the root `Containerfile`
  on the session's aarch64 engine (Podman 6.2.0 server) passed, with the
  Debian packages fetched over verified HTTPS. In the image (`26ba6e2c4d59`):
  Node.js v24.24.0, npm 11.21.3, Debian 12.15, `libc6` 2.36-9+deb12u15, no
  `openspec`. The reference shell started read-only with
  `--cap-drop=all` and `no-new-privileges`: `EDITOR=nano`, nano 7.2, Git
  2.39.5, Python 3.11.2, curl 7.88.1 with OpenSSL 3.0.22, Podman 4.3.1.
- **Unit tests on the session host** (`HULL_TEST_TMPDIR` on the workspace
  mount): `test_image_pins`, `test_agent_profile`, `test_alignment`,
  `test_render_docs`, `test_release_packaging`,
  `test_verify_published_release` and `test_macos_launcher` ran 156 tests,
  OK, with 2 skipped (`RealProfileTests`: the reference profile declares no
  authentication method). `render_docs.py --check`, `legacy-names.py` and
  `git diff --check` passed.
- **Unit tests in `localhost/docgen:1.0.0`** (the session host denies Unix
  sockets): `test_launcher`, `test_setup`, `test_setup_wrapper` and
  `test_wrapper`. Run as root, 321 tests gave 23 failures and 6 errors,
  mostly "Run setup as the non-root user". Run again as user 1000, the branch
  and `main` (`5a0cae8`) each ran 321 tests with the same 3 failures and
  6 errors, 1 skip (no `/mnt` drive root): the SELinux labeling cases
  `test_selinux_launch_labels_only_the_directories_it_creates` (both
  layouts) and `test_selinux_smoke_labels_only_its_disposable_workspace`,
  and six `test_setup` cases whose fake engine reports `linux amd64` on the
  aarch64 container (`test_fresh_and_refresh_builds_keep_previous_runtime_tag`,
  `test_recipe_acquisition_preserves_pins_and_build_failure`,
  `test_strict_engine_records_and_failed_query_stop_before_images` and three
  kernels of
  `test_shared_platform_rules_admit_native_and_active_lsm_without_version_pins`).
  They fail on `main` too, so they belong to the session's environment. The
  image freshness cases passed (`test_image_freshness_and_build_arguments`,
  `test_agent_build_inputs_join_the_hash`): `Containerfile` enters
  `build-inputs-hash`, so an image built on Node.js 22 is refused as stale
  until a maintenance rebuild.
- **OpenSpec:** `openspec validate shared-runtime-base --strict --type spec`
  and `openspec validate migrate-hull-runtime-node24 --strict` passed.
- **Unavailable in the session:** the runner modes (`--setup-runtime`,
  `--qualification`, `--wrapper`, the unrestricted suite and `--network`) and
  a maintenance rebuild through the wrapper, because the session's Podman
  service is reached over TCP and the launcher accepts only a same-host Unix
  launch service; the guard toolchain image, which only the runner modes
  use; renewed qualification on a real installation; the amd64 image. They
  move to the host runs of product release `v1.2.0`.

### Follow-up after closure

- Builds, setup, rollback and the supported launch modes of the seven
  products on x86_64 and aarch64, in the host runs of product release
  `v1.2.0`.

## Changelog completion for v1.2.0 (2026-12-20)

A maintenance update before step 3 of the product release. The `## [Unreleased]`
section of `CHANGELOG.md` lacked entries for work that ships in the product
since `v1.1.0`. A review of the merges into `main` from `v1.1.0` to `bf83e39`,
and of the files each one changed in the payload, added:

- `storage-classes-foundation`, `trusted-mirror-cache` and
  `guest-storage-hygiene` (`hull-ref-18`): the storage classes, the trusted
  mirror cache, `--hull-cache`, and the breaking narrowing of toolchain
  `state` paths;
- `migrate-guard-compiler-alpine`, `refresh-proxy-python-base` and
  `upgrade-session-engine-podman` (`hull-ref-20`): one pin entry each, with
  the previous and new versions read from `v1.1.0` and the records;
- `align-toolchain-docs-and-pssa-pin`: the toolchains guide change.

The other merges change no payload file, or already have an entry: tests,
CI, tools, records, OpenSpec artifacts, shared memory and `docs/propagation.md`.
`git diff --check` passed. Each wrapper carries these entries with its own
adoption block in its `CHANGELOG.md`.

## Family update check for product release v1.2.0 (2026-12-20)

Step 1 of the product release (`docs/release-cycles.md`). The check covers the
pinned upstream inputs of the seven products: the agent CLIs, the runtime base,
the auxiliary images of `hull-core` and the GitHub Actions. The kit inputs are
left to the kit refresh before the kits' next release (`open-items.md`).

- **Check time:** 2026-12-20T11:05Z. A release counts as 36 hours old when it
  was published by 2026-12-18T23:05Z. Times are 2026 UTC. Digests are
  shortened to 12 hexadecimal digits, except the admitted ones.
- **Queries:** npm `time` and `dist-tags`, GitHub `published_at`, Docker Hub
  `tag_last_pushed`, Quay `last_modified`, the Antigravity update manifests,
  the ACLI download headers, nodejs.org `index.json` and the PowerShell
  Gallery. The main agent ran them with scripts under `.scratch/release-v1.2.0/`.

### Agent CLIs

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| Claude Code (`hull-amber`) | 2.1.352 | 2.1.353 (12-18T17:37Z, npm) | 2.1.353: stability channel, `stable` still designates 2.1.352 | keep | the next `stable` designation |
| Codex (`hull-jade`) | 0.179.0 | none (npm `latest` is 0.179.0) | none | keep | none |
| Pi (`hull-quartz`) | 1.10.0 | none (npm and GitHub) | none | keep | none |
| ACLI (`hull-opal`) | 1.3.43-stable | none: `latest` serves the same 5974614-byte `arm64` archive (`Last-Modified` 12-17T03:21Z) | none | keep | none |
| Antigravity CLI (`hull-cobalt`) | 1.5.25 | 1.5.26 to 1.6.0 (12-08 to 12-17), 1.6.1 (12-18T21:59Z, GitHub, later than the artifact) | 1.5.26 to 1.6.0: superseded by 1.6.1, which fixes headless startup probes | admit 1.6.1, applied in `hull-cobalt` ("Antigravity CLI update (2026-12-20)") | none |
| OpenCode (`hull-slate`) | 2.4.4 | 2.4.5 to 2.6.4 (12-04 to 12-18T11:30Z), 2.6.5 (12-19T21:22Z), 2.6.6 (12-20T07:28Z); GitHub `published_at` | 2.6.5 and 2.6.6: under 36 hours. 2.6.4: not reviewed further. 2.6.5 fixes two core defects (#73539, an empty stop response ends the session; #72486, the first streamed delta waits for another event), and the review of 2.6.5 decides whether 2.6.4 carries them. Release notes of 2.6.5 and 2.6.6 read: 2.6.6 fixes only Desktop and Web, outside the family's use | hold | 2.6.5 at 12-21T09:22Z |

### Base and reference images

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| `node:22-bookworm-slim` (reference and six wrappers) | `bb1bfa8eeb0e` (Node.js 22.24.0) | `c88745c2d38b` (12-19T08:38Z, Docker Hub) | under 36 hours | replace by the Node.js 24 line, below | none |
| `node:24-bookworm-slim` (planned change `migrate-hull-runtime-node24`) | not pinned | `57701ab7c5e9` (12-19T08:39:45Z for `24-bookworm-slim`, 08:40:29Z for the `24.24.0-bookworm-slim` alias; Docker Hub) | under 36 hours. The image reports Node.js 24.24.0, the newest 24.x on nodejs.org, on Debian 12.15 with `libc6` 2.36-9+deb12u15 (DLA 4975-1), `util-linux` deb12u4 and `zlib1g` deb12u1 | hold until it reaches 36 hours | `sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202` at 12-20T20:40Z |
| Proxy base `python:3.11-slim-bookworm` | `239247b4474b` (emergency admission of 12-19) | none: the tag still points at the pin (12-19T11:07Z) | none | keep; the emergency recheck stays due | recheck at or after 12-20T23:07Z |
| Guard compiler `alpine:3.25.1` | `deacde40308b` | none (`3.25`, `3.25.1` and `latest` point at the pin; no `3.25.2`) | none | keep | none |
| Session engine `quay.io/podman/stable` | `v6.2.1-immutable` `1e0371fee6f5` | none on the `-immutable` line; the mutable `v6.2.1` rebuild `41fe0c05e78b` (12-18T04:20Z) | the mutable tags | keep | none |
| ShellCheck (`tools/shellcheck.sh`) | v0.12.0 | none | none | keep | none |
| PowerShell lint image base (`tools/powershell.Containerfile`) | `runtime-deps` `b1a0b1e81160` | `77715ec065db` (admitted at 12-19T20:27Z by the 12-18 check) | none | keep: it follows the `powershell-toolchain` refresh, with its own change | none |
| PSScriptAnalyzer | 1.25.0 | none (PowerShell Gallery latest, 2026-03-20) | none | keep | none |
| Rocky 9 test sample | amd64 `0e02ee0d2051` | `9-ubi-init` `e24bdae399e3` (12-20T05:57Z, Docker Hub) | under 36 hours | keep | `e24bdae399e3` at 12-21T17:57Z |
| Node.js 24 recipe of `tools/windows-validate.ps1` | v24.24.0 | none | none | keep | none |

### GitHub Actions

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| `actions/checkout` | v7.0.1 | none | none | keep | none |
| `actions/setup-python` | v7.1.0 | none | none | keep | none |
| `actions/attest-build-provenance` | v4.2.2 | none | none | keep | none |

### Support windows past or within 180 days

- **Node.js 22**, the runtime base: ends on 2027-04-30 (Node.js release
  schedule). The user chose on 2026-12-20 to ship the move to Node.js 24, which
  is supported until 2028-04-30, in v1.2.0.
- **ACLI**: deprecation announced without a date, in favor of the Teamwork
  Graph CLI.

### Emergencies

None admitted. The `node:22-bookworm-slim` rebuild and the Node.js 24 image
both carry glibc DLA 4975-1. The Node.js 24 image reaches 36 hours before the
candidates are built, so the regular path admits it.

### Follow-up

- At or after 12-20T20:40Z: recheck `node:24-bookworm-slim` and apply
  `migrate-hull-runtime-node24` in the seven products.
- At or after 12-20T23:07Z: the proxy base's emergency recheck.
- At or after 12-21T09:22Z: recheck OpenCode 2.6.5 in `hull-slate`.

## Change `define-two-cycle-process` (2026-12-20)

The change documents the continuous cycle and the product release cycle,
aligns the family guidance, and makes four wrappers read their agent CLI
pins in tests. No shared inventory file changed, so the change needs no
reference tag. The implementation ran in an `aarch64` Hull session with
Python 3.11.2, OpenSpec 2.3.0 and a TCP Podman service (client 4.3.1,
server 6.2.1).

### Reference checks

`python3 -I tools/select-tests.py` printed:

```text
13 changed paths since HEAD (working tree), tier default
Checks:
  git diff --check
  python3 -I tools/parity.py check block section
  python3 -I tools/render_docs.py --check
  python3 -I tools/legacy-names.py
  openspec validate define-two-cycle-process --strict
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

| Check | Result |
| --- | --- |
| `git diff --check` | Passed on the working and staged diffs |
| `python3 -I tools/parity.py check block section` | The initial run identified the expected divergence before task 2.1. After `parity.py sync`, the block, section and `CLAUDE.md` copies aligned. The full `parity.py check` also passed the table check. |
| `python3 -I tools/render_docs.py --check` | Passed |
| `python3 -I tools/legacy-names.py .` | Passed |
| `openspec validate define-two-cycle-process --strict` | Passed |
| `package_release.py --output-dir` with `SOURCE_DATE_EPOCH` from `HEAD`, `sha256sum -c SHA256SUMS`, and `--verify-archives` | Passed. The two archives contained identical 89-file trees with complete manifests. Version and help passed from the extracted trees. |
| Process documentation links | All new local links and the existing `propagation.md` anchors cited by the seven repositories resolved using the packager's Markdown link and heading parsing. The process guide is maintained in the source checkout. |

### Wrapper checks

The branch, a detached `main` worktree, and a disposable copy with a
synthetic pin update each ran `tests.test_image_pins`,
`tests.test_agent_profile`, `tests.test_network_policy`,
`tests.test_alignment` and `tests.test_reference_copy`. Each copy had the
other family products as siblings. The rehearsal changed the pin and
`tested.cli`, with synthetic checksums and updated versioned artifact URLs
where the recipes require them. The test sources were identical in the
branch and rehearsal. Parallel Codex Luna subagents used separate
directories and logs. Each result was checked against its log.

| Wrapper | Main / branch / rehearsal tests passed | Synthetic bump | Both archives verified |
| --- | --- | --- | --- |
| `hull-amber` | 88 / 88 / 88 | `2.1.352` to `2.1.353` | 90 files |
| `hull-cobalt` | 90 / 90 / 90 | `1.5.25` to `1.5.26` | 91 files |
| `hull-jade` | 89 / 89 / 89 | `0.179.0` to `0.179.1` | 90 files |
| `hull-opal` | 82 / 82 / 82 | `1.3.43-stable` to `1.3.44-stable` | 90 files |
| `hull-quartz` | 89 / 89 / 89 | `1.10.0` to `1.10.1` | 91 files |
| `hull-slate` | 89 / 89 / 89 | `2.4.4` to `2.4.5` | 91 files |

There were zero branch-only failures. Every wrapper passed the packaging
dry-run, archive checksum and extraction checks, legacy-name scan, and
`git diff --check main...HEAD`. All edited Python runtime modules passed
`py_compile`. Their assertions evaluated to `2.1.352`,
`codex-cli 0.179.0`, `1.3.43-stable` and `opencode v2.4.4` for their
respective pins, consistent with the recorded version output. Hull Slate
passed `bash -n tests/image-smoke.sh` and the reference's pinned
`tools/shellcheck.sh` against its checkout. The search for literal
`2.4.4` in its `tests/` found no matches.

The user confirmed that the mismatch scenario can use fixed synthetic
versions distinct from the current pin. The existing `9.9.9-stable` case in
`hull-opal` and the `9.9.9` cases in `hull-cobalt` stay in scope for the
unit and rehearsal checks. The delta and the guide document this rule.
The selector used the same map digest, and its four documentation and
OpenSpec checks passed again.

### Set-aside plans and shared memory

The requirement word diff compared the delta blocks with the main specs.
It confirmed the following edits.

| Plan | Spec word diff |
| --- | --- |
| `refresh-al2023-image-and-mirror` | Replaces the version in the recipe and mirror examples with `<release>` and rewords the core repository identity and architecture. Drop the rewording and edit the actual release and digest in place when admitted. |
| `refresh-docgen-ubuntu-base` | Ubuntu base digest `168a88cc61bd` to `b70dd3c4c010` |
| `upgrade-docgen-pypdf`, `upgrade-docgen-ruff`, `upgrade-docgen-uv`, `upgrade-opencode` | No spec deltas |
| `upgrade-antigravity-cli` | Replaces measured `1.5.25` in the Google account and telemetry requirements with generic pin wording. Drop the rewording and update the measured version in place if the host inventory is unchanged. |
| `upgrade-openspec-bundle` | Bundle and toolchain version `2.3.0` to `2.4.1` in requirements and examples |
| `refresh-powershell-dotnet-base` | Runtime base digest `b1a0b1e81160` to `77715ec065db` |
| `refresh-python-standalone-build` | Build `20261210` to `20261215` in pins, URLs, checksums and recipe names. The delta also describes retention of the old installed recipes in two scenarios. The Bash and PowerShell installers already write versioned recipe paths and preserve earlier versions. |
| `refresh-rocky-systemd-images` | Rocky image digest `3ac11d4ef367` to `583f3198533d` |

The maintenance updates that eventually apply the eleven inputs remove
their plans. `migrate-hull-runtime-node24` stays planned because
`shared-runtime-base` specifies the Node.js line. On 2026-12-20 the Claude
Code private memory pointer was removed at the user's request, as recorded
in the design. The family guidance now directs every harness to the
shared locations.

### Follow-up after closure

These runner modes were unavailable in the session. The isolated session
engine exposed a TCP endpoint, and the wrapper launchers require a same-host
Unix service for these runs. The wrapper runtime images were also absent.
The pending modes resolve to the next product release's
`tools/adoption-run.sh` on WSL or the native Linux host.

| Wrapper | Pending runner modes |
| --- | --- |
| `hull-amber` | `--network` |
| `hull-jade` | `--network`, `--setup-runtime` |
| `hull-opal` | Default runtime mode |
| `hull-slate` | Default runtime mode, `--network`, `--setup-runtime` |

**Hosted CI after the push.** The user pushed the 17 `main` branches on
2026-12-20, after the archive. Unauthenticated HTTPS queries then showed
each published `main` equal to the local branch, with no other branch on
GitHub, and the merged `define-two-cycle-process` branches were deleted
locally. By 03:44Z the GitHub Actions API showed the `verify` job of each
commit's CI run completed with success.

| Repository | Published main | Hosted CI |
| --- | --- | --- |
| `hull-core` | `bfa539e` | [Passed](https://github.com/yarilc/hull-core/actions/runs/50576294888) |
| `hull-amber` | `df0b227` | [Passed](https://github.com/yarilc/hull-amber/actions/runs/50576282593) |
| `hull-cobalt` | `b4dbad0` | [Passed](https://github.com/yarilc/hull-cobalt/actions/runs/50576288557) |
| `hull-jade` | `808db46` | [Passed](https://github.com/yarilc/hull-jade/actions/runs/50576301601) |
| `hull-opal` | `f523a66` | [Passed](https://github.com/yarilc/hull-opal/actions/runs/50576307657) |
| `hull-quartz` | `c5a0437` | [Passed](https://github.com/yarilc/hull-quartz/actions/runs/50576313834) |
| `hull-slate` | `8052218` | [Passed](https://github.com/yarilc/hull-slate/actions/runs/50576320057) |
| `al2023-systemd-toolchain` | `484238b` | [Passed](https://github.com/yarilc/al2023-systemd-toolchain/actions/runs/50576263324) |
| `docgen-toolchain` | `b9c9301` | [Passed](https://github.com/yarilc/docgen-toolchain/actions/runs/50576269720) |
| `go-toolchain` | `2c28ece` | [Passed](https://github.com/yarilc/go-toolchain/actions/runs/50576276721) |
| `jvm-toolchain` | `764e007` | [Passed](https://github.com/yarilc/jvm-toolchain/actions/runs/50576326442) |
| `node-toolchain` | `52aaf58` | [Passed](https://github.com/yarilc/node-toolchain/actions/runs/50576332369) |
| `openspec-toolchain` | `8c5d10c` | [Passed](https://github.com/yarilc/openspec-toolchain/actions/runs/50576338683) |
| `powershell-toolchain` | `7d641a4` | [Passed](https://github.com/yarilc/powershell-toolchain/actions/runs/50576345033) |
| `python-toolchain` | `35bb4df` | [Passed](https://github.com/yarilc/python-toolchain/actions/runs/50576352763) |
| `rocky9-systemd-toolchain` | `5f58ae4` | [Passed](https://github.com/yarilc/rocky9-systemd-toolchain/actions/runs/50576359432) |
| `rust-toolchain` | `f2a85a4` | [Passed](https://github.com/yarilc/rust-toolchain/actions/runs/50576366714) |

## Change `fix-wrapper-image-pin-tests` (2026-12-19)

**Cause.** The `unpinned package` subtest of
`ToolchainRecipeTests.test_toolchain_recipe_is_pinned_and_takes_ca_only_as_secret`
in five wrappers removed the literal `gcc=13.2.1_git20240309-r1`.
`hull-ref-20` imported the recipe with `gcc=15.2.0-r9`, so the test edited
nothing and its mutation guard failed. The reference and the five wrappers
now remove the pin found on the recipe's `apk add` line. The adoption
checklist now selects wrapper-owned unit modules from the source-area map
when the target has them, the release inventory excludes them and the map
assigns them to no runner mode. These files are outside the shared inventory,
so this change needs no reference tag.

**Published state.** Unauthenticated HTTPS queries confirmed that
`hull-ref-20`, `kit-ref-6`, `hull-ref-19` and `hull-ref-18` match their
local tag and peeled commit objects, and that `hull-ref-12^{}` still resolves
to `48fa126e3ee389b7012e8659591aa3aa975ce750`. The ten kits' published
`main` branches match their local branches and pin `kit-ref-6`. The GitHub
Actions API confirms the failing step at the five wrapper commits. The
specific subtest was reproduced locally. Hosted job logs require
authentication.

| Repository | Published main | Hosted CI | Last pre-adoption wrapper CI |
| --- | --- | --- | --- |
| `hull-core` | `c6ff2f1` | [Passed](https://github.com/yarilc/hull-core/actions/runs/50550942233) | — |
| `hull-amber` | `7824711` | [Failed at Host unit tests](https://github.com/yarilc/hull-amber/actions/runs/50550927902) | [`1d7e4c5`, passed](https://github.com/yarilc/hull-amber/actions/runs/50429717750) |
| `hull-cobalt` | `f842c8e` | [Failed at Host unit tests](https://github.com/yarilc/hull-cobalt/actions/runs/50550934731) | [`e803af6`, passed](https://github.com/yarilc/hull-cobalt/actions/runs/50429724103) |
| `hull-jade` | `6c424ea` | [Failed at Host unit tests](https://github.com/yarilc/hull-jade/actions/runs/50550949832) | [`b1d403a`, passed](https://github.com/yarilc/hull-jade/actions/runs/50421113636) |
| `hull-opal` | `7080f1f` | [Passed](https://github.com/yarilc/hull-opal/actions/runs/50550956671) | [`554cba2`, passed](https://github.com/yarilc/hull-opal/actions/runs/50429744822) |
| `hull-quartz` | `9597412` | [Failed at Host unit tests](https://github.com/yarilc/hull-quartz/actions/runs/50550963428) | [`72b3cb4`, passed](https://github.com/yarilc/hull-quartz/actions/runs/50421131030) |
| `hull-slate` | `ee0d504` | [Failed at Host unit tests](https://github.com/yarilc/hull-slate/actions/runs/50550970120) | [`3b94011`, passed](https://github.com/yarilc/hull-slate/actions/runs/50421140921) |
| `al2023-systemd-toolchain` | `463887f` | [Passed](https://github.com/yarilc/al2023-systemd-toolchain/actions/runs/50426408475) | — |
| `docgen-toolchain` | `9d7baed` | [Passed](https://github.com/yarilc/docgen-toolchain/actions/runs/50426417327) | — |
| `go-toolchain` | `be8412a` | [Passed](https://github.com/yarilc/go-toolchain/actions/runs/50426424386) | — |
| `jvm-toolchain` | `5ea8187` | [Passed](https://github.com/yarilc/jvm-toolchain/actions/runs/50426478953) | — |
| `node-toolchain` | `ad2447e` | [Passed](https://github.com/yarilc/node-toolchain/actions/runs/50426486737) | — |
| `openspec-toolchain` | `71f8e5f` | [Passed](https://github.com/yarilc/openspec-toolchain/actions/runs/50426494101) | — |
| `powershell-toolchain` | `9cf605f` | [Passed](https://github.com/yarilc/powershell-toolchain/actions/runs/50426502518) | — |
| `python-toolchain` | `d8a72dc` | [Passed](https://github.com/yarilc/python-toolchain/actions/runs/50426510312) | — |
| `rocky9-systemd-toolchain` | `3e133f7` | [Passed](https://github.com/yarilc/rocky9-systemd-toolchain/actions/runs/50426518416) | — |
| `rust-toolchain` | `9d4c6ea` | [Passed](https://github.com/yarilc/rust-toolchain/actions/runs/50426526302) | — |

**Earlier pushes.** The `hull-ref-19` release CI and the six wrapper adoption
runs passed. The first pushed revisions carrying `share-agent-memory`
passed in all 17 repositories. The 17 revisions carrying
`define-update-admission-policy` also passed. Where a merge was bundled
with other commits, the recorded CI is for the pushed descendant. These
checks cover the green
`protect-git-and-documentation-privacy` run and the green
`allow-opal-acli-plugin-download` run. [`hull-ref-19` reference CI](https://github.com/yarilc/hull-core/actions/runs/49999634808) · [Privacy and shared memory CI](https://github.com/yarilc/hull-core/actions/runs/50106260593) · [The reference's published policy follow-ups](https://github.com/yarilc/hull-core/actions/runs/50524478482) · [Opal plugin CI](https://github.com/yarilc/hull-opal/actions/runs/50331365046)

**Reproduction before the fix.** The CI host unit list ran in clones without a
sibling `hull-core` on 2026-12-19. Compared with the pre-adoption baseline,
`hull-amber` (`1d7e4c5` to `7824711`) and `hull-slate` (`3b94011` to
`ee0d504`) added just the `unpinned package` failure. The `hull-opal` control
(`554cba2` to `7080f1f`) added none. The baseline and adopted commits shared
10 launcher failures in each wrapper. Slate also had the same wrapper
failure at both revisions. The logs show the session's SELinux and cgroup
limitations, and the virtiofs path failure in Slate.

**Reference checks.** Linux `aarch64`, host Python 3.11.2. The 60 propagation
and adoption-run tests passed. The `hull-ref-19` to `hull-ref-20` checklists
for all six wrappers listed `tests.test_image_pins` after the three fixed
modules. The nine image-pin tests passed. A temporary recipe passed with
`gcc=99.0.0-r1` and failed with `toolchain package is not pinned: gcc` after
the pin was removed.

The working-tree selector printed:

```text
9 changed paths since HEAD (working tree), tier default
Unit tests:
  python3 -B tools/parallel_tests.py test_adoption_run test_image_pins test_parity test_propagate test_release_run
Lint:
  compile with Python 3.9 (Rocky 9 image): tests/test_image_pins.py tests/test_propagate.py tools/propagate.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  python3 -I tools/legacy-names.py
  openspec validate fix-wrapper-image-pin-tests --strict
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

All commands passed. The five selected unit modules passed 88 tests. Rocky
Linux 9's Python 3.9.25 compiled the three files in one container. The
reference implementation was committed as `aa5517b`, and the branch privacy
check passed.

**Wrapper checks.** Six Luna subagents, one per wrapper with a private
directory and log, ran the CI host unit list on the published main and the
fix in isolated clones on 2026-12-20. The operator approved Luna for this
run. The comparisons and packaging used host processes, with no containers.
Each report was checked against its log. The five wrappers reproduced only
the GCC subtest as a main-only failure. Opal's image-pin suite passed at both
commits. The fix-only failure lists were empty. Every packaging dry-run used
the fix commit's `SOURCE_DATE_EPOCH`, `--source-repository yarilc/<wrapper>`
and `--source-revision <commit>`. Both archives passed
`sha256sum -c SHA256SUMS` and `--verify-archives`, including identical
extracted trees, the manifest, `--hull-version` and `--hull-help`.

| Repository | Fix commit | Image-pin tests at the fix | Shared failures after retries | Verified archives |
| --- | --- | ---: | ---: | ---: |
| `hull-amber` | `8003a8e` | 8 passed | 10 | 90 files |
| `hull-cobalt` | `af858f5` | 10 passed | 12 | 91 files |
| `hull-jade` | `ed3d869` | 9 passed | 11 | 90 files |
| `hull-opal` | `f780226` | 2 passed | 10 | 90 files |
| `hull-quartz` | `8b48cea` | 9 passed | 11 | 91 files |
| `hull-slate` | `746437d` | 9 passed | 11 | 91 files |

**Unavailable in the session.** The shared launcher failures reproduced on
both revisions: SELinux labeling on the workspace share, the `pids`
controller and offline qualification fixture, and warnings from `noexec`
native scratch. The wrapper qualification probes in Cobalt, Jade, Quartz
and Slate require native guest storage and fail on the workspace's virtiofs
mount. Cobalt's initial setup run also hit the Unix socket path limit. With
shorter paths, its setup case reached the same restricted-platform
architecture failure on both commits. One launcher permission test in the
first three wrappers failed with the scratch runner's private umask and
passed on both revisions with the standard CI umask. The table counts the
shared failures after those retries.

All six wrappers passed the legacy-name, whitespace and branch privacy
checks. Each was merged into local `main` with `--no-ff`. All six working
trees were clean and the privacy check of each `main` passed.

**Hosted CI after the push.** The user pushed `hull-core` and the six wrapper
`main` branches on 2026-12-20. At 01:04Z unauthenticated HTTPS queries showed
each published `main` equal to the local branch, and the privacy check of each
`main` passed. By 01:12Z the GitHub Actions API showed each commit's CI run
completed with success, so the five wrappers pass "Host unit tests" again.

| Repository | Published main | Hosted CI |
| --- | --- | --- |
| `hull-core` | `dd6b814` | [Passed](https://github.com/yarilc/hull-core/actions/runs/50562792614) |
| `hull-amber` | `66ec6b5` | [Passed](https://github.com/yarilc/hull-amber/actions/runs/50562778334) |
| `hull-cobalt` | `38b73c9` | [Passed](https://github.com/yarilc/hull-cobalt/actions/runs/50562785159) |
| `hull-jade` | `6e6d51f` | [Passed](https://github.com/yarilc/hull-jade/actions/runs/50562798985) |
| `hull-opal` | `1672c95` | [Passed](https://github.com/yarilc/hull-opal/actions/runs/50562806395) |
| `hull-quartz` | `9d0a4aa` | [Passed](https://github.com/yarilc/hull-quartz/actions/runs/50562813669) |
| `hull-slate` | `250bc83` | [Passed](https://github.com/yarilc/hull-slate/actions/runs/50562820346) |

Follow-up after closure:

- The operator pushes `hull-core` and the six wrapper `main` branches, then
  checks hosted CI at their published commits: done on 2026-12-20. Hosted
  CI passed at all seven published commits, including "Host unit tests" in
  the five wrappers (above).
- The reference's proxy base recheck remains in "Release `hull-ref-20`".

## Release `hull-ref-20` (2026-12-19)

**Candidate.** The branch `release-hull-ref-20` starts from `main`
`a0107a6f2eca7d841eba45a6d95fc1fa14861605`. The release covers `hull-ref-20`
since `hull-ref-19` (`7d06d4e`), with no tags between them. The merge, the
local tag and the six adoptions do not wait for the emergency recheck of the
proxy base. The plan held the push of the tag and of the seven `main` branches
for it; the follow-up below records the push. The release contains:
- **the changes to the shared inventory,** the files the wrappers copy:
  - `migrate-guard-compiler-alpine` (merge `2cad750`): the guard compiler on
    Alpine 3.25.1, and `network/control.py` accepting the static-PIE guard;
  - `refresh-proxy-python-base` (merge `1d1267e`): `network/Containerfile` on
    `python:3.11-slim-bookworm` `239247b4474b`, admitted under the emergency
    path for glibc DLA 4975-1;
  - `upgrade-session-engine-podman` (merge `15b06ea`):
    `launcher/engine/Containerfile` on Podman `v6.2.1-immutable`;
  - `fix-non-dumpable-guard-tests` (merge `c8e437d`): the two guard tests that
    failed the `hull-ref-19` native Linux run read the guard's descriptors
    through an observer;
  - `protect-git-and-documentation-privacy` (merge `b3242a5`): the privacy
    gate, `.github/scripts/privacy.py`, and the profile path fixed in
    `tests/test_launcher.py`;
  - `upgrade-actions-checkout`, `upgrade-actions-setup-python` and
    `upgrade-actions-attest-provenance` (merges `331ab27`, `586e48e` and
    `3f9813d`): the shared workflows on `node24` Actions;
- **reference-only changes:** `define-update-admission-policy`,
  `share-agent-memory`, `upgrade-shellcheck`, `migrate-powershell-lint-lts`,
  `upgrade-windows-validation-node` and `refresh-rocky-test-sample`, with the
  records of `kit-ref-6` and of the `hull-ref-19` native Linux run;
- **the preparation on this branch:** this record, the shared memory, the tag
  list of `docs/propagation.md`, the reference cell of
  `docs/network-contract.md` and the follow-up lines that name `hull-ref-20`.

`python3 -I tools/propagate.py ../<wrapper> hull-ref-19 HEAD` exited 0 for all
six wrappers, with the same plan: 14 modified shared files, one added
(`.github/scripts/privacy.py`), none removed, and no migration note. Each plan
asks to review two `AGENTS.md` lines that name `.github/scripts/privacy.py`,
which the adoption adds.

**Tag.** `release-hull-ref-20` was merged into `main` with `--no-ff` as
`1c2859840711160633d319274258df359e025ba0`, and the local annotated tag
`hull-ref-20` points to that merge. `git diff --name-only a0107a6 1c28598`
lists only `docs/` files and the shared memory, none of them among the 125
files of the wrappers' manifest. The tag's shared inventory is therefore the
one the session checks below used. Against the merge, the six dry runs
`hull-ref-19 HEAD` exited 0 with the plan above. `hull-ref-19` still peels to
`7d06d4e`, and `privacy.py check --ref` passed for the tag and for `main`.

**Environment.**
- Linux `aarch64`, kernel `7.2.11-300.fc45.aarch64`, with the workspace on
  `virtiofs`. Host Python 3.11.2, without `/usr/local/bin` in `PATH`, and Git
  2.39.5. `/tmp` is `noexec`.
- A shared rootless TCP Podman service: client 4.3.1, server 6.2.0, `crun`,
  the `cgroupfs` manager. The session had network access, so the pinned bases
  were pulled.
- Checks ran in disposable worktrees under the session scratch: the candidate,
  and `hull-ref-19` as the baseline, each beside links to the sibling
  checkouts. `parity.py` ran from the `hull-core` checkout at `a0107a6`.

**How the checks ran.**
- Three Haiku subagents ran a prepared script each: one unit group on the
  candidate, then on the baseline, each with its own log and private
  `HULL_TEST_TMPDIR`. Every report was checked against its log.
- The main session ran the static checks, the builds, the linters and the
  runner modes, one container at a time beside at most one test container.
  The unit groups ran as host processes while the builds, the linters and
  `--guard` used the engine; the other runner modes ran after the unit groups.
- `tests/run-runtime.sh` starts its runner as the calling UID, and the session
  UID 501 cannot write the engine-owned test volume. The runner modes
  therefore ran a scratch copy of the script, changed only to use
  `--user 1000:1000`, the engine user, and the candidate's path. A sampler
  counted the running containers every second.

**Selector.** `python3 -I tools/select-tests.py --tag hull-ref-19` reported
136 changed paths, tier `tag`, and
`map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608`.
It printed:
- the runtime image, the guard toolchain and the engine build;
- the full unit suite;
- ShellCheck, PSScriptAnalyzer and the Python 3.9 compilation of 17 files;
- `git diff --check`, `parity.py check block section`, `render_docs.py
  --check`, `legacy-names.py` and `actionlint` on the kit template workflows;
- strict validation of `migrate-hull-runtime-node24` and seven capabilities;
- the runner modes `--setup`, `--setup-runtime`, `--qualification`,
  `--wrapper`, default, `--network-policy`, `--guard` and `--network`;
- two manual steps: the macOS checklist and `tools/windows-validate.ps1` on
  Windows PowerShell 5.1.

**Images.** Built from the candidate, without pulling during the builds:

| Image | ID | Inputs |
| --- | --- | --- |
| `localhost/hull-core:latest` | `3fc108b42e24ba0a7f1169707d3cd5702e4b05e92ddcd37f2d09b625b493982d` | `podman build` with the `build-ca` secret and the `build-inputs-hash` label that `--hull-build` sets (`037c8edbc841…`), because `--hull-build` refuses the TCP engine |
| `localhost/hull-core-guard-toolchain:development` | `220568db2cf288ae91831a30faef30c235ff5909a7f1afd676bf8a658f14396d` | `network/guard-build.Containerfile`, Alpine 3.25.1 |
| `localhost/hull-core-engine:latest` | `4b024d94096d02c158bdf4f7f9cc6aec4853b86c61e92e7c05c92e8b862d2831` | Podman `v6.2.1-immutable`, `linux/arm64` |

| Check | Result |
| --- | --- |
| Full unit suite, host Python 3.11.2 | Candidate: 1184 tests, 16 failures, 8 errors and 94 skipped. `hull-ref-19` baseline: 1141 tests with the same 24 failing entries, from 15 test IDs. The runs were split into three groups of two workers. By module: 4 IDs in `test_launcher` (10 entries), 7 in `test_setup` and 4 in `test_session`; `test_qualification` passed. Session reasons: an undelegated `pids` controller, guest scratch on the `noexec` `/tmp`, SELinux labels refused on the workspace mount, `amd64` fixtures and the restricted-platform rules on `aarch64`, and bad file descriptors on the session file system. |
| Python 3.9.25 (Rocky Linux 9 image `b8e4494df188`) | All 17 selected files compiled from a read-only mount. |
| ShellCheck v0.12.0 | Exited 0. The pinned image is `linux/amd64` and ran under emulation. |
| `tools/powershell.sh` | PSScriptAnalyzer reported no findings, and the 78 shim cases passed. |
| `actionlint` 1.7.7 | Exited 0 on `toolchain-kit/.github/workflows/ci.yml` and `release.yml`. |
| Static checks | `git diff --check` and `git diff --check hull-ref-19 HEAD`, `render_docs.py --check`, `legacy-names.py`, and `bash -n` on the four shell scripts changed since `hull-ref-19` exited 0. `parity.py check block section` printed `block: aligned`, `section: aligned` and `claude: aligned`. |
| Strict OpenSpec | `migrate-hull-runtime-node24` and six capabilities are valid. `network-egress` exits 1 with five requirement-length warnings only, the same five as at `hull-ref-19` with the same CLI. |
| Core packaging dry-run | `SOURCE_DATE_EPOCH` came from `a0107a6`, with `--source-repository yarilc/hull-core` and `--source-revision a0107a6f2eca7d841eba45a6d95fc1fa14861605`. `hull-core-v1.1.0.tar.gz` and `.zip` were packaged, and `sha256sum -c SHA256SUMS` passed. `--verify-archives` verified 89 files in identical trees, with a complete manifest and passing `--hull-version` and `--hull-help`. The output was removed. |
| Core packaging dry-run at the tag | After the merge, the same dry-run ran in a clean worktree of `1c28598`, the commit the tag `hull-ref-20` points to: `SOURCE_DATE_EPOCH` from it (`1797715326`), `--source-repository yarilc/hull-core` and `--source-revision 1c2859840711160633d319274258df359e025ba0`. `sha256sum -c SHA256SUMS` passed, and `--verify-archives` verified 89 files in identical trees, with a complete manifest and passing `--hull-version` and `--hull-help`. The output and the worktree were removed. |
| `--guard`, without the three `test_guarded_multiplex_*` cases | 22 tests: 20 passed and 2 failed, with at most 2 containers. The production guard built from the new toolchain has SHA-256 `d6fb64f2c9ba43c5ef033150f162652adf7690a64d78f6e88295272e7bda6e28`, as in "Change `migrate-guard-compiler-alpine`". Both rewritten guard tests passed. `test_existing_late_sockets_and_aliases_across_bind_roots` fails in its unguarded positive control: the session engine refuses `AF_VSOCK` with `EPERM`. `test_production_filter_and_landlock_on_real_rootless_kernel` fails at `(41, 14)`: `tests/guard_runtime_fixture.py` is x86_64-only, with syscall 41 as `socket` and an i386 `int 0x80`. |
| `--guard` baseline | The same selection at `hull-ref-19`, with its Alpine 3.20 toolchain (`1c0c352ed4ec…`) and guard `5f4b5f69…`: 22 tests and 4 failures. The same two tests fail with the same errors, and the two tests that `fix-non-dumpable-guard-tests` rewrote fail with `Permission denied: '/proc/1/fd'`. |
| `--setup` | 133 tests, 1 failure and 6 errors, all among the unit suite's `test_setup` IDs. |
| `--network-policy` | 17 tests passed. |
| `--wrapper` | 177 tests and 2 failures, both entries of `test_selinux_launch_labels_only_the_directories_it_creates`, among the unit suite's IDs. |
| `--qualification`, two cases | `test_ordinary_report_check_interruption_preserves_shutdown_budget` and `test_record_publication_is_atomic_and_refuses_unsafe_paths` passed. |
| `--network`, four cases | Both `NetworkRuntimeInstallation` inventories, `test_unsafe_policy_and_missing_proxy_image_fail_before_agent` and `test_tampered_bootstrap_fails_before_application` passed. The controlled TLS evidence named the proxy image `da0cc20b313f…`, built from the candidate's `network/Containerfile`. |
| `--setup-runtime`, one case | `test_unrestricted_fresh_setup_and_shell` passed. |
| Default mode, 19 `RuntimeTests` cases | All passed, with at most 2 containers. |
| Unavailable in the session | The full `--qualification`, `--network`, `--setup-runtime` and default modes, and the three multiplex guard cases. They need at least three containers at once, and the session runs at most two: the qualification peer and probe, the guarded proxy and agent, the offline setup's qualification, and in the default mode `test_exit_code_and_concurrent_sessions`, `test_bounded_signal_shutdown_preserves_other_session`, `test_toolchain_library_sources_environment_and_read_only_mount` and `SessionEngineTests`. The session engine also never reached readiness in a session (`newuidmap`, "Change `upgrade-session-engine-podman`"), and nested systemd needs a delegating cgroup manager. The two manual steps need a Mac and a Windows host. |

**Adoption.** The six wrappers adopted `hull-ref-20` on 2026-12-19, in their
local `main`. Each record, "Adoption of `hull-ref-20`" in the wrapper's
`docs/validation.md`, cites this section. The results of the push and the
wrapper test fix are in [Change `fix-wrapper-image-pin-tests`](#change-fix-wrapper-image-pin-tests-2026-12-19).
Every plan copied the same 15 files,
and the applied runs left the 39 commit-pinned record links of
`docs/network-contract.md` unchanged. The packaging dry-run passed at each
adoption commit. The runner modes ran in the session where their cases fit two
containers, by the method above, and found defects that also fail before the
adoption, in wrapper files only:
- `hull-opal`: `--version` asks for ACLI authentication, the runtime image's
  `HULL_OPAL_CONFIG_DIR` reaches the runtime tests through the runner, and
  `test_owned_cleanup_leaves_no_session` counts the runner's container;
- `hull-quartz`: `test_setup_runtime.py` answers `n` to a prompt that accepts
  only `yes` or `no`, and
  `test_build_context_excludes_sensitive_and_unknown_inputs` fails under the
  image's `pipefail` shell.

No shared file causes them, so design D7 of `release-hull-ref-20` does not
apply and the tag stays at `1c28598`. The setup output also showed a defect in shared code,
there since `dd5b2e5`: when a profile has no `shared_dirs`, `setup/setup.py`
joins the characters of `'no other'` ("n, o,  , o, t, h, e, r"). It changes
printed text only and fails no test, so a change after the release fixes it.

Follow-up after closure:

- **Proxy base recheck:** at or after 2026-12-20T23:07:22Z, recheck the proxy
  base admitted under the emergency path ("Change `refresh-proxy-python-base`"),
  and record the result there and here. Done at 2026-12-20T23:31Z: the pin
  stays, neither withdrawn nor superseded (see that record). The push did not
  wait for it (next item). If it finds `239247b4474b` withdrawn or superseded
  by a fix of its own, a new emergency check opens its own change, and the
  corrected pin needs a new tag: design D7 of `release-hull-ref-20` after the
  push.
- **Push:** on 2026-12-19, before the recheck, the user reported the push. At
  23:01Z the seven `origin/main` refs in the session matched the local `main`
  branches (`hull-core` at `c6ff2f1`). Public HTTPS confirmed the tag and the
  hosted CI results. [Change `fix-wrapper-image-pin-tests`](#change-fix-wrapper-image-pin-tests-2026-12-19) records the checks.
- `bash tools/release-run.sh hull-ref-20` on WSL and on the native Linux host:
  tracked in "Product release v1.2.0 (2026-12-21)".
- `hull-opal` and `hull-quartz` open the changes that fix their defects, as
  their adoption records state (pending).
- A `hull-core` change fixes the `shared_dirs` text of `setup/setup.py`
  (pending).
- The adoption run of each wrapper: covered by the run from `hull-ref-15` to
  `hull-ref-20` tracked in "Product release v1.2.0 (2026-12-21)".
- Rerun `--hull-setup` for every installed wrapper on each host, because the
  proxy, engine and guard images change: tracked by host in "Product release
  v1.2.0 (2026-12-21)".

## Change `refresh-rocky-test-sample` (2026-12-19)

### Upstream admission

The 2026-12-19 18:25–18:29 UTC check found `9-ubi-init` active in the
[Docker Hub tag API](https://hub.docker.com/v2/repositories/rockylinux/rockylinux/tags/9-ubi-init).
The tag still pointed to index
`sha256:64a737ce96c437fd1362f5419e4b176fc07343cfed2a258a2d8dc44447a236aa`,
published on December 13 at 14:13:45 UTC. Both Linux children were pulled
by digest and inspected. The index had been public for more than 36 hours,
and the tag showed no newer build, withdrawal or younger image fix.

| Input | Current pin and OCI creation (UTC) | Releases after the pin (UTC) | Excluded | Decision | Pending |
| --- | --- | --- | --- | --- | --- |
| Linux amd64 test fixtures | `sha256:99cbe0f114cc4a71cca40a014d690251bb13df65ebc3fb06ff6ec1037e0e1086` (November 22 at 07:49:15) | December 6 sibling build `3e35859042c5` (OCI creation at 08:36:20). December 13 child `0e02ee0d2051` (Docker Hub child push at 14:13:35). | None | Admit `sha256:0e02ee0d20517b17de815092208d45182effb57465f5bb918e1b2c3a39bd208d`. | None |
| Linux arm64 explicit systemd sample | `sha256:6e04b867e63ac2a5c473bbe838e36661f48cb89227ee2761ba8efe02e04ff052` (October 25 at 05:48:41) | December 6 sibling build `3ac11d4ef367` (OCI creation at 08:37:06). December 13 child `583f3198533d` (Docker Hub child push at 14:13:39). | None | Admit `sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25`. | None |

- Rocky publishes no per-build notes for this tag. The [Rocky Linux 9.9 release notes](https://docs.rockylinux.org/latest/releases/release_notes/9_9/)
  cover the arm64 minor upgrade. Their ZFS, FIPS ML-DSA RPM signing and
  EFI capsule issues are outside the fixture's use. The examined image
  labels and config retain the Rocky UBI Init provenance, BSD-3-Clause
  image license, `/sbin/init` command and `SIGRTMIN+3` stop signal.
- `rpm -qa` on the extracted RPM databases found 161 packages per image.
  The December 6 and 13 inventories match within each architecture.
  The November amd64 pin already had the same package NEVRAs. The arm64
  image moved from Rocky 9.8 to 9.9 with 92 upgrades and zero removals,
  additions or downgrades. The new systemd is `252-79.el9_9.1.rocky.0.1`,
  DNF is `4.14.0-37.el9.rocky.0.1`, and RPM is `4.16.1.3-43.el9_9`.
- Compared installed RPM versions with the Rocky Linux 9 RLSA package lists
  in the [Apollo errata API](https://apollo.build.resf.org/v2/advisories)
  from the old builds through the feed refresh at 18:03:43 UTC on December
  19. The arm64 upgrade reaches the published versions for
  [RLSA-2026:99593](https://errata.rockylinux.org/RLSA-2026:99593) (RPM) and
  [RLSA-2026:98512](https://errata.rockylinux.org/RLSA-2026:98512) (glibc).
  Both previous and admitted fixtures predate the package fixes from
  [RLSA-2026:111400](https://errata.rockylinux.org/RLSA-2026:111400) (RPM),
  [RLSA-2026:110819](https://errata.rockylinux.org/RLSA-2026:110819) (glibc),
  [RLSA-2026:113916](https://errata.rockylinux.org/RLSA-2026:113916) (D-Bus)
  and [RLSA-2026:115016](https://errata.rockylinux.org/RLSA-2026:115016)
  (Expat). These package updates warrant a recheck when the next fixture
  image is published. There is no newer fixture image to admit through
  the emergency path at this check.
- [Rocky Linux's lifecycle](https://docs.rockylinux.org/releases/) lists
  security support for Rocky Linux 9 through 2032-05-31, outside the
  180-day reporting window.

### Session verification

The Linux `aarch64` session used Podman 4.3.1 with the rootless 6.2.0
session service, cgroup v2 and the `cgroupfs` manager. The recipe, RPM
runner default and Molecule target use the admitted amd64 digest. The
explicit ARM64 sample in `docs/setup.md` uses the admitted arm64 digest.

| Check | Result |
| --- | --- |
| Selected unit tests | 18 passed, including all 9 `test_image_pins` cases. The 54 opt-in runtime cases were skipped in unit mode. |
| Python 3.9 compatibility | `tests/mirror_rpm_runtime.py` compiled with Python 3.9.25 in the selected Rocky arm64 image. |
| Credential-free RPM mirror integration | Passed on `linux/arm64` with the admitted Rocky digest passed as a positional image override, alongside `localhost/al2023-systemd:1.0.0` (`linux/arm64`). DNF refreshed the controlled repository in both nested systemd containers and builds. Both isolated DNF runs produced the expected mirror failure. |
| ARM64 systemd sample in the existing session engine | Passed with `--systemd=always --network=none --pull=never` on the admitted arm64 digest. Systemd reported `running`, started `probe.service`, kept `journaled.service` active and captured `journaled-output` in its journal. |
| Wrapper-driven nested systemd | Unavailable. The targeted `test_systemd_runs_in_nested_containers` invocation with `HULL_TEST_SYSTEMD_SAMPLE` set to the admitted arm64 image skipped at `setUpClass` because `localhost/hull-core-engine:latest` was absent. The session's `cgroupfs` manager also lacks the required systemd delegation. |
| Full runner modes | Unavailable in this session. The default and `--network` modes require the reference runtime image, and `--network` also selects the guard toolchain, both absent here. Native amd64 execution of the RPM and systemd fixtures is pending after closure. |
| Static checks | `git diff --check`, the rendered docs and legacy name checks, and strict OpenSpec validation passed. |

`python3 -I tools/select-tests.py` used the actual changed paths
`docs/setup.md`, `docs/validation.md`,
`openspec/changes/refresh-rocky-test-sample/tasks.md`,
`tests/fixtures/mirror-molecule/molecule/default/targets.yml`,
`tests/mirror_rpm_runtime.py` and `tests/systemd-sample.Containerfile`.

```text
6 changed paths since HEAD (working tree), tier default
Images:
  localhost/hull-core:latest
  localhost/hull-core-guard-toolchain:development
Unit tests:
  python3 -B tools/parallel_tests.py test_image_pins test_mirror_validate test_network_runtime test_runtime
Lint:
  compile with Python 3.9 (Rocky 9 image): tests/mirror_rpm_runtime.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  python3 -I tools/legacy-names.py
  openspec validate refresh-rocky-test-sample --strict
Runner modes:
  bash tests/run-runtime.sh
  bash tests/run-runtime.sh --network
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

## Change `upgrade-windows-validation-node` (2026-12-19)

### Upstream admission

The check at 2026-12-19 18:09 UTC reviewed the final Krypton maintenance LTS
releases after the Windows validation pin. The [Node.js distribution index](https://nodejs.org/dist/index.json)
still lists 24.24.0 as the newest 24.x release. The
[GitHub release API](https://api.github.com/repos/nodejs/node/releases)
confirms both releases are final. The index dates 24.24.0 to December 7.
The later publication time in the table governs the 36-hour check.

| Input | Current pin | Releases after the pin (UTC) | Excluded | Decision | Pending |
| --- | --- | --- | --- | --- | --- |
| Linux x64 Node.js archive in `tools/windows-validate.ps1` | `24.22.3`, SHA-256 `4f2b175a6d53a5c617a80dba2676238a0688cef28c6da4eba35c7d844e66fcfb` | `24.23.0` on November 30 at 21:47:23 (archive `Last-Modified`), 23:07:40 (GitHub) and 23:08:34 (release notes). `24.24.0` on December 9 at 00:27:04 (archive `Last-Modified`), 08:56:39 (GitHub) and 08:57:26 (release notes). | None. The vendor still lists 24.24.0 and there is no younger 24.x fix. | Admit `24.24.0`, SHA-256 `e18f625c59096773a08eabc889e41a9b44a265478ca3ad36441b66f8216dde17`. | None. |

- The [24.23.0 notes](https://nodejs.org/en/blog/release/v24.23.0) describe
  additive API changes and Alpine support updates. The
  [24.24.0 notes](https://nodejs.org/en/blog/release/v24.24.0) and
  [December security advisory](https://nodejs.org/en/blog/vulnerability/december-2026-security-releases)
  cover HTTP, TLS and bundled dependency fixes. The review found no change
  affecting the validation recipe's endpoints, configuration or licensing.
  The [Linux x64 build requirements](https://github.com/nodejs/node/blob/v24.24.0/BUILDING.md#platform-list)
  still list kernel 4.18 and glibc 2.28 as the minimums. The regular admission
  path covers the security release without waivers.
- Verified [SHASUMS256.txt](https://nodejs.org/dist/v24.24.0/SHASUMS256.txt)
  with its [detached signature](https://nodejs.org/dist/v24.24.0/SHASUMS256.txt.sig)
  using the [Node.js release keyring](https://github.com/nodejs/release-keys).
  The signature was made on December 9 at 08:17:26 UTC by key
  `5BE8A3F6C8A5C01D106C0AD820B1A390B168D356`. The downloaded
  [Linux x64 archive](https://nodejs.org/dist/v24.24.0/node-v24.24.0-linux-x64.tar.xz)
  matched the signed SHA-256. The version, URL and SHA-256 match
  `node-toolchain/recipes/node24.x86_64.json`.
- The [Node.js release schedule](https://github.com/nodejs/Release#release-schedule)
  lists April 30, 2028 as the end of security support for 24.x, outside the
  180-day reporting window.

### Session verification

The Linux arm64 session ran the PowerShell container checks and the Python
unit tests in parallel. The diff changes only the embedded recipe's version,
archive URL and SHA-256.

| Check | Result |
| --- | --- |
| `bash tools/powershell.sh .` | PSScriptAnalyzer 1.25.0 reported zero warnings or errors in `localhost/powershell:1.0.0`. All 78 shim cases passed. |
| `python3 -B tools/parallel_tests.py test_alignment test_windows_bootstrap test_windows_enter` | All 51 tests passed. |
| Generated recipe and saved snapshot | Evaluated the embedded assignment in PowerShell, then ran `python3 -I -B setup/toolchains.py check <recipe>`. Hull accepted `validate-node24 24.24.0`. Saving and reloading the normalized recipe through the helpers used by registration and restore preserved the version, URL and SHA-256. |
| `git diff --check`, `python3 -I tools/legacy-names.py` and `openspec validate upgrade-windows-validation-node --strict` | Passed. |
| Windows PowerShell 5.1 | Pending after closure. The Linux arm64 session has no Windows PowerShell 5.1 or Windows Podman machine. Run the validation against an authorized disposable Windows checkout and confirm add, launch and restore. |

`python3 -I tools/select-tests.py` used the actual changed paths
`docs/validation.md`, `openspec/changes/upgrade-windows-validation-node/tasks.md`
and `tools/windows-validate.ps1`.

```text
3 changed paths since HEAD (working tree), tier default
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_windows_bootstrap test_windows_enter
Lint:
  bash tools/powershell.sh .
Checks:
  git diff --check
  python3 -I tools/legacy-names.py
  openspec validate upgrade-windows-validation-node --strict
Manual:
  on a Windows host, from hull-core: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

## Change `migrate-powershell-lint-lts` (2026-12-19)

### Upstream admission

The check at 2026-12-19 17:27 UTC admits the PowerShell 7.6.11 LTS Linux
archives and the Ubuntu 24.04 .NET 10 dependency image already used by
`powershell-toolchain`. Microsoft still lists 7.6.11 as its
[LTS release](https://github.com/PowerShell/PowerShell/blob/master/tools/metadata.json).
The [release API](https://api.github.com/repos/PowerShell/PowerShell/releases/tags/v7.6.11)
reports a final release published at 2026-12-08 19:28:16 UTC. Both archives
have earlier asset timestamps and matching download `Last-Modified` headers
(19:14:32 UTC for x64 and 19:14:17 UTC for arm64, on December 8).
Downloads of both archives match Microsoft's
[published checksums](https://github.com/PowerShell/PowerShell/releases/tag/v7.6.11).

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| PowerShell lint runtime | 7.4.7 on Ubuntu 22.04, `mcr.microsoft.com/powershell@sha256:663a172849444279d8e7b50e19977b6e42380eae6856bdc8931ca08e2e03e92a` (linux/amd64, config created 2025-01-30 23:43:57 UTC) | [GitHub releases](https://api.github.com/repos/PowerShell/PowerShell/releases), from 7.4.10 (2025-05-13 16:15:36 UTC) through 7.4.22 (2026-10-25 17:19:31 UTC), 7.5.1 (2025-04-24 21:15:25 UTC) through 7.5.13 (2026-10-25 17:22:11 UTC), 7.6.0 (2026-03-18 18:49:57 UTC) through 7.6.11 (2026-12-08 19:28:16 UTC), and 7.7.0 (2026-11-10 20:18:47 UTC) and 7.7.1 (2026-12-08 19:29:32 UTC) | 7.4 and 7.5 are retired, 7.7 is outside LTS, preview and RC builds are prereleases. The [MCR PowerShell tag list](https://mcr.microsoft.com/v2/powershell/tags/list) has preview 7.6 tags only. `lts-ubuntu-22.04` still resolves to the current digest. The generic `lts` index is older (linux/amd64 config from 2024-04-10) and lists linux/amd64, linux/arm/v7 and windows/amd64. The [Microsoft SDK image](https://mcr.microsoft.com/v2/dotnet/sdk/manifests/10.0.405-noble) carries PowerShell 7.6.11 but its current index `75e4e163eab3` is under 36 hours old (later linux/amd64 config created 2026-12-18 08:28:20.349 UTC, linux/arm64 at 08:28:14.354 UTC). | Admit the 7.6.11 archives for linux/amd64 and linux/arm64 and use the kit's offline installation pattern. | SDK rebuild at 2026-12-19 20:28:20.349 UTC for those two platforms. |
| .NET 10 Ubuntu Noble dependency base | Ubuntu 22.04 in the old PowerShell image | [MCR `10.0-noble` index](https://mcr.microsoft.com/v2/dotnet/runtime-deps/manifests/10.0-noble): December 8 build already pinned in the kit (later linux/arm64 config created 2026-12-08 01:40:07.501 UTC), December 18 rebuild `77715ec065db` (later linux/arm64 config created 2026-12-18 08:27:24.208 UTC) | December 18 rebuild is under 36 hours old. On arm64 it advances glibc from `2.39-0ubuntu8.12` to `2.39-0ubuntu8.13` and tar from `1.35+dfsg-3ubuntu0.4` to `1.35+dfsg-3ubuntu0.5`. OpenSSL `3.0.13-0ubuntu3.18`, ICU `74.2-1ubuntu3.3` and coreutils `9.4-3ubuntu6.3` match. The [glibc notice](https://ubuntu.com/security/notices/USN-9730-1) concerns libc regex, wide input conversion and legacy encodings, outside this offline lint run's managed regex and UTF-8 input paths. The [tar notice](https://ubuntu.com/security/notices/USN-9755-1) concerns incremental dumps and `--one-top-level`. The build extracts a checksum-verified Microsoft archive with neither mode. | Admit the kit's `sha256:b1a0b1e8116082810ca5962a25a5fbbbc5c1254562305454f6747122dbf25545` index. | Base rebuild at 2026-12-19 20:27:24.208 UTC, tracked by the kit's `refresh-powershell-dotnet-base` change. |
| PSScriptAnalyzer | 1.25.0 | No later release in the [PowerShell Gallery](https://www.powershellgallery.com/packages/PSScriptAnalyzer/1.25.0), which reports publication on 2026-03-20. The package declares no dependencies. | None. The Gallery download matches the existing pin. | Keep 1.25.0, SHA-256 `14e634c828eb98efb9f40b2918ba90f139ed5eccdf663a2a747736d996995d60`. | None. |

- The selected dependency index includes linux/amd64
  (`sha256:f80a5cfc950fa1efdc421c53d5f7fefffb372977a8ea4c91aa8472d0f5cba6dd`) and
  linux/arm64
  (`sha256:495fb8a80fd00d4d0436dca8df65ed644a75ca5a5ebd7528b896d178d0ea6de3`).
  The archive pins are `8c0150127a24e1d2058b725d205fde9c64217934f9ff7bb1b5e14ccc68a2d798`
  for x64 and `92e565d57588b625d3f086b94101bc5b1250cc22d07f50b02b1f7313fee7ebb0`
  for arm64.
- The [release notes](https://github.com/PowerShell/PowerShell/releases) and
  [7.6 upgrade notes](https://learn.microsoft.com/en-us/powershell/scripting/whats-new/what-s-new-in-powershell-76)
  cover the .NET 10 transition, module and command changes, and removal of
  update notifications in 7.6.10. The lint command uses the pinned analyzer
  with `-NoProfile`, local scripts and a fake `wsl.exe`. The built-in
  ThreadJob module, interactive completion, and Windows-specific packaging
  changes are outside that path. The MIT PowerShell license is unchanged.
  The Linux archive moves the runtime to `/opt/microsoft/powershell/7`,
  retaining `pwsh` on PATH and the analyzer at the shared module path.
- The [PowerShell advisories](https://github.com/PowerShell/PowerShell/security/advisories),
  [PSScriptAnalyzer advisories](https://github.com/PowerShell/PSScriptAnalyzer/security/advisories)
  and [.NET 10.0.16 servicing notes](https://github.com/dotnet/core/blob/main/release-notes/10.0/10.0.16/10.0.16.md)
  were reviewed. PowerShell 7.6.11 picked up the December .NET servicing
  release. ASP.NET, NuGet restore, and QUIC advisories are outside the
  offline lint and shim use. The archive and base both pass regular admission.
- [Microsoft's lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle)
  places PowerShell 7.4 and 7.5 end of support on 2026-11-10 and 7.6 LTS
  end of support on 2028-11-14. Ubuntu 22.04 leaves standard support in May
  2027, within 180 days of this check, with extended coverage available.
  Ubuntu 24.04 has standard support through May 2029.
  [Ubuntu release cycle](https://ubuntu.com/about/release-cycle).

### Session verification

The change replaces the old PowerShell image digest with the admitted Noble
index and uses the PowerShell archive for the Podman builder's architecture.
The host verifies the PowerShell archive and analyzer package before the build.
The network-disabled build repeats both checks, keeps the archives in
read-only build mounts, and imports and exercises the installed analyzer.

`python3 -I tools/select-tests.py` selected the following checks for
`docs/validation.md`, `tools/powershell.Containerfile`, `tools/powershell.sh`,
and `openspec/changes/migrate-powershell-lint-lts/tasks.md`:

```text
4 changed paths since HEAD (working tree), tier default
Unit tests:
  python3 -B tools/parallel_tests.py test_powershell_tool
Lint:
  bash tools/shellcheck.sh .
  bash tools/powershell.sh .
Checks:
  git diff --check
  python3 -I tools/legacy-names.py
  openspec validate migrate-powershell-lint-lts --strict
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

Independent checks ran in parallel with separate logs on Linux arm64, Python
3.11.2, and Podman client 4.3.1 with server 6.2.0. ShellCheck and PowerShell
shared the session engine. The offline install smoke ran first with
`--network=none --pull=never` against the pre-pulled arm64 child digest
listed above.

| Check | Result |
| --- | --- |
| `test_powershell_tool` | 12 passed. |
| Offline build and smoke on linux/arm64 | Both checksums passed in the build. The built image reported PowerShell `7.6.11`, .NET `10.0.16`, and PSScriptAnalyzer `1.25.0`. The analyzer smoke passed with no findings, and both build archives were absent from the final image. |
| `bash tools/powershell.sh .` | Passed on the new fallback image after disabling toolchain discovery, and on the registered toolchain image selected by the explicit override. PSScriptAnalyzer reported no warnings or errors and all 78 shim cases passed in each run. |
| `bash tools/shellcheck.sh .` | Passed with the pinned ShellCheck 0.12.0 image. Podman emitted an amd64-on-arm64 platform warning. |
| `bash -n tools/powershell.sh`, `tools/legacy-names.py`, strict OpenSpec validation, `git diff --check` | Passed. |
| linux/amd64 offline build and smoke | Native execution was unavailable on the session's arm64 engine. The emulated build resolved the admitted amd64 base and verified both inputs before PowerShell failed at module import with `'ValueFromPipeline' property specified was not found`. The unmodified kit recipe also failed under the same emulation with a .NET access violation and QEMU abort. Running the upstream x64 archive directly with a minimal parameter-binding script and no analyzer also produced a QEMU segmentation fault. Microsoft excludes QEMU from [.NET 10 support](https://github.com/dotnet/core/blob/main/release-notes/10.0/supported-os.md#notes). |

Follow-up after closure:

- Run `tools/powershell.sh` through the fallback build on a native linux/amd64
  host to verify the x64 archive's runtime and analyzer together.
- Run `tools/windows-validate.ps1` on a Windows host with Windows PowerShell
  5.1, which is unavailable in this Linux session.

## Change `upgrade-session-engine-podman` (2026-12-19)

### Upstream admission

The check at 2026-12-19 17:00 UTC admits Podman 6.2.1 on the stable immutable
image line. The later of GitHub release and Quay publication is 2026-11-30
03:36:02 UTC, over 19 days before the check.

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| Session engine base in `launcher/engine/Containerfile` | `v6.2.0-immutable@sha256:e0da0a3aba6b332587c693dc206efa2dd2888dde286c280ef852cbad72c0e701` ([Quay](https://quay.io/api/v1/repository/podman/stable/tag/?specificTag=v6.2.0-immutable), 2026-11-18 03:31:51 UTC) | `v6.2.1` ([GitHub release API](https://api.github.com/repos/podman-container-tools/podman/releases/tags/v6.2.1), 2026-11-24 17:00:07 UTC) and `v6.2.1-immutable` ([Quay](https://quay.io/api/v1/repository/podman/stable/tag/?specificTag=v6.2.1-immutable), 2026-11-30 03:36:02 UTC) | Quay's mutable `v6.2.0` and `v6.2.1` tags were rebuilt on 2026-11-27 03:32:33 and 2026-12-18 04:20:30 UTC, respectively. Their digests can be removed on rebuild. Floating aliases and the parallel 5.8 maintenance line fall outside the selected line. | Admit `v6.2.1-immutable@sha256:1e0371fee6f525d3cc961036a1b5bfe664a2932218aebc461f8264004f7a6896`. | None. |

The tag and digest resolved to identical OCI index bytes on Quay for each
pin. The SHA-256 digests of the indexes, the four children of each index and
their image configs matched the registry descriptors. Each child config
matched the platform in the index and declared its pin's Podman version.
Both sets use the same [upstream image recipe](https://github.com/podman-container-tools/image_build/blob/646441e98687d7b5d1d40535842ead16086d52ce/podman/Containerfile),
whose stable flavor installs RPMs from Fedora's stable updates.

| Platform | Previous child SHA-256 | Admitted child SHA-256 |
| --- | --- | --- |
| `linux/amd64` | `39a21e7832dbf018803aae152b421fc589563678e2559d36125a9cc4aba2617a` | `b8807784a0442972cd8c41cfc50ff04b81f65aa1f0d5327a2aab3f73206d9499` |
| `linux/arm64` | `cf22cb4c0da4a0e918015f59bab712e281bc7098f959f7ea5cd3a2c5c92fa44e` | `05e828290aab611141396e13c155ad72a44800e8b8bc9c9d58b24624c07c33bc` |
| `linux/ppc64le` | `f664ac2d99d09ac49dcf1cf159a082c714315fa911f9522ed594125d403bca29` | `8506856fcf4d2b31dfd3ae1c7f7be8122c8c02a74f204ab5e857bc5e33cb0f8f` |
| `linux/s390x` | `fbc7997c41a76942bf8611ff0b13720d0110097f7491107770aa0d2592908c08` | `b2406c6855463ee3f13f2d1749c71be3f139f3972fce85dd33da83c10bb75d6c` |

- **Release review.** [Podman 6.2.1](https://github.com/podman-container-tools/podman/releases/tag/v6.2.1)
  fixes rootless `exec` handling of `oom_score_adj`, supplementary groups
  for `--userns=nomap`, read-only starts with secrets and the directory for
  remote build temporary files. It also restores CDI 1.1.0 to address a
  downstream build compatibility issue. The notes document no migration or
  change to service endpoints, runtime requirements, configuration paths or
  licensing for the session engine. The [release list](https://github.com/podman-container-tools/podman/releases)
  and Quay tags showed no withdrawal or younger fix on this line.
- **Advisories.** The [Podman advisories](https://github.com/podman-container-tools/podman/security/advisories)
  and [6.2.0 notes](https://github.com/podman-container-tools/podman/releases/tag/v6.2.0)
  already place the fixes for CVE-2026-121885, CVE-2026-111361 and
  CVE-2026-123876 in the previous pin. The published checkpoint/restore
  advisory (CVE-2026-94603) excludes rootless operation and was fixed in
  6.1.3. No applicable emergency condition was identified.
- **Support.** Podman's security policy gives no fixed end date for the
  current stable line. [Fedora 45's published end date](https://packages.fedoraproject.org/pkgs/fedora-release/fedora-release/fedora-45-updates.html)
  is 2027-12-08, outside the 180-day reporting window.

### Session verification

The recipe diff replaces the tag and index digest on the single `FROM`
line. The recipe tests validate the immutable reference format and derive
their fixtures from the current recipe. The setup identity derives from the
engine inputs and needs no separate version update.

The Linux `aarch64` development session ran kernel
`7.2.11-300.fc45.aarch64`, Python 3.11.2, OpenSpec 2.3.0 and Podman client
4.3.1 against a rootless Podman 6.2.0 service with Netavark and `cgroupfs`.
The session used TCP to reach that service. The test runner used its Unix
socket and a disposable native volume under the service UID. Container
checks shared one engine and ran serially.

| Check | Result |
| --- | --- |
| Pin and offline image build | Passed. Podman reported both the verified `arm64` child and the admitted index in `RepoDigests`. The selector's engine build ran with `--pull=never --network=none` and produced `sha256:ef95c7fa1bf21634312148049cf629da3db1e5f6ae9a5b2214fc4da11b5d1a13`. Its binary reported Podman 6.2.1 on Fedora 45. The RPMs included `podman-6.2.1-1.fc45`, `crun-1.31-1.fc45`, `netavark-2.1.0-1.fc45` and `aardvark-dns-2.1.0-1.fc45`. |
| `test_engine`, `test_image_pins`, `test_toolchains` | All 125 cases passed, with separate scratch directories and independent unit runs. |
| Reference runtime and guard preparation | The exact maintenance opt-in and `--hull-build` produced runtime image `sha256:23f7bac9ca7d84b464b218dffb304cd98214ab538abf953ab8ca159b45acff79`. The pinned guard compiler image built and the qualification runner packaged the guard. The unrestricted runtime case for persisting toolchain state between shared sessions passed. |
| Qualification and network selections | All 48 qualification contracts passed both on session Python and in the native runner. The same runner passed two qualification runtime cases for atomic publication and report-check interruption and four network cases for installation inventories and refusal of unsafe inputs. |
| Session engine startup, both pins | Unavailable. The production engine options and derived seccomp profile started both images with the same disposable native image store. Both exited before readiness with `newuidmap: write to uid_map failed: Operation not permitted`. The previous-pin control was built from the unmodified recipe at `ed2b2d8`. The standalone qualification engine case also timed out waiting for rootless readiness. |
| Full qualification, `SessionEngineTests` and offline engine network case | Unavailable. The startup failure prevents fresh and reused engine-session checks. Full qualification and the combined agent and engine modes also require more than the session's two concurrent containers when run through the Unix socket runner. |
| Nested systemd | Unavailable. The session's `cgroupfs` service does not delegate the controllers required by the systemd case. The pinned Rocky fixture also resolves to `linux/amd64` on this `arm64` session. |
| Static checks | `git diff --check`, `tools/legacy-names.py`, strict OpenSpec validation and the Git privacy identity check passed. |

The selector ran against `launcher/engine/Containerfile`,
`docs/validation.md` and
`openspec/changes/upgrade-session-engine-podman/tasks.md`.

```text
3 changed paths since HEAD (working tree), tier default
Images:
  localhost/hull-core:latest
  localhost/hull-core-guard-toolchain:development
Prepare:
  podman build --pull=never --tag localhost/hull-core-engine:latest launcher/engine
Unit tests:
  python3 -B tools/parallel_tests.py test_engine test_image_pins
Checks:
  git diff --check
  python3 -I tools/legacy-names.py
  openspec validate upgrade-session-engine-podman --strict
Runner modes:
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh -k SessionEngineTests
  bash tests/run-runtime.sh --network -k test_offline_session_engine_has_no_external_path
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

### Follow-up after closure

Repeat full qualification, both session-state modes, the nested systemd
case and the offline engine network case in the release runs of `hull-ref-20`.
Adopt the shared engine recipe through the normal wrapper release process,
with `hull-ref-20`.

## Change `refresh-proxy-python-base` (2026-12-19)

### Upstream admission

The check at 2026-12-19 16:43 UTC admits the December 19 Docker Official
Image rebuild of `python:3.11-slim-bookworm` under the emergency path.

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| CONNECT proxy Python base in `network/Containerfile` | `sha256:94a8fee35252d06ab75856f15f12c7bae67b10e8a6da93c7fded82b2610926cd` | November build `ef56ae98435c` (2026-11-24 14:07 UTC, recorded Docker Hub check below); December build `239247b4474b` (2026-12-19 11:07:02.651384 UTC, [Docker Hub tag metadata](https://hub.docker.com/v2/repositories/library/python/tags/3.11-slim-bookworm); 11:07:21.300419 UTC for the [3.11.18 alias](https://hub.docker.com/v2/repositories/library/python/tags/3.11.18-slim-bookworm)) | November build superseded by the admitted fix. It still carries glibc `deb12u14` on both tested platforms. | Admit `sha256:239247b4474bd06f64928957080b8b3f0e6b889288c1d1c9cbe77ad489628254`. | Recheck the emergency admission at or after 2026-12-20 23:07:22 UTC. |

- **Release review.** Both tags were active and resolved to the same OCI
  index on `registry-1.docker.io`. The [Official Images source manifest](https://github.com/docker-library/official-images/blob/master/library/python)
  lists both tags and the [Python 3.11 slim Bookworm recipe](https://github.com/docker-library/python/blob/83054588043b3a7ac1ce8324c9242164b632beb9/3.11/slim-bookworm/Dockerfile).
  There are no separate release notes for these same-tag rebuilds. The
  [index history](https://github.com/docker-library/repo-info/commits/master/repos/python/remote/3.11-slim-bookworm.md)
  shows two Nov 5 indexes (`6cbe849bdc87`, `a83ba18aef0f`, observed by
  11:56:58 and 17:53:27 UTC), two Nov 24 indexes (`c16857aad545`,
  `ef56ae98435c`, by 12:05:06 and 19:03:12 UTC), and three Dec 19 indexes
  (`a93403c4fd8e`, `e71b1f7571b52`, `239247b4474b`, by 05:56:56,
  09:57:04 and 11:55:28 UTC). The platform manifests show the Dec 19
  indexes gaining rebuilt architectures in stages, with identical
  `amd64` and `arm64/v8` children. No newer fix or withdrawal was found.
- **Emergency condition.** The current pin carries glibc `2.36-9+deb12u14`.
  The proxy depends on glibc, and [Debian DLA-4975-1](https://security-tracker.debian.org/tracker/DLA-4975-1)
  confirms the fix in `2.36-9+deb12u15` independently of Docker Hub.
  The candidate carries the fixed version on both platforms. It was about
  5 h 36 min old by the later Docker Hub publication time. The 36-hour
  minimum is the only condition waived.
- **Support.** [PEP 664](https://peps.python.org/pep-0664/) lists Python
  3.11 security support through October 2027, and [Debian LTS](https://www.debian.org/News/2026/20260712)
  covers Bookworm through 2028-06-30. Neither support window ends within
  180 days.

The registry check verified index, manifest, config and layer digests and read
the installed entries in `/var/lib/dpkg/status` from the last layer with that
file. The two platforms report the same 105 package names and versions at
each of the three checkpoints. The Nov 5 indexes and the earlier Nov 24
index have the same package inventories as `ef56ae98435c` on both platforms.

| Index | `linux/amd64` manifest and config creation (UTC) | `linux/arm64/v8` manifest and config creation (UTC) |
| --- | --- | --- |
| Previous `94a8fee35252` | `sha256:061c190f3d5815b341a18dfe8a45771f8ba68c15a607ea56997fde3009ac4eec`, 2026-10-28 02:08:01 | `sha256:87315badf0e37929a5c665b26b5242a874dfe9b0c912e5565f07bf6c5eb0aa19`, 2026-10-28 02:10:20 |
| November `ef56ae98435c` | `sha256:0f6686ddd2ccdb042d2b5b15f1cc6f015b2fdf5dc159fcccd9d4ad9d70904898`, 2026-11-24 05:07:20 | `sha256:8a0b046f63a9fb3f749a20e87478cdf76fc947f79fb884f2bc9e776772568adb`, 2026-11-24 05:14:00 |
| Admitted `239247b4474b` | `sha256:868a6a1e674d0095a1d8b8c1521a647d7fe811ce10f30a25cad6ab056e921411`, 2026-12-19 03:10:00 | `sha256:c29eba28c374ddfb2934c816aa9fa57022ef6516cb76e0ef2016bedd684a3c3b`, 2026-12-19 03:18:33 |

| Installed packages | Previous pin | November build | Admitted build | Review source |
| --- | --- | --- | --- | --- |
| `apt`, `libapt-pkg6.0` | `2.6.1` | `2.6.2` | `2.6.2` | [DLA-4880-1](https://security-tracker.debian.org/tracker/DLA-4880-1) |
| `tzdata` | `2026e-0+deb12u1` | `2026f-0+deb12u1` | `2026f-0+deb12u1` | [IANA 2026f notes](https://data.iana.org/time-zones/tzdb/NEWS) |
| `libc6`, `libc-bin` | `2.36-9+deb12u14` | same | `2.36-9+deb12u15` | [DLA-4975-1](https://security-tracker.debian.org/tracker/DLA-4975-1) |
| `zlib1g` | `1:1.2.13.dfsg-1` | same | `1:1.2.13.dfsg-1+deb12u1` | [DLA-4951-1](https://security-tracker.debian.org/tracker/DLA-4951-1) |
| `util-linux`, `util-linux-extra`, `mount`, `libblkid1`, `libmount1`, `libsmartcols1`, `libuuid1`, `bsdutils` (with epoch `1:`) | `2.38.1-5+deb12u3` | same | `2.38.1-5+deb12u4` | [DLA-4976-1](https://security-tracker.debian.org/tracker/DLA-4976-1) |
| `libpam-modules`, `libpam-modules-bin`, `libpam-runtime`, `libpam0g` | `1.5.2-6+deb12u2` | same | `1.5.2-6+deb12u3` | [DLA-4941-1](https://security-tracker.debian.org/tracker/DLA-4941-1) |
| `libzstd1` | `1.5.4+dfsg2-5` | same | `1.5.4+dfsg2-5+deb12u1` | [DLA-4946-1](https://security-tracker.debian.org/tracker/DLA-4946-1) |
| `login`, `passwd` | `1:4.13+dfsg1-1+deb12u2` | same | `1:4.13.1+dfsg1-0+deb12u1` | [DLA-4990-1](https://security-tracker.debian.org/tracker/DLA-4990-1) |

### Image input diff

`network/Containerfile` changes the digest on its `FROM` line from
`94a8fee35252` to `239247b4474b`. The diff confirms that the image
repository and the proxy build instructions remain the same.
The update changes all four layer digests and 21 installed package versions
in each platform image, with no package additions or removals. The OCI
runtime configuration, including `PYTHON_VERSION` and the Python source
checksum, is identical between the previous and admitted base. Both use
[CPython 3.11.18](https://www.python.org/downloads/release/python-31118/).
Podman pulled the tag, reported the admitted index in `RepoDigests`,
and ran `python3 --version` and `dpkg-query` for `apt`, `libc6`,
`util-linux` and `zlib1g` in the native `arm64` image. Those reported
versions match the registry inspection.

### Session verification

Linux `aarch64` with a `virtiofs` workspace, Python 3.11.2, OpenSpec 2.3.0
and Podman client 4.3.1 against the rootless Podman 6.2.0 Netavark engine.
The session client used the engine over TCP. Runner retries used the engine's
Unix socket from a disposable runner container under UID 1000, the engine
user. The session UID 501 could not write the engine-owned test volume in
the first two runner invocations. Tests used dedicated scratch paths and logs.

The `arm64` proxy built from `network/Containerfile` had immutable image ID
`sha256:69efa7aac7c7473500c75e395a417d93a3688c098db5d1370e3f0ea410da5624`,
with entry point `python3 /opt/hull-egress/proxy.py`. The built image reported
Python 3.11.18 and OpenSSL 3.0.22. The reference runtime image and guard compiler
image also built successfully for the runner.

| Check | Result |
| --- | --- |
| `test_image_pins`, `test_setup` | All 9 image pin cases passed. The combined run had 142 tests, 1 failure and 8 errors. A clean export of `0bfb201` produced the same failing cases and subcases. The setup fixtures hit `amd64` assumptions on `aarch64`, two bad file descriptors on the session filesystem, and a missing SELinux label call in the smoke fixture. |
| `test_network_policy`, `test_tls_proxy`, `test_qualification` on host Python | 78 passed of 86. Eight cases require the real rootless qualification harness. |
| `test_network_policy`, `test_tls_client_hello`, `test_tls_proxy` in the built proxy image | All 41 passed using the image's Python and OpenSSL. Packaged Python files matched the checkout. The policy path test passed after setting its state root to the private tmpfs in the read-only container. |
| Proxy process readiness and CONNECT in the built image | The production entry point published a Unix socket and readiness for synthetic provider and mirror manifests, with `mux=2`, `tls=tls-clienthello-sni-v2` and `filter=native-aarch64-v1`. The production proxy and relay also completed HTTP requests through verified TLS 1.2 and TLS 1.3 to a loopback fixture in a container with `--network=none`. These checks used a synthetic guard identity. |
| Reference build and unrestricted launch | In a disposable native checkout, `--hull-build` with exact maintenance opt-in and the build CA secret produced the labeled runtime image `sha256:4935f36ebbe4aba1f2cf50272dbf96864c4e0cca575eae2ffd0f9cb5756efbb5`. The launcher ran a command in unrestricted mode with isolated state. |
| `--qualification` and `--network`, serial case selections with the engine UID | All six cases passed with the runtime image built by `--hull-build`. They cover interruption, atomic report publication, unsafe policy and missing proxy refusal, tampered bootstrap refusal, and both installation file inventories. With the earlier unlabeled runtime image, interruption and missing-proxy checks failed on both the candidate and a clean export of `0bfb201` before reaching their assertions. |
| Full restricted qualification and guarded network acceptance | Unavailable in this session. The qualification peer, guarded probe and outer runner require at least three simultaneous containers. The session limit is two. |
| `git diff --check`, `tools/legacy-names.py`, `openspec validate refresh-proxy-python-base --strict`, `privacy.py identity` | Passed. |

The selector ran against `network/Containerfile`, `docs/validation.md` and
`openspec/changes/refresh-proxy-python-base/tasks.md`:

```text
3 changed paths since HEAD (working tree), tier default
Images:
  localhost/hull-core:latest
  localhost/hull-core-guard-toolchain:development
Unit tests:
  python3 -B tools/parallel_tests.py test_image_pins test_setup
Checks:
  git diff --check
  python3 -I tools/legacy-names.py
  openspec validate refresh-proxy-python-base --strict
Runner modes:
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh --network
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

Follow-up after closure: recheck the emergency admission at the time above.
The push of `hull-ref-20` waits for it. After the adoption of `hull-ref-20`,
verify wrapper setup and restricted qualification on the operator hosts.

**Emergency recheck (2026-12-20T23:31Z).** 36.4 hours after the later push,
Docker Hub still pointed `3.11-slim-bookworm` and `3.11.18-slim-bookworm`
at `239247b4474b`, with the same `linux/amd64` and `linux/arm64/v8`
manifests as in the table above and no push after 2026-12-19T11:07:21Z. The
registry still served the index by digest, and python.org listed no 3.11
release after 3.11.18. The pin is neither withdrawn nor superseded by a fix
of its own: it stays, and no new emergency check opens.

## Change `migrate-guard-compiler-alpine` (2026-12-19)

### Upstream admission

The check at 2026-12-19 02:15 UTC admits Alpine Linux `3.25.1`
(`docker.io/library/alpine` multi-architecture OCI image index
`sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e`) with
pinned compiler packages `gcc=15.2.0-r9`, `musl-dev=1.2.6-r7`, and
`binutils=2.45.1-r1`. `network/guard-build.Containerfile` previously pinned
Alpine `3.20` (`sha256:d9e853e87e55526f6b2917df91a2115c36dd7c696a35be12163d44e6e2a4b6bc`,
end of support `2026-04-01`) with `gcc=13.2.1_git20240309-r1`,
`musl-dev=1.2.5-r4`, and `binutils=2.42-r1`, and the Windows and runtime smoke
fixtures pinned its `linux/amd64` child
`sha256:c64c687cbea9300178b30c95835354e34c4e4febc4badfe27102879de0483b5e`.

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| Guard compiler base (`network/guard-build.Containerfile`) and Alpine smoke fixtures (`tools/windows-validate.ps1`, `tests/test_runtime.py`, `tests/test_network_runtime.py`) | Alpine `3.20` index `d9e853e87e55` (`amd64` `c64c687cbea9`, `arm64` `45e09956dc66`) | `3.21.x`–`3.24.x` (older branches); `3.25.0` index `694479177966` (`2026-12-03` [Alpine 3.25.0 notes](https://alpinelinux.org/posts/alpine-3.25.0-released/), `2026-12-04T05:24:30Z` Docker Hub `tag_last_pushed`); `3.25.1` index `deacde40308b` (`2026-12-15` [Alpine 3.25.1 notes](https://alpinelinux.org/posts/alpine-3.25.1-released/), `2026-12-16T05:24:29Z` Docker Hub `tag_last_pushed`); `edge` | `edge`: rolling development branch, not general availability; `3.21` (EOL `2026-11-01`) and `3.22` (EOL `2027-05-01`, within 180 days). Release notes read for `3.21.0`, `3.22.0`, `3.23.0`, `3.24.0`, `3.25.0`, and `3.25.1` | admit Alpine `3.25.1` index `sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e` (`amd64` `sha256:4982316723c1242097cdb63f1362899011d8f95168da8a619a774453b7d9e1c1`, `arm64` `sha256:b5ac4df5e99669dffdfe70f57cf3002dc86c84de66424814811c8c035428ed4a`) | none |
| Guard compiler APK packages (`network/guard-build.Containerfile`) | `gcc=13.2.1_git20240309-r1`, `musl-dev=1.2.5-r4`, `binutils=2.42-r1` (`v3.20/main`) | `v3.25/main` (`cdn.alpinelinux.org` `APKINDEX` `x86_64` `2026-12-18T18:01:14Z`, `aarch64` `2026-12-15T12:49:21Z`): `gcc=15.2.0-r9` (built `2026-08-20T23:30:32Z`), `musl-dev=1.2.6-r7` (built `2026-11-30T08:04:55Z`), `binutils=2.45.1-r1` (built `2026-01-08T14:49:10Z`) | none: all three versions and their transitive dependencies match identically across `x86_64` and `aarch64`, and all builds exceed 36 hours; [Alpine `v3.25` secdb](https://secdb.alpinelinux.org/v3.25/main.json) and `aports` `3.25-stable` history reviewed | admit `gcc=15.2.0-r9`, `musl-dev=1.2.6-r7`, `binutils=2.45.1-r1` | none |

- **Timestamps and age:** Docker Hub `tag_last_pushed` for `3.25.1` is
  `2026-12-16T05:24:29Z` (`3.25`: `2026-12-16T05:24:26Z`), later than the OCI
  image config `created` timestamps (`2026-12-16T01:13:48Z` `linux/amd64`,
  `2026-12-16T01:13:42Z` `linux/arm64`) and the `2026-12-15` announcement,
  making the release ~68.8 hours public at the check (well past the 36-hour
  window). No `3.25.2` or `3.26` release or withdrawal exists.
- **Registry index and platform verification:** `registry-1.docker.io` resolved
  `3.25`, `3.25.1`, and `latest` to the same OCI image index
  `sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e`
  containing `linux/amd64`
  (`sha256:4982316723c1242097cdb63f1362899011d8f95168da8a619a774453b7d9e1c1`,
  pulled image ID `846446f1570e`) and `linux/arm64/v8`
  (`sha256:b5ac4df5e99669dffdfe70f57cf3002dc86c84de66424814811c8c035428ed4a`,
  pulled image ID `d465dffe275a`).
- **Alpine and APK changes across `3.20` -> `3.25.1`:**
  - **Compiler and static dependencies:** GCC moves from `13.2.1` to `15.2.0-r9`,
    musl from `1.2.5-r4` to `1.2.6-r7`, and binutils from `2.42-r1` to
    `2.45.1-r1`. In Alpine `v3.25`, `gcc=15.2.0-r9` explicitly depends on
    `libgcc-static=15.2.0-r9` (alongside `binutils`, `libgcc`, `libgomp`,
    `libatomic`, `libstdc++`, `gmp=6.3.0-r4`, `isl26=0.26-r2`, `mpfr4=4.2.2-r0`,
    `mpc1=1.3.1-r1`, `jansson=2.15.1-r0`, and `zstd-libs=1.6.0-r1`). Both
    `x86_64` and `aarch64` resolve the exact same 14 installed packages (30
    total) without `linux-headers`.
  - **`apk-tools` v3 and bootstrap CA:** Alpine 3.23 upgraded `apk-tools` to v3
    (`3.0.12-r0` in the `3.25.1` base image). `/etc/ssl/certs/ca-certificates.crt`
    is still present (`ca-certificates-bundle-20261020-r0`), and direct testing
    confirmed `apk` v3 still enforces `SSL_CERT_FILE` (refusing an empty bundle
    with `TLS: server certificate not trusted` and succeeding with the bootstrap
    bundle).
  - **Changed build-time network endpoint:** Alpine `3.25.1`'s default
    `/etc/apk/repositories` moved from `https://dl-cdn.alpinelinux.org/alpine/...`
    to `https://cdn.alpinelinux.org/v3.25/{main,community}`. `docs/setup.md`
    updates the documented Alpine build-time endpoint in this change; wrappers
    update their own `docs/setup.md` on adoption.
- **Security advisories, licenses, support windows, and emergencies:**
  - `secdb` (`v3.25/main.json`, `Last-Modified` `2026-12-18T03:26:27Z`) confirms
    `musl=1.2.6-r7` includes `CVE-2025-26519`, `CVE-2026-6042`,
    `CVE-2026-40200`, and `CVE-2026-107891`, `binutils=2.45.1-r1` includes
    `CVE-2025-0840`, `CVE-2025-1153`, and `CVE-2025-3198`, and `libssl3=3.5.10-r0`
    includes all listed OpenSSL 3.5 fixes.
  - `busybox` `1.38.0-r10`..`r13` (`2026-12-16`..`17`, on `x86_64` `APKINDEX`
    only; not yet in a `3.25.2` base image or `aarch64` `APKINDEX`) fix
    `CVE-2026-38753` (`awk` UAF), `CVE-2025-60876` (`wget` header injection),
    `CVE-2026-124747` (`wget` FTP resume), and `CVE-2026-38755` (`ash` recursion
    limit). None apply to the family's use (`ENTRYPOINT ["gcc"]` offline static
    build of trusted `network/guard.c`, and offline fixture `true`/`wget`
    probes), and no emergency applies.
  - Licenses are unchanged (`gcc`: `GPL-2.0-or-later AND LGPL-2.1-or-later`;
    `musl-dev`/`musl`: `MIT`; `binutils`:
    `GPL-2.0-or-later AND LGPL-2.1-or-later AND BSD-3-Clause`).
  - Support windows ([Alpine releases](https://www.alpinelinux.org/releases/),
    `releases.json`): `v3.20` ended `2026-04-01` (past EOL); `v3.25` is
    supported until `2028-11-01` (beyond 180 days).

### Pin update

Each changed input matches the admission above:

- `network/guard-build.Containerfile`: index `d9e853e87e55` -> `deacde40308b`,
  and the three APK pins -> `gcc=15.2.0-r9`, `musl-dev=1.2.6-r7`,
  `binutils=2.45.1-r1`;
- `tools/windows-validate.ps1`: the `linux/amd64` child `c64c687cbea9` ->
  `4982316723c1`;
- `tests/test_runtime.py` and `tests/test_network_runtime.py`: the default
  engine sample is now the child of the host architecture (`amd64`
  `4982316723c1`, `arm64` `b5ac4df5e996`) instead of the `amd64` child alone.
  `HULL_TEST_ENGINE_SAMPLE` still overrides it;
- `tests/test_setup.py` and `tests/test_image_pins.py`: the expected index and
  package pin;
- `docs/setup.md`: the Alpine build-time host `cdn.alpinelinux.org`, and
  `network/README.md`: the measured toolchain identities below.

**Static-PIE guard.** GCC 15 in Alpine 3.25 builds position-independent
executables by default, so the unchanged `-static` flags yield a
self-relocating static-PIE guard: `ET_DYN`, no `PT_INTERP`, and one
`PT_DYNAMIC` segment with self-relocation entries only. The old
`verify_guard_elf` refused any `PT_DYNAMIC`, and the first ELF inspection
rejected both new guards. A `-no-pie` build yields `ET_EXEC` without
`PT_DYNAMIC` (`amd64` `f5fc1353b…`, `arm64` `34092d801…`), but it would change
the documented flags and drop address randomization for the guard. The change
keeps the flags instead (design decision 2), and `verify_guard_elf` admits one
`PT_DYNAMIC` in an `ET_DYN` executable marked `DF_1_PIE` whose tags are all
self-relocation, symbol, init/fini or flag entries. It still refuses
`PT_INTERP`, a second dynamic segment, a dynamic segment in `ET_EXEC`, a
missing `DF_1_PIE`, `DF_ORIGIN`, `DF_SYMBOLIC`, `DF_TEXTREL`, an unterminated
or out-of-bounds segment, and every external loading tag such as `DT_NEEDED`,
`DT_RPATH`, `DT_RUNPATH` or `DT_JMPREL`. `tests/test_platform.py` covers each
refusal with a synthetic ELF, and `tests/test_guard.py` runs the same check on
the real guard.

### Session verification

Two sessions on Linux `aarch64` (workspace on `virtiofs`) with Python 3.11.2,
OpenSpec 2.3.0, and Podman client 4.3.1 against server 6.2.0 over TCP. The first
(02:15-02:27 UTC) had registry access, built the toolchains and the guards, and
ran the real guard component tests after the last code edit (02:24 UTC). The
second (from 13:15 UTC) had no outbound access: the proxy answered `502` and
the engine failed DNS for `registry-1.docker.io`. Its engine no longer held the
first session's images. It re-verified the built guards and ran the selected
unit modules, lint and checks. Three subagents ran prepared scripts with their
own scratch directories and logs under
`.scratch/migrate-guard-compiler-alpine/` (removed after recording). Only the
checks script used containers, one at a time. Every log was read directly.

| Architecture | Toolchain image ID | Guard SHA-256 (two builds, byte-identical) | ELF |
| --- | --- | --- | --- |
| `aarch64` (native, through `network/build-guard.sh`) | `a7aa5bad98584f6da5b15dc44ac7e96e1cc31e863dab8837ab7fcdbd94dcca26` | `d6fb64f2c9ba43c5ef033150f162652adf7690a64d78f6e88295272e7bda6e28` | `ET_DYN` static-PIE, no `PT_INTERP`; tags `INIT`, `FINI`, `INIT_ARRAY(SZ)`, `FINI_ARRAY(SZ)`, `GNU_HASH`, `STRTAB`, `SYMTAB`, `STRSZ`, `SYMENT`, `DEBUG`, `RELA`, `RELASZ`, `RELAENT`, `FLAGS=BIND_NOW`, `FLAGS_1=NOW\|PIE`, `RELACOUNT` |
| `x86_64` (emulated `linux/amd64` build, exact `build-guard.sh` flags) | `9f49ace2a2652bb8454595f19673653acab19fc6a06e84985d958cd3d51172f9` | `2439db5fe7264e09f2cfab1677a285fece87a014bcb91f5cc85f88dd4c47163b` | the same type and tag set |

Both toolchains report Alpine 3.25.1, `gcc (Alpine 15.2.0) 15.2.0` and
`GNU ld (GNU Binutils) 2.45.1`, with the same 14 installed packages. The guards
report `hull-egress-guard abi3-seccomp-mux-v2 required-abi=3 uapi=linux-v6.6
mux=2`, with `seccomp=native-aarch64` and `seccomp=native-x86_64`. On
`aarch64`, the probe reported `Landlock ABI 10; required >= 3; query-only,
enforcement unverified`.

| Check | Result |
| --- | --- |
| `verify_guard_elf` on the built guards (second session) | Both static-PIE guards and both `-no-pie` builds are accepted for their own architecture and refused for the other one. |
| `test_guard` component cases with the real `aarch64` toolchain (first session, `HULL_GUARD_TESTS=1`, host Python) | Passed: 12 tests. They are the 2 `GuardRevisionSource` cases and 10 `GuardTests` cases, among them `test_static_identity_and_repeatable_build` (now through `verify_guard_elf`), `test_operator_packaging_uses_same_static_immutable_artifact` and `test_no_runtime_bypass_and_loader_environment_cannot_preempt_guard`. |
| The 17 selected unit modules, candidate (`677fbe9` and the working tree) | 481 tests: 6 failures, 24 errors and 106 skipped, from 19 failing IDs. |
| The same modules on a clean export of `677fbe9` | 480 tests: 6 failures, 24 errors and 106 skipped, from the same 19 IDs. The one extra candidate test, `test_static_pie_dynamic_segment_validation`, passed. The 19 fail for session reasons. In `test_qualification`, 7 hit denied `AF_UNIX` operations. Most of the others are `amd64` fixtures on an `aarch64` host. In `test_session`, 3 give an `amd64` platform record that the restricted-platform rules refuse, and 1 expects the `x86_64` filter. In `test_setup`, 2 are refused by the same architecture rule, and 2 stop on the fake engine's `amd64` image report. The other 4 in `test_setup` hit a bad descriptor (2), an inaccessible socket (1) and the missing SELinux labeling (1). |
| `test_image_pins` and `test_platform` | Passed: 9 and 8 tests, including the guard recipe pin and the static-PIE cases. |
| Python 3.9.25 compile (Rocky Linux 9 image, read-only checkout, no bytecode written) | Passed: the 7 selected files. |
| `bash tools/powershell.sh .` | Passed: zero PSScriptAnalyzer findings, 78 shim cases and 0 failed. |
| `git diff --check`, `tools/render_docs.py --check`, `tools/legacy-names.py`, `openspec validate migrate-guard-compiler-alpine --strict`, `privacy.py identity` | Passed. |

The selector ran against the 15 changed paths:

```text
15 changed paths since HEAD (working tree), tier default
Images:
  localhost/hull-core:latest
  localhost/hull-core-guard-toolchain:development
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_dependency_mirror test_guard test_image_pins test_mirror_profiles test_network_policy test_network_runtime test_platform test_qualification test_runtime test_session test_setup test_setup_runtime test_setup_wrapper test_tls_proxy test_windows_bootstrap test_windows_enter
Lint:
  bash tools/powershell.sh .
  compile with Python 3.9 (Rocky 9 image): network/control.py tests/test_guard.py tests/test_image_pins.py tests/test_network_runtime.py tests/test_platform.py tests/test_runtime.py tests/test_setup.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  python3 -I tools/legacy-names.py
  openspec validate migrate-guard-compiler-alpine --strict
Runner modes:
  bash tests/run-runtime.sh --setup
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh
  bash tests/run-runtime.sh --network-policy
  bash tests/run-runtime.sh --guard
  bash tests/run-runtime.sh --network
Manual:
  on a Windows host, from hull-core: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

Unavailable in the session:
- All seven runner modes, `--guard` included, exited 125 before test
  discovery. `localhost/hull-core:latest` is absent and the pull from
  `localhost` is refused. The guard toolchain image is absent, and without
  outbound access the session could rebuild neither image. The 14 `test_guard`
  cases that need the runner therefore did not run with the new guard: the
  production filter and Landlock on the real kernel, terminal signals, nested
  mounts, provider preconnect and guarded multiplex.
- The changed expectation in `test_setup`'s
  `test_recipe_acquisition_preserves_pins_and_build_failure`: on `aarch64` the
  test stops before it, as on the baseline, because the fake engine reports
  `linux/amd64`.
- A native `x86_64` guard build and run: the `x86_64` guard was built under
  emulation and only inspected.
- `tools/windows-validate.ps1` on Windows PowerShell 5.1.

### Follow-up after closure

- On WSL and on the native Linux host, build the guard toolchain and the
  runtime image from these pins, and run the seven runner modes, `--guard` in
  full. Record the toolchain image ID and guard SHA-256 for each architecture,
  and confirm that the static-PIE guard passes the production filter and
  Landlock cases.
- On an `x86_64` host, confirm `test_recipe_acquisition_preserves_pins_and_build_failure`.
- On a Windows host, run `tools/windows-validate.ps1` on Windows PowerShell 5.1
  with the new Alpine `amd64` child.
- At the next reference release, `hull-ref-20`, the wrappers adopt the new
  compiler, the static-PIE check and the documented build host.

## Change `upgrade-shellcheck` (2026-12-19)

### Upstream admission

The check at 2026-12-19 01:45 UTC admits `docker.io/koalaman/shellcheck`
`v0.12.0` (`linux/amd64` digest
`sha256:f619045892a01fc24fca1f0e496db18fc4f8db6f71bd691d3042ad33bfac6514`).
`tools/shellcheck.sh` previously pinned `v0.11.0` (`linux/amd64` digest
`sha256:b9389b73c8f26f710a7171cb7d8848a34a9c1e07a7865e727c9ec4ce99f9a83f`).

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| Local ShellCheck image (`tools/shellcheck.sh`) | `v0.11.0` `amd64` `b9389b73c8f2` | `v0.12.0` (`2026-12-03T04:47:02Z` GitHub `published_at`; `2026-12-03T04:54:51Z` Docker Hub `tag_last_pushed`); Docker Hub floating `latest` (`2026-12-09T15:25:55Z`) | `latest`: floating development build, not general availability. [v0.12.0 release notes](https://github.com/koalaman/shellcheck/releases/tag/v0.12.0) and `CHANGELOG.md` read | admit `v0.12.0` `amd64` `sha256:f619045892a01fc24fca1f0e496db18fc4f8db6f71bd691d3042ad33bfac6514` | none |

- **Timestamps and age:** the later publication time is Docker Hub
  `2026-12-03T04:54:51Z` (compared to GitHub `2026-12-03T04:47:02Z`), well past
  the 36-hour soak window. No newer final release exists, and `v0.12.0` is not
  withdrawn or marked pre-release.
- **Registry index verification:** `registry-1.docker.io` resolved `v0.12.0` to
  OCI image index
  `sha256:58f379f5dc85dd049c9795f66706745f7cf9c8638f5149f4a5b87c0d42de4149`
  containing `linux/amd64`
  (`sha256:f619045892a01fc24fca1f0e496db18fc4f8db6f71bd691d3042ad33bfac6514`),
  `linux/arm64` (`sha256:4a749f27551e...`), `linux/arm/v6`, and `linux/riscv64`.
  Docker Hub `stable` (`2026-12-03T04:54:37Z`) references the same `linux/amd64`
  and `linux/arm64` digests. Pulling the candidate `linux/amd64` digest on the
  session Podman engine (`f0042e992e05`) verified `os=linux`, `arch=amd64`, and
  `shellcheck --version` reporting `0.12.0`.
- **Advisories, license and support:** the
  [GitHub security advisories API](https://api.github.com/repos/koalaman/shellcheck/security-advisories)
  lists 0 published advisories. The `GPL-3.0` `LICENSE` file is byte-identical
  between `v0.11.0` and `v0.12.0` (SHA-256 `3972dc9744f6...`). ShellCheck has no
  dated support window (only the latest release is maintained), and no emergency
  fix applies.
- **Warning-level check changes reviewed:** `v0.12.0` adds `SC2336` (`cp -R`
  over `cp -r`), `SC2337` (`grep -q/-m/-L` in pipelines under `pipefail`),
  optional `SC2338`, and `SC2339`/`SC2340`/`SC2341`/`SC3426` (exit/return
  validation), and widens `SC2024`/`SC2232` (`doas`/`run0`), `SC2114`/`SC2115`
  (`rm` on globs/non-canonical paths), `SC2236`/`SC2237` (negated `-n`/`-z` in
  `test`), and `SC2147` (tilde in `$PATH` in `declare`/`local`/`export`).

### Session verification

`tools/shellcheck.sh` now pins `v0.12.0` (`linux/amd64` digest
`sha256:f619045892a01fc24fca1f0e496db18fc4f8db6f71bd691d3042ad33bfac6514`,
previous pin `v0.11.0` `b9389b73c8f2`). A preliminary scan across all 17
checkouts with `v0.12.0` found zero warnings in all 10 kits, in `hull-jade`,
`hull-quartz`, and `hull-slate`, and in every shared file (`launcher/`,
`network/`, `setup/`). It reported 7 new `SC2337` (`grep -q` in a `pipefail`
pipeline) findings across 4 repositories, all resolved by capturing command
output or passing a here-string (`<<<`, compatible with Bash 3.2+):

- `hull-core`: `tests/image-smoke.sh:25` (`root_options=$(findmnt ...)` +
  `grep -Eq ... <<< "$root_options"`) and `tests/smoke-macos.sh:938-939`
  (`grep -q ... <<< "$xdg_c_err"` / `"$xdg_s_err"`).
- Sibling wrapper-owned `tests/image-smoke.sh` (fixed on branch
  `upgrade-shellcheck` and merged `--no-ff` into local `main` with operator
  approval, leaving `tests/test_launcher.py` untouched): `hull-amber`
  (`1d7e4c5`, line 22), `hull-cobalt` (`e803af6`, line 26), and `hull-opal`
  (`554cba2`, lines 70 and 75).

The selector ran against the 5 changed paths in `hull-core`:

```text
5 changed paths since HEAD (working tree), tier default
Images:
  localhost/hull-core:latest
Unit tests:
  python3 -B tools/parallel_tests.py test_macos_launcher test_powershell_tool test_runtime
Lint:
  bash tools/shellcheck.sh .
  bash tools/powershell.sh .
Checks:
  git diff --check
  python3 -I tools/legacy-names.py
  openspec validate upgrade-shellcheck --strict
Runner modes:
  bash tests/run-runtime.sh
Manual:
  copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless libkrun using the docs/macos.md checklist
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

Three parallel subagents ran prepared scripts with isolated scratch directories
and logs under `.scratch/upgrade-shellcheck/` (removed after recording) on
Linux `aarch64` with Python 3.11.2, OpenSpec 2.3.0, and Podman client 4.3.1
against server 6.2.0. Two subagents (`sc-hull` and `sc-kits`) shared the
session Podman engine with at most 2 concurrent containers total; `host-checks`
used no containers. Every log was verified directly.

| Check | Result |
| --- | --- |
| `bash tools/shellcheck.sh <checkout>` on all 7 Hull checkouts (`hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, `hull-slate`) | Passed: exit 0, zero warnings on all 7 checkouts (`hull-core` 20 `*.sh`, `hull-amber` 13, `hull-cobalt` 14, `hull-jade` 12, `hull-opal` 14, `hull-quartz` 14, `hull-slate` 13). |
| `bash tools/shellcheck.sh <checkout>` on all 10 toolchain kits (`al2023-systemd`, `docgen`, `go`, `jvm`, `node`, `openspec`, `powershell`, `python`, `rocky9-systemd`, `rust`) | Passed: exit 0, zero warnings on all 10 checkouts. |
| `bash tools/powershell.sh .` | Passed: zero PSScriptAnalyzer findings and 78/78 shim cases passed in `localhost/powershell:1.0.0`. |
| `python3 -B tools/parallel_tests.py test_macos_launcher test_powershell_tool test_runtime` | Passed: 79 tests ran, 51 passed, 28 skipped (`HULL_RUNTIME_TESTS=1` unset). |
| `bash -n` on all 6 changed scripts (`hull-core/tools/shellcheck.sh`, `hull-core/tests/image-smoke.sh`, `hull-core/tests/smoke-macos.sh`, and `tests/image-smoke.sh` in `hull-amber`, `hull-cobalt`, `hull-opal`) | Passed. |
| `git diff --check`, `tools/legacy-names.py` (all 4 modified repos), `openspec validate upgrade-shellcheck --strict`, `privacy.py` | Passed (in the 3 wrappers on `hull-ref-19`, `privacy.py identity` passed and `staged` reported only the known pre-existing `tests/test_launcher.py:1329` entry). |

Unavailable in this session:
- `bash tests/run-runtime.sh`: `localhost/hull-core:latest` is absent on the
  session engine and the launcher refuses TCP `CONTAINER_HOST`.
- Real Apple Silicon macOS checklist (`tests/smoke-macos.sh` on a macOS host
  with rootless `libkrun` Podman Machine): session runs inside Linux.
- Live image smoke execution of the edited `tests/image-smoke.sh` inside
  `hull-core`, `hull-amber`, `hull-cobalt`, and `hull-opal` runtime images.

### Follow-up after closure

- Exercise `tests/image-smoke.sh` (in `hull-core`, `hull-amber`, `hull-cobalt`,
  and `hull-opal`) and `tests/smoke-macos.sh` during the next reference/wrapper
  host release and smoke runs.
- Push `hull-core`, `hull-amber`, `hull-cobalt`, and `hull-opal` when
  authorized.

## Kit reference `kit-ref-6` (2026-12-19)

Annotated tag `kit-ref-6` points to `cff7736f2d79` (`Toolchain kit reference:
Node.js 24 GitHub Actions`). It bundles the three archived GitHub Actions
changes (`upgrade-actions-checkout` v7.0.1, `upgrade-actions-setup-python`
v7.1.0, and `upgrade-actions-attest-provenance` v4.2.2) for
`toolchain-kit/.github/workflows/ci.yml` and `release.yml`, and was propagated
to all ten toolchain kits with `python3 -I tools/propagate_kit.py --apply`.

- `kit-ref-6` tag privacy check (`python3 -I .github/scripts/privacy.py check --ref refs/tags/kit-ref-6`): passed.
- Each kit adopted `kit-ref-6` on branch `adopt-kit-ref-6` (updating only
  `.github/workflows/ci.yml`, `.github/workflows/release.yml` and
  `tests/test_reference_copy.py`), then merged into `main` with `--no-ff`
  (local only, not pushed).

Three parallel subagents ran isolated prepared scripts with separate logs
under `.scratch/kit-ref-6/` (removed after recording) on Linux `aarch64` with
Python 3.11.2, and every log was inspected directly.

| Kit | `main` merge | Reference copy, privacy, diff, CRLF, metadata, legacy names, reproducible packaging | Host unit tests (`package_kit.py --unit-tests`) |
| --- | --- | --- | --- |
| `go-toolchain` | `be8412a` | Passed (9 files, equal `SHA256SUMS`) | 29/29 passed |
| `node-toolchain` | `ad2447e` | Passed (9 files, equal `SHA256SUMS`) | 28/28 passed |
| `python-toolchain` | `d8a72dc` | Passed (9 files, equal `SHA256SUMS`) | 29/29 passed |
| `rust-toolchain` | `9d4c6ea` | Passed (9 files, equal `SHA256SUMS`) | 28/28 passed |
| `jvm-toolchain` | `5ea8187` | Passed (11 files, equal `SHA256SUMS`) | 28/28 passed |
| `openspec-toolchain` | `71f8e5f` | Passed (`1.0.1`, 12 files, equal `SHA256SUMS`) | 79/79 passed |
| `powershell-toolchain` | `9cf605f` | Passed (9 files, equal `SHA256SUMS`) | 37/37 passed |
| `docgen-toolchain` | `9d7baed` | Passed (27 files, equal `SHA256SUMS`; CI `grep -lI` CRLF check passed) | 37 passed, 5 skipped (`HULL_REFERENCE_CHECKOUT` unset) |
| `al2023-systemd-toolchain` | `463887f` | Passed (11 files, equal `SHA256SUMS`) | `test_machine_lease` 20/20, `test_reference_copy` 2/2, `test_release` 2/2 passed; `test_build_sh` 26 passed, 7 known `aarch64` host-dependent cases (4 failures, 3 errors expecting `x86_64` mirror filenames) |
| `rocky9-systemd-toolchain` | `3e133f7` | Passed (10 files, equal `SHA256SUMS`) | `test_reference_copy` 2/2, `test_release` 2/2 passed; `test_build_sh` 25 passed, 2 known `aarch64` host-dependent failures expecting `x86_64` Rocky digest |

After each `--no-ff` merge into `main`, `privacy.py check --ref refs/heads/main`
and `tests/test_reference_copy.py` passed in all ten kits.

Follow-up after closure:
- Push `hull-core`, tag `kit-ref-6`, and the ten kits' `main` branches when
  authorized, and confirm each kit's hosted CI `verify` job passes on
  `ubuntu-24.04` (`x86_64`).

## Change `upgrade-actions-attest-provenance` (2026-12-19)

### Upstream admission

The check at 2026-12-19 01:15 UTC admits `actions/attest-build-provenance`
v4.2.2 at `4d101475d8b20a2381f78447822ac1eab6504dd8`. The two release
workflows pinned v2.4.0 at `e8998f949152b193b063cb0ec769d69d929409be`,
which calls `actions/attest` v2.4.0 on Node.js 20. The tags resolve to
the recorded commits. GitHub retired Node.js 20 on hosted runners on
2026-09-23. [GitHub runner lifecycle](https://github.blog/changelog/2026-09-23-node-20-is-no-longer-available-in-github-actions/).

| Version reviewed | GitHub publication time (UTC) | Review |
| --- | --- | --- |
| v3.0.0 | 2025-08-28 21:14:25 | Node.js 24 for attestation and predicate generation, runner 2.327.1 or later, and checksum parsing changes. |
| v3.1.0 | 2025-12-19 00:17:11 | Added storage records for registry artifacts and updated dependencies. |
| v3.2.0 | 2026-01-26 17:52:21 | Updated dependencies and documented storage records. |
| v4.0.0 | 2026-02-25 22:42:44 | Delegates predicate generation and attestation to a single `actions/attest` step. Upstream supports the wrapper for existing callers. |
| v4.1.0 | 2026-02-26 23:11:12 | Updated the nested action, including an optional subject version for storage records. |
| v4.1.1 | 2026-06-26 17:17:06 | Updated the nested action to v4.1.1. |
| v4.2.2 | 2026-08-06 19:59:04 | Uses `actions/attest` v4.2.1, published 2026-07-29 20:14:43 UTC, which updates `tar` and fixes an OCI registry path. |

The [GitHub release API](https://api.github.com/repos/actions/attest-build-provenance/releases)
supplied the publication times. Its latest release and the Git refs agree on
v4.2.2. The release is stable, immutable and older than 36 hours, with no
withdrawal or younger release of the composite. The
[pinned composite](https://github.com/actions/attest-build-provenance/blob/4d101475d8b20a2381f78447822ac1eab6504dd8/action.yml)
calls `actions/attest` v4.2.1 at `508db95dd578ae2727ebd6217d5ba78e4fbda05d`.
The [nested action metadata](https://github.com/actions/attest/blob/508db95dd578ae2727ebd6217d5ba78e4fbda05d/action.yml)
declares `runs.using: node24`. The composite's MIT license is identical at
both pins.

The [composite](https://github.com/actions/attest-build-provenance/security/advisories)
and [nested action](https://github.com/actions/attest/security/advisories)
publish no repository advisories. The nested action's
[v4.2.2 release](https://github.com/actions/attest/releases/tag/v4.2.2)
updates OCI and transitive dependencies. The release workflows use local
archive subjects, a fixed glob and no registry publication. The open issues
review found reports about repeated signing calls and literal paths with
special characters. Each release job makes a single call with `dist/*`.
[Repeated signing report](https://github.com/actions/attest/issues/547) and
[literal path report](https://github.com/actions/attest/issues/537).

All 17 family repositories were confirmed public through GitHub metadata.
The [migration and usage notes](https://github.com/actions/attest-build-provenance/blob/4d101475d8b20a2381f78447822ac1eab6504dd8/README.md)
and [nested action documentation](https://github.com/actions/attest/blob/508db95dd578ae2727ebd6217d5ba78e4fbda05d/README.md)
confirm that the existing input generates SLSA v1 build provenance for the
archives and `SHA256SUMS`. Public repositories continue through public
Sigstore and the GitHub attestations API. The action receives the existing
OIDC and attestations permissions. Its default `push-to-registry: false`
keeps storage-record creation out of the workflow. The release verifier's
`gh attestation verify --signer-workflow` uses the same predicate and
workflow identity. [GitHub CLI verification](https://cli.github.com/manual/gh_attestation_verify).

### Session verification

The two workflow diffs change only the provenance Action SHA and version
comment. The selector ran against the four paths in the change:

```text
4 changed paths since HEAD (working tree), tier default
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_kit_packaging test_launcher test_macos_launcher test_release_packaging test_setup test_verify_published_release
Checks:
  git diff --check
  python3 -I tools/legacy-names.py
  podman run --rm -v "$PWD/toolchain-kit:$PWD/toolchain-kit:ro" -w "$PWD/toolchain-kit" docker.io/rhysd/actionlint:1.7.7 -no-color .github/workflows/ci.yml .github/workflows/release.yml
  openspec validate upgrade-actions-attest-provenance --strict
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

Three Luna subagents ran separate scripts and logs on Linux aarch64 with
Python 3.11.2, OpenSpec 2.3.0 and Podman client 4.3.1 against server 6.2.0.
The main agent checked the logs. Actionlint used the session Podman engine
sequentially for the kit, Hull and pre-change workflow checks. The copy
rehearsal and unit suites exercised local fixtures.

| Check | Result |
| --- | --- |
| Selected alignment, kit packaging, product packaging and release verification unit tests | 98 passed. |
| Selected launcher, macOS launcher and setup unit tests | Of 342 tests, 337 passed including the targeted rerun, one WSL drive-root test was skipped, and four setup fixtures reproduced the same six architecture exceptions as the pre-change baseline. |
| Release packaging dry runs | The Hull archives matched across 89 files and passed the self-check and CLI smoke. Two OpenSpec kit builds had identical checksums, and both formats matched across 12 files. Each dry run produced exactly the tarball, zip and `SHA256SUMS` covered by the workflow subject glob. |
| Actionlint 1.7.7 | Kit workflows passed with ShellCheck. Hull workflow syntax and expression lint passed. The full Hull lint reported the same pre-existing `SC2016` on baseline and candidate. |
| Propagation rehearsal | All six wrappers from `hull-ref-19` and ten kits from `kit-ref-5` received byte-identical workflow copies in disposable clones. All 50 reference-copy tests passed. |
| Whitespace, legacy names and strict OpenSpec change validation | Passed. |

The launcher fixtures used native executable storage because the workspace
mount cannot copy SELinux metadata into native fixture trees. The first
launcher run named its temporary directories with the checkout path as a
prefix, which tripped the SELinux setup test's printed-path assertion in
both checkouts. That test passed in both on rerun with disjoint paths. The
architecture exceptions came from fixtures reporting an amd64 engine or
image on the aarch64 session.

### Follow-up after closure

- Include the pin in the coordinated Hull and kit reference adoptions
  alongside the other Node.js 24 Actions changes.
- Confirm the first affected hosted CI and, on the next authorized tag
  release, verify OIDC signing, attestation upload and the published
  archives. The local session has no GitHub-hosted release job or its OIDC
  credentials.

## Change `upgrade-actions-setup-python` (2026-12-19)

### Upstream admission

The check at 2026-12-19 01:01 UTC admits `actions/setup-python` v7.1.0 at
`6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`. The two Hull workflows and
two kit templates pinned v5.6.0 at `a26af69be951a213d495a4c3e4e4022e16d87065`.
GitHub's Git refs resolved both tags to the stated commits. The old
`action.yml` declares `node20` and the admitted
[action metadata](https://github.com/actions/setup-python/blob/6d4fd22b20465ccc0f7354476588e8df7c9ca0e0/action.yml)
declares `node24`. GitHub retired the Node.js 20 hosted runner runtime.
[GitHub runner lifecycle](https://github.blog/changelog/2026-09-23-node-20-is-no-longer-available-in-github-actions/).

| Version reviewed | GitHub publication time (UTC) | Review |
| --- | --- | --- |
| v6.0.0 | 2025-09-04 03:14:37 | Node.js 24 and Actions Runner 2.327.1 or later. Added version and pip options and updated dependencies. |
| v6.1.0 | 2025-11-25 02:46:03 | Added an optional `pip-install` input and expanded GraalPy support. |
| v6.2.0 | 2026-01-22 03:04:50 | Updated Node.js 24 dependencies and Python test data. |
| v6.3.0 | 2026-06-24 02:48:35 | Added RHEL support, distro-aware dependency cache keys and cache fixes. |
| v7.0.0 | 2026-07-20 03:15:01 | Moved the action to ESM, removed the unused `pip-install` input and improved manifest retry and validation. |
| v7.1.0 | 2026-10-22 02:56:04 | Added distribution mirror inputs and dependency fixes. The latest stable release is available and passes the 36-hour window. |

Publication times and release notes came from the
[GitHub release list](https://github.com/actions/setup-python/releases).
The latest release metadata and the upstream tags agree on v7.1.0.
The [advisory index](https://github.com/actions/setup-python/security/advisories)
has no published advisory and the license comparison confirms MIT on both pins.
The new mirror inputs are optional. The workflows select `python-version: '3.12'`
on `ubuntu-24.04` using the default hosted tool cache. If there is no
matching interpreter, the action can retrieve the manifest from
`raw.githubusercontent.com` and the CPython archive from
`actions/python-versions` releases. The vendor manifest lists Python 3.12.16
archives for Ubuntu 24.04 on x64 and arm64. The workflow inputs, job
permissions and default `check-latest: false` behavior are preserved.
[Tool cache and distribution documentation](https://github.com/actions/setup-python/blob/v7.1.0/docs/advanced-usage.md)
and [Python release manifest](https://github.com/actions/python-versions/blob/main/versions-manifest.json).

### Session verification

The four workflow diffs contain only the `setup-python` SHA and version
comment. The selector ran against the change branch working tree:

```text
6 changed paths since HEAD (working tree), tier default
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_kit_packaging test_launcher test_macos_launcher test_release_packaging test_setup test_verify_published_release
Checks:
  git diff --check
  python3 -I tools/legacy-names.py
  podman run --rm -v "$PWD/toolchain-kit:$PWD/toolchain-kit:ro" -w "$PWD/toolchain-kit" docker.io/rhysd/actionlint:1.7.7 -no-color .github/workflows/ci.yml .github/workflows/release.yml
  openspec validate upgrade-actions-setup-python --strict
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

Three Luna subagents ran separate prepared scripts and logs on Linux aarch64
with Python 3.11.2, OpenSpec 2.3.0 and Podman client 4.3.1 against server 6.2.0.
The main agent checked the logs and compared the native setup exceptions
with the pre-change baseline.

| Check | Result |
| --- | --- |
| Selected alignment, kit packaging, product packaging and release verification unit tests | 98 passed. |
| Selected launcher, macOS launcher and setup unit tests | Native candidate: 342 tests, 337 passed and one WSL drive-root test skipped. Six architecture exceptions across four setup fixtures reproduced with identical test IDs and errors on the pre-change tree, matching the checkout change's validation. |
| Product release packaging dry run | Both archive formats matched across 89 files. Archive self-check, CLI smoke and SHA256SUMS verification passed. |
| Actionlint 1.7.7 | Kit workflows passed with ShellCheck. Hull workflow syntax and expression lint passed. The full Hull lint reported the same pre-existing `SC2016` on baseline and candidate. |
| Propagation rehearsal | All six wrapper and ten kit disposable checkouts received byte-identical workflow copies and passed their reference manifest tests. Candidate reference tags were confined to the rehearsal. |
| Offline Python selection | The official action bundle at the pinned SHA ran under Node.js 24.24.0 in a network-disabled Linux arm64 container. It resolved the `3.12` input to cached CPython 3.12.3, emitted the version and interpreter PATH, and the selected executable reported 3.12.3. |
| Whitespace, legacy names and strict OpenSpec change validation | Passed. |

### Follow-up after closure

- Include the pin in the coordinated Hull and kit reference adoptions
  alongside the other Node.js 24 Actions changes.
- Confirm Python selection in the first hosted CI and, when run, tag release
  jobs after the authorized push.

## Change `upgrade-actions-checkout` (2026-12-19)

### Upstream admission

The check at 2026-12-19 00:39 UTC admits `actions/checkout` v7.0.1
at `3d3c42e5aac5ba805825da76410c181273ba90b1`. All four source
workflows pinned v4.2.2 at `11bd71901bbe5b1630ceea73d27597364c9af683`.
The old commit declares `node20`. The admitted commit declares `node24`,
and GitHub no longer supplies the Node.js 20 runtime on hosted runners.
[Runner lifecycle](https://github.blog/changelog/2026-09-23-node-20-is-no-longer-available-in-github-actions/)
and [pinned action metadata](https://github.com/actions/checkout/blob/3d3c42e5aac5ba805825da76410c181273ba90b1/action.yml).

| Published versions after v4.2.2 | GitHub release publication time (UTC) | Review |
| --- | --- | --- |
| v4.3.0, v4.3.1, v4.4.0 | 2025-08-11 10:32:57, 2025-11-17 16:06:48, 2026-07-20 15:36:10 | v4.4.0 backports the fork checkout restriction. Its Node.js 20 runtime excludes the line. |
| v5.0.0, v5.0.1, v5.1.0 | 2025-08-11 12:39:13, 2025-11-17 15:57:55, 2026-07-20 15:27:58 | v5 introduces Node.js 24 and requires Actions Runner 2.327.1 or later. Later releases backport cleanup and fork checkout restrictions. |
| v6-beta, v6.0.0, v6.0.1, v6.0.2, v6.0.3, v6.1.0 | 2025-11-03 19:42:16, 2025-11-20 16:24:08, 2025-12-02 16:38:59, 2026-01-09 19:53:28, 2026-06-02 14:35:13, 2026-07-20 15:23:28 | Exclude the beta. GA moves credentials to a temporary runner file, improves worktree support and tag fetching, and backports the stricter fork checkout default. |
| v7.0.0, v7.0.1 | 2026-06-18 13:53:05, 2026-07-20 15:10:05 | v7 uses ESM and adds the stricter fork checkout default. v7.0.1 adjusts ref validation and updates dependencies. It is the latest stable release and passes the 36-hour window. |
| v2.8.0, v3.7.0 | 2026-07-20 15:43:41, 15:40:05 | Older major maintenance backports outside the upgrade path. |

Publication times came from the [GitHub releases API](https://api.github.com/repos/actions/checkout/releases).
The [release notes](https://github.com/actions/checkout/releases) and
[v7 migration notes](https://github.com/actions/checkout/blob/v7.0.1/README.md)
were reviewed through v7.0.1. The published tag peels directly to the pinned
commit, the release is available, and no younger stable release is listed.
The [upstream advisory index](https://github.com/actions/checkout/security/advisories)
has no published advisory. The [fork checkout hardening notice](https://github.blog/changelog/2026-06-18-safer-pull_request_target-defaults-for-github-actions-checkout/)
applies to privileged PR-related events. The family uses ordinary
`pull_request`, `push` and `workflow_call`, with checkout of the event ref
and no unsafe-checkout opt-in. The upstream notes identify no incompatible
network or license change for these jobs. Admission follows the regular policy.

The workflows use the action's default credential setting. With v7.0.1 the
token is stored for the job in a separate `RUNNER_TEMP` file and removed
during post-job cleanup. Checkout continues to fetch full history and tags
with the existing credential setting and job permissions.

### Session verification

The only workflow edits are the checkout SHA and version comment in the two
Hull workflows and the two kit templates. The selector ran against the
working tree on the change branch:

```text
7 changed paths since HEAD (working tree), tier default
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_kit_packaging test_launcher test_macos_launcher test_release_packaging test_setup test_verify_published_release
Checks:
  git diff --check
  python3 -I tools/legacy-names.py
  podman run --rm -v "$PWD/toolchain-kit:$PWD/toolchain-kit:ro" -w "$PWD/toolchain-kit" docker.io/rhysd/actionlint:1.7.7 -no-color .github/workflows/ci.yml .github/workflows/release.yml
  openspec validate upgrade-actions-checkout --strict
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

Three Luna subagents ran separate prepared scripts and logs on Linux aarch64
with Python 3.11.2, OpenSpec 2.3.0 and Podman client 4.3.1 against server 6.2.0.
The main agent checked the logs and compared the native candidate errors
with the baseline by full test name and exception.

| Check | Result |
| --- | --- |
| Selected alignment, kit packaging, product packaging and release verification unit tests | 98 passed. |
| Selected launcher, macOS launcher and setup unit tests | Native candidate: 342 tests, 337 passed, one WSL drive-root test skipped, and six errors across four test IDs. The same six exceptions reproduced on the unchanged pre-change tree. |
| Product release packaging dry run | Both archive formats matched across 89 files. The archive self-check, CLI smoke and SHA256SUMS verification passed. |
| Actionlint 1.7.7 | Kit workflows passed with ShellCheck. Hull workflow syntax and expressions passed. The full Hull lint reported the same pre-existing `SC2016` in the embedded PowerShell lint script on the baseline and candidate. |
| Propagation rehearsal | Both reference copy tools applied the candidate on disposable clones. The two workflows matched their source byte for byte and the manifest tests passed in all six wrappers and ten kits. Candidate tags were confined to the disposable reference clone. |
| Whitespace, legacy names and strict OpenSpec change validation | Passed. |

With fixtures on the virtiofs mount, the launcher batch encountered native
storage and permission errors. A retry copying fixture metadata from
virtiofs to native storage hit `EACCES` at fixture construction. A native Git
clone plus native fixture directories completed the batch. The remaining
errors are the architecture-dependent `test_setup` cases:

- `test_fresh_and_refresh_builds_keep_previous_runtime_tag` and
  `test_recipe_acquisition_preserves_pins_and_build_failure` use amd64
  image fixture records on the aarch64 host.
- `test_shared_platform_rules_admit_native_and_active_lsm_without_version_pins`
  (three kernel subtests) and
  `test_strict_engine_records_and_failed_query_stop_before_images`
  use an engine fixture that fails the native architecture check.

### Follow-up after closure

- Include the pin in the coordinated Hull and kit reference adoptions
  alongside the other Node.js 24 Actions changes.
- On 2026-12-19 the operator reported that all hosted CI checks for this
  change passed. Tag release verification is pending when a release runs.

## Change `fix-non-dumpable-guard-tests` (2026-12-18)

The two guard tests that failed the native Linux release run of `hull-ref-19`
now pass against the real guard. Since `d86e0c6`, they had listed
`/proc/1/fd` from inside the application, and the non-dumpable guard refuses
that. Now:
- `test_waiting_guard_is_confined_and_keeps_only_standard_error` and
  `test_real_provider_preconnect_and_descriptor_contract` read the waiting
  guard's descriptors through `guard_descriptors()`. That helper runs an
  observer with `podman exec --privileged --user 0` and repeats the listing for
  at most 5 seconds, until it reads exactly `['2']`.
- From inside the application, both tests assert `EACCES` on listing
  `/proc/1/fd` and on opening `/proc/1/mem`.
- The application prints `ready` and waits for one line, so the observer reads
  the guard while the application runs. In provider mode, the application then
  exchanges the channel bytes on descriptor 3.
- The `network-egress` requirement "Restricted sessions run the application
  under a confined init" now states that the waiting guard is non-dumpable.
  `network/README.md`, `docs/network-contract.md` and
  `docs/launcher-test-map.md` say the same.
- No runtime behavior changes. The change's design records the two spikes
  behind the observer (spikes 1 and 2).

The checks ran in a session on Linux `x86_64` under WSL2, kernel
`6.18.58.1-microsoft-standard-WSL2`, with host Python 3.11.2 and OpenSpec
2.3.0. The session engine was rootless Podman 6.2.0, reached over loopback TCP
by client 4.3.1. Three Haiku subagents ran one prepared script per check,
each with its own log, and each report matched its log:
- the host checks and the Python 3.9 compilation, in parallel with the image
  builds on the same engine;
- then `--guard`, alone on the engine.

Scratch, scripts and logs were under
`.scratch/fix-non-dumpable-guard-tests/` in the workspace root, removed at
closure.

The selector ran on the branch at `b7db3d8`:

```text
$ python3 -I tools/select-tests.py main HEAD --checklist
image	runtime	localhost/hull-core:latest
image	toolchain	localhost/hull-core-guard-toolchain:development
unit	unit	python3 -B tools/parallel_tests.py test_guard
manual	py39	compile with Python 3.9 (Rocky 9 image): tests/test_guard.py
check	diff	git diff --check
check	render	python3 -I tools/render_docs.py --check
check	legacy	python3 -I tools/legacy-names.py
check	openspec-change-fix-non-dumpable-guard-tests	openspec validate fix-non-dumpable-guard-tests --strict
mode	guard	bash tests/run-runtime.sh --guard
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

| Check | Result |
| --- | --- |
| `python3 -B tools/parallel_tests.py test_guard` | Passed: 26 tests, 24 skipped. The skips are the runtime cases without `HULL_GUARD_TESTS=1` |
| Python 3.9 compilation | Passed: `tests/test_guard.py` compiled with Python 3.9.25 in Rocky Linux 9.9 (`docker.io/rockylinux/rockylinux@sha256:3e358590…`) |
| `git diff --check` (against `main` and on the worktree), `tools/render_docs.py --check`, `tools/legacy-names.py` | Passed: no output |
| `openspec validate fix-non-dumpable-guard-tests --strict` | Passed: the change is valid |
| `python3 -B tools/parallel_tests.py test_alignment` | Passed: 31 tests, after the documentation edit |
| Images for `--guard` | Built on the session engine from the current pins, with the host CA bundle as the optional `build-ca` secret. Guard toolchain: `e918f148…`, with GCC 13.2.1, musl 1.2.5-r4 and binutils 2.42-r1. Runtime image: `bd0bdfe0…`, built with `podman build` from the `Containerfile`, because the wrapper refuses a TCP engine for `--hull-build`. It carries no `build-inputs-hash` label, and served only as the runner and test image |
| `--guard`, without the four multiplex cases | 22 tests, 21 passed, 1 failed for the session's reason (below). **Passed:** both rewritten tests, the production filter and Landlock on the session kernel, the two terminal interrupt cases, and the static guard, which measured `98fa8fdb…`, the same digest as on the native Linux release run |

Unavailable in the session:

- `test_existing_late_sockets_and_aliases_across_bind_roots` failed in its
  positive control, an unguarded `--network=none` container, before any guard
  runs. Creating an `AF_VSOCK` socket raised `PermissionError` (errno 1). A
  one-container probe of the runtime image without the guard got the same
  `EPERM`, and so did the session itself, which runs under two seccomp
  filters. The change does not touch that test, which passed on the native
  Linux release run.
- The three `test_guarded_multiplex_*` cases run a proxy container beside the
  runner and the guarded container. Three containers at once exceed the
  session's limit of two, and the session has no proxy image. The fourth
  case is the opt-in idle check.

Before the guard images existed, scratch scripts ran the helper against a
stand-in container on the same engine, started as in spike 2:
- `guard_descriptors()` returned `['2']` after 0.4 seconds. With a stand-in
  that also keeps standard output, it returned `['1', '2']` after the 5-second
  bound.
- `observed_container()`, with that stand-in in place of the guard, returned
  status 0 and `supervisor-confined`.
- With the stand-in that keeps standard output, it failed with
  `['1', '2'] != ['2']`, and its `finally` block left no container behind.
- In both stand-ins, the unprivileged exec and the child got errno 13, and
  PID 1 kept effective capabilities `0`.

Follow-up after closure:
- `bash tests/run-runtime.sh --guard` on WSL, on the native Linux host and in
  the macOS and Windows Podman machines, the whole mode. The two rewritten
  tests must pass, and the observer must work in the SELinux-enabled macOS
  machine (pending).
- The next reference release, `hull-ref-20`, carries `tests/test_guard.py`,
  `network/README.md` and the `network-egress` delta to the six wrappers,
  through its adoption change. Until then, the wrappers' `--guard` fails with
  the same two tests (pending).

### OpenSpec archive (2026-12-18)

OpenSpec confirmed that the four artifacts and the eight tasks were complete.
The archive at
`openspec/changes/archive/2026-12-18-fix-non-dumpable-guard-tests/` retains
the change metadata. In the `network-egress` main spec, the requirement
"Restricted sessions run the application under a confined init" now carries
the delta's text: the waiting guard is non-dumpable, and the "Confined
supervisor" scenario adds that the application cannot list the guard's
descriptors or open its memory. The sync changed only those two lines, so
the Purpose and the other requirements are unchanged.

The selector reported the archive paths and the affected main spec:

```text
$ python3 -I tools/select-tests.py HEAD~1 HEAD --checklist   # at ca299e2
check	diff	git diff --check
check	legacy	python3 -I tools/legacy-names.py
check	openspec-change-fix-non-dumpable-guard-tests	openspec validate fix-non-dumpable-guard-tests --strict
check	openspec-spec-network-egress	openspec validate network-egress --strict --type spec
```

The same selection without `--checklist` printed the map sha256
`8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608`.

Two Haiku subagents each ran one prepared script with its own log, and each
report matched its log:
- `git diff --check`, on the worktree and between `3f05138` and `ca299e2`,
  and `tools/legacy-names.py` exited 0 with no output.
- The change is archived, so its strict validation ran in a temporary root
  that held the archived change and the main spec before the sync. The
  change is valid.
- `openspec validate network-egress --strict --type spec` exits 1 with five
  requirement-length warnings (requirements 1, 6, 22, 25 and 41), the same
  before and after the sync. The synced requirement, requirement 42, adds
  none. Standard mode passes.
- OpenSpec validated all 40 main specs and reported an empty active change
  list.

Scratch was under `.scratch/fix-non-dumpable-guard-tests-archive/` in the
workspace root, removed at closure. The follow-up above is unchanged.

## Native Linux release run of `hull-ref-19` (2026-12-18)

The operator ran `bash tools/release-run.sh hull-ref-19` on the Rocky 9 lab
host, the native Linux host of the release runs, from a checkout detached at
the tag (`7d06d4e`). The run took about 18 minutes, and its result was
`failed`, from `--guard` only. The session read the run's log archive.

- Kernel `5.14.0-687.12.1.el9_8` `x86_64`, Landlock ABI 6, rootless Podman
  5.8.0 with crun 1.27, cgroup v2 with the `systemd` manager and delegated
  controllers `[memory pids]`, host Python 3.9.25.
- The runtime image `8ba4aa5a1898`, the guard toolchain `eafa0e03ff45` and the
  engine image `23e2b7048ae6` came from the build cache. The run pulled the
  pinned ShellCheck and PowerShell images.

| Check | Result |
| --- | --- |
| Unit discovery, in the runtime image (host Python 3.9.25 is older than 3.11) | Passed: 1141 tests, 98 skipped. The skips need a real engine, a prepared guard toolchain, native protected ancestors or sibling checkouts |
| `tools/powershell.sh .`, `tools/shellcheck.sh .` | Passed: no finding, 78 shim cases |
| `git diff --check`, `tools/render_docs.py --check`, `tools/legacy-names.py`, kit `actionlint` | Passed: no output |
| `package_release.py --report-smoke` | Exit 0 with the note that `release-smoke.json` is absent at the tag. The report never fails on a missing record |
| `tools/parity.py check block section` | Not run: the runner lists workspace checks as not run, because they need every sibling checkout |
| `--setup` | Passed: 133 tests |
| `--setup-runtime` | Passed: 2 tests. The image list, 25 references, was the same before and after the mode |
| `--qualification` | Passed: 56 tests, 1 skipped (the TLS gate, because the reference profile declares no authentication method) |
| `--wrapper` | Passed: 177 tests, 1 skipped (no single-letter drive root under `/mnt`) |
| Default runtime mode | Passed: 28 tests, 3 skipped. Four `SessionEngineTests` passed, among them the cgroup delegation and the library images inside the session boundaries. Two process rlimit cases skipped, because the engine uses cgroups. **Unavailable:** `test_systemd_runs_in_nested_containers`, because the Rocky Linux 9 UBI Init sample `99cbe0f1…` was not prepared in the engine |
| `--network-feasibility` | Passed: 1 test. It printed its expected `DESIGN BLOCKER` line, which reproduces the IPC bypass and is not a gate result |
| `--network-policy`, `--mux` | Passed: 17 and 27 tests |
| `--network` | Passed: 28 tests, 4 skipped. The proxy budgets held under 64 slow inspections and 64 verified TLS connections. Skipped: the mirror refresh in nested systemd (no registered RPM targets) and the proxy's rlimit case. **Unavailable:** the two terminal cases of `test_guarded_arguments_stdin_status_and_tty_both_state_modes`, because crun gives the runner's client a read-only `/dev` (`unlink /dev/console`), as recorded on 2026-11-10 |
| `--guard` | **Failed:** 26 tests, 2 failures, 3 skipped. The production filter and Landlock passed on the real kernel, the static guard measured `98fa8fdb…`, and the three multiplex cases kept `tls-clienthello-sni-v2` TLS. Skipped: the opt-in 305-second idle check, and the two terminal interrupt cases for the read-only `/dev` above |
| macOS and Windows manual steps | Not run: the runner lists them for their own hosts |

**The `--guard` failures.** Two tests stopped at the same point:
`test_waiting_guard_is_confined_and_keeps_only_standard_error` and
`test_real_provider_preconnect_and_descriptor_contract` both raised
`PermissionError: [Errno 13] Permission denied: '/proc/1/fd'`, after the guard
reported `enforced revision=abi3-seccomp-mux-v2 abi=6`. From the application,
both tests list the descriptors of the waiting guard, PID 1.

- The cause is the test, not the host. Since `d86e0c6`
  (`harden-launcher-egress-and-governance`, 2026-12-07), the guard makes itself
  non-dumpable (`PR_SET_DUMPABLE=0`) before it starts the application. The
  kernel then lets only a process with `CAP_SYS_PTRACE` over the guard list
  `/proc/1/fd`, and the application has no capability.
- That change left `--guard` as host follow-up, and no host ran the mode
  between it and this run. The two tests cannot pass on any host at
  `hull-ref-19`, and the wrappers carry the same shared `tests/test_guard.py`.
- Session reproduction (WSL2 kernel `6.18.58.1`, Podman server 6.2.0,
  `localhost/docgen:1.0.0` with `--cap-drop=all`, `--user 1000:1000` and
  `--network=none`): PID 1 made itself non-dumpable and ran a child. The child
  got errno 13 on `/proc/1/fd` and read `/proc/1/status` and `/proc/1/comm`.
  With a dumpable PID 1, the child read all three.
- The confinement is stronger than the tests assume, so the guard did not
  regress. The two tests stop before their other assertions, so the descriptor
  contract has no host evidence at `hull-ref-19`: the guard keeps only standard
  error, and descriptor 3 carries the approved proxy channel.
- No test checks the relay's `/proc/<pid>/mem` denial, the other half of that
  change's follow-up. This run gives no evidence for it.

Follow-up:

- Open a change in `hull-core` so that the two guard tests check the
  non-dumpable guard without listing `/proc/1/fd` from the application, then
  propagate the test: done by `fix-non-dumpable-guard-tests` (see "Change
  `fix-non-dumpable-guard-tests`"). The propagation stays pending until the
  next reference release, `hull-ref-20`.
- Prepare the Rocky Linux 9 UBI Init sample in the engine and run
  `test_systemd_runs_in_nested_containers` on this host (pending).

## Update admission policy (`define-update-admission-policy`, 2026-12-18)

The family now has a written rule for changing its pinned upstream inputs:
the new capability `upstream-update-admission`. The procedure is the section
"Updating pinned upstream inputs" in `docs/propagation.md`.

- The body of "Updating pinned image inputs" in `docs/validation.md` is now a
  pointer to that section. Its heading stays, because the reference
  `Containerfile` cites it.
- The "Family workspace" block in `AGENTS.md` gains one bullet that sends
  agents to the policy. `tools/parity.py sync` copied it to the 16 siblings
  and to the unversioned root `AGENTS.md`.
- The `toolchain-releases` requirement "Current upstream pins at release" now
  asks for the newest patch that the policy admits.

No tool, image or pin changes, so the change needs no tag and no adoption. The
first family-wide check under the policy is the next record, "Family-wide
update check".

Checks ran on Linux `aarch64` with host Python 3.11.2 and OpenSpec 2.3.0.
Scratch, scripts and logs were under `.scratch/define-update-admission-policy/`
in the workspace root, removed at closure.

- **Procedure coverage.** A scratch list mapped each of the 11 requirements
  and 27 scenarios of `upstream-update-admission` to the paragraph of the new
  section that covers it. Every requirement has a line. The three obligations
  of the `runtime-image` scenario "Maintainer updates a pinned input" are
  steps of "Applying a pin in the reference": the exact maintenance opt-in,
  the requalification and the dated validation entry.
- **Old procedure section.** `CLAUDE_CODE_VERSION`, `OPENSPEC_VERSION` and
  `CLAUDE_CONTAINER_MAINTENANCE` no longer appear in it. The reference
  `Containerfile` is unchanged. A search of `hull-core` for links to
  `#updating-pinned-image-inputs` found none broken.
- **Block.** The block with its marker lines has one SHA-256 in all 17
  repositories and in the root `AGENTS.md`:
  `021d588afd679ba87bbdee7fe7bf0d19c57ae7990b017048aa59ffe801991cd6`. It is
  computed as in the `share-agent-memory` record, whose method gives back that
  record's value at `f36354a`. On `main` before the change, after
  `protect-git-and-documentation-privacy`, it was
  `a81094969c5e7337dbf0466053a67e8e5c0c775d198eddb59eed09366de52028`.
  `python3 -I tools/parity.py check` printed `block`, `section` and `claude`
  aligned. Each sibling changed only its `AGENTS.md`, and no kit `AGENTS.md`
  has a CRLF line ending.
- **`hull-core` checks.** The selector ran on the working tree against `HEAD`,
  which was still `main`, so it covers the whole branch:

  ```text
  10 changed paths since HEAD (working tree), tier default
  Checks:
    git diff --check
    python3 -I tools/parity.py check block section
    python3 -I tools/render_docs.py --check
    python3 -I tools/legacy-names.py
    openspec validate define-update-admission-policy --strict
  map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
  ```

  All five exited 0. `git diff --check` also ran against `main` through a
  temporary index, so it covered the untracked files of the change.
  `openspec validate define-update-admission-policy --strict` reported the
  change valid.
- **Sibling checks.** Two Haiku subagents, one for the six wrappers and one
  for the ten kits, ran one prepared script that writes one log per
  repository: `python3 -I tools/legacy-names.py ../<repository>` from
  `hull-core`, and `git diff --check main` in the repository. All 16 logs show
  the branch `define-update-admission-policy`, `M AGENTS.md` as the only
  change, and exit 0 for both checks. Each report matched its log.
- **Dry run.** The record "Family-wide update check" covers the 32 inputs of
  the inventory. On all 17 branches, `git diff --name-only main` and the
  untracked files list no `Containerfile`, recipe, lock, mirror file or
  workflow, so the check changed no pin.
- **Unavailable in the session:** the hosted CI of the 17 repositories, which
  runs after the push.

Follow-up after closure:
- Push `hull-core`, the six wrappers and the ten kits when the user asks, and
  check that their hosted CI is green.
- The follow-up changes that the "Family-wide update check" record lists,
  each under the policy: the agent CLI pins, the reference's auxiliary pins,
  the kit refresh, the GitHub Actions on `node24`, the guard compiler and the
  PowerShell lint image off their ended lines, and a plan for Node.js 22.

### OpenSpec archive (2026-12-18)

OpenSpec confirmed all four artifacts and eleven tasks were complete. The
archive at `openspec/changes/archive/2026-12-18-define-update-admission-policy/`
retains the change metadata. The `upstream-update-admission` main spec copies
the delta's Purpose and eleven requirements. The `family-workspace` main spec
adds one requirement, and the `toolchain-releases` main spec carries the
updated release pin requirement. The three main specs match their deltas,
and the existing specs retain their Purpose and unrelated requirements.

The selector reported the archive paths and the affected main specs:

```text
13 changed paths since HEAD (working tree), tier default
Checks:
  git diff --check
  python3 -I tools/legacy-names.py
  openspec validate family-workspace --strict --type spec
  openspec validate toolchain-releases --strict --type spec
  openspec validate upstream-update-admission --strict --type spec
map sha256 8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608
```

Two parallel checks ran the selector commands and the staged whitespace
check. Each command exited 0. OpenSpec also validated all 40 main specs and
reported an empty active change list after the archive move. Hosted CI remains
in the follow-up above.

## Family-wide update check (`define-update-admission-policy`, 2026-12-18)

The first check under the update admission policy, "Updating pinned upstream
inputs" in `docs/propagation.md`. It covers every pinned upstream input of the
seventeen repositories and changes no pin. Each decision below is applied by a
follow-up change, which first runs the check again for its inputs.

- **Check time:** 2026-12-18T15:23Z. A release counts as 36 hours old when it
  was published by 2026-12-17T03:23Z. All times below are in 2026 and UTC,
  unless a year is given. Digests are shortened to 12 hexadecimal digits,
  except the admitted ones.
- **Inventory:** 32 inputs, read by prepared scripts from:
  - the reference and wrapper `Containerfile`s and auxiliary images;
  - the kit recipes and `Containerfile`s;
  - `docgen-toolchain/image/requirements.lock`;
  - the pinned `uses:` lines of every workflow;
  - the pins in `hull-core/tools/` and in the test samples.

  A grep of the seventeen repositories for digests, `*_VERSION` arguments,
  recipe sources and Action commits found no pin outside the inventory. The
  only lines it did not match were 55 synthetic fixture URLs in 23 test files,
  and Rocky test strings that name digests already inventoried.
- **Queries:** the main agent ran them, without subagents. Sources:
  - package registries: npm, PyPI and the PowerShell Gallery;
  - GitHub releases and raw `action.yml` files;
  - image registries: Docker Hub, Quay, MCR, public ECR and GHCR;
  - vendor sites: nodejs.org, go.dev, static.rust-lang.org, the Adoptium
    API, the Antigravity update manifest and the ACLI download headers;
  - OSV, for the 97 locked npm and PyPI packages;
  - endoflife.date, used only as an index of the vendors' lifecycle dates.

  One python-build-standalone query returned HTTP 504, and its retry
  succeeded. The dependency mirror refuses the `@openai/codex` and
  `opencode-ai` metadata because of its 4 MiB limit, so the check used direct
  egress.

### Agent CLIs

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| Claude Code (`hull-amber`) | 2.1.335 | 2.1.336 (12-03T18:09Z), 2.1.337 (12-04T17:10Z), 2.1.339 (12-07T19:41Z), 2.1.340 (12-08T20:08Z), 2.1.341 (12-09T18:20Z), 2.1.345 (12-10T19:01Z), 2.1.346 (12-11T18:45Z), 2.1.347 (12-14T17:01Z), 2.1.348 (12-15T17:10Z), 2.1.349 (12-16T15:17Z), 2.1.350 (12-16T19:16Z), 2.1.351 (12-16T22:48Z), 2.1.352 (12-17T15:32Z); npm `time` | every release but 2.1.345: stability channel, the `stable` dist-tag designates 2.1.345. 2.1.352 is also under 36 hours. `CHANGELOG.md` read from 2.1.336 to 2.1.352 | admit 2.1.345 | the next `stable` designation |
| Codex (`hull-jade`) | 0.173.0 | 0.174.0 (12-04T02:12Z), 0.175.0 (12-09T02:00Z), 0.176.0 (12-10T19:58Z), 0.177.0 (12-11T00:37Z), 0.176.1 (12-11T04:51Z), 0.177.1 (12-11T05:58Z), 0.177.3 (12-11T23:31Z), 0.177.4 (12-12T22:05Z), 0.178.0 (12-15T22:19Z), 0.179.0 (12-17T23:07Z); npm `time`, later than GitHub `published_at`. The alpha versions are pre-releases; the platform builds such as `0.179.0-linux-x64` belong to their release | 0.179.0: under 36 hours. GitHub release notes read from 0.174.0 to 0.179.0 | admit 0.178.0 | 0.179.0 at 12-19T11:07Z |
| Pi (`hull-quartz`) | 1.8.0 | 1.9.0 (12-09T21:11Z), 1.9.1 (12-10T21:52Z), 1.10.0 (12-11T22:48Z); GitHub `published_at`, later than npm | none. GitHub release notes read from 1.9.0 to 1.10.0 | admit 1.10.0 | none |
| OpenCode (`hull-slate`) | v2.4.4 | v2.4.5 (12-04T23:55Z), v2.4.6 (12-08T06:21Z), v2.5.0 (12-09T05:18Z), v2.5.1 (12-09T20:39Z), v2.6.0 (12-17T08:44Z), v2.6.1 (12-17T12:59Z), v2.6.3 (12-17T20:43Z), v2.6.4 (12-18T11:30Z); GitHub `published_at`. v2.6.2 was never published: no tag and no npm version | v2.6.0 to v2.6.4: under 36 hours. Once they reach it, v2.6.0 to v2.6.3 stay excluded by a younger fix: v2.6.4 fixes the context-cap transforms that v2.6.0 added to the core, which recreated removed models as empty stubs. GitHub release notes read from v2.4.5 to v2.6.4 | admit v2.5.1 | v2.6.4 at 12-19T23:30Z |
| Antigravity CLI (`hull-cobalt`) | 1.5.25 | 1.5.26 (12-08T03:52Z), 1.5.27 (12-09T00:07Z), 1.5.28 (12-10T07:34Z), 1.5.29 (12-11T06:57Z), 1.5.30 (12-12T08:02Z), 1.5.31 (12-15T01:51Z), 1.5.32 (12-16T06:48Z), 1.6.0 (12-17T16:26Z); GitHub `published_at` of `google-antigravity/antigravity-cli`. The update manifest names only 1.6.0, `Last-Modified` 12-17T12:17Z | 1.6.0: under 36 hours, counted from the later GitHub time. `CHANGELOG.md` read from 1.5.26 to 1.6.0: it names no regression fix | admit 1.5.32 | 1.6.0 at 12-19T04:26Z |
| ACLI (`hull-opal`) | 1.3.42-stable | 1.3.43-stable (12-17T03:19Z, artifact `Last-Modified`) | 1.3.43-stable: review not passed. The vendor published no notes: the ACLI changelog ends at v1.3.15-stable | hold 1.3.42-stable until the comparison of `hull-opal`'s own procedure (`tested.cli`, endpoint inventory) admits 1.3.43-stable | none: 36 hours reached at 12-18T15:19Z |

Review findings for the agent CLIs:

- **Claude Code.**
  - From 2.1.346, some model requests of subscriptions behind a custom CA go
    to paths under `/v1/messages/`. From 2027-01-05, all paid subscriptions
    behind a proxy or a custom CA do so. The family's provider proxy binds the
    CONNECT host and the SNI and never sees paths. `hull-amber`'s policy lists
    `api.anthropic.com:443` by host and port.
  - 2.1.345 stops ignoring managed `sandbox` settings that hold an invalid
    value. `hull-amber` ships no managed sandbox settings.
  - 2.1.352 fixes regressions that came in with 2.1.348 and 2.1.349, neither
    in 2.1.345, and one that came in with 2.1.333, which the pin already
    carries. The one regression between the pin and 2.1.345, of 2.1.339, was
    fixed in 2.1.340.
- **Codex.**
  - 0.179.0 fixes two problems of Codex's own sandbox: #67933 asks a fresh
    approval for a retry outside the sandbox, and #68036 keeps read-only
    restrictions through symlinks. They are outside the family's use and do
    not exclude 0.178.0: `hull-jade` runs Codex with
    `sandbox_mode="danger-full-access"` inside the hull container
    (`agent/launcher.sh`).
  - The 0.177.0 burst (0.176.1, 0.177.1, 0.177.3 and 0.177.4 within 46 hours)
    is contained in 0.178.0.
  - `openai/codex` has published no security advisory since 2025.
- **Pi.**
  - The breaking change of 1.10.0 concerns extensions that register tools
    late. `hull-quartz` installs no extension.
  - 1.9.1 adds the Radius provider. Its endpoint is not in `hull-quartz`'s
    policy; that wrapper's endpoint inventory decides.
- **OpenCode.**
  - v2.6.0 changes the default context limits of Claude and GPT models.
  - v2.6.1 and v2.6.3 fix mostly the desktop application and the Web UI,
    outside the family's use.
- **Antigravity.**
  - 1.5.x fetches the model catalog of Google Cloud pay-as-you-go and
    Application Default Credentials sessions from the Google Cloud
    default-config endpoint.
  - 1.6.0 adds `agy server` and `--hub`, which serves a Web UI on local port
    4400.
  - Both changes go to `hull-cobalt`'s endpoint inventory.
  - The update manifest names only the latest version, so the 1.5.32
    artifacts come from the GitHub release (`agy_cli_linux_x64.tar.gz`,
    `agy_cli_linux_arm64.tar.gz`), not from the `storage.googleapis.com` path
    that the `Containerfile` pins. `hull-cobalt`'s change confirms that source
    and its checksums, or takes 1.6.0 from the manifest once 1.6.0 is
    admitted.
- **ACLI.** The command reference announces a deprecation without a date:
  "Atlassian CLI remains supported for now, but we plan to deprecate it".

### Base and reference images

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| `node:22-bookworm-slim` (reference and six wrappers) | `bb1bfa8eeb0e` | none: the tag still points at the pin (12-09T17:48Z, Docker Hub) | none | keep | the tag's next rebuild, see the emergencies |
| Proxy base `python:3.11-slim-bookworm` (seven `network/Containerfile`s) | `94a8fee35252` | `ef56ae98435c` (11-24T14:07Z, Docker Hub) | none. Package diff of the amd64 images: `apt` 2.6.1 to 2.6.2 (DLA 4880-1) and `tzdata` 2026e to 2026f. Python stays 3.11.18 | admit `sha256:ef56ae98435cc40d8a27020b0b32a9941515acd5840f0fba34858bb34dd362d1` | none |
| Guard compiler `alpine:3.20` | `d9e853e87e55` | none: the tag still points at the pin (2026-04-17, Docker Hub) | none | keep until the line moves, see the support windows | none |
| Session engine `quay.io/podman/stable` | `e0da0a3aba6b` (`v6.2.0-immutable`, 11-18T03:31Z) | `v6.2.1-immutable` `1e0371fee6f5` (11-30T03:36Z, Quay `last_modified`); in-place rebuilds of the mutable tags `v6.2.0` (11-27) and `v6.2.1` (12-18T04:20Z) | the mutable tags: the pin is an `-immutable` build, and the 12-18 rebuild is under 36 hours. `RELEASE_NOTES.md` of 6.2.1 read: bug fixes only, no regression named | admit `v6.2.1-immutable` `sha256:1e0371fee6f525d3cc961036a1b5bfe664a2932218aebc461f8264004f7a6896` | none |
| ShellCheck (`tools/shellcheck.sh`) | `b9389b73c8f2` (amd64 build of v0.11.0, 2025-08-04) | v0.12.0 (12-03T04:54Z, Docker Hub, later than GitHub) | none. `CHANGELOG.md` of v0.12.0 read: new checks SC2336 to SC2341 and SC3426, and wider SC2114, SC2115, SC2236 and SC2237, so a warning-level run can report new findings | admit v0.12.0, amd64 `sha256:f619045892a01fc24fca1f0e496db18fc4f8db6f71bd691d3042ad33bfac6514` (index `58f379f5dc85`) | none |
| PowerShell lint image (`tools/powershell.Containerfile`) | `663a17284944` (PowerShell 7.4.7 on Ubuntu 22.04, built 2025-01-30) | not queried: the 7.4 line has ended, and its newest patch is 7.4.22 | none | keep until the line moves, see the support windows | none |
| PSScriptAnalyzer (workflows and `tools/powershell.sh`) | 1.25.0 | none (1.25.0 published 2026-03-20, PowerShell Gallery) | none | keep | none |
| Rocky 9 test sample (`hull-core` tests) | amd64 `99cbe0f114cc` | `9-ubi-init` index `64a737ce96c4` (12-13T14:13Z, Docker Hub) | none. Rocky publishes no notes per image build. The RLSA feed of Rocky Linux 9 was read from 12-05 | admit amd64 `sha256:0e02ee0d20517b17de815092208d45182effb57465f5bb918e1b2c3a39bd208d` | none |
| Node.js 24 recipe of `tools/windows-validate.ps1` | v24.22.3 | v24.23.0 (11-30), v24.24.0 (12-07, a security release); nodejs.org `index.json` dates | none | admit v24.24.0, which `node-toolchain` already pins | none |

### Kit components and base images

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| Go (`go-toolchain`) | `golang:1.27.5` digests | none: 1.27.5 is the newest release on go.dev, and the tag still points at the pin (12-11T10:23Z) | none | keep | none |
| Temurin 21 (`jvm-toolchain`) | `eclipse-temurin:21.0.13.1_2-jdk` digests | none: 21.0.13.1+2 (11-18) is the newest on the Adoptium API, and the tag still points at the pin | none | keep | none |
| Maven 3.9 (`jvm-toolchain`) | `maven:3.9.16-eclipse-temurin-21` digests | none on the 3.9 line (3.9.16, 2026-05-13); 4.0.0-rc-5 to 4.0.0-rc-7 | 4.0.0-rc-7: not general availability | keep | none |
| Node.js 24 (`node-toolchain`, `openspec-toolchain`) | v24.24.0 | none | none | keep | none |
| CPython 3.13 (`python-toolchain`) | 3.13.18+20261210 (12-10T18:35Z) | 20261211 (12-11T16:06Z), 20261215 (12-15T21:46Z); GitHub `published_at` | none. Release notes read: 20261211 changes macOS only; 20261215 fixes `sys.exec_prefix` on Linux for 3.11 to 3.13 when `python` is a symlink or libpython is embedded. CPython stays 3.13.18 | admit 3.13.18+20261215 | none |
| Rust (`rust-toolchain`) | 1.100.1 | none (stable channel manifest of 11-27) | none | keep | none |
| OpenSpec bundle (`openspec-toolchain`) | 2.3.0 | 2.4.0 (12-11T22:54Z), 2.4.1 (12-12T21:06Z); npm `time`, later than GitHub | none. Release notes read: 2.4.0 adds presets and dedicated store checkouts. In 2.4.1, `openspec init` and `openspec update` run from a script stop before they discard edited global skills, unless `--force` is given | admit 2.4.1 | none |
| PowerShell 7.6 LTS (`powershell-toolchain`) | v7.6.11 (12-08T19:28Z) | none | none | keep | none |
| `dotnet/runtime-deps:10.0-noble` (`powershell-toolchain`) | `b1a0b1e81160` (config `created` 12-08T01:39Z) | `77715ec065db` (config `created` 12-18T08:27Z). MCR lists only the tag's current digest | under 36 hours. Package diff: 19 Ubuntu security updates, among them USN-9730-1 (GNU C Library, 12-08), USN-9755-1 (tar), USN-9815-1 (dpkg), USN-9867-1 (shadow) and USN-9884-1 (Perl) | hold | `sha256:77715ec065db6f182bcccc57fe46b35d526b81d31c0bb0ff951ade2d2adcd414` at 12-19T20:27Z |
| `amazonlinux:2023` and the AL2023 mirror revision (`al2023-systemd-toolchain`) | image `1c4790c50f55`; revision `2023.12.20261210`, repository metadata of 12-10T06:23Z | image index `fac8d9a44a3e` (config `created` 12-16T22:55Z, public ECR); repository `044a9bcb4cf0`, metadata of 12-16T20:26Z | none. ALAS read: ALAS2023-2026-3614 (expat, 12-10T19:20Z) and ALAS2023-2026-3631 (shadow-utils, 12-15T19:30Z) came after the pinned revision | admit the image `sha256:fac8d9a44a3e7aa9bdff0457e32af541b2b317fe9673bf6cca3f0fc61f4670db` and the repository `044a9bcb4cf01fed84dc700a767846c694ff6fc750620e482cfc78bde50c956f` | none |
| `ubuntu:24.04` and the archive snapshot (`docgen-toolchain`) | image `168a88cc61bd`; snapshot `20261211T000000Z` | image `b70dd3c4c010` (12-16T07:04Z, Docker Hub); the snapshots after 12-11 | none. Package diff: 16 Ubuntu security updates, among them USN-9730-1 (GNU C Library), USN-9755-1 (tar) and USN-9793-1 (GCC) | admit the image `sha256:b70dd3c4c01054b2d52f59986b17a9b070612a0a8eee1bc8a8dde885bd120e18` and the snapshot `20261217T000000Z` | none |
| Rocky 9 (`rocky9-systemd-toolchain`) | amd64 `3e35859042c5`, arm64 `3ac11d4ef367` | `9-ubi-init` index `64a737ce96c4` (12-13T14:13Z, Docker Hub) | none. The RLSA feed of Rocky Linux 9 was read from 12-05 | admit amd64 `sha256:0e02ee0d20517b17de815092208d45182effb57465f5bb918e1b2c3a39bd208d` and arm64 `sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25` | none |
| Rocky 9 mirror revision (`rocky9-systemd-toolchain`) | `9-<arch>-1` | not an upstream release: the mirror files name the live Rocky 9 repositories | none | nothing to admit | none |
| uv image (`docgen-toolchain/tools/lock.sh`) | `0.13.10-python3.12-trixie-slim`, `a3fdff607889` | 0.13.11 (12-01T18:57Z), 0.13.12 (12-01T22:25Z), 0.13.13 (12-04T15:28Z), 0.13.14 (12-10T15:16Z), 0.13.15 (12-12T10:36Z), 0.13.16 (12-16T03:51Z), 0.13.17 (12-16T21:39Z), 0.14.0 (12-17T22:59Z); GitHub `published_at` | 0.14.0: under 36 hours, and a new minor line that marks breaking changes. Changelog read: 0.13.11 to 0.13.17 name no regression and no security fix, and 0.14.0 fixes no defect that came in after 0.13.10 | admit `0.13.17-python3.12-trixie-slim` `sha256:c216d93068cad8a71e9f2797b56cb38c36ce1bceb7ab01ef3b02a05cf74bc20c` | 0.14.0 at 12-19T10:59Z, as a line decision |
| `docgen-toolchain/image/requirements.lock` (23 packages) | pypdf 7.3.1, ruff 0.17.7 and 21 others | pypdf 7.4.0 (12-14T15:14Z), 7.4.1 (12-17T14:23Z); ruff 0.17.8 (12-17T17:06Z); PyPI `upload_time_iso_8601`. No other package has a newer release, and none is yanked | pypdf 7.4.1 and ruff 0.17.8: under 36 hours. The pypdf 7.4.1 fixes (#4637, #4661) limit memory on paths that 7.3.1 already had, so they do not exclude 7.4.0. Changelogs read | admit pypdf 7.4.0; keep the rest | pypdf 7.4.1 at 12-19T02:23Z; ruff 0.17.8 at 12-19T05:06Z |

### GitHub Actions

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| `actions/checkout` (36 workflow files) | v4.2.2 `11bd71901bbe` (`node20`) | v4.4.0, v5.1.0, v6.1.0 and v7.0.1, all on 2026-07-20; GitHub `published_at` | v4.4.0: support window, it still runs on `node20`. `runs.using` read in each `action.yml` | move to v7.0.1 `3d3c42e5aac5ba805825da76410c181273ba90b1` (`node24`) in the Actions change | none |
| `actions/setup-python` (36 workflow files) | v5.6.0 `a26af69be951` (`node20`) | v6.0.0 (2025-09-04) to v7.0.0 (2026-07-20), v7.1.0 (10-22T02:56Z); GitHub `published_at` | none. `runs.using` read in each `action.yml` | move to v7.1.0 `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` (`node24`) in the Actions change | none |
| `actions/attest-build-provenance` (18 workflow files) | v2.4.0 `e8998f949152`, composite over `actions/attest` v2.4.0 (`node20`) | v3.1.0 (2025-12-19) to v4.2.2 (2026-08-06T19:59Z); GitHub `published_at` | none. `runs.using` read in each `action.yml` and in the `actions/attest` it calls | move to v4.2.2 `4d101475d8b20a2381f78447822ac1eab6504dd8`, composite over `actions/attest` v4.2.1 (`node24`), in the Actions change | none |

The Actions change reads the release notes of each major before it moves.

### Support windows past or within 180 days

- **Alpine 3.20**, the guard compiler of the reference and the six wrappers:
  ended on 2026-04-01 (alpinelinux.org, releases page).
- **PowerShell 7.4**, the lint image `tools/powershell.Containerfile`: ended
  on 2026-11-10 (Microsoft's PowerShell support lifecycle). Its base, Ubuntu
  22.04, leaves standard support on 2027-06-01.
- **The `node20` runtime of GitHub Actions**: no longer available on
  GitHub-hosted runners (GitHub changelog, 2026-09-23). It is used by
  `actions/checkout` v4.2.2, `actions/setup-python` v5.6.0, and the
  `actions/attest` v2.4.0 inside `actions/attest-build-provenance` v2.4.0.
- **Node.js 22**, the runtime base of the reference and the six wrappers:
  ends on 2027-04-30 (Node.js release schedule, `nodejs/Release`).
- **ACLI**: deprecation announced without a date (Atlassian CLI command
  reference).

The other lines are supported beyond 180 days:

| Line | End of support |
| --- | --- |
| Debian 12, through Debian LTS | 2028-06-30 |
| Python 3.11 | 2027-10 |
| Python 3.13 | 2029-10 |
| Node.js 24 | 2028-04-30 |
| Ubuntu 24.04 | 2029-05-31 |
| Amazon Linux 2023 | 2029-06-30 |
| Rocky Linux 9 | 2032-05-31 |
| .NET 10 | 2028-11-14 |
| PowerShell 7.6 | 2028-11-14 |
| Temurin 21 | 2031-09-30 |
| Go 1.27 | until Go 1.29 is released |

These lines have no dated end, because the vendor supports only its newest
release: the agent CLIs, Rust stable, uv, OpenSpec, pypdf, Podman 6.2,
ShellCheck and PSScriptAnalyzer. Maven 3.9 has no published end date.

### Emergencies

The check admitted no release through the emergency path. It considered these
fixes:

- **`tar` 7.5.24 in the OpenSpec bundle lock**, through `skills` 1.9.0. OSV
  lists 22 advisories (21 high, 1 moderate), fixed in `tar` 8.0.0 and later.
  - They are outside the family's use. OpenSpec installs its skills from a
    local directory that it writes itself (`installReleaseSkills` in
    `dist/core/skill-installer.js`). `skills` extracts a tar archive only for
    a downloaded source (`downloadSource`). The kit puts only `bin/openspec`
    on `PATH` (`tools/bundle.py`), not the `skills` command.
  - No OpenSpec release fixes it yet. 2.4.1 depends on `skills` 1.9.1, which
    still allows `tar` ^7.5.22. `skills` 1.11.0 (12-14) requires `tar` ^8.1.5.
- **Debian LTS fixes that no image carries yet**:
  - DLA 4975-1, glibc 2.36-9+deb12u15 (12-08);
  - DLA 4951-1, zlib 1:1.2.13.dfsg-1+deb12u1 (11-29);
  - DLA 4976-1, util-linux 2.38.1-5+deb12u4 (12-09).

  The pinned `node:22-bookworm-slim` and the current
  `python:3.11-slim-bookworm` both hold glibc deb12u14, zlib 1:1.2.13.dfsg-1
  and util-linux deb12u3. The `Containerfile`s install packages without
  upgrading the base. glibc is in every session image, so the first rebuild
  of either tag that carries deb12u15 enters the emergency path, confirmed by
  DLA 4975-1.
- **`dotnet/runtime-deps:10.0-noble` of 12-18**: it carries USN-9730-1 (GNU
  C Library) and four other USNs that the pin lacks. It reaches 36 hours at
  12-19T20:27Z, before the kit refresh can run, so the regular path admits
  it. The refresh checks it again.
- **Hardening without an advisory**: Codex 0.179.0, Antigravity 1.6.0 and
  pypdf 7.4.1. For Codex it is outside the family's use, see the review
  findings. Each reaches 36 hours by 12-20.

### Follow-up changes

Each change runs the check again for its inputs, and applies the decisions
through the input's own procedure:

- **The agent CLI pin updates**, one change per wrapper:
  - `hull-amber`: Claude Code 2.1.345, or the next `stable` designation;
  - `hull-jade`: Codex 0.178.0 or later;
  - `hull-quartz`: Pi 1.10.0;
  - `hull-slate`: OpenCode v2.5.1, or v2.6.4 once admitted;
  - `hull-cobalt`: Antigravity 1.5.32, or 1.6.0;
  - `hull-opal`: ACLI 1.3.43-stable, after its own comparison.

  Each adds one line to the wrapper's "Updating pinned image inputs" section
  that points to the policy.
- **The reference's auxiliary pins**:
  - the proxy base `ef56ae98435c`;
  - the session engine `v6.2.1-immutable`;
  - ShellCheck v0.12.0, with a ShellCheck run over all seventeen checkouts;
  - the Rocky 9 test sample;
  - Node.js 24.24.0 in `tools/windows-validate.ps1`.

  The proxy and the engine are shared files, so they propagate to the
  wrappers.
- **The kit refresh** before the kits' next release:
  - CPython 3.13.18+20261215 and OpenSpec 2.4.1;
  - the AL2023 image and repository;
  - the Ubuntu 24.04 image and snapshot;
  - the Rocky 9 images;
  - `runtime-deps` after 12-19T20:27Z;
  - uv 0.13.17;
  - pypdf 7.4.0, or 7.4.1 once admitted.
- **The GitHub Actions** to their `node24` majors: `actions/checkout` v7.0.1,
  `actions/setup-python` v7.1.0 and `actions/attest-build-provenance` v4.2.2.
- **Lines that have lost support**: the guard compiler off Alpine 3.20, and
  the PowerShell lint image from PowerShell 7.4 to the 7.6 LTS line.
- **A plan for Node.js 22**, which loses support on 2027-04-30.
- **Watches**:
  - the rebuilds of `node:22-bookworm-slim` and `python:3.11-slim-bookworm`
    for DLA 4975-1, through the emergency path;
  - an OpenSpec release on `skills` 1.11.0 or later.

The query scripts and their logs were under
`.scratch/define-update-admission-policy/` in the workspace root, and were
removed at closure.

## Change `protect-git-and-documentation-privacy` (2026-12-17)

The initial offline inventory covered 17 repository tips, 4,563 tracked
entries and 3,344 tracked documents. Each tip matched one distinct fixed
baseline. The 38 commits above those baselines had no disallowed Git
identities. The boundary check left all 17 ref inventories intact.

The current trees had 89 workstation path findings, 35 profile path findings
and two personal mailbox findings. The editorial review found 23 additional
fragment sightings, all in intentional public attribution. This record
retains counts only.

The committed reference candidate `ae5f4da` was verified against `main`
with `python3 -I tools/select-tests.py main HEAD --checklist`. The selection
used map SHA-256
`8e60056d2c74cb7972deb8b04dd2b4ca11e539e7bdb2d389dc411dea8ac7c608`.

| Selected verification | Result |
| --- | --- |
| Unit modules `test_alignment test_areas test_kit_packaging test_launcher test_macos_launcher test_privacy test_propagate test_release_packaging test_setup test_verify_published_release test_wrapper` | On native protected storage, the candidate ran 561 tests and the baseline ran 519. The same three failures, six errors and two skips occurred on each. Failures cover SELinux labeling and errors cover x86_64 fixtures on aarch64. The skips cover a historical tag range and unavailable WSL drive roots. |
| Python 3.9 compilation | All nine selected files compiled with Python 3.9.25 in `localhost/al2023-systemd:1.0.0`. The nominated Rocky 9 image reference was unavailable. |
| Diff, family guidance, rendered docs, legacy names, strict OpenSpec change and mount spec validation | Passed. |
| Runtime image and `tests/run-runtime.sh --wrapper` | Unavailable. The local runtime image was absent and the localhost registry refused the connection. |
| Kit actionlint | Unavailable. The actionlint image was absent and Docker Hub DNS resolution failed. |

Scripts and logs were isolated per run. The two native Python 3.12 unit
runs shared one Podman engine, one container each. They used separate
native fixture directories with protected ancestors and reran the unit
check after an initial run under `/tmp` hit the launcher's path checks.
The host checks and Python 3.9 fallback also used that engine.

The committed reference passed the privacy check, including this validation
record. The tar and ZIP contained 89 matching files. Their checksums,
extracted manifest, offline version and help checks, and final release
notes check passed. The Windows profile example in the spec and fixture
agrees with the delta. Synchronization in a disposable reference checkout
passed strict validation for all four specs and passed the privacy check.

The annotated local tag `kit-ref-5` points to `3b8bc39`. The tagger and
tree passed the privacy check. Each kit's dry-run proposed the same four
file changes. The copied files matched the tag's content and each manifest
pin matched the same peeled commit. Local main branches fast-forwarded to
the tested candidates.

| Kit | Candidate | Unit cases | Session result |
| --- | --- | ---: | --- |
| al2023-systemd-toolchain | `eedebfd` | 57 | Baseline also has four failures and three errors. The recipes and mirror checks exercise architecture-specific fixtures. |
| docgen-toolchain | `7e429fd` | 42 | Passed |
| go-toolchain | `90eb750` | 29 | Passed |
| jvm-toolchain | `2ab661e` | 28 | Passed |
| node-toolchain | `f9836ff` | 28 | Passed |
| openspec-toolchain | `e06e222` | 79 | Passed, including bundle inputs and recipes in both formats |
| powershell-toolchain | `c129ce0` | 37 | Passed |
| python-toolchain | `9c687c4` | 29 | Passed |
| rocky9-systemd-toolchain | `90ebdd8` | 31 | Baseline also has two failures. The tests expect x86_64 image pins on aarch64. |
| rust-toolchain | `7d526b3` | 28 | Passed |

All ten kit tips passed privacy and final notes checks. Each of the two
packaging runs per kit used the same timestamp and produced matching
checksums for the tar and ZIP. The per-kit suites ran in two groups on one
offline engine, then repeated with a checked-out sibling reference on native
storage. The two failing kit modules were compared to separate local main
checkouts from before the tag adoption.

The tag-range selector `python3 -I tools/select-tests.py --tag hull-ref-19`
used the same map digest. Full unit discovery ran 1,183 tests on the
candidate and 1,141 on local main. All eight failures, six errors and
94 skips matched the baseline. The additional tag-range OpenSpec checks
passed. The Python 3.9 compilation, runtime image and actionlint results
matched the focused selection above.

Dry-run propagation to six disposable wrapper checkouts found no omitted
shared files or migration warnings. The review locations in the common
guidance name the new checker. Workspace mount guidance retained the
wrapper-specific requirements and the synthetic profile.

The six disposable wrapper adoptions used the rehearsal-only
`hull-ref-20` at `e7ffb90`, which contains the synchronized reference
specs. Each resulting commit passed the unit checklist, manifest digest
checks, legacy-name check, Git and document privacy check, and CI packaging
dry-run. The tar and ZIP checks covered members, documentation links,
checksums, and extracted version and help. Each workspace spec and
launcher fixture uses the same synthetic profile.

| Wrapper rehearsal | Candidate | Files per archive | Unavailable runner |
| --- | --- | ---: | --- |
| hull-amber | `dcbc65e` | 90 | Runtime image absent, registry refused the pull |
| hull-cobalt | `65276eb` | 91 | Runtime image needs a build |
| hull-jade | `f999d13` | 90 | Runtime image absent, registry refused the pull |
| hull-opal | `7af99d4` | 90 | Runtime image absent, registry refused the pull |
| hull-quartz | `dba7c31` | 91 | Runtime image needs a build |
| hull-slate | `57becc7` | 91 | The runner could not access the Podman Unix socket |

Two concurrent wrapper checklists used separate scratch directories and
logs. The first Amber rehearsal found the wrapper's separate identifier
test needed the same exact filename exception as the shared test. Its
wrapper-owned manifest test now reads the shared allowance. The isolated
replay passed all 63 selected unit tests on the corrected candidate.

The final evidence accounts for 17 candidates, including the reference,
ten adopted kit tips and six wrapper rehearsals. All 116 pre-existing tag
refs still resolve to their original objects. Family parity and whitespace
checks passed. The reviewed session scratch directory was removed.

Pending host work includes installing or integrating the hooks on pushing
clones, running the unavailable runner and lint checks, and repeating the
release and adoption checks on WSL and native Linux. A subsequent authorized
archive and reference tag enable actual wrapper adoption. Hosted CI and
publication checks follow their own authorized pushes and releases.

## Shared agent memory (`share-agent-memory`, 2026-12-17)

The family now keeps one agent memory in
`openspec/workspace-history/memory/`: a `README.md` with the rules and the
index, and four topic files (`status.md`, `open-items.md`,
`working-practices.md`, `session-environment.md`). The README of
`openspec/workspace-history/` gains a `memory/` paragraph. The "Family
workspace" block in `AGENTS.md` gains one bullet that sends every agent to the
memory's `README.md`. `tools/parity.py sync` copied the block to the 16
siblings and the unversioned root `AGENTS.md`. No tool changes, so the change
needs no tag and no adoption.

Checks ran on Linux `aarch64` with host Python 3.11.2 and OpenSpec 2.3.0.
Scratch, scripts and logs were under `.scratch/share-agent-memory/` in the
workspace root, removed at closure.

- **Migration check.** Each entry of the twelve topic files of the Claude Code
  private memory was checked against the repositories: the Git log and
  `origin/main`, the `docs/validation.md` records, the specs and archived
  changes, and the files the entry names. User statements and lessons of the
  `hull-ref-19` session that no file held were checked too. The 86 lines
  of the check record:

  | Verdict | Lines |
  | --- | --- |
  | Kept | 25 |
  | Corrected | 11 |
  | Pointed to | 12 |
  | Dropped (resolved, superseded or recorded elsewhere) | 38 |

  Only kept and corrected lines went into the memory. Pointed-to lines name
  the spec, archived change or record that already holds the fact.
- **Memory files.** The index lists exactly the four topic files, every file
  carries `Updated: 2026-12-17`, and `README.md` has 42 lines. A search of the
  memory found no email address, no personal name of the user and no
  token-like string.
- **Block.** The block with its marker lines has one SHA-256 in all 17
  repositories and the root `AGENTS.md`,
  `1f618fce36b818c0b83d8f9d5b6bd514b218f1154e184e881c2dd4f5667941ef`, computed
  as in the `version-workspace-openspec-history` record. On `main` before the
  change it was
  `22b0b04acae7f1dd62e109ff9f87c2234bada710f824c0b5423e269810f57da0`.
  `python3 -I tools/parity.py check` printed `table`, `block`, `section` and
  `claude` aligned. Each sibling changed only its `AGENTS.md`, and no
  `AGENTS.md` has a CRLF line ending.
- **`hull-core` checks.** The selector ran on the working tree against `HEAD`,
  which was still `main`, so it covers the whole branch:

  ```text
  12 changed paths since HEAD (working tree), tier default
  Checks:
    git diff --check
    python3 -I tools/parity.py check block section
    python3 -I tools/render_docs.py --check
    python3 -I tools/legacy-names.py
    openspec validate share-agent-memory --strict
  map sha256 0b396a568f311178a932e50a7136dc31ba3e71730b98e8c822292a438e3e7bb4
  ```

  All five exited 0. `git diff --check` ran against `main` through a temporary
  index, so it covered the untracked files too (12 files, 572 insertions).
  `openspec validate share-agent-memory --strict` reported the change valid.
- **Sibling checks.** Two Haiku sub-agents, one for the six wrappers and one
  for the ten kits, ran one prepared script with a log per repository:
  `python3 -I tools/legacy-names.py ../<repository>` from `hull-core`, and
  `git diff --check main` in the repository. All 16 logs show the branch
  `share-agent-memory`, `M AGENTS.md` as the only change, and exit 0 for both
  checks. Each report matched its log.
- **Unavailable in the session:** the hosted CI of the 17 repositories, which
  runs after the push, and a session of another harness reading the memory.

Follow-up after closure:
- Push `hull-core`, the six wrappers and the ten kits, and check that their
  hosted CI is green (pending; the user holds the push for security checks).
- In a session of another harness, for example Codex in `hull-jade`, confirm
  that the agent reads `openspec/workspace-history/memory/README.md` before
  it works, and that its private memory, if it keeps one, only points there.
  On 2026-12-17 the operator confirmed that an agent of another harness reads
  the shared memory.

## Release `hull-ref-19` (2026-12-17)

**Candidate.** The branch `release-hull-ref-19` starts from `main`
`faf9d5e674cda7e784d49da3b9eea6378baf27e4`, which was pushed with green hosted
CI. The release covers `hull-ref-19` since `hull-ref-18` (`93259e4`), with no
tags between them. It contains:
- **the two changes that modify the shared inventory:**
  - `use-native-overlay-in-session-engine` (merge `7731cfb`): the session
    engine and the toolchain store helper run on kernel overlay without the
    FUSE device, and setup handles an old-format image store;
  - `rebuild-local-images-after-machine-recreation` (merge `839729d`): the
    old-format store guidance names the local-image toolchains that a machine
    recreation loses, and `restore` checks them before it fetches anything;
- **six reference-only changes:** `keep-parity-history-commits` (`8930f96`),
  `powershell-test-tmpdir` (`854e9d5`), `version-workspace-openspec-history`
  (`b70e123`), `add-family-parity-tool` (`65d9c1c`), `add-release-runner`
  (`4548412`) and `move-kit-caches-to-hull-cache` (`e55435b`);
- **the macOS records** `701f05d` and `faf9d5e`, which are the two sections
  below;
- **the preparation on this branch** (`dc2c8f7`):
  - two migration notes in `tools/propagate.py`, with `tests/test_propagate.py`.
    One flags a wrapper setup guide without the one-time image store rebuild
    and its local-image step. The other flags wrapper-owned engine text that
    still names a FUSE device;
  - the adoption steps in `docs/propagation.md`.

`git diff --name-only 839729d dc2c8f7` lists four files: `docs/propagation.md`,
`docs/validation.md`, `tests/test_propagate.py` and `tools/propagate.py`. None
of them is among the 125 files of the wrappers' manifest. The tag's shared
inventory is therefore the one the macOS runs used.

**Environment.**
- The session runs Linux `aarch64`, with host Python 3.11.2 and `/usr/local/bin`
  removed from `PATH`. `/tmp` is `noexec`.
- It shares a rootless TCP Podman service (client 4.3.1, server 6.2.0), which
  holds only the library images.
- Python 3.12.3 ran in `localhost/docgen:1.0.0` (`2e520455`), and Python 3.9.25
  in `localhost/al2023-systemd:1.0.0` (`2d88277c`). Both containers ran with
  `--network=none`, the workspace at its host path and a private `0700`
  `/hull-unit` on the container's root file system. They also had a portable
  copy of the session's Git 2.39.5, with its own loader and libraries.

**How the checks ran.**
- Haiku subagents ran a prepared script per group, each with its own log in
  the session scratch. Every report was checked against its log.
- The full suite ran as two groups, `test_launcher` and the other modules,
  with two workers each. It ran on the candidate `dc2c8f7` and on a detached
  `hull-ref-18` worktree.
- The four host groups ran together. Then the two Docgen groups ran for the
  candidate, then the two for the baseline, then the Python 3.9 group alone.
  The containers shared one engine, at most two at a time.
- The main session ran the static checks, OpenSpec validation, the packaging
  dry-run and the serial probes while the host groups ran.

**New tests first.** Before `tools/propagate.py` changed, both new tests
failed, because the constants did not exist yet:
- `test_setup_guide_without_the_store_rebuild_is_a_migration_step`;
- `test_fuse_device_wording_is_a_migration_step`.

After the change, `test_propagate` passed 48 tests.
`python3 -I tools/propagate.py ../<wrapper> hull-ref-18 HEAD` exited 0 for all
six wrappers:
- each plan printed the setup-guide note;
- only `hull-amber` (`docs/network-contract.md`) and `hull-quartz`
  (`SECURITY.md`) printed the FUSE note.

**Selector.** `python3 -I tools/select-tests.py --tag hull-ref-18` ran on
`dc2c8f7`, with 165 changed paths in the working tree, tier `tag` and
`map sha256 0b396a568f311178a932e50a7136dc31ba3e71730b98e8c822292a438e3e7bb4`.
It printed:
- the full unit suite;
- ShellCheck, and Python 3.9 compilation of 19 files;
- `git diff --check`, `parity.py check block section`, `render_docs.py
  --check` and `legacy-names.py`;
- strict validation of the change and of 14 capabilities;
- the engine image build;
- the runner modes `--setup`, `--setup-runtime`, `--qualification`,
  `--wrapper`, default and `--network`.

| Check | Result |
| --- | --- |
| Full unit suite, host Python 3.11.2 | Candidate: 1141 tests, 21 failures, 24 errors and 144 skipped, from 31 failing test IDs. `hull-ref-18` baseline: 1101 tests, 23 failures, 26 errors and 147 skipped, from 35 failing IDs. Every candidate ID also fails on the baseline. The four baseline-only IDs are the `test_powershell_tool` cases that `powershell-test-tmpdir` fixed. The 31 fail for the session reasons of the records below: SELinux labels refused on the workspace mount, an undelegated `pids` controller, guest scratch on the `noexec` `/tmp`, denied `AF_UNIX` operations, `amd64` fixtures, and the restricted-platform rules on the TCP-connected engine. By module: 12 in `test_launcher`, 7 in `test_qualification`, 4 in `test_session` and 8 in `test_setup`. |
| Full unit suite, Docgen Python 3.12.3 | Candidate: 1141 tests, 26 failures, 7 errors and 94 skipped, from 19 failing IDs. Baseline: 1101 tests, 26 failures, 7 errors and 97 skipped, from the same 19 IDs. The container runs as root, which setup and the macOS guest refuse. The PTY cases lose their terminal, the session cases fail the restricted-platform rules, and two setup cases lack verified `aarch64` variants of pinned images. |
| Python 3.9.25 (AL2023) | All 19 selected files compiled from a read-only checkout. `test_propagate`, `test_toolchains` and `test_setup` ran 275 tests: 1 failure, 6 errors and 4 skipped. All of them are the five `test_setup` IDs that also fail in Docgen, because the container runs as root on `aarch64`. |
| Static checks | These all exited 0: `git diff --check hull-ref-18 HEAD`, the working-tree `git diff --check`, `render_docs.py --check`, `legacy-names.py`, and `bash -n` on the three shell scripts changed since `hull-ref-18`. `parity.py check block section` printed `block: aligned`, `section: aligned` and `claude: aligned`. |
| Strict OpenSpec | `release-hull-ref-19` and eleven capabilities are valid. `container-setup` (requirements 1, 4, 7 and 34), `session-container-engine` (requirement 9) and `toolchain-library` (requirements 1 and 3) exit 1 with requirement-length warnings only. They are the same warnings as at `hull-ref-18`. |
| Core packaging dry-run | `SOURCE_DATE_EPOCH` came from `dc2c8f7`, with `--source-repository yarilc/hull-core` and `--source-revision dc2c8f73394997aa717c844aaeeb20cec75f6ca6`. `hull-core-v1.1.0.tar.gz` and `.zip` were packaged, and `sha256sum -c SHA256SUMS` passed. `--verify-archives` verified 89 files in identical trees, with a complete manifest and passing `--hull-version` and `--hull-help`. The output was removed. |
| Core packaging dry-run at the tag | After the merge, the same dry-run ran on `7d06d4e`, the commit the tag `hull-ref-19` points to: `SOURCE_DATE_EPOCH` from it, `--source-repository yarilc/hull-core` and `--source-revision 7d06d4ec04ba8ab26c66ad04331ae48375f28502`. `sha256sum -c SHA256SUMS` passed, and `--verify-archives` verified 89 files in identical trees, with a complete manifest and passing `--hull-version` and `--hull-help`. The output was removed. |
| Runner modes (serial) | Unavailable in the session. All six modes exited 125 before test discovery: `localhost/hull-core:latest` is absent, and the pull from `localhost` is refused. |
| Engine build and ShellCheck | Unavailable in the session. The pinned base `quay.io/podman/stable@sha256:e0da0a3a…` is not in the store (`image not known`). `koalaman/shellcheck@sha256:b9389b73…` cannot be pulled. |

**Runtime evidence on `aarch64`.** Two records below cover the same shared
inventory on the Apple Silicon Podman Machine:
- "Runtime modes on the macOS Podman Machine" ran `main` `839729d`:
  - the builds, `--qualification`, `--wrapper` and the network engine test
    passed;
  - `SessionEngineTests` ran a systemd target on kernel overlay;
  - the failures came only from the harness defects listed there.
- "macOS upgrade with hull-core as the canary" ran `main` `701f05d`:
  - setup stopped on the old-format store, then the machine was recreated, the
    toolchains restored and the local images rebuilt;
  - the session engine ran on kernel overlay;
  - the parallel `al2023-systemd` benchmark ran 3.1 to 4.3 times faster.

**Adoption.** The six wrappers adopted `hull-ref-19` on 2026-12-17. Each
record, "Adoption of `hull-ref-19`" in the wrapper's `docs/validation.md`, cites
this section. In every wrapper the `tools/propagate.py` dry run kept 13
references in `docs/network-contract.md`, among them this row's link to the
`hull-ref-18` record, and the applied run left the commit-pinned record links
unchanged. That closes the adoption follow-up of `keep-parity-history-commits`.

Follow-up after closure:

- Push `hull-core` with the tag `hull-ref-19` and the six wrappers' `main`,
  then check hosted CI (pending).
- Confirm on `origin` that `refs/tags/hull-ref-12^{}` peels to
  `48fa126e3ee389b7012e8659591aa3aa975ce750`, and that `hull-ref-18` and
  `hull-ref-19` are published (pending). The session has no SSH.
- `bash tools/release-run.sh hull-ref-19` on WSL: pending.
- `bash tools/release-run.sh hull-ref-19` on the native Linux host: ran on
  2026-12-18 and failed in `--guard`, from two tests that cannot pass since
  `d86e0c6`. See "Native Linux release run of `hull-ref-19`".
- Rerun `--hull-setup` for every installed wrapper (pending). On macOS the store
  was already rebuilt by the canary. Until the last wrapper has rerun setup,
  `--hull-toolchain add`, `restore` and `remove` run only from `hull-core` or
  from an adopted wrapper. On Windows, the first adopted wrapper's setup stops
  on the old-format store, and the machine recreation of the macOS record
  applies.

## macOS upgrade with hull-core as the canary (`main` `701f05d`, 2026-12-17)

This was phase 2 of the macOS host test of `use-native-overlay-in-session-engine`
and `rebuild-local-images-after-machine-recreation`. It was a real upgrade of
the operator's Mac, run before a reference release. Only `hull-core` ran the
new code; the other wrappers stayed on their installed earlier releases.

Environment:
- **Mac and machine:** the Mac and the machine `hull` of the record below, with
  the same `~/.config/hull/machine.json`: 4 vCPU and 8 GiB.
- **Code:** `./hull-core.sh --hull-setup`, run on the Mac from the clean
  `hull-core` checkout at `main` `701f05d`.
- **Library before the upgrade:** 11 toolchains, with the store marker reading
  `true`:
  - three local images, built by their kits: `al2023-systemd` (`d6847143…`),
    `docgen` and `powershell` (`f8a19900…`);
  - one image pinned by digest: `rocky9-systemd`;
  - seven file toolchains.

Steps and results:
1. **Setup on the old-format store** stopped before preparing anything:

   ```text
   hull-core: setup incomplete: Installed toolchains list images in an old-format image store: al2023-systemd, docgen, powershell, rocky9-systemd. The image store /var/home/core/.local/share/hull-toolchains/.images was written for fuse-overlayfs by an earlier Hull; this release runs containers on kernel overlay and does not use it. Close the wrapper sessions, remove the dedicated Podman machine (for the default machine name: podman machine stop hull, then podman machine rm hull), and rerun --hull-setup: it recreates the machine and offers to restore the toolchains saved on the host. The restore cannot bring back toolchains whose local images lived only in the machine: al2023-systemd, docgen, powershell. Build each image again in the new machine, for example with the kit that built it, then add the recipe that build writes with --hull-toolchain add <recipe.json>.
   ```

2. **Machine recreation:** the operator closed every session, then ran
   `podman machine stop hull` and `podman machine rm hull`.
3. **Setup on the new machine:**
   - setup recreated `hull`, then built and installed the runtime, engine,
     guard toolchain and egress images (`setup-17b11a8b…`);
   - the operator accepted the restore, which ended with `Toolchain restore
     summary: 8 restored, 0 skipped, 3 failed`;
   - `rocky9-systemd` was pulled by digest into the new store, and the file
     toolchains were downloaded again;
   - the excerpt the operator kept shows the `powershell` failure, with no
     download or pull before it:

     ```text
     hull-core: restore powershell failed: local image sha256:f8a1990093910edf08116819ab1309ed3a161a02e9211838361dc1238b8047fe (localhost/powershell:1.0.0) is not in the machine's engine: recreating the machine loses local images; build it again there, for example with the kit that built it, and add the recipe that build writes
     ```

4. **Kit rebuilds:**
   - the three kits ran `./build.sh` on the Mac, in the new machine;
   - `hull-core --hull-toolchain add` copied each new image into the store:
     `al2023-systemd` `2d88277c…`, `docgen` `2e520455…` and `powershell`
     `1055657c…`;
   - the operator also added the `al2023` mirror profile again, and
     `--hull-mirror verify al2023` passed;
   - `--hull-toolchain list` showed the 11 toolchains, all verified on
     2026-12-17.
5. **hull-core session** (mirror mode, locally qualified):
   - the engine received 2 CPUs, 4 GiB of memory and 921 tasks;
   - the store marker read `false`;
   - the engine's storage options were `overlay.mountopt: nodev`, with no
     `mount_program`.
6. **Earlier-release wrapper:** `hull-amber` was set up again on its installed
   earlier release:
   - its session engine still runs on fuse-overlayfs;
   - it listed the four library images with their new IDs, and ran
     `al2023-systemd` in the benchmark below;
   - the store marker still read `false` after its setup and after the run
     below.

**Benchmark:** a session-scratch script ran N `al2023-systemd` targets in
parallel in the session engine. Each target:
- started detached and waited until `systemctl is-system-running --wait`
  reported `running` or `degraded`;
- read every file under `/usr` with Python;
- copied the Python 3.9 standard library without `__pycache__` and
  `site-packages`, compiled it with `compileall`, and removed it;
- ran ten `podman exec … python3 -c 'import json'`;
- was then removed.

Every run had the following conditions:
- one warm-up target, then three rounds of N = 1, 2 and 4;
- the same session limits: 4 CPUs, 6 GiB and 1024 processes;
- no other workload in its engine;
- no container left at the end.

The table shows medians: wall time per round, and each step per target.

| Targets | Step | Old engine, old store (`hull-amber`, before) | New engine (`hull-core`) | Old engine, new store (`hull-amber`, after) |
| --- | --- | --- | --- | --- |
| 1 | wall | 3.89 s | 0.99 s | 3.86 s |
| 2 | wall | 4.89 s | 1.15 s | 4.87 s |
| 4 | wall | 5.86 s | 1.89 s | 5.74 s |
| 2 | boot | 0.66 s | 0.15 s | 0.66 s |
| 2 | read `/usr` | 2.14 s | 0.13 s | 2.09 s |
| 2 | write | 1.66 s | 0.43 s | 1.63 s |
| 2 | ten execs | 0.40 s | 0.44 s | 0.47 s |

How to read the results:
- **The change explains the gain.** The "before" run used the old image
  `d6847143…`, the other two the rebuilt `2d88277c…`. The old engine on the
  new store and image matched the "before" run within 2%, so neither the new
  machine nor the rebuilt image changed the time.
- **Size of the gain:** with the new engine, the wall time dropped 3.1 to 4.3
  times.
- **Steps that did not change:** `exec`-bound steps stayed alike, as in spike
  S1.
- **Write at 4 targets:** the write step, which `compileall` makes CPU-bound,
  went from 0.43 s at 2 targets to 0.89 s at 4. The four targets share the
  engine's 2 CPUs.

## Runtime modes on the macOS Podman Machine (`main` `839729d`, 2026-12-17)

This was phase 1 of the macOS host test of `use-native-overlay-in-session-engine`
and `rebuild-local-images-after-machine-recreation`, run before a reference
release. It is evidence for the follow-ups of both records below, but it does
not replace the release runs on WSL and on the native Linux host.

Environment:
- **Machine:** the Podman Machine `hull` on Apple Silicon:
  - Fedora kernel `7.2.11-300.fc45.aarch64`, 4 vCPU, 7903 MiB;
  - rootless Podman 6.2.1 with crun, cgroup v2 with the `systemd` manager
    delegating `cpu io memory pids`, and overlay storage;
  - SELinux enforcing, and host Python 3.15.2.
- **Code:** a clean clone of `main` (`839729d`) on the workspace share.
- **Shared engine:** an open wrapper session kept the machine running and
  shared its engine during the run.

The operator ran two scripts from session scratch, as user `core`, with
`podman machine ssh hull 'systemd-run --user …'`. Each wrote its logs to the
workspace share, and the session checked them.
- `phase1.sh`:
  - pulled by digest the missing pinned inputs, Rocky Linux 9 UBI Init
    `99cbe0f1…` and Alpine `c64c687c…`;
  - built the three images as `tools/release-run.sh` does;
  - checked the engine image and probed the runner container;
  - ran six runtime modes, one after another, through `tests/run-runtime.sh`.
- `phase1b.sh` ran `SessionEngineTests` again in the documented host form,
  `HULL_RUNTIME_TESTS=1 python3 -m unittest discover -s tests -p
  test_runtime.py -k SessionEngineTests`, with test state in a disposable
  volume and these settings:
  - `CONTAINER_HOST` on the machine's rootless socket;
  - `HULL_TEST_ENGINE_SAMPLE` set to the `linux/arm64` Alpine image of the
    guard base index `d9e853e8…`;
  - `HULL_TEST_SYSTEMD_SAMPLE` set to `localhost/al2023-systemd:1.0.0`, built
    by the `al2023-systemd` kit.

  A first attempt without `CONTAINER_HOST` failed every test at its first
  `add`. The tests give each session a synthetic `HOME`, so a local Podman
  client found an empty storage.

The run built three images:
- the runtime image `9cacc5f2…`, from cache;
- the guard toolchain image `e34b53c6…`;
- the engine image `b20a84d1…`. It carries `mount_program = ""` and
  `mountopt = "nodev"`, and its probe root belongs to `podman:podman`.

| Check | Result |
| --- | --- |
| `-k SessionEngineTests`, host form with `arm64` samples | 6 tests: 5 passed and 1 skipped, because the engine does not use the process rlimit fallback. In the nested engine, on kernel overlay: `al2023-systemd` reached `running` or `degraded`, ran units and kept their journal output; nested limits applied; library images ran from the read-only store; a build from a library image, `save` and `load` worked; concurrent sessions stayed isolated. |
| `--qualification` | 56 tests passed and 1 skipped, because the reference profile declares no authentication method. |
| `--wrapper` | 177 tests passed and 1 skipped (`no single-letter drive root under /mnt`). |
| `--network -k test_offline_session_engine_has_no_external_path` | Passed. |
| `--setup` | 133 tests and 6 errors, from the `amd64` fixtures and the restricted-platform rules on `aarch64`, as in the session records below. |
| `--setup-runtime` | 2 tests and 1 failure. `test_fresh_offline_new_terminal_rerun_and_failed_update` asserts that the first release's qualification report is unchanged after two sessions. Under SELinux the report is not reusable (`"reusable": false`), so each launch requalifies and rewrites it. |
| `-k SessionEngineTests` through `run-runtime.sh` | 6 tests: 2 passed, 2 failures, 1 error and 1 skipped, all caused by the `amd64` samples (see below). The steps before each failure passed. |
| Toolchain library | Unchanged: the fingerprints before and after both runs matched, and the store marker read `true`. |
| Engine inventory | No container or volume was left. The images added were the two new builds and the two pulled samples. |

The run also found harness defects on this machine. The runner modes need
their own change before they can pass there:
- **Samples resolve to `linux/amd64` on `aarch64`:**
  - Alpine `c64c687c…`, in `tests/test_runtime.py` and
    `tests/test_network_runtime.py`, is the `amd64` child of the guard
    compiler index;
  - Rocky Linux 9 UBI Init `99cbe0f1…`, in
    `tests/systemd-sample.Containerfile`, is also `amd64`, although the Apple
    Silicon record selects the `arm64` manifest `6e04b867…`.

  On the engine, `podman build --pull=never` from an `amd64` image fails with
  `image not known`, and the platform warning splits the output of the
  nested-limits check.
- **The runner container cannot reach the socket under SELinux:**
  `tests/run-runtime.sh` mounts the Podman socket into its runner container
  with default labels, and SELinux denies access (`permission denied`). The
  run set `label = false` through `CONTAINERS_CONF_OVERRIDE` for that container
  only; the containers under test kept SELinux.
- **The sample overrides are not forwarded:** `tests/run-runtime.sh` does not
  pass `HULL_TEST_ENGINE_SAMPLE` or `HULL_TEST_SYSTEMD_SAMPLE` to the tests.
- **The report is assumed reusable:** `test_setup_runtime` expects a
  qualification report that does not change between launches.

## Local images after a machine recreation (`rebuild-local-images-after-machine-recreation`, 2026-12-17)

On macOS and Windows a local image lives only in the dedicated machine, so the
restore that follows a machine recreation cannot bring it back:
- the old-format store guidance that `add`, `verify`, `launch-env` and setup
  give on a machine host now names the toolchains with local images, with the
  rebuild step: build the image again in the new machine, for example with its
  kit, and add the recipe that build writes;
- `--hull-toolchain restore` checks every local image of a saved recipe in the
  machine's engine before it fetches anything, and fails that recipe with the
  same step, while independent recipes still restore;
- `docs/toolchains.md` (through its template), `docs/setup.md` and
  `CHANGELOG.md` describe it.

Only messages, one pre-check and documents change; the next reference release
carries them to the wrappers with `use-native-overlay-in-session-engine`.

Commits on the branch `rebuild-local-images-after-machine-recreation`:
- `19a39d6`: the planning artifacts;
- `c7246d5`: the implementation, tests and documents.

Checks ran in the same session environment as the record below: Linux
`aarch64`, host Python 3.11.2, a `noexec` `/tmp`, and a session engine with
only the library images and no registry access. Unit runs had `/usr/local/bin`
removed from `PATH` and a new `0700` `HULL_TEST_TMPDIR` under
`.scratch/rebuild-local-images-after-machine-recreation/`, removed afterwards.

Haiku sub-agents ran four jobs in parallel, each from a prepared script with
its own log, and each report was checked against its log:
- the unit suite on the branch;
- the same suite on a `git archive` export of `main` (`7731cfb`);
- the static checks with the Python 3.9 compile;
- the runtime mode probes.

The Python 3.9 compile and the mode probes shared the session engine.

- **New tests first.** Both new tests in `test_toolchains` failed before their
  code change:
  - `test_old_format_store_guidance_names_local_image_toolchains` (no
    `local_image_toolchains()`). It checks the messages of `add`, `verify`,
    `old_store_check()` and `launch_env()` on a machine host with a local and a
    digest-pinned image toolchain, the native Linux text, and a machine host
    without local images.
  - `test_restore_reports_a_local_image_lost_with_the_machine`, which got the
    old `add the recipe again` error only after `db`'s sources were fetched.
    It checks that a lost local image fails `db` before any fetch, store helper
    or copy, that `solo` restores, and that `db` restores while the image is
    still there.
- **`test_toolchains`:** 92 tests passed before the change and 94 after it.
- **`test_setup`, after the guidance change:** 133 tests on the branch and on
  the `main` export, each with the same failure and 9 errors by name.
- **Unit suite.** `python3 -B tools/parallel_tests.py` with the 16 selected
  modules:
  - on `c7246d5`: 675 tests, 21 failures, 9 errors and 51 skipped;
  - on the `main` export: 673 tests, 22 failures, 9 errors and 53 skipped.

  The branch failures are a subset of the `main` ones by name. The extra
  failure on `main` is `test_propagate`'s
  `test_old_tag_inventory_is_readable`, because the export is not a Git
  repository. The two extra skips are the sibling-wrapper checks of
  `test_render_docs` and `test_alignment`, because the export has no wrappers
  beside it. The shared failures (15 in `test_launcher`, 5 in `test_session`,
  10 in `test_setup`) have the session causes of the record below:
  - denied socket operations;
  - `amd64` fixtures and restricted-platform rules on an `aarch64`
    TCP-connected engine;
  - SELinux labels refused on the workspace mount;
  - undelegated controllers for the process rlimit cases;
  - the `noexec` session storage.
- **Static checks.** These all exited 0:
  - `git diff --check main HEAD`;
  - `render_docs.py --check`;
  - `legacy-names.py`;
  - `openspec validate rebuild-local-images-after-machine-recreation --strict`;
  - `openspec validate --specs`.
- **Python 3.9.25** compiled the two changed Python files in the local Rocky
  Linux image (`b8e4494df188`), with `--network=none` and a read-only
  checkout.
- **Unavailable in the session:**
  - **Runtime modes:** `--setup`, `--setup-runtime`, `--qualification` and
    `--wrapper` each exited 125. `localhost/hull-core:latest` and
    `localhost/hull-core-guard-toolchain:development` are absent from the
    session engine, and the pull from `localhost` is refused.
  - **A real machine recreation:** the restore after a new machine, and a kit
    rebuilding a local image there, are host operations that the session
    cannot reach.

The selector (`python3 -I tools/select-tests.py main HEAD` on `c7246d5`, map
SHA-256 `0b396a568f311178a932e50a7136dc31ba3e71730b98e8c822292a438e3e7bb4`)
printed these checks:

```text
image	runtime	localhost/hull-core:latest
image	toolchain	localhost/hull-core-guard-toolchain:development
unit	unit	python3 -B tools/parallel_tests.py test_acl test_alignment test_cache test_launcher test_macos_launcher test_mirror_profiles test_netlog test_propagate test_release_packaging test_render_docs test_session test_setup test_setup_wrapper test_toolchains test_verify_published_release test_wrapper
manual	py39	compile with Python 3.9 (Rocky 9 image): setup/toolchains.py tests/test_toolchains.py
check	diff	git diff --check
check	render	python3 -I tools/render_docs.py --check
check	legacy	python3 -I tools/legacy-names.py
check	openspec-change-rebuild-local-images-after-machine-recreation	openspec validate rebuild-local-images-after-machine-recreation --strict
mode	setup	bash tests/run-runtime.sh --setup
mode	setup-runtime	bash tests/run-runtime.sh --setup-runtime
mode	qualification	bash tests/run-runtime.sh --qualification
mode	wrapper	bash tests/run-runtime.sh --wrapper
```

Follow-up after closure:
- **Runtime modes:** at the next release, `hull-ref-19`, with the modes of the
  record below, on WSL and on the native Linux host (pending). Before the release, the four
  modes ran on the macOS Podman Machine with the results of the record above:
  `--qualification` and `--wrapper` passed, while `--setup` and
  `--setup-runtime` failed only on the harness defects listed there.
- **macOS upgrade:** after setup stops on the old-format store and the machine
  is recreated, the restore reports `al2023-systemd`, `docgen` and
  `powershell`, their kits rebuild the images in the new machine, and `add`
  installs the recipes they write. Passed on 2026-12-17 with `main` `701f05d`:
  see "macOS upgrade with hull-core as the canary" above.

## Session engine on kernel overlay (`use-native-overlay-in-session-engine`, 2026-12-16)

The session engine and the toolchain store helper run nested containers and
image builds on the kernel's overlay file system instead of fuse-overlayfs:

- `launcher/engine/storage.conf` sets `mount_program = ""` and
  `mountopt = "nodev"`;
- `container_options()` and the store helper drop `/dev/fuse`;
- the qualification probe root belongs to the engine user;
- qualification expects `fuse=absent`.

An image store that an earlier release wrote for fuse-overlayfs, marked `true`
in `.images/storage/overlay/.has-mount-program`, is never used:

- setup deletes it when no toolchain lists an image, and otherwise stops with
  the platform's rebuild steps;
- `--hull-toolchain add`, `restore` and `verify` refuse it for image
  toolchains;
- `launch-env` gives the session no engine and a warning.

The shared modules and the engine recipe change, so the next reference
release carries the change to the wrappers.

The two spikes in the change's design measured the engine on the macOS Podman
Machine (kernel 7.2, Podman 6.2.1) with the session budgets: two parallel
`al2023-systemd` targets ran in 3.0 s instead of 8.3 s, and the rebuilt engine
passed both nested qualification probes. The design records their commands
and results.

Commits on the branch `use-native-overlay-in-session-engine`:
- `fee042c`: the planning artifacts;
- `1c88f4e`: the implementation, tests and documents;
- `73866a8`: requirement texts shortened for `openspec validate --strict`.

Checks ran on Linux `aarch64`, with host Python 3.11.2 and a `noexec` `/tmp`,
in a session whose engine has only the library images (`powershell`,
`docgen`, `al2023-systemd`, `rockylinux`) and no registry access. Unit runs
had `/usr/local/bin` removed from `PATH` and a new `0700` `HULL_TEST_TMPDIR`
under `.scratch/use-native-overlay-in-session-engine/`, removed afterwards.

Haiku sub-agents ran four jobs in parallel, each from a prepared script with
its own log, and each report was checked against its log:
- the unit suite on the branch;
- the same suite on a worktree of `main`;
- the static checks with the Python 3.9 compile;
- the runtime mode probes.

The Python 3.9 compile and the mode probes shared the session engine.

- **New tests first.** Each new or changed test failed before its code
  change:
  - **`test_engine`:** the options without `/dev/fuse`, the kernel overlay
    drop-in, and the probe root `chown`;
  - **`test_toolchains`:**
    - the helper without devices;
    - `store_format_old()` for missing, `true`, `false`, other content,
      oversize, symlink, directory and unreadable markers;
    - the `add`, `restore`, `verify` and `remove` cases;
    - `launch_env()` and the `launch-env` command;
    - `old_store_check()` and `delete_old_store()`;
  - **`test_qualification`:** the `fuse=absent` state, plus `fuse=present` as
    a hardening failure;
  - **`test_setup`:** `setup.main()` stops before any preparation when image
    toolchains use an old-format store. It lists and deletes an empty one
    after consent and before the artifacts, and leaves a kernel-format store
    alone. This test also failed against the unchanged `setup/setup.py`.
- **Unit suite.** `python3 -B tools/parallel_tests.py` with the 23 selected
  modules:
  - on `1c88f4e`: 823 tests, 21 failures, 24 errors and 111 skipped;
  - on `main` (`d6652c5`): 812 tests, with the same 21 failures and 24
    errors, by name and count, and 113 skipped.

  The two extra skips on `main` are the sibling-wrapper checks of
  `test_render_docs` and `test_alignment`, because the worktree has no
  wrappers beside it. Both ran and passed on the branch. The shared failures
  have the session causes of the earlier records:
  - denied `AF_UNIX` sockets (`test_qualification`'s Unix fixtures);
  - `amd64` fixtures and restricted-platform rules on an `aarch64`
    TCP-connected engine;
  - SELinux labels refused on the workspace mount;
  - undelegated controllers for the process rlimit cases;
  - the `noexec` session storage.
- **Static checks.** These all exited 0:
  - `git diff --check main HEAD`;
  - `render_docs.py --check`;
  - `legacy-names.py`;
  - `openspec validate --specs` (39 passed);
  - `bash -n tests/run-runtime.sh`.

  `openspec validate use-native-overlay-in-session-engine --strict` first
  failed on five requirement texts over 500 characters. After `73866a8` it
  reports the change valid.
- **Python 3.9.25** compiled the eight changed Python files in the local
  Rocky Linux image (`b8e4494df188`), with `--network=none` and a read-only
  checkout.
- **Unavailable in the session:**
  - **Runtime modes:** `--setup`, `--setup-runtime`, `--qualification`,
    `--wrapper`, `-k SessionEngineTests` and
    `--network -k test_offline_session_engine_has_no_external_path` each
    exited 125. `localhost/hull-core:latest` is absent from the session
    engine, and its registry name does not resolve.
  - **Engine image:** `podman build --pull=never launcher/engine` exited 125,
    because the pinned `quay.io/podman/stable` base is not local and
    `quay.io` does not resolve. No image built from this branch has run here.
    The spikes ran the same storage drop-in and probe-root ownership on the
    macOS machine.
  - **Real upgrades:** the macOS upgrade end to end, with the setup stop,
    machine removal and restore, a Windows WSL machine, and a native Linux
    host are host operations that the session cannot reach.

The selector (`python3 -I tools/select-tests.py main HEAD` on `1c88f4e`, map
SHA-256 `0b396a568f311178a932e50a7136dc31ba3e71730b98e8c822292a438e3e7bb4`)
printed these checks:

```text
image	runtime	localhost/hull-core:latest
image	toolchain	localhost/hull-core-guard-toolchain:development
prepare	engine	podman build --pull=never --tag localhost/hull-core-engine:latest launcher/engine
unit	unit	python3 -B tools/parallel_tests.py test_acl test_alignment test_cache test_engine test_guard test_image_pins test_launcher test_macos_launcher test_mirror_profiles test_netlog test_network_runtime test_platform test_propagate test_qualification test_release_packaging test_render_docs test_session test_setup test_setup_runtime test_setup_wrapper test_toolchains test_verify_published_release test_wrapper
manual	py39	compile with Python 3.9 (Rocky 9 image): network/qualify.py setup/engine.py setup/setup.py setup/toolchains.py tests/test_engine.py tests/test_qualification.py tests/test_setup.py tests/test_toolchains.py
check	diff	git diff --check
check	render	python3 -I tools/render_docs.py --check
check	legacy	python3 -I tools/legacy-names.py
check	openspec-change-use-native-overlay-in-session-engine	openspec validate use-native-overlay-in-session-engine --strict
mode	setup	bash tests/run-runtime.sh --setup
mode	setup-runtime	bash tests/run-runtime.sh --setup-runtime
mode	qualification	bash tests/run-runtime.sh --qualification
mode	wrapper	bash tests/run-runtime.sh --wrapper
mode	runtime-engine	bash tests/run-runtime.sh -k SessionEngineTests
mode	network-engine	bash tests/run-runtime.sh --network -k test_offline_session_engine_has_no_external_path
```

Follow-up after closure:
- **Runtime modes:** at the next release, `hull-ref-19`, run them with an
  engine image built from the tag, on WSL and on the native Linux host
  (`bash tools/release-run.sh hull-ref-19`). They cover the qualification
  probes on the new probe root and a systemd target on kernel overlay
  (pending). Before the release, on the macOS Podman Machine (see "Runtime
  modes on the macOS Podman Machine" above), both checks passed:
  - `--qualification`;
  - `SessionEngineTests` with `al2023-systemd` as the systemd target, after the
    `amd64` samples were replaced with `arm64` images.
- **macOS upgrade:** setup stops on the old-format store, and the operator
  removes the machine, reruns setup and restores the toolchains. Passed on
  2026-12-17 with `main` `701f05d`: see "macOS upgrade with hull-core as the
  canary" above. There, the parallel `al2023-systemd` benchmark ran 3.1 to 4.3
  times faster on the new engine. An earlier-release wrapper read the new
  store and left its marker `false`.
- **Windows WSL machine:** the same upgrade path, and a session engine on the
  WSL kernel (pending).

## Kit caches on the session storage classes (`move-kit-caches-to-hull-cache`, 2026-12-16)

The five language kits now keep their caches on the storage classes of
`hull-ref-18`, not on the 128 MiB `noexec` `/tmp`:

| Kit | Recipe variables |
|---|---|
| go | `GOPATH=/hull-cache/go`, `GOCACHE=/hull-scratch/go-build`, `GOTMPDIR=/hull-scratch` |
| jvm | `maven3.9`: `MAVEN_OPTS=-Dmaven.repo.local=/hull-cache/maven/repository -Djava.io.tmpdir=/hull-scratch`; `java21` unchanged |
| node | `npm_config_cache=/hull-cache/npm` |
| python | `PIP_CACHE_DIR=/hull-cache/pip` |
| rust | `CARGO_HOME=/hull-cache/cargo` |

Each kit's smoke tests now stop first, naming `HULL_CACHE_DIR`,
`HULL_SCRATCH_DIR` and the README prerequisites, in a session of an older
Hull. The README prerequisites state that requirement and how to check it in a
session, and name no `hull-ref-N` tag. The kits' specs and the `[Unreleased]`
changelog sections follow. The node, rust and rocky9-systemd specs lose the
`hull-ref-1+` / `hull-ref-1+` pairs that the rename left. hull-core gains the
capability `toolchain-kit-storage` only. Its shared code, rendered documents
and parity table do not change, so there is no tag and no propagation.

Kit commits, each on the branch `move-kit-caches-to-hull-cache` of its
checkout:

| Kit | `main` | Commit |
|---|---|---|
| go | `40f7959` | `8dcb7bc` |
| jvm | `d2aff80` | `8de6d19` |
| node | `0f8f759` | `8fa2246` |
| python | `6976def` | `02ad764` |
| rust | `94ac99c` | `094b960` |
| rocky9-systemd | `a9c7913` | `d99e7a9` |

All checks ran on 2026-12-16 in a `hull-core` session at `hull-ref-18`, on
Linux `aarch64` with host Python 3.11.2. In that session, `/tmp` was a 128 MiB
`noexec` `tmpfs`, `/hull-cache` and `/hull-scratch` were on the guest disk,
and the v1.0.0 kits were installed in `/toolchains`.

Scripts, logs and unit test temporary directories were under
`.scratch/move-kit-caches/` in the workspace root, and were removed
afterwards. Each unit run set the kit's `<KIT>_TOOLCHAIN_TEST_TMPDIR` (and, for
rocky9-systemd, `HULL_TEST_TMPDIR`) to a new `0700` directory there. Haiku
sub-agents ran every unit and smoke run in parallel, each from a prepared
script with its own log. Each report was checked against its log. None of
these runs used the session container engine.

**Spikes** (design S1 to S4):

- S1: with `GOCACHE` on `/tmp` or `/hull-cache`, the second `go run .` failed
  with `fork/exec <GOCACHE>/...: permission denied`, because Go 1.24 and later
  executes the cached binary. On `/hull-scratch`, both runs and `go test`
  passed. The build cache was 33 MiB after two runs, and 63 MiB after
  `go test`.
- S2: `go version`, `mvn -v` and `cargo --version` exit `0` with every cache
  and temporary path missing, so the recipe check commands need neither
  mount.
- S3: with `java.io.tmpdir` on the `noexec` `/tmp`, jansi failed to load its
  native library (`UnsatisfiedLinkError`). With
  `-Djava.io.tmpdir=/hull-scratch`, it loaded.
- S4: `setup/toolchains.py check` refuses any recipe that a session could
  write. Importing `toolchains.validate_recipe` works, and the scratch
  `validate-recipes.sh` uses it.

**Red and green.** The `x.1` tasks first changed `tests/test_build_sh.py`
and then the recipes. For this record, the red half was reproduced on a
disposable clone of each committed branch, with `recipes/` restored from
`main`. The clones skip `test_sibling_reference_tag`, which needs a sibling
hull-core checkout. Each run failed on recipe values only:

| Kit | Red: branch tests, `main` recipes | Failing tests | Green: branch |
|---|---|---|---|
| go | `FAILED (failures=5, skipped=1)` of 29 | the storage test for `GOCACHE` and `GOPATH` in both recipes; the x86_64 pinned-recipe test | 29 OK |
| jvm | `FAILED (failures=3, skipped=1)` of 28 | the storage test for `MAVEN_OPTS` in both `maven3.9` recipes; the pinned-recipe test | 28 OK |
| node | `FAILED (failures=4, skipped=1)` of 28 | the storage test for `npm_config_cache` and the pinned-recipe test, for both recipes | 28 OK |
| python | `FAILED (failures=3, skipped=1)` of 29 | the storage test for `PIP_CACHE_DIR` in both recipes; the pinned-recipe test | 29 OK |
| rust | `FAILED (failures=4, skipped=1)` of 28 | the storage test for `CARGO_HOME` in both recipes; both pinned-recipe tests | 28 OK |

**Kit checks** (tasks `x.2` and 8.1). `kit-check.sh <kit>` ran twice for each
language kit: once on the uncommitted branch, and once more, in 8.1, on the
commits above. Both runs passed every step:

- the unit tests;
- `bash -n` on every `tests/smoke-*.sh`;
- `validate-recipes.sh` on both recipes of each toolchain: `validate_recipe`
  accepts them, and no `env` value names `/tmp`, `/var/tmp` or `/hull-home`,
  or sets `TMPDIR`;
- the offline smoke test, with `HULL_TOOLCHAINS_MOUNT` pointing at a scratch
  library of `env.sh` files generated from the new recipes by `env_script`.
  The tested versions were go1.27.5, java21 21.0.13.1 with maven3.9 3.9.16,
  node24 24.24.0, python3.13 3.13.18+20261210, and rust 1.100.1. The go smoke
  test ran `go run .` twice. The rust smoke test created `/hull-cache/cargo`
  without operator action. The jvm smoke test found no native-library
  failure in `mvn -v`;
- the same smoke test under `env -u HULL_CACHE_DIR`, which exited `1` with
  the guard's message.

In each of the six kits, the 8.1 run also passed:

- `git diff --check main`;
- `python3 -I tools/legacy-names.py <kit>` from hull-core;
- the search for the old cache paths, which found nothing. Task 8.1 now names
  the pattern
  `/tmp/(go|go-build|m2|npm-cache|pip-cache|cargo)([^A-Za-z0-9_-]|$)`. The
  original pattern `/tmp/(go|m2|npm-cache|pip-cache|cargo)` also matched the
  go test path `/tmp/go-toolchain-untrusted-test`, a recipe directory
  argument. A positive control matched all five old values.

**rocky9-systemd.** The commit changes only the spec. `grep -c 'hull-ref-1+'`
prints `1`: the single mention in the first scenario. On the branch and on a
clean clone of `main` (`a9c7913`), the unit tests give the same
`FAILED (failures=2)` of 31 on this host. The two failures are:

- `test_smoke_dnf_mirror_passes_default_and_custom_package_and_cleans_up`,
  which expects the x86_64 image digest while the script picks the aarch64 one;
- `SandboxCrossValidationTests.test_installed_files_pass_sandbox_container_validation`,
  which compares with the x86_64 digest and runs only with a sibling hull-core
  checkout.

Both are failures of this session's host, recorded before at the `kit-ref-1`
adoption. The x86_64 GitHub runner is the reference for them. The other 29
tests pass.

**hull-core.** `python3 -I tools/select-tests.py main` printed, for the six
changed paths (the map ignores `docs/validation.md`):

```
6 changed paths since main (working tree), tier default
Checks:
  git diff --check
  python3 -I tools/legacy-names.py
  openspec validate move-kit-caches-to-hull-cache --strict
map sha256 0b396a568f311178a932e50a7136dc31ba3e71730b98e8c822292a438e3e7bb4
```

All three passed, as did `git diff --check main`.

**Unavailable in the session:**

- ShellCheck: the pinned image is not in the session engine's store, the
  session is offline, and no local image ships `shellcheck`. Kit CI runs it on
  the changed smoke scripts.
- PSScriptAnalyzer: no `.ps1` file changed. Kit CI runs it.
- Mirror smoke tests: they need a mirror-mode session.
- `--hull-toolchain add` with the new recipes: it runs on the host.

**Follow-up after closure:**

- Push and hosted CI of hull-core and the six kits, including ShellCheck on
  the changed smoke scripts and PSScriptAnalyzer in kit CI: passed. The
  operator pushed the seven `main` branches (hull-core `e55435b`) and
  confirmed every hosted CI green on 2026-12-16.
- On a host whose Hull wrapper is at `hull-ref-18` or later, on x86_64 and
  aarch64 (pending):
  - register the new recipes with `--hull-toolchain add`;
  - run each kit's offline smoke test and, in a mirror-mode session, its
    mirror smoke test;
  - record the results for the kits' `release-smoke.json`.
- At the next Hull product release, its changelog tells operators to update
  the five language kits. The kits then release v1.1.0, naming that Hull
  release as the minimum in the README and changelog (pending).

## Release runner (`add-release-runner`, 2026-12-16)

The new reference tool `tools/release-run.sh` runs a release's host
verification in one step, on WSL or on the native Linux host. It refuses,
with exit status 2 and before it writes anything, unless the clean checkout's
`HEAD` is the commit of the annotated tag `hull-ref-N`. It then:

- records the environment;
- builds the runtime, guard toolchain and engine images from the tag;
- runs every unit, lint, check and mode entry of the full tier, each with its
  own log;
- lists the manual steps and the workspace checks as not run;
- packs one new archive per run.

Supporting changes:

- `tools/select-tests.py --checklist` prints the selection as `kind`, `name`
  and `command` lines for the runner.
- The map's optional `workspace_checks` gives `guidelines` the kind
  `workspace`, because it needs every sibling checkout.
- The code shared with `tools/adoption-run.sh` moved to `tools/run-common.sh`.
  Its skip parser also reads the parallel runner's `skip '<reason>'` lines.
- `docs/propagation.md` "Releases" names the runner line for each host.

The tools and tests are reference-only, so the change needs no tag and no
adoption.

Two details changed in the planning artifacts during the apply:

- **Name uniqueness.** The checklist's names are unique among the `image` and
  `prepare` entries, which name the builds, and among the other entries,
  which `--only` takes. The image `runtime` and the default mode `runtime`
  share a name, as they do in `tools/propagate.py --checklist`.
- **Fixture files.** The runner's test fixture holds the build inputs and a
  stub `tools/shellcheck.sh` instead of `network/agent_profile.py`, which the
  runner does not read.

Checks ran on Linux `aarch64` with host Python 3.11.2 and a `noexec` `/tmp`.
Unit runs had `/usr/local/bin` removed from `PATH` and a new `0700`
`HULL_TEST_TMPDIR` under `.scratch/add-release-runner/` in the workspace root,
removed afterwards. Haiku sub-agents ran the final unit run, the container
checks and the static checks in parallel, each from a prepared script with
its own log, and each report was checked against its log. The container
checks (ShellCheck and the Python 3.9 compile) were the only ones on the
session engine.

- **Selector checklist** (`8d805cc`). Before the edit, the new `test_areas`
  cases failed (`FAILED (failures=5, errors=2, skipped=1)`, counting
  subtests). They covered:
  - the full tier's three fields, names, unit entry and modes;
  - a `-k` selection's map name;
  - `py39` as `manual`;
  - `guidelines` as `workspace` while the grouped output keeps it under
    "Checks";
  - the refusal of an unknown or malformed `workspace_checks`;
  - an `openspec-change-<name>` check;
  - the refusal of `--checklist` with `--json`.

  After the edit, `test_areas test_propagate` passed 78 tests, with 1 skip
  for the missing `hull-ref-52` and `hull-ref-53` tags, as before.
  `--full --checklist` printed the same 26 commands, in the same order, as
  `--full`.
- **Common runner file** (`0cba6ee`). `test_adoption_run` passed 8 of 8
  tests before the refactor, on `8d805cc`, and 8 of 8 after it.
  `tests/test_adoption_run.py` is unchanged from `main`. The common skip
  parser read a unittest skip, a parallel-runner skip, and a parallel-runner
  skip whose reason `repr` quotes with double quotes.
- **Release runner** (`88ac197`). Before the runner existed, all 9 tests of
  `tests/test_release_run.py` failed (`FAILED (failures=14)`, counting
  subtests). After it was added, `test_release_run test_adoption_run` passed
  17 tests. On the session checkout:
  - `bash tools/release-run.sh` printed the usage and exited 2;
  - `bash tools/release-run.sh hull-ref-18` exited 2 naming `HEAD`
    `0cba6ee41eaa9dd0d96e63a565c9dde2798a400b` and the tag's commit
    `93259e4095c57536d51be6c6b385d43907f9dd48`. It created nothing in the
    home directory.
- **Selection** (`50ca792`). The branch range prints `test_adoption_run`,
  `test_areas`, `test_release_run`, `test_parity` and `test_propagate`.
  `test_areas` passed 32 tests, with the same 1 skip.
- **Procedure** (`538a105`). Each `release-run.sh` line in the new text
  matches the runner's usage line. `render_docs.py --check` and
  `legacy-names.py` exited 0.
- **Unit tests.** `python3 -B tools/parallel_tests.py test_adoption_run
  test_areas test_parity test_propagate test_release_run` on `538a105`: 105
  tests passed, 1 skipped (the same tags).
- **Python 3.9.25** compiled the four changed Python files in the local Rocky
  Linux 9 image, with `--network=none` and a read-only checkout.
- **Static checks.** These all exited 0:
  - `git diff --check main HEAD`;
  - `render_docs.py --check`;
  - `legacy-names.py`;
  - `openspec validate add-release-runner --strict`;
  - `openspec validate --specs` (37 passed).
- **Unavailable in the session:**
  - ShellCheck (`bash tools/shellcheck.sh .`, exit 125): the pinned
    `koalaman/shellcheck` image is not local, and the registry name does not
    resolve. `bash -n` passed on the three shell files. The hosted CI runs
    ShellCheck on every tracked `*.sh` file after the push.
  - The runner on a real host, where it builds real images. WSL and the native
    Linux host are not reachable from the session. The stubbed tests cover the
    control flow.

The selector (`python3 -I tools/select-tests.py main HEAD` on `538a105`, map
SHA-256 `0b396a568f311178a932e50a7136dc31ba3e71730b98e8c822292a438e3e7bb4`)
printed these checks:

```text
Unit tests: python3 -B tools/parallel_tests.py test_adoption_run test_areas test_parity test_propagate test_release_run
Lint: bash tools/shellcheck.sh .
      compile with Python 3.9 (Rocky 9 image): tests/test_areas.py tests/test_release_run.py tools/areas.py tools/select-tests.py
Checks: git diff --check
        python3 -I tools/render_docs.py --check
        python3 -I tools/legacy-names.py
```

Follow-up after closure:
- Push `hull-core`, and check that its hosted CI is green, ShellCheck included.
  Passed: `main` `faf9d5e`, which contains this change, was pushed with green
  hosted CI (reported by the operator on 2026-12-17).
- At the next release, `hull-ref-19`, run `bash tools/release-run.sh
  hull-ref-19` on WSL and on the native Linux host, and record both archives
  in the release section (pending).

## Family alignment tool (`add-family-parity-tool`, 2026-12-16)

The new reference tool `tools/parity.py` keeps three texts aligned across the
checkouts beside `hull-core`:

- the parity table of `docs/network-contract.md`, in the seven Hull
  repositories;
- the "Family workspace" block of `AGENTS.md`, in those seven, the ten kits
  and the workspace root;
- the "Change workflow and validation environments" section, in the seven.

`check` reports each copy that differs, and every `CLAUDE.md` that holds more
than `@AGENTS.md`. `sync` writes each source into the differing copies, in the
working tree only. Each parity row comes from its owner, or every row from
one repository with `sync --from`. A change to `AGENTS.md` or `CLAUDE.md` now
selects `python3 -I tools/parity.py check block section`. `docs/propagation.md`
step 4 uses `sync` and `check table` instead of copying rows by hand. The tool
and its test are reference-only, so the change needs no tag and no adoption.
The block's text is unchanged, so no sibling repository changed.

Checks ran on Linux `aarch64` with host Python 3.11.2 and a `noexec` `/tmp`.
Unit runs had `/usr/local/bin` removed from `PATH` and a new `0700`
`HULL_TEST_TMPDIR` under `.scratch/add-family-parity-tool/` in the workspace
root, removed afterwards. Haiku sub-agents ran the final unit run, the Python
3.9 compile and the static checks in parallel, each from a prepared script
with its own log, and each report was checked against its log. The compile
was the only check on the session engine.

- **Tests first.** `tests/test_parity.py` builds a disposable workspace with
  the seven Hull checkouts, the ten kits and the root files. Before the tool
  existed, all 10 of its tests failed (`FAILED (failures=17, errors=1)`,
  counting subtests). With `tools/parity.py` (`b08d17e`), all 10 passed, and
  `test_parity test_propagate` passed 56 tests.
- **Real workspace.** `python3 -I tools/parity.py check` printed
  `table: aligned`, `block: aligned`, `section: aligned` and
  `claude: aligned`, and exited 0. `sync` printed `nothing to write` and
  exited 0. `git status --porcelain` was the same before and after in all 17
  repositories, and the root `AGENTS.md` and `CLAUDE.md` were unchanged.
- **Selection** (`285dae0`). With a scratch edit of `AGENTS.md`, later
  reverted, the selector printed
  `python3 -I tools/parity.py check block section` beside the render and
  legacy checks. The branch range prints `test_parity`. No tier prints a
  table check. `test_areas` passed 27 tests, with 1 skip for the missing
  `hull-ref-52` and `hull-ref-53` tags, as before.
- **Procedure** (`1f3c04c`). Each command in the new text ran as written on
  the workspace and exited 0, the tables being aligned:
  - `check`;
  - `check block section`;
  - `check table`;
  - `sync`;
  - `sync --from hull-core`.

  The unversioned root `AGENTS.md` now names `sync` for changes to the block.
  After that edit, `check block` printed `block: aligned`.
- **Unit tests.** `python3 -B tools/parallel_tests.py test_areas test_parity
  test_propagate` on `1f3c04c`: 83 tests passed, 1 skipped (the same tags).
- **Python 3.9.25** compiled `tests/test_parity.py` and `tools/parity.py` in
  the local `docker.io/rockylinux/rockylinux` image, with `--network=none` and
  a read-only checkout.
- **Static checks.** These all exited 0:
  - `git diff --check main HEAD`;
  - `render_docs.py --check`;
  - `legacy-names.py`;
  - `openspec validate add-family-parity-tool --strict`;
  - `parity.py check`.
- **Unavailable in the session:** the hosted CI, which runs after the push.

The selector (`python3 -I tools/select-tests.py main HEAD` on `1f3c04c`, map
SHA-256 `c92df6e17a27b601cd227c5fc81409552d4b62c964c158f98541b931a35e23e2`)
printed these checks:

```text
Unit tests: python3 -B tools/parallel_tests.py test_areas test_parity test_propagate
Lint: compile with Python 3.9 (Rocky 9 image): tests/test_parity.py tools/parity.py
Checks: git diff --check
        python3 -I tools/render_docs.py --check
        python3 -I tools/legacy-names.py
```

Follow-up after closure:
- Push `hull-core`, and check that its hosted CI is green. Passed: `main`
  `faf9d5e`, which contains this change, was pushed with green hosted CI
  (reported by the operator on 2026-12-17).

## Workspace history and family workspace block (`version-workspace-openspec-history`, 2026-12-16)

The eleven OpenSpec changes archived in the unversioned workspace root's
`openspec/` (2026-12-06 to 2026-12-11) now live, unchanged, in
`openspec/workspace-history/changes/`, with a README for the directory.
`tools/legacy-names.py` skips that directory as history. The root `openspec/`
keeps only `config.yaml` and a README that points there. Every repository of
the family, and the workspace root, now carry the same "Family workspace"
block in `AGENTS.md`, between `<!-- family-workspace:start -->` and
`<!-- family-workspace:end -->`. The ten kits gain `AGENTS.md` and a
`CLAUDE.md` that imports it. `hull-opal` now has the shared "Change workflow
and validation environments" section. The legacy-name tool and both tests are
reference-only, so the change needs no tag and no adoption.

Checks ran on Linux `aarch64` with host Python 3.11.2 and a `noexec` `/tmp`.
Unit runs had `/usr/local/bin` removed from `PATH` and a new `0700`
`HULL_TEST_TMPDIR` under `.scratch/version-workspace-openspec-history/` in the
workspace root, removed afterwards. Haiku sub-agents ran every unit run and
every selected check from a prepared script with its own log, and each report
was checked against its log. The unit tests, the Python 3.9 compile and the
static checks ran in parallel. The compile was the only check on the session
engine.

- **History move.** `diff -r` between the root archive and the new
  `changes/` reported only the root `.gitkeep`. The new directory holds 60
  files plus the README. `openspec list` showed no new change, and
  `openspec validate --specs` passed 35 of 35. After commit `7e4f437`, a
  `git worktree` of that commit compared byte for byte with the root archive,
  again apart from the `.gitkeep`. Only then were the root `openspec/changes/`
  removed and the root README rewritten. The worktree was removed.
- **Legacy-name check, before and after the fix.** With the history staged
  and the tool unchanged, `python3 -I tools/legacy-names.py` exited 1 with 140
  lines under `openspec/workspace-history/`: 138 in the four
  `2026-12-06-rename-to-hull` files and 2 in
  `2026-12-09-release-and-align-hull-wrappers`. In
  `python3 -B tools/parallel_tests.py test_legacy_names test_propagate`, 53
  tests passed and the extended `test_history_is_not_scanned` failed.
  `test_reference_changes_of_the_range`, a regression guard with a history
  file inside its tag range, already passed. After the fix, the tool exited 0
  and all 54 tests passed.
- **Block.** `hull-core` committed it as `bd28a07`. Each sibling has it on a
  branch `version-workspace-openspec-history`:

  | Repository | Commit | Repository | Commit |
  | --- | --- | --- | --- |
  | `hull-amber` | `7d8d108` | `go-toolchain` | `32bcc7f` |
  | `hull-cobalt` | `6ebabb3` | `jvm-toolchain` | `bd2ac55` |
  | `hull-jade` | `ef82b51` | `node-toolchain` | `3bb642f` |
  | `hull-opal` | `01ded73` | `openspec-toolchain` | `1c74fec` |
  | `hull-quartz` | `1ae3923` | `powershell-toolchain` | `19046d6` |
  | `hull-slate` | `1b67345` | `python-toolchain` | `4fede74` |
  | `al2023-systemd-toolchain` | `8f2e25c` | `rocky9-systemd-toolchain` | `e5e4e92` |
  | `docgen-toolchain` | `46113cb` | `rust-toolchain` | `e9d2761` |

  A check script read all 17 repositories and the unversioned root
  `AGENTS.md`:
  - the block bodies have one SHA-256,
    `22b0b04acae7f1dd62e109ff9f87c2234bada710f824c0b5423e269810f57da0`;
  - the seven "Change workflow and validation environments" bodies have one
    SHA-256, `bf00e6ec44e71c5cc06fdfde8e23aaeff438566732ac51ef32b07e0e498d3300`;
  - every `CLAUDE.md` is `@AGENTS.md`;
  - the wrapper branches change only `AGENTS.md`, and the kit branches only
    `AGENTS.md` and `CLAUDE.md`;
  - no tracked file has a CRLF line ending;
  - `git diff --check main` and `tools/legacy-names.py` passed in each
    repository.

  The only lines removed are the ones the design names:
  - `hull-cobalt`'s `# Language conventions` section;
  - `hull-quartz`'s sentence "Communicate with the user in the language and
    style the user asks for.";
  - `hull-opal`'s short `## Change workflow` section.
- **Unit tests.** `python3 -B tools/parallel_tests.py test_adoption_run
  test_legacy_names test_propagate` on `bd28a07`: 62 tests passed.
- **Python 3.9.25** compiled `tests/test_legacy_names.py`,
  `tests/test_propagate.py` and `tools/legacy-names.py` in the local
  `docker.io/rockylinux/rockylinux` image, with `--network=none` and a
  read-only checkout.
- **Static checks.** `git diff --check`, `render_docs.py --check` and
  `legacy-names.py` exited 0. The family check above passed again on the final
  state, and `openspec validate version-workspace-openspec-history --strict`
  passed.
- **Unavailable in the session:** the hosted CI of the 17 repositories, which
  runs after the push.

The selector (`python3 -I tools/select-tests.py main HEAD` on `bd28a07`, map
SHA-256 `df93ba54c90bc8562e50f4a050d9ea60c9992c1de0c859f469f8743b954051a3`)
printed these checks:

```text
Unit tests: python3 -B tools/parallel_tests.py test_adoption_run test_legacy_names test_propagate
Lint: compile with Python 3.9 (Rocky 9 image): tests/test_legacy_names.py tests/test_propagate.py tools/legacy-names.py
Checks: git diff --check
        python3 -I tools/render_docs.py --check
        python3 -I tools/legacy-names.py
```

Follow-up after closure:
- Push `hull-core`, the six wrappers and the ten kits, and check that their
  hosted CI is green (pending).

## PowerShell tool test storage (`powershell-test-tmpdir`, 2026-12-16)

`tests/test_powershell_tool.py` wrote its stub `podman` and `curl` into
`tempfile.TemporaryDirectory()` and ignored `HULL_TEST_TMPDIR`. In a session
whose `/tmp` is `noexec`, `tools/powershell.sh` could not run the stubs, and
four tests failed for the session's reasons. Both `setUp` methods now create
their temporary directory under `HULL_TEST_TMPDIR` when it is set, and under
the default temporary directory otherwise. This resolves the observation on
`tests/test_powershell_tool.py` in the `hull-ref-16` record. The test is
reference-only, so the change needs no tag and no adoption. The
`unit-test-runner` spec gains the requirement that host unit test stubs run
from the test temporary directory.

Checks ran on Linux `aarch64` with host Python 3.11.2 and a `noexec` `/tmp`.
Unit runs had `/usr/local/bin` removed from `PATH` and a new `0700` test
directory on the workspace mount, removed afterwards. Haiku sub-agents ran
every check from a prepared script, and each report was checked against its
log. The unit tests, the Python 3.9 compile and the static check ran in
parallel. The compile was the only check on the session engine.

- **Reproduction before the fix.** On `8930f96`, with `HULL_TEST_TMPDIR` on
  the workspace mount, 12 tests ran in 46.3 s with 2 failures and 2 errors:
  - `test_explicit_override_missing_fails_closed` and
    `test_toolchain_index_discovery_present` raised `FileNotFoundError` on the
    stub's `calls.log` under `/tmp`, because the stub never ran;
  - `test_explicit_override_present` exited 1 with
    `HULL_POWERSHELL_IMAGE is not available locally in podman: localhost/custom-pwsh:1.0.0`;
  - `test_toolchain_index_missing_image_falls_back_and_fails_offline` exited
    0 instead of failing.

  The two toolchain index tests took about 46 s each. Bash skipped the stubs
  it could not execute and found the real `podman`, which ran the registered
  `localhost/powershell:1.0.0` image.
- **Same run with the fix.** All 12 tests passed in 1.2 s. With
  `HULL_TEST_TMPDIR` unset and `TMPDIR` on a new workspace directory, all 12
  passed in 1.18 s, so the default temporary directory still works. No
  `tempfile.TemporaryDirectory()` without `dir=` is left in the module.
- **Unit tests.** `python3 -B tools/parallel_tests.py test_powershell_tool` on
  `e1108de`: 12 tests passed in 1.14 s. A first run also passed (12 tests,
  runner exit 0), but the check script wrote its summary and the runner log to
  the same file, which overwrote the log's head. The run was repeated alone
  with its own log.
- **Python 3.9.25** compiled `tests/test_powershell_tool.py` in the local
  `docker.io/rockylinux/rockylinux` image, with `--network=none` and a
  read-only checkout.
- **Static checks.** `git diff --check` and `legacy-names.py` exited 0, and
  `openspec validate powershell-test-tmpdir --strict` passed.
- **Unavailable in the session:** the `verify` job, which runs after the push.

The selector (`python3 -I tools/select-tests.py main HEAD` on `e1108de`, map
SHA-256 `df93ba54c90bc8562e50f4a050d9ea60c9992c1de0c859f469f8743b954051a3`)
printed these checks:

```text
Unit tests: python3 -B tools/parallel_tests.py test_powershell_tool
Lint: compile with Python 3.9 (Rocky 9 image): tests/test_powershell_tool.py
Checks: git diff --check
```

Follow-up after closure:
- Push hull-core and check that its `verify` job is green, including the
  "Host unit tests" step. Passed: `main` `faf9d5e`, which contains this
  change, was pushed with green hosted CI (reported by the operator on
  2026-12-17).

## Parity history commits in propagation (`keep-parity-history-commits`, 2026-12-16)

`tools/propagate.py --apply` replaced the old tag's commit everywhere in a
wrapper's `docs/network-contract.md`. The hull-core row of the parity table
links its release records at each tag's commit, so every adoption moved the
link to the previous release's record to the new tag's commit. The
`hull-ref-18` adoptions did this in all six wrappers, and the parity
synchronization restored the links. Now the old commit moves only outside the
parity table and in the contract adoption cells of the target's row and of the
reference row, as the old tag already did. The dry run counts the kept commits
with the kept tags. The change touches only the reference-only
`tools/propagate.py` and `tests/test_propagate.py`, and `docs/propagation.md`,
so it needs no tag and no adoption.

Checks ran on Linux `aarch64` with host Python 3.11.2 and workspace-mounted
test storage. Haiku sub-agents ran the unit tests, the two Python 3.9 compiles
and the static checks from a prepared script, and each report was checked
against its log. The unit tests, the AL2023 compile and the static checks ran
in parallel, and the Rocky compile ran after them. The two compiles were the
only checks on the session engine.

- **Reproduction before the fix.** The clones of `hull-core`, `hull-jade` and
  `hull-amber` were disposable and sat side by side. The `hull-core` clone had
  the scratch tag `hull-ref-19` at its `main` (`29d0286`), and the command was
  `tools/propagate.py <target> hull-ref-18 hull-ref-19 --apply`. In both
  targets, the hull-core row's link to the `hull-ref-18` record moved from
  `blob/93259e4…` to `blob/29d0286…`. The dry runs printed
  `docs/network-contract.md (5, 12 kept)` for `hull-jade` and
  `docs/network-contract.md (3, 12 kept)` for `hull-amber`.
- **Same clones with the fix.** The scratch tag moved to the fix commit
  `e261f55`, and the dry runs printed `(4, 13 kept)` for `hull-jade` and
  `(2, 13 kept)` for `hull-amber`:
  - The four hull-core record links (`c16ab0d…`, `2beb1b8…`, `6d60f4a…` and
    `93259e4…`) are byte-identical.
  - In the table, only the "Contract adoption" cells of the target's row and
    of the reference row changed, to `hull-ref-19`.
  - Outside the table, only `hull-jade`'s reference line changed, to
    `` `hull-ref-19` (commit `e261f55…`) ``.

  The clones and the scratch tag were removed. The real checkouts stayed clean
  and have no `hull-ref-19` tag.
- **Unit tests.** `python3 -B tools/parallel_tests.py test_adoption_run test_propagate`: 54
  tests passed. Before the fix in `tools/propagate.py`, three of the 46
  `test_propagate` tests failed:
  - the new `test_contract_keeps_commit_pinned_parity_history`;
  - the updated `test_apply_copies_rewrites_and_keeps_history`;
  - the updated `test_dry_run_plans_without_writing`, whose dry run printed
    `(7, 5 kept)` instead of `(5, 7 kept)`.
- **Python 3.9.25** compiled `tests/test_propagate.py` and
  `tools/propagate.py` in the local `docker.io/rockylinux/rockylinux` image and
  in `localhost/al2023-systemd:1.0.0`. Both runs used `--network=none` and a
  read-only checkout.
- **Static checks.** `git diff --check`, `render_docs.py --check` and
  `legacy-names.py` exited 0, and
  `openspec validate keep-parity-history-commits --strict` passed.
- **Unavailable in the session:** the `verify` job, which runs after the push.

The selector (`python3 -I tools/select-tests.py main HEAD` on `e261f55`, map
SHA-256 `df93ba54c90bc8562e50f4a050d9ea60c9992c1de0c859f469f8743b954051a3`)
printed these checks:

```text
Unit tests: python3 -B tools/parallel_tests.py test_adoption_run test_propagate
Lint: compile with Python 3.9 (Rocky 9 image): tests/test_propagate.py tools/propagate.py
Checks: git diff --check
        python3 -I tools/render_docs.py --check
        python3 -I tools/legacy-names.py
```

Follow-up after closure:
- Push hull-core and check that its `verify` job is green. Passed: `main`
  `faf9d5e`, which contains this change, was pushed with green hosted CI
  (reported by the operator on 2026-12-17).
- At the next reference adoption, check that the dry run's kept count for
  `docs/network-contract.md` includes the hull-core row's record link to the
  previous release, and that the applied run leaves the links unchanged in all
  six wrappers. Passed at the `hull-ref-19` adoption (2026-12-17): each dry run
  kept 13 references, including the link to the `hull-ref-18` record, and the
  commit-pinned links were the same before and after the applied run in all six
  wrappers.

## Release `hull-ref-18` (2026-12-15)

**Candidate.** Branch `release-hull-ref-18` from `main`
`cc8302d90832f306294ecce0a8337dee142ca5f2`. The release covers `hull-ref-18`
since `hull-ref-17` (`6d60f4a`), with no intermediate tags. It contains:

- `storage-classes-foundation` (merge `0b0ef65`): four storage classes
  (persistent, guest cache, guest scratch and bounded memory), profile
  `cache_dirs` and `scratch_dirs`, and the read-only `<P>_AGENTS_DIR=1` opt-in;
- `trusted-mirror-cache` (merge `8f7489d`): the proxy-only mirror cache on
  native guest storage;
- `guest-storage-hygiene` (merge `79e93b4`): `--hull-cache list|prune`;
- the fixes `60331bc` (ShellCheck SC2088 in `tests/smoke-macos.sh`) and
  `cc8302d` (four-class assertions in `tests/test_launcher.py`);
- the pre-tag preparation on this branch: the migrated wrapper paths in
  `setup/family-paths.json`, ten `ADOPTION_PENDING` entries in
  `tests/test_alignment.py` gated on `hull-ref-17` (three for `hull-opal`,
  three for `hull-quartz`, four for `hull-slate`), the updated state-conflict
  and SELinux library cases in `tests/test_toolchains.py`, the storage
  migration notes in `tools/propagate.py` with `tests/test_propagate.py`, and
  the adoption steps in `docs/propagation.md`.

**Environment.** Linux `aarch64` session, Python 3.11.2, a private `0700`
`HULL_TEST_TMPDIR` on the workspace mount, `/usr/local/bin` removed from
`PATH` for unit runs, and a shared rootless TCP Podman service (client 4.3.1,
server 6.2.0). Python 3.12.3 ran in `localhost/docgen:1.0.0` and Python 3.9.25
in `localhost/al2023-systemd:1.0.0`, both with `--network=none`, the workspace
at its host path, a private `0700` `/hull-unit` on the container's root
filesystem and a portable copy of the session's Git 2.39.5.

**How the checks ran.** Haiku subagents ran a prepared script per group. The
full unit suite ran as two groups, `test_launcher` and the other modules, with
two workers each, on the candidate working tree and on a detached `hull-ref-17`
baseline worktree. The four host groups ran together, then the four Docgen
groups with the Python 3.9 and PowerShell groups, all on the same Podman
service. Static checks, OpenSpec validation, the packaging dry-run and the
serial runner-mode probes ran in the main session. Every reported result was
checked against its raw log. A first Docgen attempt put `HULL_TEST_TMPDIR`
below the container's sticky `/tmp`, which the protected-path checks refuse
(`Unsafe protected path: /tmp`). It was stopped, and the results below come
from the rerun on `/hull-unit`.

**Selector** (`python3 -I tools/select-tests.py --tag hull-ref-17`, 127 changed
paths since `hull-ref-17` in the working tree): the full unit suite, the ten
runner modes, the engine image build, ShellCheck, `bash tools/powershell.sh .`,
Python 3.9 compilation of 35 files, `git diff --check`, `render_docs.py
--check`, `legacy-names.py`, `package_release.py --report-smoke`, actionlint,
strict validation of the change and of 12 capabilities, and the manual macOS
and Windows PowerShell 5.1 steps. Seven fixture files select everything.
`map sha256 df93ba54c90bc8562e50f4a050d9ea60c9992c1de0c859f469f8743b954051a3`.

| Check | Result |
| --- | --- |
| Full unit suite, host Python 3.11.2 | Candidate: 40 modules, 1101 tests, 23 failures, 26 errors, 146 skipped (35 failing test IDs). `hull-ref-17` baseline: 39 modules, 1065 tests, 48 failures, 26 errors, 143 skipped (50 failing IDs). 33 IDs fail on both, all for session reasons: `AF_UNIX` binds are denied, the TCP-connected engine fails the restricted-platform rules, the workspace mount refuses SELinux labels, pinned images are absent, `/tmp` is `noexec`, and cgroup controllers are not delegated. Two IDs fail only on the candidate, and both are new since `hull-ref-17`. `test_sensitive_workspaces_refused_before_engine` gets the warning `/hull-scratch inherited noexec`, because the test guest storage lies on the session's `noexec` `/tmp`. `test_trusted_mirror_cache_wiring_readonly_selinux_and_agent_isolation` gets the same warning and a denied `AF_UNIX` bind. Both pass in Docgen. 17 baseline failures pass on the candidate. |
| Full unit suite, Docgen Python 3.12.3 | Candidate: 1101 tests, 26 failures, 7 errors, 94 skipped (19 failing IDs). Baseline: 1065 tests, 54 failures, 7 errors, 92 skipped (38 failing IDs). Every candidate failure also fails on the baseline. The container runs as root. Setup refuses a root caller (the `test_setup_wrapper` cases and one `test_setup` diagnosis), the macOS guest refuses a root guest user, and `test_inaccessible_state_and_ignored_permissions` can still read `0000` directories. The session cases fail the restricted-platform rules on the TCP-connected engine, and two setup cases lack verified aarch64 variants of pinned images. 19 baseline failures pass on the candidate. |
| Python 3.9.25 (AL2023) | All 35 selected files compiled from a read-only checkout. `test_alignment`, `test_toolchains`, `test_propagate`, `test_cache`, `test_areas` and `test_render_docs`: 209 tests OK, 5 skipped. |
| Family table | `test_alignment` passed with the six siblings beside the checkout, all pinned to `hull-ref-17`, on both Python versions; the ten gated entries cover the pending migrations. |
| PowerShell (`bash tools/powershell.sh .`, `localhost/powershell:1.0.0`) | PSScriptAnalyzer reported nothing, and the 78 shim cases passed (exit 0). |
| Static checks | `git diff --check`, `render_docs.py --check` and `legacy-names.py` exited 0. `bash -n` passed on the five shell scripts changed since `hull-ref-17`. `package_release.py --report-smoke` exited 0 and noted the missing `release-smoke.json`, because this is no product release. |
| Strict OpenSpec (CLI 2.3.0) | `release-hull-ref-18` is valid. `guest-cache-management`, `shared-launcher`, `storage-classes`, `toolchain-state`, `wrapper-help` and `reference-release-adoption` are valid. `container-isolation` (1), `container-setup` (4: requirements 1, 4, 7 and 34), `dependency-mirror` (1), `macos-launcher` (1), `network-egress` (5), `persistent-state` (2) and `windows-launcher` (3) exit 1 with 17 requirement-length warnings only. These are main specs that this change does not touch. |
| Core packaging dry-run | `SOURCE_DATE_EPOCH` from `cc8302d`, the candidate working tree, `--source-repository yarilc/hull-core` and `--source-revision cc8302d90832f306294ecce0a8337dee142ca5f2`: `hull-core-v1.1.0.tar.gz` and `.zip` were packaged, `sha256sum -c SHA256SUMS` passed, and `--verify-archives` verified 89 files in identical trees with a complete manifest and passing `--hull-version` and `--hull-help`. The scratch directory was removed. |
| Runner modes (serial) | Unavailable in the session. The nine modes that use `localhost/hull-core:latest` exited 125 before test discovery: the image is absent and the localhost registry refused the connection. `--guard` exited 125 because `localhost/hull-core-guard-toolchain:development` is not known. |
| Engine build, ShellCheck and actionlint | Unavailable in the session: the pinned base `quay.io/podman/stable:v6.2.0-immutable@sha256:e0da0a3a...` is not in the store, `koalaman/shellcheck@sha256:b9389b73...` is not cached and the registry name does not resolve, and `docker.io/rhysd/actionlint:1.7.7` is not known. |
| Real macOS and Windows hosts | Not run in this session. The release plan cites the `guest-storage-hygiene` smoke results as 31/0/1 on macOS and 34/0/0 on Windows (pass/fail/skip), which this file does not record. The records below hold 28/0/1 and 31/0/0 for `trusted-mirror-cache`, and 26/0/1 and 29/0/0 for `storage-classes-foundation`. The release plan also reports green hosted CI on `cc8302d`. |

**Tag correction before push.** Adopting the tag in `hull-opal`, the first
wrapper whose profile declares `native.cache_dirs`, failed
`LauncherConsistency.test_agent_part_mismatch_is_detected` in the shared
`tests/test_alignment.py`. The case replaced the literal `AGENT_CACHE_DIRS=()`
and `AGENT_SCRATCH_DIRS=()`, which only a wrapper without guest directories
declares. Branch `fix-hull-ref-18-alignment` replaces each whole declaration
with a regular expression. Neither the tag nor `main` had been pushed, so
`hull-ref-18` moved from `6f3611f` to the merge of that branch, and
`hull-amber`, `hull-cobalt` and `hull-jade` took the corrected file (see their
adoption records). The selector (`python3 -I tools/select-tests.py HEAD`, the
same map) printed `test_alignment`, Python 3.9 compilation of
`tests/test_alignment.py`, `git diff --check`, `legacy-names.py` and strict
validation of `release-hull-ref-18`. Haiku subagents ran the three unit groups
from a prepared script, each checked against its log.

| Check | Result |
| --- | --- |
| `test_alignment`, host Python 3.11.2 and Docgen Python 3.12.3 | Passed: 31 tests on each. The family table had `hull-opal` beside the checkout with its migrated profile on `hull-ref-18`, and used only the seven gated entries of `hull-quartz` and `hull-slate`. |
| Python 3.9.25 (AL2023) | `tests/test_alignment.py` compiled from a read-only checkout, and `test_alignment` passed 31 tests. |
| Static checks | `git diff --check` and `legacy-names.py` exited 0, and `release-hull-ref-18` is valid. |

Follow-up after closure:

- Confirm the historical `hull-ref-12` inventory on `origin` (pending). SSH is
  unavailable in the session. The historical tag peels locally to
  `48fa126e3ee389b7012e8659591aa3aa975ce750`.
- Push `hull-core` (including `hull-ref-18`) and the six wrappers, and check
  their hosted CI (pending).
- Release host runs (pending): every mode of `python3 -I
  tools/select-tests.py --full`, in full, on WSL and on the native Linux host,
  with the prepared runtime and guard images, ShellCheck, actionlint and the
  engine image build.
- Manual steps (pending): the `docs/macos.md` checklist on Apple Silicon, and
  `.\tools\windows-validate.ps1` on Windows PowerShell 5.1.
- Operator smoke check after the six adoptions: passed (operator-reported on
  2026-12-16: a setup smoke test and verification sessions with the agents
  found no problems). It does not replace the host runs and manual steps
  above, which stay pending.

## Change `trusted-mirror-cache` (2026-12-15)

**Candidate.** Branch `trusted-mirror-cache` on top of `0b0ef65` (`main` after `storage-classes-foundation`). Implements OpenSpec change `trusted-mirror-cache` (Change 2 of the four-class storage refactor):

- Persistent cross-session, multi-process disk-backed dependency mirror cache in `network/mirror_cache.py` (`entries/<shard>/<sha256>.obj`, bounded UTF-8 JSON header <= 16 KiB + raw body, `O_NOFOLLOW`, `flock`-guarded `.partial-*` staging, atomic `os.replace`, UTC wall-clock `expires_at` with clock-skew cap, `read_only` mode, non-blocking `.gc.lock` cross-process LRU GC and dead-partial reclamation, persistent defaults `2 GiB` / `128 MiB` object / `4096` entries / `7 days`);
- HTTP cacheability & CA-bound keying in `network/mirror.py` (duplicate `Vary` header combining in `header_lines()`, `ca_identity` bound into `Client` and `cache_key()`, Maven `-SNAPSHOT` exclusion, immutable Maven release artifacts and Go `@v/<version>.{info,mod,zip}` caching while keeping `/acl/...`, `Range`/conditional requests, and mutable indexes uncached, RFC 9111 `cache_ttl()`/`cacheable()` clamping valid `max-age`/`s-maxage` and permitting only `Vary: Accept-Encoding`/`Accept`);
- Preflight validation, manifest binding, and proxy-only mount isolation across `network/control.py`, `network/session.py`, and `network/proxy.py` (`--mirror-cache` / `--mirror-cache-readonly`, user-symlink/permission/overlap refusals, `/config/manifest.json` `mirror_cache` mode binding verified fail-closed by `open_mirror_cache()`, `/cache:<rw|ro>,nosuid,nodev,noexec` mounted in egress proxy only, `--probe` and `offline` refusal);
- Host launcher, macOS guest, and SELinux setup wiring in `launcher/core.sh`, `launcher/macos/guest.py`, and `setup/setup.py` (`${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror` native-guest enforcement, `0700` creation and `container_file_t:s0` labeling, non-mutating `<P>_READONLY_STATE=1` handling, `network/guard.c`, `network/guard_landlock.h`, and `network/guard_seccomp.h` untouched), updated rendered docs and templates, and extended macOS/Windows smoke checks (`tests/smoke-macos.sh`, `tests/smoke-windows.ps1`, plus relative `-Output` path resolution against PowerShell's current provider location in `smoke-windows.ps1`).

| Check | Result |
| --- | --- |
| Python 3.9 compilation & `CacheTests` (`localhost/al2023-systemd:1.0.0`, Python 3.9.25) | Passed (exit 0; all 7 modified `.py` files compiled cleanly with `py_compile`, and `tests.test_dependency_mirror.CacheTests` passed **8/8** in 0.299s). |
| `test_dependency_mirror` (`localhost/docgen:1.0.0`, Python 3.12.3, `--network=none`, non-root `0700`) | Passed (**46/46 PASS**, 0 FAIL, 0 ERROR, 1 SKIP `npm client unavailable`). |
| `test_network_policy` (`localhost/docgen:1.0.0`, non-root `0700`) | Passed (**17/17 PASS**, 0 FAIL, 0 ERROR, 0 SKIP), including real `control.py` ELF preflight/snapshot `--mirror-cache`/`--mirror-cache-readonly` overlap, mode, and symlink refusals plus `proxy.open_mirror_cache()` manifest/env tests. |
| `test_session` (`localhost/docgen:1.0.0`, non-root `0700`) | All new `trusted_mirror_cache` tests (`rw`/`ro` proxy-only mount, `agent-args` exclusion, `--probe`/`offline`/`--mirror-cache-readonly` refusals) passed; 29/33 total passed (4 failures are pre-existing `x86_64` fixture expectations on `aarch64`). |
| `test_macos_launcher` & `test_setup` (`localhost/docgen:1.0.0`, non-root `0700`) | `test_macos_launcher`: **39/39 PASS** (including `hull/mirror` `virtiofs` refusal). `test_setup`: **127/131 PASS** (including `container_labels()` SELinux coverage for `hull/mirror`; 4 errors are pre-existing `linux amd64` fixtures on `aarch64`). |
| `test_launcher` (`localhost/docgen:1.0.0`, non-root `0700`, `tests/fake_podman.py` aligned to `os.uname().machine`) | `test_trusted_mirror_cache_wiring_readonly_selinux_and_agent_isolation` and `test_selinux_launch_labels_its_session_directory_before_any_session_file` passed; **166/170 PASS** overall (0 regressions; remaining 3 pre-existing failures are Change-1 `hull/projects` cases when `XDG_CACHE_HOME` defaults to `$HOME/.cache` and 1 `/mnt` WSL skip). |
| Guardrails, docs, shell, PowerShell, OpenSpec | `test_areas`, `test_alignment`, `test_propagate`, `test_agent_profile`, `test_wrapper`, `test_render_docs`, `test_legacy_names` (**153/153 PASS**, 4 env skips); `tools/render_docs.py --check`, `tools/legacy-names.py`, `bash -n launcher/core.sh tests/smoke-macos.sh`, `bash tools/powershell.sh .` (**78/78** shim tests, 0 PSScriptAnalyzer warnings), `git diff --check`, `openspec validate trusted-mirror-cache --strict`, and empty `git diff -- network/guard.c network/guard_landlock.h network/guard_seccomp.h` all passed. |
| Real macOS Apple Silicon host (`./hull-core.sh --hull-setup` + `./tests/smoke-macos.sh`) | Passed on `2026-12-15T14:12:58Z`, macOS `27.2.1` (`Darwin arm64`), Podman `6.2.1`, guest Fedora `7.2.11-300.fc45.aarch64`, **`SELinux=Enforcing`**, `network=mirror`, `mode=shared`: `--hull-setup` rebuilt the proxy image and requalified cleanly; `smoke-macos.sh` passed **28/28** executed checks (**0 FAIL**, **1 SKIP** preserving existing `~/.config/hull/shared/.agents`), including `trusted-mirror-cache-native-and-isolated` (`~/.cache/hull/mirror` private `0700` on native `xfs`, invisible inside agent) and `trusted-mirror-cache-readonly-nonmutating` (`READONLY_STATE=1` clean without mutating `~/.cache/hull/mirror`). |
| Real Windows 11 host (`.\hull-core.ps1 --hull-setup` + `.\tests\smoke-windows.ps1`) | Passed on `2026-12-15T14:38:37Z`, Microsoft Windows NT `10.0.26300.0`, PowerShell `7.7.1 Core`, WSL `2.5.10.0`, kernel `6.6.87.2-microsoft-standard-WSL2 x86_64`, `podman-hull` `6.1.4`, `network=mirror`, `mode=shared`: `--hull-setup` rebuilt the proxy image and requalified cleanly; `smoke-windows.ps1` passed **31/31 PASS** (**0 FAIL**, **0 SKIP**), including `trusted-mirror-cache-native-and-isolated` (`~/.cache/hull/mirror` private `0700` on native `ext4`, invisible inside agent) and `trusted-mirror-cache-readonly-nonmutating`. A relative `-Output` path save error (`[IO.File]::WriteAllText` resolving against `.NET`'s `C:\Users\...` CWD instead of PowerShell's provider path) was observed after the `31/31` summary and fixed via `GetUnresolvedProviderPathFromPSPath()`. |

## Change `storage-classes-foundation` (2026-12-15)

**Candidate.** Working tree on top of `43f9748ed6e9dc615458ec13fbec0a10c2cee3bd` (`main` after `release-hull-ref-17`). Implements OpenSpec change `storage-classes-foundation`:

- Four-class storage architecture (`persistent`, `cache`, `scratch`, `memory`) with `network/guard.c`, `network/guard_landlock.h`, and `network/guard_seccomp.h` unchanged (`git diff` empty);
- Profile schema (`network/agent_profile.py`), `agent/launcher.sh`, `setup/family-paths.json`, and alignment checks (`tests/test_alignment.py`) extended with `AGENTS_DIR`, `native.cache_dirs` (`{path, exec=false}`), and `native.scratch_dirs`;
- Host sandbox exclusions (`setup/common.py`, `launcher/macos/guest.py`, `launcher/windows/core.ps1`) excluding `<host_root>/shared/.agents` alongside `shared/acl/`, `shared/mirrors/`, and `shared/toolchains/`, and refusing host shares for guest cache/scratch roots;
- Schema-3 `toolchain-state` breaking update (`setup/toolchains.py`) removing `.cache/` from `STATE_PREFIXES` and reserving `.agents`, `.cache`, `.npm`, and profile/family `cache_dirs`/`scratch_dirs`;
- Shared launcher (`launcher/core.sh`) pure-Bash native-storage checks, canonical project path resolution (matching `setup/acl.py` linked Git worktrees without executing `git` or host Python 3), SHA-256 project/state-scope cache keying, owner-tagged per-session scratch root with `scratch_reconcile()`, reduced `tmpfs` caps (`/tmp` 128 MiB, `/var/tmp` 64 MiB, `/run` 32 MiB), guest-scratch ephemeral home, executable `/hull-scratch` (`HULL_SCRATCH_DIR`) and `noexec` `/hull-cache` (`HULL_CACHE_DIR`), isolated-mode `.cache`/`.npm` overlays, `READONLY_STATE=1` scratch substitution, ascending target-depth mount sorting, read-only parent missing-child skip, centralized exact `<P>_AGENTS_DIR=1` read-only mounting, expanded `agent_mounts`/`agent_environment` collision refusals, and SELinux `:Z` vs `container_file_t:s0` handling;
- Restricted preflight `--writable`/`--mount-target` forwarding (`launcher/core.sh`), disposable probe cache/scratch admission (`network/session.py:offline_fixture_state()`), host-sandbox-aware `network/qualify.py:writable(env)`, guided setup SELinux labeling coverage (`setup/setup.py:container_labels()` for existing toolchain state subdirectories and `~/.cache/hull/projects`), pre-created ephemeral scratch home mountpoints (`prepare_scratch_home_mountpoints()` in `launcher/core.sh` preventing rootless `crun` mapped-root ownership inside `$scratch_dir/home`), rendered documentation/help templates, real-container runtime integration tests (`tests/test_runtime.py`, `tests/test_network_runtime.py`), and end-to-end macOS/Windows host smoke scripts (`tests/smoke-macos.sh`, `tests/smoke-windows.ps1`, mapped in `tools/test-areas.json`).

**Environment.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR` outside `hull-core`, `PATH=/usr/bin:/bin` for the 38-module candidate run (skipping the `npm` relay test whose `127.0.0.1:18081` bind collides with this container's egress relay), rootless session Podman service (cached `localhost/powershell:1.0.0` and Rocky Linux 9 `b8e4494df188`; `koalaman/shellcheck`, `rhysd/actionlint`, `localhost/hull-core:latest`, and `localhost/hull-core-guard-toolchain:development` absent offline).

**How the checks ran.** Five parallel Gemini Hydrogen (`flash`) sub-agents executed: `test_launcher` (`-j 3`) and the 38 remaining modules (`-j 2`) on both the candidate and a detached `HEAD` (`43f9748`) baseline worktree, plus a 5th sub-agent for PowerShell analysis/tests, Rocky Linux 9 Python 3.9 compilation, static checks, strict OpenSpec validation, and offline container probes.

**Selector** (`python3 -I tools/select-tests.py`):

```text
55 changed paths since HEAD (working tree), tier default
Images:
  localhost/hull-core:latest
  localhost/hull-core-guard-toolchain:development
Prepare:
  podman build --pull=never --tag localhost/hull-core-engine:latest launcher/engine
Unit tests:
  python3 -B tools/parallel_tests.py
Lint:
  bash tools/shellcheck.sh .
  bash tools/powershell.sh .
  compile with Python 3.9 (Rocky 9 image): launcher/macos/guest.py network/agent_profile.py network/qualify.py network/session.py setup/common.py setup/setup.py setup/toolchains.py tests/test_agent_profile.py tests/test_alignment.py tests/test_launcher.py tests/test_macos_launcher.py tests/test_network_runtime.py tests/test_qualification.py tests/test_runtime.py tests/test_session.py tests/test_setup.py tests/test_toolchains.py tests/test_windows_bootstrap.py tests/test_wrapper.py tools/render_docs.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  python3 -I tools/legacy-names.py
  python3 -I -B .github/scripts/package_release.py --report-smoke
  podman run --rm -v "$PWD/toolchain-kit:$PWD/toolchain-kit:ro" -w "$PWD/toolchain-kit" docker.io/rhysd/actionlint:1.7.7 -no-color .github/workflows/ci.yml .github/workflows/release.yml
  openspec validate storage-classes-foundation --strict
Runner modes:
  bash tests/run-runtime.sh --setup
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh --wrapper
  bash tests/run-runtime.sh
  bash tests/run-runtime.sh --network-feasibility
  bash tests/run-runtime.sh --network-policy
  bash tests/run-runtime.sh --mux
  bash tests/run-runtime.sh --guard
  bash tests/run-runtime.sh --network
map sha256 0ef556f5255e45fa60e794d8efad6eff0e90dae73c8b413eccfaff527ed5096e
```

| Check | Result |
| --- | --- |
| Full unit suite (`test_launcher` `-j 3` + 38 remaining modules `-j 2`) | Candidate: 39 modules, 1080 tests (+15 new), 36 failures, 24 errors, 145 skipped (`test_launcher`: 168 tests, 29 failures, 0 errors, 34 skipped; remaining 38 modules: 912 tests, 7 failures, 24 errors, 111 skipped). `HEAD` (`43f9748`) baseline: 39 modules, 1064 (+1 deadlocked `npm` relay test) tests, 46 failures, 24 errors (`test_launcher`: 160 tests, 39 failures, 0 errors, 34 skipped; remaining 38 modules: 904/905 tests, 7 failures, 24 errors, 108 skipped). Every failing/erroring test ID in the candidate is a strict subset of the baseline (zero regressions; 10 prior `mkfifo`-on-`virtiofs` failures in `test_launcher` were eliminated by moving non-egress `session_dir` onto native guest scratch). |
| Targeted new unit suites | All new tests across `test_agent_profile`, `test_alignment` (30/30), `test_wrapper` (7/7), `test_render_docs` (14/14), `test_macos_launcher` + `test_windows_bootstrap` (49/49), `test_setup_wrapper` (11/11), `test_setup` (new SELinux & `.agents` exclusion cases), `test_toolchains` (Schema-3 `.cache/` & reserved path cases), `test_session` (in-process `offline_fixture_state` probe guest cache/scratch cases), `test_qualification` (`writable(env)` host sandbox resolution), `test_launcher` (pure-Bash canonical project keying parity with `setup/acl.py`, scratch reconciliation, Python-free unrestricted launch, storage classes/isolated overlays/`READONLY_STATE=1`, profile `cache_dirs`/`scratch_dirs` depth sorting & read-only parent skip & SELinux `:Z` vs `container_file_t:s0`, `<P>_AGENTS_DIR=1` early validation, restricted preflight `--writable`/`--mount-target`, and `test_ephemeral_scratch_home_precreates_nested_mountpoints_before_create` preventing rootless `crun` mapped-root mountpoint ownership inside `$scratch_dir/home`), and `test_network_runtime` (`NetworkRuntimeInstallation` 2/2) passed. |
| PowerShell lint & shim tests (`bash tools/powershell.sh .`) | Passed (exit 0; PSScriptAnalyzer clean on all `.ps1` files including `tests/smoke-windows.ps1`, 78/78 shim test cases passed on cached `localhost/powershell:1.0.0`). |
| Python 3.9 compilation | Passed (exit 0; all 20 modified `.py` files compiled cleanly with `py_compile.compile(..., doraise=True)` on Python 3.9.25 in cached Rocky Linux 9 image `b8e4494df188` with `--network=none --pull=never`). |
| Static & Bash syntax checks | `git diff --check`, `python3 -I tools/render_docs.py --check`, `python3 -I tools/legacy-names.py`, `python3 -I -B .github/scripts/package_release.py --report-smoke`, `bash -n` on all shell scripts (including `tests/smoke-macos.sh`), `test_areas`/`test_alignment`/`test_propagate` (101/101 tests, `guard_problems=[]` with updated `tools/test-areas.json` sha256 `43b5586317ef861f7939b0b3e64eaac222eb00b865bb14b42596e97930b330f0`), and empty `git diff -- network/guard.c network/guard_landlock.h network/guard_seccomp.h` all passed (exit 0). |
| OpenSpec validation & sync | `openspec validate storage-classes-foundation --strict` passed before archive (0 errors, 0 warnings); 9 delta specs synced to `openspec/specs/` (`storage-classes` created + 8 updated; 30/30 requirements verified); `openspec validate --specs` passed (34/34 specs); archived at `openspec/changes/archive/2026-12-15-storage-classes-foundation/`. |
| Real macOS Apple Silicon host (`./hull-core.sh --hull-setup` + `bash tests/smoke-macos.sh`) | Passed on macOS 27.2.1 (`Darwin arm64`, Podman 6.2.1, `hull` libkrun VM running Linux `7.2.11-300.fc45.aarch64`, `SELinux=Enforcing`, `network=mirror`, `mode=shared`): `--hull-setup` + mirror qualification passed; `tests/smoke-macos.sh` passed **26/26** executed checks (**0 FAIL**, **1 SKIP** preserving existing `~/.config/hull/shared/.agents`), covering offline help/version, single machine lease, `tmpfs` 128/64/32 MiB caps, native `xfs` ephemeral `/hull-home` (`noexec`) and executable `/hull-scratch` with 0 leftover `session.*` directories, native `xfs` `noexec` `/hull-cache` (`EACCES`) + warm reuse + project isolation + linked Git worktree canonical keying, `virtiofs` persistent config, `READONLY_STATE=1`, isolated `~/.cache`/`.npm` guest overlays without host leaks, read-only `HULL_CORE_AGENTS_DIR=1`, and `virtiofs` `XDG_CACHE_HOME`/`XDG_STATE_HOME`, `HULL_CORE_PODMAN=1`, and host-sandbox workspace refusals. |
| Real Windows 11 host (`.\tests\smoke-windows.ps1`) | Passed on Microsoft Windows NT `10.0.26300.0`, PowerShell `7.7.0 Core`, WSL `2.5.10.0`, kernel `6.6.87.2-microsoft-standard-WSL2 x86_64`, `podman-hull` 6.1.4, `network=mirror`, `mode=shared`: **29/29 PASS** (**0 FAIL**, **0 SKIP**), covering offline help/version, installed command parity, strict user-only NTFS ACL check on `%USERPROFILE%\.config\hull`, single machine lease, drive workspace with spaces, `tmpfs` 128/64/32 MiB caps, native `ext4` ephemeral `/hull-home` (`noexec`) and executable `/hull-scratch` with 0 leftover `session.*` directories, native `ext4` `noexec` `/hull-cache` (`EACCES`) + warm reuse + project isolation + linked Git worktree canonical keying, `9p` persistent config, `READONLY_STATE=1`, isolated `~/.cache`/`.npm` guest overlays without Windows host leaks, `HULL_CORE_AGENTS_DIR=1` missing refusal (without auto-creation) and read-only mount, `9p` `XDG_CACHE_HOME`/`XDG_STATE_HOME` refusal, `HULL_CORE_PODMAN=1` refusal, host-sandbox workspace refusal, and PowerShell pipeline refusal. |
| ShellCheck (`bash tools/shellcheck.sh .`) | Unavailable offline in this session (exit 125; `koalaman/shellcheck@sha256:b9389b73...` not cached locally and registry DNS unavailable). Run on host/CI. |
| `actionlint` | Unavailable offline in this session (`docker.io/rhysd/actionlint:1.7.7` not cached locally). Run on host/CI. |
| Runtime runner modes (`tests/run-runtime.sh --wrapper`, `""`, `--setup`, `--setup-runtime`, `--qualification`, `--network`, etc.) | Unavailable offline in this session (`--wrapper` probed and exited 125 because `localhost/hull-core:latest` is absent from the session container engine and registry access is blocked). |

Follow-up after closure (remaining host/CI checks outside this offline container):

- Run `bash tools/shellcheck.sh .` and all selected `tests/run-runtime.sh` modes (`--wrapper`, `""`, `--setup`, `--setup-runtime`, `--qualification`, `--network`, etc.) on native Linux (including SELinux-enforcing) and WSL2 with prepared `localhost/hull-core:latest`, `localhost/hull-core-guard-toolchain:development`, and `localhost/hull-core-engine:latest` images.
- Run `.\tools\windows-validate.ps1 -Checkout <checkout>` and `.\tests\smoke-windows.ps1` on Windows PowerShell 5.1 (PowerShell 7.7 Core smoke passed 29/29 above).
- Verify clean guest cache reset on `hull` VM recreation on Apple Silicon macOS (remaining items from `docs/macos.md` checklist passed 26/26 above).

## Release `hull-ref-17` (2026-12-14)

**Candidate.** `42711efae166a51d77b2bcb6d6d19ef2fccec7ed` (`release-hull-ref-17` branched from `main` `42711ef`). The release covers `hull-ref-17` since `hull-ref-16` (`86ad198`); there are no intermediate tags. It contains:

- `isolate-wrapper-setup-images` (`5073d01`): per-wrapper `io.hull.product=<profile.name>` labels on setup-built engine, egress proxy, and guard toolchain images with matching-label reuse validation and updated `docs/setup.md` / `tools/propagate.py`;
- `document-upgrade-shared-store-reset` (`42711ef`): upgrade reset documentation for shared host stores (`hull-toolchains` and host-saved recipe snapshots, `hull-mirrors`, `hull-acl`) in `docs/setup.md`, `docs/templates/{toolchains,mirrors}.md.tmpl` (`docs/toolchains.md`, `docs/mirrors.md`), `docs/propagation.md`, and `CHANGELOG.md`.

**Environment.** Linux `aarch64`, Python 3.11.2, private `0700` workspace-mounted `HULL_TEST_TMPDIR`, `/usr/local/bin` removed from `PATH` for unit runs, shared rootless TCP Podman service (client 4.3.1, server 6.2.0).

**How the checks ran.** Four parallel Gemini Hydrogen (`flash`) sub-agents ran prepared scripts: `test_launcher` (3 workers) and the other 38 modules (2 workers) on both the candidate and a detached `hull-ref-16` baseline worktree. Static checks, Rocky Linux 9 Python 3.9 compilation, serial runner-mode probes, and the reference packaging dry-run ran in the main session. Every reported result was verified against its raw log.

**Selector** (`python3 -I tools/select-tests.py --tag hull-ref-16`):

```text
31 changed paths since hull-ref-16 (working tree), tier tag
Images:
  localhost/hull-core:latest
Unit tests:
  python3 -B tools/parallel_tests.py
Lint:
  compile with Python 3.9 (Rocky 9 image): setup/setup.py tests/test_propagate.py tests/test_setup.py tools/propagate.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  python3 -I tools/legacy-names.py
  openspec validate release-hull-ref-17 --strict
  openspec validate container-setup --strict --type spec
Runner modes:
  bash tests/run-runtime.sh --setup
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --wrapper
map sha256 0ef556f5255e45fa60e794d8efad6eff0e90dae73c8b413eccfaff527ed5096e
```

| Check | Result |
| --- | --- |
| Full unit suite (`test_launcher` with 3 workers + 38 remaining modules with 2 workers) | Candidate: 39 modules, 1065 tests, 46 failures, 24 errors, 143 skipped. `hull-ref-16` baseline: 39 modules, 1062 tests, 46 failures, 24 errors, 143 skipped. All 70 failing/erroring test IDs match the baseline identically with zero regressions and zero kind diffs (only the random `hull-wrapper-*` scratch suffix differs in one `test_hardening_and_budgets_in_every_mode` subtest). |
| New and updated cases since `hull-ref-16` | Three new `test_setup` tests passed (`test_build_image_labels_shared_recipes_with_product_name`, `test_image_product_label_parses_present_missing_null_and_invalid_responses`, `test_advanced_setup_reuses_shared_recipe_images_only_with_matching_product_label`). `test_propagate` passed 44/44 (including `test_short_setup_guide_without_the_isolated_images_note_is_a_migration_step`). `test_render_docs` passed 14/14. |
| Python 3.9 compilation | All 4 selected files (`setup/setup.py`, `tests/test_propagate.py`, `tests/test_setup.py`, `tools/propagate.py`) compiled on Python 3.9.25 in cached Rocky Linux 9 image `b8e4494df188` with a read-only checkout bind and `--network=none`. |
| Static checks | `git diff --check`, `python3 -I tools/render_docs.py --check`, and `python3 -I tools/legacy-names.py` passed (exit 0). |
| Strict OpenSpec | `release-hull-ref-17` is valid (0 errors, 0 warnings). `container-setup` reports only the 5 pre-existing long-requirement warnings (requirements 1, 4, 7, 10, and 34). |
| Runner modes `--setup`, `--setup-runtime`, `--wrapper` | Ran serially. Each exited 125 before test discovery because `localhost/hull-core:latest` is absent and the localhost registry refused connection. |
| Real Podman 6.2.0 operator verification (`isolate-wrapper-setup-images`) | Verified on the `hull` Podman Machine (`core@localhost`): real `setup.build_image()` produced distinct `io.hull.product`-labeled image IDs across two products with cached layers and preserved `io.containers.capabilities="SETUID,SETGID,SYS_CHROOT,CHOWN"`, and `test_qualification.py` (`QualificationContracts` + `QualificationRuntime`) passed 55/55 (`skipped=1` for provider TLS on auth-less `hull-core`). |
| Core packaging dry-run at `42711efae166a51d77b2bcb6d6d19ef2fccec7ed` | Passed (`SOURCE_DATE_EPOCH` from commit, `--source-repository yarilc/hull-core`, `--source-revision 42711efae166a51d77b2bcb6d6d19ef2fccec7ed`). Packaged `hull-core-v1.1.0.tar.gz` and `.zip`, `sha256sum -c SHA256SUMS` passed, `--verify-archives` verified 87 files in identical trees with a complete manifest, and `--hull-version` and `--hull-help` passed. |
| Six wrapper dry runs from `hull-ref-16` to candidate | Each wrapper gets `setup/setup.py` and `tests/test_setup.py` (no additions, removals, or `review:` lines), renders `README.md`, `docs/mirrors.md`, and `docs/toolchains.md`, and prints the `isolate-wrapper-setup-images` `migration:` line for `docs/setup.md`. |

**Shared inventory since `hull-ref-16`:**

| Files | Source change |
| --- | --- |
| `setup/setup.py` and `tests/test_setup.py` | `isolate-wrapper-setup-images` |

`document-upgrade-shared-store-reset` updates `docs/templates/{toolchains,mirrors}.md.tmpl` (rendered automatically by `tools/propagate.py`), `docs/setup.md`, `docs/propagation.md`, and `CHANGELOG.md`.

Follow-up after closure:

- Confirm the historical `hull-ref-12` inventory on `origin` (pending). SSH is unavailable in the session. The historical tag peels locally to `48fa126e3ee389b7012e8659591aa3aa975ce750`.
- Push and hosted CI of `hull-core` (including `hull-ref-17`) and all six wrappers: passed (operator-confirmed green across all seven repositories on 2026-12-14).
- Multi-wrapper operator check across all six wrappers: passed (operator verified on 2026-12-14 that every launched wrapper uses container and image names aligned with its own Hull product regardless of setup order).
- Release host runs (pending): every mode of `python3 -I tools/select-tests.py --full`, in full, on WSL and on the native Linux host, with the prepared runtime and guard images and the documented same-host rootless service.

## Release `hull-ref-16` (2026-12-14)

**Candidate.** `73f8ae50f2d10663d7c3df48181bf050f6014e48` is the `release-hull-ref-16` branch on top of `main` `313616e`. The release covers the tags since `hull-ref-15`; there are no others. It contains:

- the changes recorded in the sections below, from "Node.js 22.24.0 runtime base" through `protect-shared-setup-images`;
- the migration line for short setup guides that lack the shared-images note (commit `73f8ae5`, below).

**Environment.** Linux `aarch64`, with Python 3.11.2 and workspace-mounted test storage. `/usr/local/bin` was removed from `PATH` for the unit runs. A shared rootless TCP Podman service ran it: client 4.3.1, server 6.2.0, `cgroupfs`.

**How the checks ran.** Three Haiku sub-agents ran prepared scripts in parallel:

- the unit suite on the candidate;
- the same suite on a `hull-ref-15` worktree, as the baseline;
- the runner modes and the Python 3.9 compilation, on the session engine.

The static checks, ShellCheck, PowerShell, actionlint and the packaging dry-run ran in the main session, on the same engine. Each report was checked against its log.

**Selector** (`python3 -I -B tools/select-tests.py --tag hull-ref-15`):

```text
114 changed paths since hull-ref-15 (working tree), tier tag
Images:
  localhost/hull-core:latest
Unit tests:
  python3 -B tools/parallel_tests.py
Lint:
  bash tools/shellcheck.sh .
  bash tools/powershell.sh .
  compile with Python 3.9 (Rocky 9 image): .github/scripts/package_release.py setup/setup.py tests/test_areas.py tests/test_kit_packaging.py tests/test_legacy_names.py tests/test_powershell_tool.py tests/test_propagate.py tests/test_release_packaging.py tests/test_setup.py tests/test_verify_published_release.py toolchain-kit/.github/scripts/package_kit.py tools/legacy-names.py tools/propagate.py tools/propagate_kit.py tools/verify-published-release.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  python3 -I tools/legacy-names.py
  podman run --rm -v "$PWD/toolchain-kit:$PWD/toolchain-kit:ro" -w "$PWD/toolchain-kit" docker.io/rhysd/actionlint:1.7.7 -no-color .github/workflows/ci.yml .github/workflows/release.yml
  openspec validate release-hull-ref-16 --strict
  openspec validate container-setup --strict --type spec
  openspec validate family-product-release --strict --type spec
  openspec validate github-releases --strict --type spec
  openspec validate product-naming --strict --type spec
  openspec validate provider-mode-guidance --strict --type spec
  openspec validate reference-release-adoption --strict --type spec
  openspec validate shared-launcher --strict --type spec
  openspec validate shared-runtime-base --strict --type spec
  openspec validate test-selection --strict --type spec
  openspec validate toolchain-kit-windows-recipes --strict --type spec
  openspec validate toolchain-releases --strict --type spec
Runner modes:
  bash tests/run-runtime.sh --setup
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --wrapper
  bash tests/run-runtime.sh
map sha256 0ef556f5255e45fa60e794d8efad6eff0e90dae73c8b413eccfaff527ed5096e
```

| Check | Result |
| --- | --- |
| Unit suite, run module by module in five groups (`test_launcher` with 3 workers, the others with 2) | Candidate: 39 modules, 1062 tests, 48 failures, 26 errors, 143 skipped. `hull-ref-15`: 37 modules, 998 tests, 49 failures, 25 errors, 143 skipped. The 74 failing test IDs are the same, apart from the scratch path in one subtest name. One test changed kind: `test_toolchain_index_discovery_present` is an error on the candidate and a failure on `hull-ref-15`. No module stalled. |
| Causes of the unit failures | The failures are the environment ones recorded before: `amd64` engine fixtures on `aarch64`, an ineligible restricted platform, FIFOs and a Unix socket that cannot be created, a bad file descriptor and missing SELinux labels. The four `test_powershell_tool` failures come from its stub `podman`, which it writes into `tempfile.TemporaryDirectory()`: `/tmp` is `noexec` here, and the test ignores `HULL_TEST_TMPDIR`. With `TMPDIR` on the workspace, all 12 tests pass. |
| New cases since the last section | `test_propagate`: 44 tests pass, including `test_short_setup_guide_without_the_shared_images_note_is_a_migration_step`. `test_kit_packaging` (27 tests) and `test_verify_published_release` (8 tests) pass; neither module exists in `hull-ref-15`. |
| Python 3.9 compilation | All 15 selected files compiled on Python 3.9.25. It ran in the cached Rocky Linux 9 image `b8e4494df188`, with a read-only checkout bind and `--network=none`. |
| `bash tools/powershell.sh .` | Passed. PSScriptAnalyzer 1.25.0 from the registered `powershell` toolchain image reported nothing, and the 78 shim cases passed. |
| `bash tools/shellcheck.sh .` | Unavailable (exit 125): the pinned ShellCheck image is not local, and the session cannot reach `docker.io`. |
| actionlint on the kit workflows | Unavailable (exit 125) for the same reason. The operator host run recorded under `install-kits-from-releases` covers the same two workflows. |
| Static checks | `git diff --check`, `python3 -I tools/render_docs.py --check` and `python3 -I tools/legacy-names.py` passed. |
| Strict OpenSpec | `release-hull-ref-16` and the ten other selected specs are valid. `container-setup` reports the five long-requirement warnings (requirements 1, 4, 7, 10 and 34) that were already on `main`. |
| Runner modes `--setup`, `--setup-runtime`, `--wrapper` and the default mode | Ran serially. Each exited 125 before test discovery, because `localhost/hull-core:latest` is absent and the localhost registry refused the connection. |
| Core packaging dry-run at the candidate | Passed: `SOURCE_DATE_EPOCH` from the commit, `--source-repository yarilc/hull-core` and `--source-revision` set to the candidate. It packaged `hull-core-v1.1.0.tar.gz` and `.zip`, and `sha256sum -c SHA256SUMS` passed. `--verify-archives` found 87 files in identical trees with a complete manifest, and `--hull-version` and `--hull-help` passed. |
| Six wrapper dry runs from `hull-ref-15` to the candidate | Each wrapper gets the same six shared files and adds or removes none. `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate` print the migration line that replaces the old tag removal; `hull-opal` prints the new shared-images note line. |

**Shared inventory since `hull-ref-15`:**

| Files | Source change |
| --- | --- |
| `.github/scripts/package_release.py`, `.github/workflows/release.yml` and `tests/test_release_packaging.py` | `verify-hull-release-archives` |
| `.github/workflows/ci.yml` | `verify-hull-release-archives`, and the analyzer pin from `align-toolchain-docs-and-pssa-pin` |
| `setup/setup.py` and `tests/test_setup.py` | `protect-shared-setup-images` |

The migration line commit `73f8ae5` touches only `tools/propagate.py`, `tests/test_propagate.py` and `docs/propagation.md`, none of which the wrappers copy.

Observation: `tests/test_powershell_tool.py` ignores `HULL_TEST_TMPDIR`, so it fails in sessions where `/tmp` is `noexec`. This was already true before this release and needs a new change.

Follow-up after closure:

- Confirm the tag `hull-ref-16` and the historical `hull-ref-12` inventory on `origin` (pending). SSH is unavailable in the session. The historical tag peels locally to `48fa126e3ee389b7012e8659591aa3aa975ce750`.
- After the user pushes, check the hosted CI of `hull-core` and of the six wrappers (pending).
- Release host runs (pending): every mode of `python3 -I tools/select-tests.py --full`, in full, on WSL and on the native Linux host, with the prepared runtime and guard images and the documented same-host rootless service.

## Shared setup images and manual tag removal (`protect-shared-setup-images`, 2026-12-14)

An operator noticed on the `hull` machine that a hull-amber session listed its egress and engine containers under hull-slate tags. One proxy image, `02d78285…`, carried `hull-amber-egress:setup-a184…`, `hull-core-egress:setup-99c5…` and `hull-amber-egress:setup-2dcb…`. The proxy, engine and toolchain build inputs are the same in every wrapper, so one image serves several wrappers and setup records it by ID. The guide's manual tag removal kept only the tags that a `setup.json` names in `image`. It could therefore untag every name of an in-use proxy or engine image, which a later prune would delete.

The change has three parts:
- setup tags a reused proxy image, and an existing toolchain image that compiles the guard, `setup-<release>`, like the runtime and engine;
- `docs/setup.md` keeps a tag by name and by recorded image ID across all wrappers' installation roots, and explains the shared image and `podman ps`;
- `tools/propagate.py` prints a `migration:` line while a wrapper's guide keeps the old rule, and `docs/propagation.md` describes the adoption step.

Checks ran on Linux `aarch64` with Python 3.11 and workspace-mounted scratch storage, with `/usr/local/bin` removed from `PATH` for the unit runs. Four Haiku sub-agents ran the independent checks in parallel, each with its own top-level scratch directory, and each report was checked against its log:
- the branch unit suite;
- the same suite on a `main` worktree as the baseline;
- the Python 3.9 compile and the static checks;
- the runner modes.

The operator stopped the first branch run halfway through `test_launcher`, and a fifth sub-agent ran it again from a prepared script. The Python 3.9 compile and the three runner modes shared the session engine.

The selector printed the checks below. It ran on the working tree with the change staged, because the branch had no commit yet. `select-tests.py main HEAD` printed only `git diff --check`. Adding this record makes 13 changed paths, and the selector then prints the same checks.

```text
12 changed paths since HEAD (working tree), tier default
Images:
  localhost/hull-core:latest
Unit tests:
  python3 -B tools/parallel_tests.py test_adoption_run test_alignment test_launcher test_macos_launcher test_propagate test_release_packaging test_setup test_setup_runtime test_setup_wrapper test_verify_published_release test_wrapper
Lint:
  compile with Python 3.9 (Rocky 9 image): setup/setup.py tests/test_propagate.py tests/test_setup.py tools/propagate.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  python3 -I tools/legacy-names.py
  openspec validate protect-shared-setup-images --strict
Runner modes:
  bash tests/run-runtime.sh --setup
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --wrapper
map sha256 0ef556f5255e45fa60e794d8efad6eff0e90dae73c8b413eccfaff527ed5096e
```

| Check | Result |
| --- | --- |
| Selector unit suite, run as `test_launcher` and the ten other modules | Branch: 160 tests (39 failures, 34 skipped) and 298 tests (1 failure, 9 errors, 2 skipped). `main`: 160 tests with the same 39 failures, and 293 tests with the same 10 failures and errors. The failing test IDs are identical, apart from the scratch path in one subtest name. The failures come from the environment: `amd64` engine fixtures on `aarch64`, an ineligible restricted platform, FIFOs and a Unix socket that cannot be created, a bad file descriptor and missing SELinux labels. |
| The five new cases | All pass: `test_reused_proxy_image_gets_the_candidate_tag`, `test_existing_toolchain_image_that_compiles_the_guard_gets_the_candidate_tag`, `test_reused_guard_binary_runs_and_tags_no_toolchain_image`, `test_candidate_with_reused_images_that_is_not_activated_loses_only_its_tags`, `test_setup_guide_with_the_old_tag_removal_is_a_migration_step`. |
| Python 3.9 compile | The four files compiled with Python 3.9.25 in the local Rocky Linux 9 image `b8e4494df188`, run with `--network=none` and the checkout mounted read-only. |
| Static checks | Rerun on the final tree: `git diff --check`, `render_docs.py --check`, `legacy-names.py` and `openspec validate protect-shared-setup-images --strict` pass. |
| Runner modes | `--setup`, `--setup-runtime` and `--wrapper` ran one after another on the session engine. Each exited `125` before test discovery: `localhost/hull-core:latest` is absent, and the localhost registry refused the connection. |
| Archive and spec sync | The change is archived as `2026-12-14-protect-shared-setup-images`. Its two requirements were added to `container-setup`, which now has 40 requirements. `openspec validate --specs` passes (33 specs). After the archive, the selector adds `openspec validate container-setup --strict --type spec`. It passes in standard mode, and strict mode reports the same five requirement-length warnings as `main` (requirements 1, 4, 7, 10 and 34). The delta passed strict validation before the archive. |

The guide's commands were checked as written, in the session engine (Podman 4.3.1 client):
- **Fixtures.** Three images were built `FROM scratch`:
  - X carried three `setup-*` tags of two fake wrappers;
  - Y carried a runtime tag that an `image` field named;
  - Z carried one unrecorded tag.

  A scratch `HOME` held the roots `~/.local/lib/hull-a` and `~/.local/lib/hull-b`. X's ID was recorded bare in one and with `sha256:` in the other.
- **Listing.** The commands printed only Z's tag. They still did so with X recorded only with `sha256:`, and with Y named only by its tag.
- **Negative control.** With no release recording X, they printed X's three tags as well.
- **No release found.** Without any `setup.json`, as on the Mac host, which holds only setup inputs, they stopped with exit 1 and a message.
- **Untag.** `podman untag` of Z's tag left the image present by ID, with no names.
- **Display.** A container created from X's ID was listed under X's tag added last. `podman ps --format '{{.Names}}  {{.ImageID}}'` and `podman image inspect --format '{{.RepoTags}}' <id>` ran as written.
- **Cleanup.** The scratch images and directory were removed.

`migration_notes()` on the sibling checkouts reports the guide for hull-amber, hull-cobalt, hull-jade, hull-quartz and hull-slate. It does not report hull-opal, whose short guide links to the reference's.

Unavailable in the session:
- The runner modes, which need `localhost/hull-core:latest` and a same-host rootless Unix service.
- The guide's commands on a real `hull` machine with real installations.

Follow-up after closure (pending):
- On the `hull` machine (`podman machine ssh hull`), run the guide's commands and check that no tag of an in-use proxy or engine image, such as `02d78285…`, is listed. Then run a hull-amber setup and check that its proxy image gains `hull-amber-egress:setup-<release>`.
- Tag `hull-ref-N`, push hull-core, and adopt it in the six wrappers. Five of them copy the guide steps until their `migration:` line disappears.
- Host runner modes on WSL and native Linux for the release that includes this tag.

## Legacy-name citations in the naming spec (`cite-product-naming-legacy-names`, 2026-12-13)

On the first push since `consolidate-family-release-specs`, the `verify` job of hull-core failed in "Static checks and release metadata validation". `tools/legacy-names.py` reported ten old names on nine lines of `openspec/specs/product-naming/spec.md`, which that change moved into hull-core (`b7b6148`). The spec cites those names on purpose, for example "`CLAUDE_YOLO` has no effect". The scan passes at `aa494eb` and fails from `b7b6148` on.

The selector had not picked the scan for that change. The selector always adds `git diff --check` and picks `legacy` only for the tool's own area, while the `openspec` and `docs` areas selected no legacy check.

The fix has three parts:
- `tools/legacy-names.py` cites the nine lines one by one, each with its old name and text found only on that line;
- `tools/test-areas.json` gives the `openspec` and `docs` areas the `legacy` check;
- `tests/test_legacy_names.py` and `tests/test_areas.py` cover the citation and the selection.

Checks ran on Linux `aarch64` with Python 3.11 and workspace-mounted test storage. Two Haiku sub-agents ran the unit tests and the lint and static checks in parallel, each with its own scratch directory, and each report was checked against its log. The Python 3.9 compile was the only check on the session engine.

- `python3 -B tools/parallel_tests.py test_areas test_legacy_names test_propagate`: 77 tests passed, 1 skipped. The skipped test is `test_areas.Command.test_reference_range_and_json`, which needs the `hull-ref-52` and `hull-ref-53` tags.
  - The new `test_naming_spec_citation_and_the_same_name_elsewhere` fails against the previous tool.
  - The new `test_spec_or_documentation_change` checks the real map for a main spec, a `docs/` file, `README.md` and `AGENTS.md`.
- `python3 -I tools/legacy-names.py` on this checkout: no finding, exit 0. On a scratch Git checkout of the spec:
  - an old name added to an uncited line is still reported;
  - an edited cited line is reported again.
- `python3 -I tools/select-tests.py HEAD <commit>`, run on one commit that changes only the naming spec and on one that changes only `README.md`, prints `python3 -I tools/legacy-names.py` for both.
- Python 3.9.25 (local `docker.io/rockylinux/rockylinux` image): the three changed Python files compile.
- The CI step's other commands also pass on the branch:
  - `package_release.py --check-version` prints `hull-core 1.1.0`;
  - `--report-smoke` prints its note that `release-smoke.json` is missing and exits 0, as in CI;
  - `render_docs.py --check` passes.
- `git diff --check` and `openspec validate cite-product-naming-legacy-names --strict`: passed.
- Unavailable in the session: the `verify` job itself, which runs after the push.

The selector (`tools/select-tests.py main HEAD`, map SHA-256 `0ef556f5255e45fa60e794d8efad6eff0e90dae73c8b413eccfaff527ed5096e`), run on a commit of the working tree, selects the checks below.

```text
Unit tests: python3 -B tools/parallel_tests.py test_areas test_legacy_names test_propagate
Lint: compile with Python 3.9 (Rocky 9 image): tests/test_areas.py tests/test_legacy_names.py tools/legacy-names.py
Checks: git diff --check
        python3 -I tools/legacy-names.py
        openspec validate cite-product-naming-legacy-names --strict
```

Follow-up after closure:
- push hull-core and check that the `verify` job's "Static checks and release metadata validation" step passes.

## Kit installation from releases (`install-kits-from-releases`, 2026-12-13)

The ten kit READMEs now install the kit from its GitHub release:
- download the archive and `SHA256SUMS`;
- check the archive's own checksum line, and the attestation with `gh attestation verify` and the kit's release workflow as signer;
- extract it under `~/kits/` or `C:\Kits\`.

Upgrade and rollback install each version in its own directory. Working from a clone, the smoke tests, the host unit tests and the release steps move to `Maintainers: working from a clone`. `build.sh` and `build.ps1` stop with "the kit has no tests directory (...); move the kit into a subdirectory such as ~/kits/ (C:\Kits\) and run the build again" when the kit's parent has no `tests` directory, before writing any recipe.

`kit-ref-4` adds a README check to the kit packager. `package_kit.py`, in both packaging and `--check-version`, refuses a README that names an archive or download path of another release than `VERSION`, or none of `VERSION`. All ten kits adopt `kit-ref-4` and carry a README test and the new stop-message tests.

`docs/toolchains.md` already says to download a release, verify it as the kit's README describes, and build from the extracted archive. It still matches the kits' READMEs and is unchanged.

Checks ran on Linux `aarch64` with Python 3.11 and workspace-mounted scratch storage. Seven Haiku sub-agents ran the independent checks in parallel, each with its own top-level scratch directory, and each report was checked against its log. The container runs (PSScriptAnalyzer, the docgen in-image tests and the YAML parse) ran one after another on the session engine, and the Python 3.9 compile ran alone on it. The powershell kit's rerun after the fix below ran outside the sub-agents. "Previous `main`" below is the kit's `main` before this change (`HEAD~1` of the change commit), run from a scratch worktree.

- hull-core:
  - `python3 -B tools/parallel_tests.py test_kit_packaging`: 27 tests passed. The four new README cases fail against the previous packager.
  - Python 3.9.25 (local `docker.io/rockylinux/rockylinux` image): `package_kit.py` and `tests/test_kit_packaging.py` compile.
  - The four workflows under `.github/workflows/` and `toolchain-kit/.github/workflows/` parse with ruamel.yaml in the `docgen` toolchain image. The change does not touch them.
- Per kit:
  - checks: host unit tests, `build.ps1` tests with PowerShell 7.6 on Linux, PSScriptAnalyzer through `tools/powershell.sh`, `package_kit.py --check-version`, a packaging dry-run, and `git diff --check` of the change;
  - for every kit, `--check-version` and `git diff --check` passed, and PSScriptAnalyzer reported no finding;
  - results:

  | Kit | Host unit tests | `build.ps1` tests | Archive files |
  | --- | --- | --- | --- |
  | go | 27 passed | 13 passed | 9 |
  | jvm | 25 passed | 11 passed | 11 |
  | node | 26 passed | 11 passed | 9 |
  | python | 27 passed | 11 passed | 9 |
  | rust | 26 passed | 11 passed | 9 |
  | openspec | 79 passed | 12 passed, 2 skipped (Windows only) | 13 |
  | docgen | 45 run, 5 failed, 5 skipped; in-image pytest 75 passed, 2 skipped | 17 passed | 27 |
  | al2023-systemd | 57 run, 4 failed, 3 errors | 16 passed, 3 failed | 11 |
  | rocky9-systemd | 31 run, 2 failed | 11 passed | 10 |
  | powershell | 37 passed | 3 passed | 9 |

- Failures against previous `main`:
  - docgen: the 5 host failures are real image builds in `test_build.py` that cannot resolve `registry-1.docker.io` without network. The same five fail on previous `main`. The in-image pytest run follows the Makefile `test` target in `localhost/docgen:1.0.0`, without network, and `tests/test_readme.py` passes there (15 tests).
  - al2023-systemd: previous `main` fails the same 7 host tests (55 run) and the same 3 `build.ps1` cases (15 passed). They expect mirror files named for `x86_64` on this `aarch64` host.
  - rocky9-systemd: previous `main` fails the same 2 host tests (29 run). They are the sandbox container validation and the DNF mirror smoke, which need the session's container engine to accept them.
  - The single skip on previous `main` in these two kits is `test_sibling_reference_tag`, which needs a sibling hull-core checkout that the scratch worktree lacks.
- PSScriptAnalyzer found that the new powershell-kit test assigned `$buildPs1` and reached the copied script only through PowerShell's dynamic scoping. The fix, commit `07c2c39`, passes the script to the test helper explicitly. After it, the analyzer reports nothing, the 3 `build.ps1` tests pass, and the expected message still names the copied kit's path.
- Spike (task 3.1), with go-toolchain `main` (`6845a89`) under `env -i` and a scratch `HOME`:
  - `package_kit.py` packaged the kit into a scratch directory;
  - the README's checksum command, as written, printed `go-toolchain-v1.0.0.tar.gz: OK`;
  - extracted under `$HOME/kits/`, `./build.sh` exited 0, and the printed command, with `$HOME` read as `/home/me`, equals the README example `cd /home/me/kits/go-toolchain-v1.0.0 && hull-core --hull-toolchain add /home/me/.config/go-toolchain/go-1.27.5.json`;
  - extracted directly in a second scratch `HOME`, `./build.sh` exited 1 with the new stop message, and that `HOME` holds only the extracted kit.
- `git diff --check` and `openspec validate install-kits-from-releases --strict`: passed.
- Unavailable in the session, then run by the operator before archiving:
  - actionlint on the kit workflows, which the selector picks for the kit packager's area (no local image and no registry access in the session): the selected `podman run … docker.io/rhysd/actionlint:1.7.7` command exited 0 with no finding on an operator Linux host.
  - the docgen real builds (no network in the session): `python3 -B -m unittest discover -s tests/host -p 'test_build.py' -v` on a Rocky Linux 9 `x86_64` host with network passed the 5 tests that failed here (498 s).
  - the README download and verification steps (no GitHub access in the session), run as written against the published go-toolchain `v1.0.0` assets, whose archive still carries the previous README. The fresh directory was `~/kits-check`.
    - Rocky Linux 9 `x86_64` host:
      - `sha256sum -c -` printed `go-toolchain-v1.0.0.tar.gz: OK`;
      - `gh attestation verify` with `--signer-workflow` verified the archive (digest `sha256:26ffa25c05a8a99e4317fc89788ca71126b38d44986fa5d140d6e66bce0e8624`, signer workflow `release.yml@refs/tags/v1.0.0`);
      - after `tar -xzf`, `./build.sh` installed the `x86_64` recipe and printed the registration command in the README's form.
    - Apple Silicon macOS, with `shasum -a 256 -c`: the same result and digest, and `./build.sh` installed the `aarch64` recipe. The check line there omitted the trailing `-`, which `shasum` treats the same way.
    - Windows `x86_64`, PowerShell 7.7 and Windows PowerShell 5.1 (`5.1.26100.9818`), with the same output in both, in `C:\KitsCheck`: the README commands, with the URL and the archive name held in `$base` and `$zip` so that no pasted line wraps.
      - `Get-FileHash` matched the archive's `SHA256SUMS` line.
      - `gh attestation verify` verified the zip (digest `sha256:8d45a0f9c79715a5041efe3c8fdb058202492f574b35863d8781ab43fe502f23`, signer workflow `release.yml@refs/tags/v1.0.0`).
      - After `Expand-Archive`, `.\build.ps1` installed the `x86_64` recipe under `%LOCALAPPDATA%\go-toolchain` and printed the PowerShell registration commands in the README's form.
      - A first paste of the README's one-line `Invoke-WebRequest` lost its URL at a terminal line wrap, which PowerShell reports as a missing `-Uri` argument.
- On Windows with PowerShell 7.7, openspec-toolchain's `tests/build_ps1_tests.ps1` at the published `main` `de1a81e`, before this change, passed all 13 cases. Those include the UNC and read-only replacement cases, which are skipped here.
- At the change's commit `26b49f9`, the same tests passed all 14 cases on PowerShell 7.7.0 on Windows, including the new "A kit placed directly in the home directory without tests is refused".
- On Windows PowerShell 5.1 (`5.1.26100.9818`), the same tests at `26b49f9` passed 13 of 14 cases, including the new "A kit placed directly in the home directory without tests is refused".
  - "A rebuild replaces the recipe" failed with `files: openspec-2.3.0.json,openspec-2.3.0-bundle-0123456789ab.tar`. The build wrote exactly the two expected files, and the test compares them in ordinal order after a culture-sensitive `Sort-Object`.
  - Windows PowerShell 5.1 orders the hyphen differently, so this is a test defect.
  - The change does not touch that assertion, which is the same at `de1a81e`.
  - Commit `5c2f277` sorts the names with `[StringComparer]::Ordinal`. On Linux after it, the kit's `build.ps1` tests pass (12 passed, 2 skipped, including the rebuild case), PSScriptAnalyzer reports nothing, the 79 host tests pass, and the packaging dry-run writes 13 files.
  - On Windows PowerShell 5.1 (`5.1.26100.9818`) at `5c2f277`, the kit's `build.ps1` tests passed all 14 cases.

The selector (`tools/select-tests.py main HEAD`, map SHA-256 `c2c0403b1477b2fa3542432afe51811da0fa1289f1c1a31b347e62aaf96a2bc0`), run on a commit of the working tree, selects the checks below.

```text
Unit tests: python3 -B tools/parallel_tests.py test_kit_packaging
Lint: compile with Python 3.9 (Rocky 9 image): tests/test_kit_packaging.py toolchain-kit/.github/scripts/package_kit.py
Checks: git diff --check
        podman run --rm -v "$PWD/toolchain-kit:$PWD/toolchain-kit:ro" -w "$PWD/toolchain-kit" docker.io/rhysd/actionlint:1.7.7 -no-color .github/workflows/ci.yml .github/workflows/release.yml
        openspec validate install-kits-from-releases --strict
```

Follow-up after closure:
- push hull-core, `kit-ref-4` and the ten kits, and check each kit's `verify` job on GitHub;
- the kits' next releases update the README release names with `VERSION`, which the packager now enforces.

## Release archive self-check and operator smoke record (`verify-hull-release-archives`, 2026-12-13)

The shared packager now:
- refuses a payload whose Python files import a checkout module that the payload leaves out;
- verifies released archives from their extracted trees with `--verify-archives`: checksums, safe members, identical formats, the complete manifest, and `--hull-version` and `--hull-help` run offline;
- validates the operator smoke record `release-smoke.json` with `--check-smoke` and reports it with `--report-smoke`.

`ci.yml` reports the record and self-checks its dry-run archives. `release.yml` requires a valid record before packaging and self-checks the archives before attestation. `docs/propagation.md` describes the operator smoke on `x86_64` and `aarch64` and the post-publication check with the new `tools/verify-published-release.py`. That tool replaces the workspace root's unversioned `fetch-hull-releases.sh`, which was removed.

Checks ran on Linux `aarch64` with Python 3.11 and executable workspace-mounted test storage. Three Haiku sub-agents ran the unit runs in parallel, each with its own scratch directory, and each report was checked against its log. The branch and `main` runs of `test_launcher` and `test_setup` ran at the same time on the same host.

- `python3 -B tools/parallel_tests.py test_alignment test_areas test_propagate test_release_packaging test_verify_published_release test_macos_launcher` (without `/usr/local/bin` on `PATH`): 169 tests passed, 1 skipped (`test_areas`, which needs the `hull-ref-52` and `hull-ref-53` tags).
  - `test_release_packaging` holds the new import, self-check and smoke record cases.
  - The import cases fail against the previous packager.
  - The self-check cases cover a symlink, an absolute path, a `..` member and a member outside the stem, with nothing extracted; differing bytes, mode or paths between formats; a wrong checksum; an unexpected mode; and a missing manifest file, a wrong version line, a wrong help and mismatched metadata.
  - `test_verify_published_release` uses a fake `gh`. Its positive control shows that the archive's entry runs once checksums and attestations pass, and the failure cases show that it does not run before.
- `python3 -B tools/parallel_tests.py test_launcher test_setup`: 283 tests, 40 failures and 9 errors, 34 skipped. The same names fail with the same counts on an export of `main`: ineligible platform, undelegated `pids` controller, `mkfifo` and AF_UNIX denied in the session, missing SELinux labels, and engines that report `amd64`.
- Python 3.9.25 (local `docker.io/rockylinux/rockylinux` image): the four changed Python files compile, and `package_release.py --verify-archives` on the hull-core 1.1.0 dry-run archives passes there.
- Self-check on real payloads, with this checkout's packager:
  - `--output-dir`, then `--verify-archives`, passed for hull-core (87 files) and for the wrapper checkouts amber, jade and opal (88 files each) and cobalt, quartz and slate (89 files each);
  - `--verify-archives` passed on the published `v1.1.0` assets of the six wrappers, downloaded earlier into the workspace's `hull-releases/`.

  No temporary directory was left in the asset directories.
- `python3 -I tools/select-tests.py` on a commit that adds only `release-smoke.json` selects `git diff --check` and `package_release.py --report-smoke`.
- `git diff --check`, `python3 -I tools/render_docs.py --check` and `openspec validate verify-hull-release-archives --strict`: passed.
- Unavailable in the session:
  - actionlint and YAML parsing of the two workflows (no actionlint image, no registry access, no PyYAML here or in the docgen image). The workflow changes add one command line each inside existing `run:` blocks, and every action stays pinned by SHA.
  - `gh` and GitHub access, so `tools/verify-published-release.py` has not run against a real release.

The selector (`tools/select-tests.py main HEAD`, map SHA-256 `c2c0403b1477b2fa3542432afe51811da0fa1289f1c1a31b347e62aaf96a2bc0`), run on a commit of the working tree, selects the checks below.

```text
Unit tests: python3 -B tools/parallel_tests.py test_alignment test_areas test_launcher test_macos_launcher test_propagate test_release_packaging test_setup test_verify_published_release
Lint: compile with Python 3.9 (Rocky 9 image): .github/scripts/package_release.py tests/test_release_packaging.py tests/test_verify_published_release.py tools/verify-published-release.py
Checks: git diff --check
        python3 -I tools/render_docs.py --check
        openspec validate verify-hull-release-archives --strict
```

Follow-up after closure:
- run `tools/verify-published-release.py v1.1.0` for the seven products, and with `--kit` for one kit release, on a host with `gh` and GitHub access;
- check the `verify` job on GitHub after the push, which parses the workflows and runs the new self-check on x86_64;
- the wrappers adopt the shared `.github/` changes with the next `hull-ref-N`, and from then on each product release needs its own `release-smoke.json`.

## Family release specs in hull-core (`consolidate-family-release-specs`, 2026-12-13)

The five family-wide capabilities that lived in the unversioned workspace root `openspec/specs/` are now hull-core main specs under the same names: `family-product-release`, `reference-release-adoption`, `shared-runtime-base`, `product-naming` and `provider-mode-guidance`. Release-specific values in their scenarios became durable wording (design D2). In `github-releases`, "Repository release hygiene" replaces "Coordinated v1.0.0 repository hygiene", and the Purpose covers every Hull repository. The workspace root `openspec/` now holds only `README.md`, which points here, `config.yaml` and `changes/archive/`. The change archive keeps the original text in `root-specs/`. Checks ran on Linux `aarch64` with Python 3.11; no unit test is selected, so no sub-agent ran.

- `openspec validate consolidate-family-release-specs --strict`: passed.
- `openspec validate <spec> --strict --type spec` for the six specs the change touches: passed.
- `openspec validate --specs`: 33 specs passed. The warnings about long requirement text concern existing specs only.
- `diff` of each new main spec against its `root-specs/` copy: `product-naming`, `provider-mode-guidance` and `reference-release-adoption` are identical; `family-product-release` and `shared-runtime-base` differ only by the D2 edits. Each `root-specs/` copy matched the workspace file (`cmp`) before the workspace `specs/` was removed.
- `grep -nE 'v1\.1\.0|seven|sha256:[0-9a-f]{64}'` on the two generalized specs, and `grep -n six` on `github-releases`: no match.
- `git diff --check`: passed.

The selector (`tools/select-tests.py main HEAD`, map SHA-256 `16ccd3d9b948b49cae67e508747983639969f2160794491fdf36bb56cbd850a0`), run on a commit of the working tree, selects the checks below.

```text
Checks: git diff --check
        openspec validate consolidate-family-release-specs --strict
        openspec validate family-product-release --strict --type spec
        openspec validate github-releases --strict --type spec
        openspec validate product-naming --strict --type spec
        openspec validate provider-mode-guidance --strict --type spec
        openspec validate reference-release-adoption --strict --type spec
        openspec validate shared-runtime-base --strict --type spec
```

## Analyzer pin and toolchain docs (`align-toolchain-docs-and-pssa-pin`, 2026-12-13)

`tools/powershell.sh` selects the registered `powershell` toolchain image first. With `powershell-toolchain` v1.0.0, which ships PSScriptAnalyzer 1.25.0, the check failed closed in every session on its 1.24.0 pin (`The specified module 'PSScriptAnalyzer' with version '1.24.0' was not loaded`). The pin is now 1.25.0 in `tools/powershell.sh`, `.github/workflows/ci.yml` and `toolchain-kit/.github/workflows/ci.yml`, and `tests/test_powershell_tool.py` keeps the three pins equal and compares them with the sibling `powershell-toolchain/build.sh`. `docs/toolchains.md` drops the nonexistent Ubuntu kit, the repository count and the analyzer version, and links each kit's Releases. `kit-ref-3` carries the kit CI pin to the ten kits, whose READMEs now list `hull-opal` and name product releases instead of `hull-ref-N`.

Checks ran on Linux `aarch64` with Python 3.11 and executable workspace-mounted test storage. Independent runs went to parallel Haiku sub-agents and were checked against their logs; the kit lint runs shared the session container engine.

- `bash tools/powershell.sh .` with the registered `powershell` 1.0.0 image: exit 1 before the change, exit 0 after it (78 shim cases, no analyzer finding).
- `python3 -B tools/parallel_tests.py test_powershell_tool`: 12 tests passed. A real copy of the kit's `build.sh` set to 1.24.0 and a CI copy set to 1.24.0 were both reported; a missing sibling skips with its path.
- `python3 -B tools/parallel_tests.py test_alignment test_kit_packaging test_launcher test_macos_launcher test_powershell_tool test_propagate test_release_packaging test_render_docs test_setup` (without `/usr/local/bin` on `PATH`): 453 tests, 40 failures and 9 errors, 34 skipped. All 49 are in `test_launcher` and `test_setup` and fail with the same names on `main` (283 tests in those two modules there): ineligible platform, undelegated `pids` controller, `mkfifo` and AF_UNIX denied in the session, missing SELinux labels, and engines that report `amd64`.
- `python3 -B tools/parallel_tests.py test_render_docs test_toolchains`: 98 tests, one failure, `test_launch_env_labels_only_a_library_it_creates_on_selinux_engines`, which fails the same way on `main`.
- Python 3.9.25 (local `docker.io/rockylinux/rockylinux` image): `tests/test_powershell_tool.py` parses and imports. The module now uses `from __future__ import annotations`; it already had `X | None` annotations that Python 3.9 cannot evaluate.
- `python3 -I tools/render_docs.py --check`, `git diff --check` and `openspec validate align-toolchain-docs-and-pssa-pin --strict`: passed.
- ShellCheck and actionlint: unavailable in the session (no local image and no registry access). The shell and workflow changes only replace the pinned version and hash.
- Kits on `kit-ref-3`: `tests/test_reference_copy.py` passes in all ten; `bash tools/powershell.sh <kit>` exits 0 without findings in all ten. Host unit tests: go 25, jvm 23, node 24, openspec 77, powershell 35, python 25 and rust 24 passed; docgen 49 passed and 6 skipped in its image (`pytest`, run as the session user). al2023 has 7 failing cases and rocky9 2, and they fail identically on `main` with `HULL_REFERENCE_DIR` set: they expect the x86_64 artefacts or digest where this `aarch64` session selects the aarch64 ones. The README tests changed here pass in every kit.

Known state: the wrappers' CI keeps the 1.24.0 pin until they adopt the next `hull-ref-N`. Their CI downloads its own pinned package, and their session check uses this repository's `tools/powershell.sh`, which already carries 1.25.0. `docs/toolchains.md` in the wrappers and in the published `v1.1.0` archives keeps the old table until that adoption and the next product release.

The selector (`tools/select-tests.py main HEAD`, map SHA-256 `16ccd3d9b948b49cae67e508747983639969f2160794491fdf36bb56cbd850a0`) selects the checks below.

```text
Unit tests: python3 -B tools/parallel_tests.py test_alignment test_kit_packaging test_launcher test_macos_launcher test_powershell_tool test_propagate test_release_packaging test_render_docs test_setup
Lint: bash tools/shellcheck.sh .
      bash tools/powershell.sh .
      compile with Python 3.9 (Rocky 9 image): tests/test_powershell_tool.py
Checks: git diff --check
        python3 -I tools/render_docs.py --check
        actionlint on toolchain-kit/.github/workflows/ci.yml and release.yml
        openspec validate align-toolchain-docs-and-pssa-pin --strict
```

Follow-up after closure: push hull-core, `kit-ref-3` and the ten kits, and check each kit's `verify` job on GitHub, which also runs ShellCheck, PSScriptAnalyzer 1.25.0 and the unit tests on x86_64.

## Build script inputs in the kit archives (`check-kit-archive-build-files`, 2026-12-13)

The `openspec-toolchain` v1.0.0 archives omitted `tools/bundle.py`, so `build.sh` failed from them with `No module named 'bundle'`. The packager now refuses a payload that leaves out a tracked file which `build.sh` or `build.ps1` references. Checks ran on Linux `aarch64` with Python 3.11 and executable workspace-mounted test storage:

- `python3 -B tools/parallel_tests.py test_kit_packaging`: 23 tests passed, including the new reference cases (literal path, backslash path, quoted directory and name, `include` override, unrelated names).
- Python 3.9 syntax check (Python 3.9.25 in the local `docker.io/rockylinux/rockylinux` image) of `package_kit.py` and `test_kit_packaging.py`: passed.
- `git diff --check` and `openspec validate check-kit-archive-build-files --strict`: passed.
- actionlint: unavailable in the session (no local image and no registry access). The workflows are unchanged.
- Spike on the ten kit checkouts: no file flagged. `openspec-toolchain` with its v1.0.0 `release.json` flags `tools/bundle.py`.

The selector (`tools/select-tests.py`, map SHA-256 `16ccd3d9b948b49cae67e508747983639969f2160794491fdf36bb56cbd850a0`) selects the checks below.

```text
Unit tests: python3 -B tools/parallel_tests.py test_kit_packaging
Lint: compile with Python 3.9 (Rocky 9 image): tests/test_kit_packaging.py toolchain-kit/.github/scripts/package_kit.py
Checks: git diff --check
        actionlint on toolchain-kit/.github/workflows/ci.yml and release.yml
```

## Read-only Windows recipes in the toolchain kits (`fix-kit-windows-recipe-permissions`, 2026-12-11)

The operator's Windows x86_64 run refused the recipes of go, rust and al2023-systemd with "Toolchain recipe must be owned by caller or root and not group/other writable"; only openspec-toolchain, fixed on 2026-12-09, registered. The fix commits are go `adeea44`, node `ec8b8f4`, python `7e23de8`, rust `567a549`, jvm `d3c69a7`, powershell `c6c7388`, al2023-systemd `0fdd6ba`, rocky9-systemd `f9ce952` and docgen `141ae83`. Checks ran on Linux `aarch64` in the arm64 `localhost/powershell:1.0.0` image (PSScriptAnalyzer 1.24.0, non-root user). Haiku sub-agents ran them in parallel, and the failures were checked again directly:

- PSScriptAnalyzer on `build.ps1` and the PowerShell tests of the nine kits: no findings.
- PowerShell tests: go 12, node, python, rust, jvm and rocky9-systemd 10 each, and powershell 2 passed with no failures. The new read-only rebuild case passes, but its attribute checks run only on Windows. al2023-systemd had 14 passed and 4 failed, and docgen 8 failed. These are the host-dependent failures recorded for `kit-ref-1` (default aarch64 architecture; `python3` missing from the image).
- Python unit tests: unchanged by the fix. The smoke-script cases that fail in this sandbox (no executable temporary directory, no loopback mirror, no session Podman) fail the same way on the previous commit.

The Windows behavior itself (attribute set, rebuild over a read-only recipe, `--hull-toolchain add` accepting the recipe) is verified only by the operator on Windows (change task 2.1).

## Toolchain kit release files (`add-toolchain-github-releases`, 2026-12-11)

`toolchain-kit/` adds the shared kit CI and release workflows and the kit packager, with `tools/propagate_kit.py` for the `kit-ref-N` copy. Checks ran on Linux `aarch64` with Python 3.11.2 and executable workspace-mounted test storage. Two Haiku sub-agents ran them in parallel, and their reports were checked against the command output.

- `python3 -B tools/parallel_tests.py test_areas test_kit_packaging test_propagate`: 88 tests passed, 1 skipped (`test_reference_range_and_json` needs the `hull-ref-52`/`hull-ref-53` tags).
- actionlint 1.7.7 (container `docker.io/rhysd/actionlint:1.7.7`) on both kit workflows: no findings.
- Python 3.9 syntax check (`python:3.9-slim`) of `package_kit.py` and `test_kit_packaging.py`: passed.
- `git diff --check`, `tools/render_docs.py --check`, `openspec validate add-toolchain-github-releases --strict`: passed.
- Trial packaging of the go, al2023-systemd, docgen and openspec kits from clean clones: archives built, and links to repository-only files rewritten to commit-pinned GitHub URLs.

Kit adoption of `kit-ref-1` (`19e67e5`): every kit's full local suite ran in parallel through Haiku sub-agents. The suite covers the whitespace check, metadata, unit tests (one `unittest discover` per file, as in CI), ShellCheck, PSScriptAnalyzer 1.24.0, the PowerShell tests as a non-root user in the arm64 `localhost/powershell:1.0.0` image, and two packaging runs with equal `SHA256SUMS`. go, node, python, rust, jvm, openspec and powershell passed every step. The remaining failures depend on the host and were already present before the adoption:

- al2023-systemd unit tests and four PowerShell tests: without an explicit architecture, `build.sh` and `build.ps1` use the host architecture (aarch64 here), and the tests expect x86_64 output.
- rocky9-systemd `test_smoke_dnf_mirror_*`: the script picks the aarch64 image digest on this host. The `SandboxCrossValidationTests` cases of both systemd kits fail only with the sibling hull-core checkout, which CI does not have, so CI skips them.
- docgen PowerShell tests: the fake Podman machine runs `build.sh`, which needs `python3`, missing from the PowerShell image.

The x86_64 GitHub runner is the reference for these cases, verified by change task 5.2. The adoption fixed two problems that the new kit CI would have reported. Some test helpers in go, jvm, powershell, al2023 and docgen tripped PSScriptAnalyzer: unused `$work` parameters, an unused variable, and state-changing verbs. The powershell UNC test now runs only on Windows.

The kit workflows run only on GitHub, so they are verified after the kit `main` branches are pushed (change tasks 5.2 and 5.4).

The selector (`tools/select-tests.py`, map SHA-256 `16ccd3d9b948b49cae67e508747983639969f2160794491fdf36bb56cbd850a0`) selects the checks below.

```text
Unit tests: python3 -B tools/parallel_tests.py test_areas test_kit_packaging test_propagate
Lint: compile with Python 3.9 (Rocky 9 image): tests/test_kit_packaging.py toolchain-kit/.github/scripts/package_kit.py tools/propagate_kit.py
Checks: git diff --check
        actionlint on toolchain-kit/.github/workflows
        openspec validate add-toolchain-github-releases --strict
```

## Node.js 22.24.0 runtime base (2026-12-10)

The root `Containerfile` pins the multi-platform index `sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070`. The Docker Registry configs for `linux/amd64` and `linux/arm64` both report Node.js 22.24.0.

The credential-free `python3 -B -m unittest tests.test_image_pins tests.test_alignment` run passed **39 tests**. The shared base digest was the only change in the root recipe.

The synthetic stale-image case `test_image_freshness_and_build_arguments` passed with a private executable fixture directory on the workspace mount. It verifies stale-image rejection and the maintenance build arguments.

The Linux arm64 session exposes its rootless Podman service over TCP. `HULL_CORE_NETWORK=unrestricted HULL_CORE_MAINTENANCE=1 ./hull-core.sh --hull-build` exited before the pull because the launcher requires local Podman or a same-host Unix socket. The local engine probe also lacked subordinate UID/GID mappings and writable CNI configuration. On a supported host, repeat the maintenance rebuild and verify `node --version` reports `v22.24.0`, then run `bash tests/run-runtime.sh` (including image smoke) and `bash tests/run-runtime.sh --qualification` for the supported restricted modes.

The selector (`tools/select-tests.py`, map SHA-256 `1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`) selects the checks below for these changes. The macOS launcher and release packaging suites passed all 49 cases. The workspace release record reports the launcher and setup comparisons against the pre-update candidate. The two real runner modes could not start without the rebuilt runtime image.

```text
Images: localhost/hull-core:latest
Unit tests: python3 -B tools/parallel_tests.py test_alignment test_image_pins test_launcher test_macos_launcher test_release_packaging test_setup
Checks: git diff --check
Runner modes: bash tests/run-runtime.sh --wrapper
              bash tests/run-runtime.sh
```

## Release `hull-ref-15` (2026-12-10)

Candidate `b64eba9325c878920e871a63f256f40b013513d4` includes the shared
traffic-log follow fix and the release archive documentation fix. Validation
ran on Linux `aarch64` with Python 3.11.2, executable workspace-mounted test
storage and a shared rootless TCP Podman service (client 4.3.1, server 6.2.0,
`cgroupfs`). The prior section for each fix records its targeted tests and
the comparisons against a clean baseline.

Selector (`python3 -I -B tools/select-tests.py --tag hull-ref-14`):

```text
23 changed paths since hull-ref-14 (working tree), tier tag
Images:
  localhost/hull-core:latest
  localhost/hull-core-guard-toolchain:development
Unit tests:
  python3 -B tools/parallel_tests.py
Lint:
  compile with Python 3.9 (Rocky 9 image): .github/scripts/package_release.py setup/netlog.py tests/test_netlog.py tests/test_release_packaging.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  openspec validate egress-traffic-log --strict --type spec
  openspec validate github-releases --strict --type spec
Runner modes:
  bash tests/run-runtime.sh --setup
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh --wrapper
  bash tests/run-runtime.sh --network
map sha256 1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4
```

| Check | Result |
| --- | --- |
| Full selector unit suite | Interrupted when the workers stalled without printing a final summary. The log recorded 845 passes, 141 skips, 34 failures and 16 errors. Reports include denied Unix socket fixtures and failures in launcher, setup, session, toolchain and PowerShell checks in this environment. Full-suite verification remains pending on a supported host. |
| Focused propagation, alignment and fix suites | `test_netlog` passed 16 tests, `test_release_packaging` passed 10, `test_propagate` passed 42 and `test_alignment` passed 30. The traffic-log fix's earlier launcher and setup comparison recorded the same failures and errors on a clean baseline. |
| Python 3.9 compilation | All four files compiled on Python 3.9.25 in cached Rocky Linux 9 image `21dfb2320b56`, using the shared service, a read-only checkout bind and `--network=none`. |
| Static checks and strict OpenSpec | `git diff --check`, rendered documentation, and strict checks for `egress-traffic-log` and `github-releases` passed. |
| Core candidate archives | The CI-equivalent dry-run at `b64eba9` produced both archives with valid `SHA256SUMS`. The 87 files, including 10 Markdown documents, matched byte for byte between the formats. Local guide links resolved and repository-only links named the tested source commit. |
| Runner modes | `--setup`, `--setup-runtime`, `--qualification`, `--wrapper` and `--network` ran serially through the shared session service. Each exited `125` before test discovery because `localhost/hull-core:latest` was absent and the localhost registry refused the connection. |

The reference inventory changes comprise `.github/scripts/package_release.py`,
`setup/netlog.py`, `tests/test_netlog.py` and `tests/test_release_packaging.py`.
All six wrapper dry-runs from `hull-ref-14` to the initial candidate found
those same changes, with no additions or removals.

### Family adoption closure

The workspace archived `adopt-next-hull-reference` with all 11 tasks complete
and synchronized `reference-release-adoption`. All six wrappers pin the
annotated `hull-ref-15` tag at `c16ab0d4b013739314ed63e83b72dedc8f7f7211`.
Their manifests cover all 121 shared files with matching hashes, contents and
modes. The seven parity tables match and retain earlier runtime results.

The CI packaging dry-run passed for both archive formats and `SHA256SUMS` on
the tagged reference and the following local `main` revisions. The archives
included the README-linked guides and their local links resolved. Pinned
documentation links were verified against the named source commits.

| Repository | Verified revision |
| --- | --- |
| `hull-core` | `894c758d0c0e8635574d6acda170f9973197e945` |
| `hull-amber` | `064efb83bd29faa676869bc2a9071da2c27dcfa3` |
| `hull-cobalt` | `a9ca26f6e0baec33e205227cae8d599a72021ebc` |
| `hull-jade` | `de39868a780ab3f5d829c7472cabd08ac4f61484` |
| `hull-opal` | `c13ccc8fd574d941b708ea4b3511fea25c21c3da` |
| `hull-quartz` | `aba5834e65f07df997b442827290a93ef167f14e` |
| `hull-slate` | `fbe42d47c5ac2b7ff5a7d4e2ae8506ddce64541e` |

Each wrapper reported 61 unit cases with one skip. Reference copy, alignment,
profile, legacy-name and rendered-guide checks passed. The wrapper runner
modes stopped before discovery because the images were missing or the session
denied access to the runner's Podman Unix socket.

Follow-up after closure:

- Confirm the new reference tag and the historical `hull-ref-12` inventory on
  `origin` before publication. SSH was unavailable and the unauthenticated HTTPS
  fallback returned HTTP 502 at the proxy. The historical tag peels locally to
  `48fa126e3ee389b7012e8659591aa3aa975ce750`.
- Run the full release checks on native Linux and WSL with the prepared runtime
  and guard images and the documented same-host rootless service.

## Traffic log follow through shutdown (`fix-netlog-follow-session-tail`, 2026-12-10)

Validation ran on the working tree at base commit
`58b7c82672825cabb6d9b42639a9f49b6a1addd6` in the Linux `aarch64` session
(`7.2.11-300.fc45.aarch64`, Python 3.11.2). The working tree and the clean
`git archive HEAD` comparison used separate executable `HULL_TEST_TMPDIR`
directories on the workspace mount.

The working-tree selector (`python3 -I -B tools/select-tests.py`) reported:

```text
8 changed paths since HEAD (working tree), tier default
Images:
  localhost/hull-core:latest
  localhost/hull-core-guard-toolchain:development
Unit tests:
  python3 -B tools/parallel_tests.py test_launcher test_netlog test_setup test_setup_wrapper
Lint:
  compile with Python 3.9 (Rocky 9 image): setup/netlog.py tests/test_netlog.py
Checks:
  git diff --check
  openspec validate fix-netlog-follow-session-tail --strict
Runner modes:
  bash tests/run-runtime.sh --setup
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh --wrapper
  bash tests/run-runtime.sh --network
map sha256 1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4
```

| Check | Result |
| --- | --- |
| `PYTHONPATH="$PWD/tests" python3 -B -m unittest tests.test_netlog` | All 16 tests passed. Before the fix, the deterministic handoff test missed both final records in readable and JSON output. |
| Selector unit suite | The working tree ran 310 tests and clean `HEAD` ran 305. The same 40 failures, 9 errors and 34 skips occurred in both. The matching failure and error IDs include subtests. The diagnostics cover `amd64` fixtures on `aarch64`, unavailable Unix sockets, FIFO permission failures, SELinux expectations and file replacement errors. |
| Targeted launcher tests | All three existing netlog shutdown cases passed in cached Rocky Linux 9 image `21dfb2320b56` with disposable tmpfs and the fake engine reporting the native architecture. They covered retention and rotation, CLI dispatch and session selection, and preservation of statuses `0` and `7` on retention failure. |
| Python 3.9 compilation | Both changed Python files compiled with Python 3.9.25 in cached Rocky Linux 9 image `21dfb2320b56`. |
| Static checks | `git diff --check` and `openspec validate fix-netlog-follow-session-tail --strict` passed. |
| Runner modes | All five were attempted serially through the session engine. Each exited `125` before container startup because `localhost/hull-core:latest` was absent and the localhost registry refused the connection. The targeted launcher tests and Python compilation used the same engine with `--network=none`. |

Follow-up after closure:

- Run the selected modes in full on native Linux and WSL for the next reference
  release, with the prepared images and a same-host rootless Unix service.
  Recheck the launcher and setup cases that failed in the working session.
- Carry the fix through reference adoption and verify the six wrappers using
  the adoption checklist.

## Release archive documentation (`fix-release-archive-documentation`, 2026-12-10)

Validation ran in the Linux `aarch64` working session with Python 3.11.2
and Git 2.39.5. The host test runs used separate executable
`HULL_TEST_TMPDIR` directories on the workspace mount, with cleanup after
the runs. The archive checks and the source lookup ran offline.

The working-tree selector (`python3 -I -B tools/select-tests.py`) selected
the default tier.

```text
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_launcher test_macos_launcher test_release_packaging test_setup
Lint:
  compile with Python 3.9 (Rocky 9 image): .github/scripts/package_release.py tests/test_release_packaging.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  openspec validate fix-release-archive-documentation --strict
map sha256 1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4
```

| Check | Result |
| --- | --- |
| `test_alignment` and `test_release_packaging` | 40 passed with four workers and the GitHub checkout environment simulated. |
| `test_macos_launcher` | 39 passed with four workers. |
| `test_launcher` | 160 tests in 72.7 seconds with four workers. The runner reported 39 failures and 34 skips, including subtests. Three cases reproduced on a clean export of `HEAD`: `test_offline_launch_reports_inactive_acls_without_a_gateway` and `test_restricted_environment_and_application` rejected the restricted platform, and `test_failed_signal_delivery_still_removes_owned_container` failed with `mkfifo: Permission denied`. Full coverage remains unavailable in this session. |
| `test_setup` | 123 cases with two workers. The same SELinux failure and nine errors reproduced on a clean export of `HEAD`. The errors cover the amd64 fixture on an aarch64 host, denied `AF_UNIX` sockets and file replacement errors in the session filesystem. Full coverage remains unavailable in this session. |
| Python 3.9 compilation | Passed for the packager and packaging tests on Python 3.9.25, using the cached Rocky 9 image `21dfb2320b56` with a read-only checkout mount and `--network=none`. |
| Static checks | `git diff --check`, rendered documentation, the legacy-name scan, and strict validation of the change and `github-releases` passed. |
| Core packaging | The CI `--output-dir` command and the `--tag v1.0.0` path produced byte-identical outputs with valid `SHA256SUMS`. Both formats contain 87 members, including 10 Markdown documents, with identical contents and modes. Non-documentation payload matches the previous packager. The README's Linux guide link is local and repository-only references use the exact source commit. |

Five historical links in the common parity rows now name the commits and
repositories that contain the evidence. The preview copies use those same rows.

### Wrapper adoption preview

The simulated GitHub dry-run, the `--tag v1.0.0` path and a replay using each
checkout's local origin produced identical archives and checksums. The SHA-256
checks passed for each build. TAR and ZIP agreed on member paths, bytes and
modes, and the runtime payload matched the baseline archives. Each new guide
stayed relative in the README and converted repository-only links used the
corresponding preview commit. The preview commits and their archives were
temporary.

| Wrapper | Preview commit | Members | Markdown |
| --- | --- | ---: | ---: |
| Amber | `1936d936ee655abf69d43a5afebf82fa1ddc173a` | 88 | 11 |
| Cobalt | `3e072f04409149bad650544d247fa6a87ba6cceb` | 89 | 11 |
| Jade | `18e699ce28571075d9dacbab8555b24d204fa2e8` | 88 | 11 |
| Opal | `4889b29fb1b20a1bfe48175d20cebd086002aeb3` | 88 | 11 |
| Quartz | `17cb34c47c4bfef6f4bc5f3349cd9635db159756` | 89 | 11 |
| Slate | `3feac0784ece2718934ff65a84c5d475dc1cc32b` | 89 | 12 |

The preview copies retain the current product `VERSION` and apply the following
wrapper-owned documentation corrections for the later adoption:

- All six wrappers use the core parity rows with the corrected evidence links.
- Cobalt links its authentication guidance in `docs/setup.md` to
  `antigravity.md#authentication-and-persistent-state`.
- Slate links its desktop instructions in `docs/setup.md` to
  `#desktop-podman-machine-setup`.
- Opal uses `validation.md` as the link target in `docs/rovo-dev.md`. Its
  setup and network guides link to its local `rovo-dev-wrapper` spec and
  Core's `container-setup`, `network-egress` and `host-ca-trust` specs at
  `c0888449eae94fa1eeb156a25b47fef3805bf1b2`. Its setup guide supplies the
  dependency-mirror heading linked by the rendered guide and points to
  `mirrors.md#managing-mirror-profiles`.

Follow-up after closure:

- Carry the shared packager and tests through reference adoption, apply the
  wrapper-owned preview corrections and verify both archives from the exact
  adopted commits in GitHub CI.
- Re-run the affected launcher and setup suites on a supported host.

## Release `hull-ref-14` (2026-12-10)

Validation in the working session on Linux `aarch64` (container session),
Python 3.11.2, rootless Podman 4.3.1 with `crun` and the `cgroupfs` cgroup
manager. `HULL_TEST_TMPDIR` pointed at a new private directory on the workspace
mount; `/tmp`, `/var/tmp` and `/hull-home/.cache` are `noexec` here.

Selector (`python3 -I tools/select-tests.py --tag hull-ref-13`), 15 changed
paths since the tag (working tree), tier tag, `map sha256
1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`:

```text
Unit tests:
  python3 -B tools/parallel_tests.py
Lint:
  compile with Python 3.9 (Rocky 9 image): tests/test_propagate.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  openspec validate release-hull-ref-14 --strict
  openspec validate github-releases --strict --type spec
map sha256 1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4
```

| Check | Result |
| --- | --- |
| `python3 -B tools/parallel_tests.py` | Interrupted after 1024 emitted records (832 ok, 33 FAIL, 18 ERROR, 141 skip): the workers blocked and the runner never printed a final summary. Failures were in `test_launcher` (26), `test_setup` (12), `test_qualification` (7), `test_session` (4), `test_toolchains` and `test_mirror_validate`; none names a file changed since the tag. Isolation confirmed session causes: `socket.AF_UNIX` `PermissionError: [Errno 1] Operation not permitted`, a `native-aarch64-v1` guard identity where an x86_64 filter was expected, and a SELinux label-list difference. Follow-up on a supported host. |
| Compile with Python 3.9 (Rocky 9 image): `tests/test_propagate.py` | Passed: `Python 3.9.25`, `COMPILE_OK`, cached image `21dfb2320b56` with `--network=none`. |
| `git diff --check` | Passed (exit 0). |
| `python3 -I tools/render_docs.py --check` | Passed (exit 0). |
| `openspec validate release-hull-ref-14 --strict` | Passed; the change declares no spec-level deltas (zero accepted). |
| `openspec validate github-releases --strict --type spec` | Passed. |
| Focused historical inventory: `python3 -B -m unittest tests.test_propagate.RealSharedInventory.test_old_tag_inventory_is_readable` | Passed: 1/1, reading 103 shared files and 41 shared tests from `refs/tags/hull-ref-12`. |

Prior evidence: the `harden-github-publication` section below records the
candidate's own working-session checks (the seven selected modules, Python 3.9
compilation of `tests/test_propagate.py`, static checks, the focused historical
inventory test and the documented publication commands). No mode that ran
failed because of this release.

Shared-file scope: six `tools/propagate.py` dry runs against candidate
`6f2b9606ff84d296c1bf1e8c6e452303a796dc0a` all listed `.github/workflows/ci.yml`
as the sole modified shared file, with no additions or removals.
`git diff hull-ref-13 <candidate>` confirms it is the only shared-code change;
the other changed paths are documentation, `tests/test_propagate.py` and OpenSpec
records. The candidate's `.github/workflows/ci.yml` has `fetch-depth: 0`.

The annotated `hull-ref-14` tag was created on the prepared release commit
`c0888449eae94fa1eeb156a25b47fef3805bf1b2` after a diff confirmed the shared
inventory still matches the candidate merge. `git cat-file -t
refs/tags/hull-ref-14` returns `tag`, `git rev-parse
'refs/tags/hull-ref-14^{commit}'` returns that commit, and the tagged
`.github/workflows/ci.yml` contains `fetch-depth: 0`.

Final family check (2026-12-10): all six wrappers pin `hull-ref-14` and its
peeled commit `c0888449eae94fa1eeb156a25b47fef3805bf1b2`; all seven manifests
cover the tag's 121 shared files with matching hashes, the seven-row parity table
is identical in all seven repositories, and `.github/workflows/ci.yml` has the
same SHA-256 (`5159cf8871a111942176a100b0affb4e4e8fde919457bd549523a51f851c8da0`)
in all seven and matches the tagged blob. Each wrapper's adoption ran its session
checklist (61 tests, one skipped; legacy names clean) and was merged into local
`main`. Host runners and GitHub publication remain follow-up after closure.

Follow-up after closure (pending):

- Confirm the annotated `hull-ref-12` tag on the GitHub remote and compare its peeled commit with `48fa126e3ee389b7012e8659591aa3aa975ce750`; publish it if absent and investigate a mismatch. This session cannot reach `origin` (`cannot run ssh: No such file or directory`).
- Verify the repaired `verify` job and the `Release packaging dry-run` step on a GitHub pull request and on `main`, and make the `verify` check required for `main` in this repository and each wrapper.
- Run the `python3 -I tools/select-tests.py --full` modes, a complete `python3 -B tools/parallel_tests.py`, `tools/shellcheck.sh .` and `tools/powershell.sh .` on native Linux/WSL, `tools/windows-validate.ps1` on Windows PowerShell 5.1, and the Apple Silicon checklist.
- Follow the maintainer's publication procedure for the reference tag and the six adoption branches, then verify the shared `verify` jobs and required checks for `main` in all seven repositories.
- Run the full-tier native WSL and Linux release modes in the reference and the adoption runner for each wrapper after publication.

## Hardened GitHub publication (`harden-github-publication`, 2026-12-09)

Validation in the working session on Linux `aarch64` (container session),
Python 3.11.2, rootless Podman 4.3.1 with `crun` and the `cgroupfs` cgroup
manager. `HULL_TEST_TMPDIR` pointed at a new private directory on the workspace
mount and was removed afterwards; `/tmp`, `/var/tmp` and `/hull-home/.cache`
are `noexec` here.

Selector (`python3 -I tools/select-tests.py`), 8 changed paths since HEAD, tier
default, `map sha256
1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`:

```text
Unit tests:
  python3 -B tools/parallel_tests.py test_adoption_run test_alignment test_launcher test_macos_launcher test_propagate test_release_packaging test_setup
Lint:
  compile with Python 3.9 (Rocky 9 image): tests/test_propagate.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  openspec validate harden-github-publication --strict
map sha256 1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4
```

| Check | Result |
| --- | --- |
| `python3 -B tools/parallel_tests.py` (the seven selected modules) | Ran 405 tests in 77.6 s with 4 workers: 40 failures, 13 errors, 34 skips. No failure names a file changed by this change: the emitted causes are session limits (`ineligible restricted platform; require native Linux x86_64 or aarch64, rootless same-host Unix Netavark/Podman >= 4.9 ... usable Landlock ABI >= 3`, `mkfifo ... Permission denied`, `PermissionError` writing `/hull-home/.cache/.fixture-agent-setup-*`, `AF_UNIX unavailable`). The selected modules were rerun in isolation below. |
| Isolation: `python3 -B -m unittest discover -s tests -p 'test_adoption_run.py'` | Passed: 8/8. |
| Isolation: `tests.test_alignment` | Passed: 30/30. |
| Isolation: `tests.test_propagate` | Passed: 42/42, including the exact-tag historical inventory test. |
| Isolation: `tests.test_macos_launcher` | Passed: 39/39. |
| Isolation: `tests.test_release_packaging` | Passed: 3/3. |
| Isolation: `tests.test_launcher` | Unavailable in this session in full: 160 tests, 39 failures, 34 skips, all `ineligible restricted platform` (architecture, Netavark/Podman version, Landlock and qualification) or `mkfifo ... Permission denied` in the test temp directory. No failure names a file changed by this change. Follow-up on a supported host. |
| Isolation: `tests.test_setup` | Unavailable in this session in full: 123 tests, 1 failure, 13 errors from `PermissionError` on `/hull-home/.cache/.fixture-agent-setup-*`, `AF_UNIX`/`Operation not permitted`, and pinned amd64 images with `no verified native Linux aarch64 variant`. No failure names a file changed by this change. Follow-up on a supported host. |
| Compile with Python 3.9 (Rocky 9 image): `tests/test_propagate.py` | Passed: `Python 3.9.25`, `COMPILE_OK` using the cached `21dfb2320b56` image with `--network=none` (bytecode written under `/tmp` because the checkout is read-only). |
| `git diff --check` | Passed (exit 0). |
| `python3 -I tools/render_docs.py --check` | Passed (exit 0). |
| `openspec validate harden-github-publication --strict` | Passed. |

Task reproductions in this session:

- CI entry points: `.github/workflows/ci.yml` has one `verify` checkout with
  `fetch-depth: 0`, shared by push to `main`, pull requests and the
  `workflow_call` used by `release.yml`; the `release` job already fetches full
  depth. A scratch repository with `origin` at this checkout, a full fetch and
  a detached checkout of event commit `2353e88b39ef9af0ae821ddd0fb86bb99693eb6f`
  ended at that commit and resolved `refs/tags/hull-ref-12^{tree}` to
  `59a195339abde98a051d4d31ea18b4ea509bf204`.
- Focused historical test: the candidate tree with the reference tag passed
  `python3 -B -m unittest tests.test_propagate.RealSharedInventory.test_old_tag_inventory_is_readable`,
  with the inventory assertions (103 shared files, 41 shared tests). Without
  the tag the same check failed with `historical inventory input
  refs/tags/hull-ref-12 is unavailable`, naming
  `git ls-remote --exit-code origin 'refs/tags/hull-ref-12^{}'` and
  `git fetch origin 'refs/tags/hull-ref-12:refs/tags/hull-ref-12'`.
- Documented publication commands: against a scratch origin, `ls-remote
  --exit-code origin 'refs/tags/hull-ref-12^{}'` and the local `rev-parse`
  peeled to the same commit, fetching a deleted local tag restored its tree,
  `merge-base --is-ancestor <candidate> origin/main` returned 0, `ls-remote
  --exit-code origin main` printed the published tip, and a missing tag made
  the `ls-remote` exit nonzero. The documented `verify` job, `Release
  packaging dry-run` step, `--check-tag`, `needs: verify` and `--verify-tag`
  match the two workflows.

Follow-up after closure (pending):

- Confirm the annotated `hull-ref-12` tag on the GitHub remote and compare its
  peeled commit with `48fa126e3ee389b7012e8659591aa3aa975ce750`; publish the
  verified tag if absent and investigate a mismatch.
- Verify the repaired `verify` job on a GitHub pull request and on `main`,
  including the packaging dry-run, and configure the GitHub Actions `verify`
  check as required for `main` in this repository and each wrapper.
- Publish the next reference tag and adopt it in all six wrappers with
  `tools/propagate.py` (dry runs first), recording each adoption's checks.
- On the next product release, verify the exact tag candidate's successful
  `main` CI, the tag-triggered `verify` before publication, the archives,
  `SHA256SUMS`, provenance attestations and release notes; record the GitHub
  results here.

## Release `hull-ref-13` / reference preparation (`prepare-hull-ref-13`, 2026-12-09)

Validation in the working session on Linux `aarch64` (container session),
Python 3.11.2, rootless Podman 4.3.1 with `crun` and the `cgroupfs` cgroup
manager. `HULL_TEST_TMPDIR` points at a private directory on the workspace
mount; `/tmp` and `/hull-home/.cache` are `noexec` here.

Selector (`python3 -I tools/select-tests.py --tag hull-ref-12`), 153 changed
paths since the tag, tier tag, `map sha256
1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4`:

```text
Images:
  localhost/hull-core:latest
  localhost/hull-core-guard-toolchain:development
Prepare:
  podman build --pull=never --tag localhost/hull-core-engine:latest launcher/engine
Unit tests:
  python3 -B tools/parallel_tests.py
Lint:
  bash tools/shellcheck.sh .
  bash tools/powershell.sh .
  compile with Python 3.9 (Rocky 9 image): [the changed .py files]
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  python3 -I tools/legacy-names.py
  openspec validate <twelve specs> --strict --type spec
Runner modes:
  --setup, --setup-runtime, --qualification, --wrapper, default,
  --network-feasibility, --network-policy, --mux, --guard, --network
Manual:
  Darwin dispatch on Apple Silicon and the Windows PowerShell 5.1 validation script
```

| Check | Result |
| --- | --- |
| `python3 -B tools/parallel_tests.py` | Interrupted in this session after 1024 emitted records (831 ok, 34 FAIL, 18 ERROR, 141 skip) because the parallel workers blocked on pipes and sockets; the runner never printed its final summary. The emitted skips name the session limits (`AF_UNIX unavailable; run on the host`, `unprivileged user and mount namespaces are unavailable`), and no failure was attributed to this change. The changed modules were rerun in isolation below. |
| Isolation: `python3 -B -m unittest tests.test_propagate`, `tests.test_alignment` | Passed: 42/42 and 30/30. |
| Isolation: `python3 -B -m unittest tests.test_render_docs` | Passed: 14/14. The single parallel-run failure was shared-engine interference. |
| Isolation: `python3 -B -m unittest tests.test_toolchains.ToolchainTests.test_state_conflicts_name_every_owner tests.test_toolchains.ToolchainTests.test_check_names_the_product_of_a_conflicting_path` | Passed: 2/2 — the family-table owner tests for the new table. The full module hits the session's `Unsafe protected path: /tmp` setup error (25 failures, 49 errors), unchanged by this release. |
| Isolation: `tests.test_session`, `tests.test_qualification`, `tests.test_setup`, `tests.test_mirror_validate` | Still fail alone with the session's socket, permission and toolchain-directory limits (5, 15, 14 and 1 respectively). No failure names a shared file changed by this release. |
| `bash tools/shellcheck.sh .` | Unavailable in this session: the pinned `koalaman/shellcheck` image is not cached and the registry lookup fails (`Temporary failure in name resolution`). Follow-up on a host with registry access. |
| `bash tools/powershell.sh .` | Passed: `78 cases, 0 failed` (the WSL user-not-found line is an expected environment message). |
| Compile with Python 3.9 (Rocky 9 image): `tests/test_alignment.py`, `tests/test_propagate.py` | Passed: `Python 3.9.25`, `COMPILE_OK`, using the cached `21dfb2320b56` image with `--network=none`. |
| `git diff --check` | Passed (exit 0). |
| `python3 -I tools/render_docs.py --check` | Passed (exit 0) after re-rendering from `agent/readme-notes.md`, which now lists all six wrappers. |
| `python3 -I tools/legacy-names.py` | Passed (exit 0). |
| `openspec validate --specs --strict` for the twelve selector specs | 6 valid; 6 report only pre-existing `Requirement text is very long (>500 characters)` warnings (`container-isolation`, `dependency-mirror`, `macos-launcher`, `persistent-state`, `toolchain-library`, `windows-launcher`). No warning was introduced by this change. |
| `openspec validate prepare-hull-ref-13 --strict` | Passed before the change was closed and archived as `2026-12-09-prepare-hull-ref-13`; main specs were updated by the archive. |
| All ten runner modes and the engine image prepare | Unavailable in this session: `localhost/hull-core:latest` and `localhost/hull-core-guard-toolchain:development` are not present and `podman run` cannot pull from `localhost` (`dial tcp [::1]:443: connect: connection refused`); `--guard` fails earlier inspecting the missing guard-toolchain image. No runner failure is caused by the change. |

The annotated `hull-ref-13` tag was created on the release commit
`48971b7ecd5998328dcd66708fbf36cf75eba4d7` after the six pre-tag dry runs
passed by SHA. The tag was verified as an annotated tag with that peeled commit;
six dry runs with the tag also passed. This entry was completed after tagging
with a documentation-only commit, leaving the tagged shared inventory intact.

Final family check (2026-12-09): all six wrappers now pin `hull-ref-13` and its
peeled commit `48971b7ecd5998328dcd66708fbf36cf75eba4d7`; all seven manifests
cover the tag's 121 shared files with matching hashes, the seven-row parity table
is identical in all seven repositories, all seven base digests match, and
`tests.test_alignment` passes 30/30 here with Amber and the other five wrappers
at the new pin. Bundled OpenSpec is gone from every image recipe and every guide
points to the schema 3 `openspec-toolchain` kit. Remaining host checks: the full
tier on WSL and native Linux, `tools/adoption-run.sh` per wrapper on a supported
host, manual macOS and Windows PowerShell 5.1 checks, and real-account Rovo Dev
verification under separate operator authorization.

Follow-up after closure:
- Run ShellCheck with the pinned image on a host with registry access.
- Build the prepared images and run every selected runner mode on WSL and on the native Linux host; record results under this release entry.
- Run `bash tests/run-runtime.sh` from `tools/select-tests.py --full` on both native hosts and record the release follow-up.

## Ephemeral home `notmpcopyup` (`use-notmpcopyup-for-ephemeral-home`, 2026-12-09)

Validation in the working session on Linux `aarch64` (container session),
Python 3.11.2, rootless Podman 4.3.1 with `crun` and the `cgroupfs` cgroup
manager. `HULL_TEST_TMPDIR` pointed at a directory on the workspace mount
outside the checkout (`<workspace>/.hull-core-test-state`);
`/tmp` and `/hull-home/.cache` are `noexec` in this session.

Selector (`python3 -I tools/select-tests.py`), 9 changed paths since HEAD, tier default:

```text
Images:
  localhost/hull-core:latest
  localhost/hull-core-guard-toolchain:development
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_launcher test_runtime test_setup test_wrapper
Lint:
  bash tools/shellcheck.sh .
  compile with Python 3.9 (Rocky 9 image): tests/test_launcher.py tests/test_runtime.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  openspec validate use-notmpcopyup-for-ephemeral-home --strict
Runner modes:
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh --wrapper
  bash tests/run-runtime.sh
  bash tests/run-runtime.sh --network
map sha256 1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4
```

| Check | Result |
| --- | --- |
| `bash -n launcher/core.sh` | Passed (exit 0). |
| `bash tools/shellcheck.sh .` | Unavailable in this session: the pinned `koalaman/shellcheck` image is not cached and the registry lookup fails (`temporary failure in name resolution`). Recorded as follow-up on a host with registry access. |
| `python3 -B tools/parallel_tests.py test_wrapper test_alignment` | Passed: 33/33 ok. |
| `HULL_TEST_TMPDIR="$PWD/.test-state" python3 -B -m unittest discover -s tests -p 'test_launcher.py' -v` | Both assertions changed by this change pass: `test_composition_and_independence_in_both_state_modes` (default `noexec` shared-state home) and `test_profile_may_allow_executable_temporary_storage` (`native.exec_tmp=true`). The full module reports 39 failures/34 skips on `HEAD` as well: the session has no eligible restricted platform (`ineligible restricted platform`), no usable AF_UNIX socket, and `mkfifo` is refused on the workspace mount. |
| `HULL_TEST_TMPDIR=... python3 -B tools/parallel_tests.py test_alignment test_launcher test_runtime test_setup test_wrapper` | Ran 343 tests; the 51 failures/14 errors are the same session limitations (ineligible restricted platform, `noexec` `/hull-home/.cache`, socket/`mkfifo` permission errors) plus a toolchain-overlap artifact when `HULL_TEST_TMPDIR` was inside the checkout. With the temp dir outside the checkout, `test_wrapper` and `test_alignment` pass (33/33) and only the 39 launcher environment failures remain. |
| `HULL_TEST_TMPDIR=... python3 -B tools/parallel_tests.py test_qualification test_guard` | 81 tests, 15 errors, 32 skips; every error is `PermissionError: [Errno 1] Operation not permitted` when a test creates an AF_UNIX socket, which this session forbids. Unrelated to the change; follow-up on a host that permits local sockets. |
| `compile with Python 3.9 (Rocky 9 image): tests/test_launcher.py tests/test_runtime.py` | Passed: both files compile under the cached `21dfb2320b56` Python 3.9 image. |
| Real-engine `tests/test_runtime.py` (`HULL_RUNTIME_TESTS=1`) | Unavailable in this session: no `localhost/hull-core:latest` image is present and no network is available to build it. The new `test_shared_state_ephemeral_home_ignores_image_layer_leftovers` is discovered and skips cleanly without `HULL_RUNTIME_TESTS=1`; both it and the runner modes are follow-up on a host with a built image and an eligible rootless engine. |
| `git diff --check` | Passed (exit 0). |
| `python3 -I tools/render_docs.py --check` | Passed (exit 0). |
| `openspec validate use-notmpcopyup-for-ephemeral-home --strict` | Passed (`Change 'use-notmpcopyup-for-ephemeral-home' is valid`). |

Follow-up after closure:
- Run ShellCheck with the pinned image on a host with registry access.
- Run `HULL_RUNTIME_TESTS=1 python3 -m unittest discover -s tests -p test_runtime.py -v` with a built image and an eligible rootless engine, including `test_shared_state_ephemeral_home_ignores_image_layer_leftovers`.
- Run the selected runner modes (`--setup-runtime`, `--qualification`, `--wrapper`, `--network`) on the native Linux host and WSL after the reference tag.

## PowerShell toolchain integration and PSScriptAnalyzer fix (`use-powershell-toolchain-and-fix-pssa`, 2026-12-09)

Validation on Linux `aarch64` (container session).

```text
11 changed paths since HEAD (working tree), tier default
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_areas test_powershell_tool test_propagate test_render_docs test_windows_bootstrap test_windows_enter
Lint:
  bash tools/powershell.sh .
  bash tools/shellcheck.sh .
  compile with Python 3.9 (Rocky 9 image): tests/test_powershell_tool.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  openspec validate use-powershell-toolchain-and-fix-pssa --strict
Manual:
  on a Windows host, from hull-core: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1
map sha256 1eb6b04bd0d60a1f72a7dbbddc6e905662c040f3b5a92f2ec66002c7365dbbd4
```

| Check | Result |
| --- | --- |
| `python3 -B tools/parallel_tests.py test_alignment test_areas test_powershell_tool test_propagate test_render_docs test_windows_bootstrap test_windows_enter` | Passed: 132 tests run, 131 ok, 1 skipped (`test_reference_range_and_json`, needs `hull-ref-52`/`hull-ref-53` tags). |
| `bash tools/shellcheck.sh .` | Passed (exit 0). |
| `git diff --check` | Passed (exit 0). |
| `python3 -I tools/render_docs.py --check` | Passed (exit 0). |
| `openspec validate use-powershell-toolchain-and-fix-pssa --strict` | Passed (`Change 'use-powershell-toolchain-and-fix-pssa' is valid`). |
| `bash tools/powershell.sh .` | Passed offline using registered `localhost/powershell:1.0.0` (`--pull=never --network=none`): 0 PSScriptAnalyzer 1.24.0 findings across all 8 tracked `*.ps1` files, and `tests/windows/shim_tests.ps1` 78/78 passed (`78 cases, 0 failed`). |
| `compile with Python 3.9 (Rocky 9 image): tests/test_powershell_tool.py` | Passed (`py_compile` in Rocky Linux 9 image `21dfb2320b56`, Python 3.9). |
| Manual: `.\tools\windows-validate.ps1` on Windows PowerShell 5.1 | Follow-up on a Windows host on the next reference tag carrying `launcher/windows/core.ps1`. |

## Wrapper README notes moved to wrapper docs (`trim-wrapper-readme-notes`, 2026-12-09)

Validation on Linux `aarch64` (container session). Each wrapper's long `agent/readme-notes.md` moved into a wrapper-owned `docs/<agent>.md`; READMEs re-rendered with the `hull-ref-12` renderer (the wrappers' adopted release). A line-by-line check found no content lost. Each wrapper merged branch `trim-wrapper-readme-notes` into `main` with `--no-ff` (not pushed).

| Wrapper | New document | README lines before | After |
| --- | --- | --- | --- |
| `hull-amber` | `docs/claude.md` | 177 | 130 |
| `hull-cobalt` | `docs/antigravity.md` | 329 | 123 |
| `hull-jade` | `docs/codex.md` | 243 | 135 |
| `hull-slate` | `docs/opencode.md` | 189 | 116 |

| Check | Result |
| --- | --- |
| Wrappers: `render_docs.py --check --target` (`hull-ref-12`), `git diff --check` | Passed in all four. |
| Wrappers: `tests.test_reference_copy` + `tests.test_alignment` | Passed: 26/26 in each. |
| Wrappers: `tests.test_wrapper` | Fails in this session, identically on `HEAD` before the change: amber 6 failures/2 errors, cobalt 30/15, jade 29/14, slate 77/18. Causes: Podman unreachable (`cannot query Podman`) and `/tmp` mounted noexec (`PermissionError` on the synthetic install). Rerun on a host with rootless Podman. |
| hull-core: `python3 -B tools/parallel_tests.py test_render_docs` | Passed: 14/14, including `test_render_preview_against_sibling_wrappers` for every sibling. |
| hull-core: `openspec validate trim-wrapper-readme-notes --strict`, `git diff --check` | Passed. |

## OpenSpec toolchain documentation alignment (`align-openspec-toolchain-docs`, 2026-12-09)

Validation on Linux `aarch64` (container session).

```text
7 changed paths since HEAD (working tree), tier default
Unit tests:
  python3 -B tools/parallel_tests.py test_propagate test_render_docs
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  openspec validate align-openspec-toolchain-docs --strict
map sha256 d8784e0b45ef8942086ca0f10c682f9d5cc775892b2fd23a2140c0a7d2adf47e
```

| Check | Result |
| --- | --- |
| `test_propagate` | Passed: 40/40 ok. |
| `test_render_docs` | First run: 4 pre-existing failures of `test_render_preview_against_sibling_wrappers` (wrapper READMEs over 160 lines, also on `HEAD`). After `trim-wrapper-readme-notes`: passed, 14/14. |
| `git diff --check` | Passed. |
| `python3 -I tools/render_docs.py --check` | Passed. |
| `python3 -I tools/legacy-names.py .` | Passed (exit 0). |
| `openspec validate align-openspec-toolchain-docs --strict` | Passed (`skip_specs`). |
| Recipe alignment | Passed: the schema 3 example's `env` and `state` in `docs/toolchains.md` equal those of `openspec-toolchain/recipes/openspec.aarch64.json`; no `.local/state/openspec` remains in the template. |
| Anchor | Passed: `docs/toolchains.md#toolchain-state` exists (`## Toolchain State`). |

## OpenSpec as a toolchain with persistent state (`move-openspec-to-toolchain`, 2026-12-08)

Scope:
- OpenSpec is removed from the runtime image, and the host `~/.config/openspec` is no longer shared.
- Recipe schema 3 adds a `state` field: paths mounted at native paths in the home, backed by `~/.config/hull-toolchain-state/<toolchain>/`.
- Toolchain state conflicts are checked against `setup/family-paths.json`, the running profile and `agent_mounts`.
- New subcommand: `--hull-toolchain check`.

The checks ran in the working session:
- Linux aarch64 (`7.2.11-300.fc45.aarch64`), Python 3.11.2;
- `HULL_TEST_TMPDIR` on the workspace mount, outside the checkout (`/tmp` is `noexec` there);
- offline, with a TCP session-container engine (`tcp://127.0.0.1:2375`).

Selector (`python3 -I tools/select-tests.py`): every module and mode, because `tests/fixtures/` changed ("full").

```text
52 changed paths since HEAD (working tree), tier default
Images:
  localhost/hull-core:latest
  localhost/hull-core-guard-toolchain:development
Prepare:
  podman build --pull=never --tag localhost/hull-core-engine:latest launcher/engine
Unit tests:
  python3 -B tools/parallel_tests.py
Lint:
  bash tools/shellcheck.sh .
  bash tools/powershell.sh .
  compile with Python 3.9 (Rocky 9 image): network/qualification_records.py setup/common.py setup/toolchains.py tests/test_alignment.py tests/test_image_pins.py tests/test_launcher.py tests/test_macos_launcher.py tests/test_render_docs.py tests/test_runtime.py tests/test_setup.py tests/test_toolchains.py tests/test_wrapper.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  python3 -I tools/legacy-names.py
  openspec validate move-openspec-to-toolchain --strict
Runner modes:
  bash tests/run-runtime.sh --setup
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh --wrapper
  bash tests/run-runtime.sh
  bash tests/run-runtime.sh --network-feasibility
  bash tests/run-runtime.sh --network-policy
  bash tests/run-runtime.sh --mux
  bash tests/run-runtime.sh --guard
  bash tests/run-runtime.sh --network
Manual:
  copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless libkrun using the docs/macos.md checklist
  on a Windows host, from hull-core: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1
map sha256 d8784e0b45ef8942086ca0f10c682f9d5cc775892b2fd23a2140c0a7d2adf47e
```

| Check | Result |
|---|---|
| `git diff --check`, `bash -n launcher/core.sh hull-core.sh` | passed |
| `python3 -I tools/legacy-names.py .` | passed |
| `python3 -I tools/render_docs.py --check` | passed |
| `openspec validate move-openspec-to-toolchain --strict` | passed |
| Python 3.9 grammar of the 12 listed files (Python 3.9.25 in the local Rocky 9 image) | passed |
| `python3 -B tools/parallel_tests.py` (all modules), on the change and on an unmodified worktree of `HEAD` | change: 974 tests, failures=50, errors=24, skipped=141, unfinished=1. `HEAD`: 951 tests, failures=50, errors=24, skipped=140, unfinished=1. Both runs fail the same 47 tests (74 FAIL/ERROR lines), so the change causes no failure. The 23 new tests pass |
| New and changed cases: `test_toolchains` (schema 3 validation, conflicts, `check`, snapshots, `launch-env` state), `test_launcher` (state mounts per mode, conflicts, hook mount), `test_alignment` (`FamilyTableAlignment`), `test_image_pins`, `test_wrapper`, `test_setup`, `test_macos_launcher`, `test_render_docs` | passed, except the pre-existing failures listed below |

The common failures come from the session itself and fail the same way on `HEAD`:
- Restricted launches report an ineligible platform (cgroup `pids`, an engine reporting `amd64` on the aarch64 host).
- The SELinux cases fail, including `test_toolchains...test_launch_env_labels_only_a_library_it_creates_on_selinux_engines`.
- `mkfifo` is refused in the diagnostics directory.
- `AF_UNIX` bind is unavailable for the qualification Unix fixtures.
- In `test_render_docs.test_render_preview_against_sibling_wrappers`, the sibling README notes exceed 160 lines.

The one unfinished test is `test_dependency_mirror...test_npm_install_uses_rewritten_tarball_in_a_fresh_cache`:
- It needs `127.0.0.1:18081`, which this session's relay holds (see `add-project-egress-acls`).
- It blocked one worker on both checkouts; the worker was stopped after 25 minutes.

Compatibility with a wrapper on `hull-ref-12` (task 5.1). The checks used the tag's `setup/toolchains.py`, extracted with `git archive`, against a library holding a schema 3 toolchain with `state`.

| Operation of the old code | Result |
|---|---|
| `launch-env`, `list`, `remove` | work; `state` is ignored |
| `add` of a schema 3 recipe | refused (`schema must be 1 or 2`) |
| re-rendering `index.json` | drops unknown keys from the index but keeps every manifest key |
| `restore` from a snapshot directory holding a schema 3 recipe | the whole restore fails |

Effects on the change:
- `launch-env` reads state from each `toolchain.json` manifest, never from `index.json`, so state survives an index the old code wrote. `test_toolchains...test_state_survives_an_index_written_without_it` covers this layout.
- The `restore` limit is documented in `docs/propagation.md` (mixed-version restore), with no code change.

Unavailable in the session:
- `HULL_CORE_MAINTENANCE=1 ./hull-core.sh --hull-build`: it stops with "remote TCP/SSH Podman contexts are not supported", because the session engine is `tcp://127.0.0.1:2375`. The pinned bases also cannot be pulled offline. For the same reasons these did not run:
  - `bash tests/image-smoke.sh`, including the new check that neither `openspec` nor `claude` is in the image;
  - every runner mode the selector lists, and the `podman build` of the engine image;
  - task 5.2's two-session check, which `tests/test_runtime.py...test_toolchain_state_persists_between_shared_sessions` encodes: schema 3 state `.config/openspec` persists between sessions, and the host `~/.config/openspec` is never visible.
- `bash tools/shellcheck.sh .` and `bash tools/powershell.sh .`: the pinned ShellCheck image and PSScriptAnalyzer cannot be fetched offline (registry DNS failure).
- The manual macOS (Apple Silicon) and Windows (`tools/windows-validate.ps1`, PowerShell 5.1) checks.

Follow-up after closure (pending):
- Build the image on a Linux host with a local Podman engine. Then run `bash tests/image-smoke.sh`, every runner mode, and `bash tests/run-runtime.sh` with the two-session state test.
- ShellCheck and PSScriptAnalyzer with network access.
- `--hull-toolchain check` and toolchain state on macOS and Windows, through the managed commands. On macOS and Windows the state area is `<host_root>/shared/.config/hull-toolchain-state/`.
- When hull-amber adopts this release, remove `.config/openspec` from its `shared_dirs` and the matching `ADOPTION_PENDING` entry in `tests/test_alignment.py`.

## Expanded help (`expand-hull-help`, 2026-12-08)

Rendered help files (`help/*.txt`) printed by the Linux, macOS and Windows
entries, per-command help (`--hull-toolchain|mirror|acl|netlog help`), removal
of the `agent_help` hook and removal of the bare `--help` shortcut on macOS.
Run in the working session: Linux aarch64, Python 3.11.2, `HULL_TEST_TMPDIR` on
the workspace mount (`/tmp` is `noexec` there).

Selector (`python3 -I tools/select-tests.py`): every module and mode, because
`tests/fixtures/` changed ("full"); `map sha256 96d8c5e3127240d1c5fbfcd0e5f8079e43001cb76fff3ca969475878cdb73403`.

| Check | Result |
|---|---|
| New and changed tests: `test_render_docs`, `test_macos_launcher`, `test_alignment`, `test_propagate`, `test_areas`, `test_setup_wrapper`, `test_wrapper`, `test_release_packaging`, `test_launcher.LauncherArgumentTests` | passed |
| `test_launcher`, `test_setup`, `test_toolchains` and 18 other modules, compared with an unmodified worktree of `HEAD` | same failing set before and after (50 and 24 lines): cgroup `pids`, SELinux, `linux amd64` engine on an aarch64 host, `mkfifo` denied. No new failure; 5 + 8 new tests pass |
| `test_render_docs.test_render_preview_against_sibling_wrappers` | fails before and after: sibling README notes exceed 160 lines |
| `bash -n launcher/core.sh hull-core.sh`, `git diff --check`, `python3 -I tools/legacy-names.py`, `python3 -I tools/render_docs.py --check`, `openspec validate expand-hull-help --strict` | passed |
| Python 3.9 grammar of the changed Python files (Rocky 9 image) | passed |
| Common help and the four topic helps from `hull-core.sh` and from the macOS entry on this host | byte-identical |

Unavailable here:

- `bash tools/powershell.sh .`: PSScriptAnalyzer cannot be downloaded (HTTP 502), so
  `launcher/windows/core.ps1` and the new cases of `tests/windows/shim_tests.ps1`
  were not run, and the Windows output was not compared with the others.
- `bash tools/shellcheck.sh .`: the pinned ShellCheck image is not present.
- `tools/windows-validate.ps1` on Windows PowerShell 5.1, and macOS on Apple Silicon.

## Project egress ACLs and session traffic log (`add-project-egress-acls`, 2026-12-08)

Host-stored, per-project, read-only HTTPS grants (`--hull-acl`, the GitHub
preset, the `hull-fetch` client and the trusted `/acl/` route family), the
trusted-proxy traffic recorder (`traffic.jsonl`, 5 MiB cap), per-project
retention of the 10 most recent session logs, and `--hull-netlog`. The checks
ran in the working session: Linux aarch64 (`7.2.11-300.fc45.aarch64`), host
Python 3.11.2, itself a mirror session whose relay holds `127.0.0.1:18081`,
offline, without `AF_UNIX` bind, and with a TCP session-container engine.

Selector (`python3 -I tools/select-tests.py`):

```text
43 changed paths since HEAD (working tree), tier default
Images:
  localhost/hull-core:latest
  localhost/hull-core-guard-toolchain:development
Unit tests:
  python3 -B tools/parallel_tests.py test_acl test_alignment test_areas test_dependency_mirror test_engine test_guard test_launcher test_macos_launcher test_mirror_profiles test_mux test_netlog test_network_feasibility test_network_policy test_network_runtime test_platform test_propagate test_qualification test_render_docs test_session test_setup test_setup_runtime test_setup_wrapper test_tls_proxy test_toolchains test_windows_bootstrap test_windows_enter test_wrapper
Lint:
  bash tools/shellcheck.sh .
  bash tools/powershell.sh .
  compile with Python 3.9 (Rocky 9 image): network/control.py network/mirror.py network/mirror_policy.py network/proxy.py network/qualification_records.py network/session.py setup/acl.py setup/common.py setup/launch.py setup/netlog.py tests/fake_podman.py tests/mirror_rpm_runtime.py tests/network_tls_fixture.py tests/test_acl.py tests/test_alignment.py tests/test_dependency_mirror.py tests/test_launcher.py tests/test_macos_launcher.py tests/test_mirror_profiles.py tests/test_netlog.py tests/test_network_policy.py tests/test_network_runtime.py tests/test_session.py tests/test_tls_proxy.py tools/render_docs.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  openspec validate add-project-egress-acls --strict
Runner modes:
  bash tests/run-runtime.sh --setup
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh --wrapper
  bash tests/run-runtime.sh
  bash tests/run-runtime.sh --network-policy
  bash tests/run-runtime.sh --guard
  bash tests/run-runtime.sh --network
Manual:
  on a Windows host, from hull-core: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1
map sha256 7831ec1a816cab5fb0b85a3028b8f55b0346bf9584caa9c60bb880070331b365
```

| Check | Result |
|---|---|
| `git diff --check`, `bash -n` (`launcher/core.sh`, `hull-core.sh`), `sh -n network/hull-fetch` | passed |
| `python3 -I tools/legacy-names.py .` | passed |
| `python3 -I tools/render_docs.py --check` | passed |
| `openspec validate add-project-egress-acls --strict` | passed |
| Python 3.9 grammar (`ast.parse(..., feature_version=(3, 9))` in `docker.io/rockylinux/rockylinux@sha256:6e04b867e63a...`) on the 26 listed files | passed |
| `python3 -B tools/parallel_tests.py` (all modules), checkout and `HEAD` worktree, `HULL_TEST_TMPDIR` on the workspace mount | did not finish: both stop at the 1800 s limit in `test_dependency_mirror...test_npm_install_uses_rewritten_tarball_in_a_fresh_cache`, which needs `127.0.0.1:18081`, held by this session's relay |
| The same modules except `test_dependency_mirror`, on native-architecture copies of the change and of `HEAD` (see below) | change: 889 tests, failures=20, errors=24, skipped=140; `HEAD`: 843 tests, failures=20, errors=24, skipped=138; the same 29 failing tests in both, none caused by the change |
| `test_dependency_mirror` without the npm install case | passed (42 tests) |
| `test_acl`, `test_netlog` | passed (23 and 11 tests) |

Session-only conditions:
- The fake engine of the shared launcher tests reports `amd64`; on this
  aarch64 host the restricted launcher and session cases fail at `HEAD` too.
  They ran on disposable copies (checkout and `HEAD` worktree) whose
  `tests/fake_podman.py` reports the native architecture, and, without
  `AF_UNIX` bind in the session, whose fake proxy control publishes a plain
  file that `network/session.py` accepts. Those two edits exist only in the
  copies, for local comparison; the checkout is unchanged.
- The 29 failures common to both copies: `test_qualification` Unix fixtures
  (no `AF_UNIX` bind), `test_setup` and `test_session` platform cases
  (aarch64 engine against amd64 fixtures, image variants, socket access,
  `EBADF` in the sandboxed PTY), SELinux and signal cases of `test_launcher`
  (`mkfifo` refused in the diagnostics directory), the `test_toolchains`
  SELinux case, and `test_alignment` sibling identifiers (the sibling
  checkouts carry pre-existing names).
- `HULL_TEST_TMPDIR` inside the checkout makes `test_wrapper` refuse the
  synthetic toolchain library as overlapping the workspace; with a directory
  on the workspace mount outside the checkout, `test_wrapper` passed.

Unavailable in the session:
- `bash tools/shellcheck.sh .` and `bash tools/powershell.sh .`: the pinned
  ShellCheck image and PSScriptAnalyzer cannot be fetched offline (registry
  DNS failure, HTTP 502).
- Every runner mode the selector lists, including `--network` with the new
  case `test_project_acl_reads_are_confined_and_recorded` (approved
  `hull-fetch` read, in-route redirect, denied `POST`, out-of-prefix and
  direct HTTPS reads, `traffic.jsonl` records and `--hull-netlog`): the
  session engine has no `localhost/hull-core` image and the pinned bases
  cannot be pulled offline (`bash tests/run-runtime.sh --network` stops at
  `fetching manifest latest in localhost/hull-core`).

Operator check on macOS (Apple Silicon, `hull` Podman Machine, 2026-12-08),
after `--hull-setup` from the change's checkout, in a project holding the
`github.com/yarilc/hull-core` preset ACL, in a `mirror` session opened with
the managed command. These are manual results, not runner evidence:

| Check | Result |
|---|---|
| `hull-fetch https://raw.githubusercontent.com/yarilc/hull-core/main/README.md` | passed: file returned |
| Direct `curl https://raw.githubusercontent.com/yarilc/hull-core/main/README.md` | passed: denied |
| `curl -X POST` to the `/acl/raw.githubusercontent.com/yarilc/hull-core/...` route | passed: denied |
| `hull-fetch` under the sibling prefix `/yarilc/hull-core-evil/` | passed: denied |
| `--hull-netlog` on the Mac for the same project | passed: reported as verified by the operator |

`bash tests/run-runtime.sh --network` did not run there, for reasons of the
environment and not of the change:
- On the Mac, the runner stops at `stat -c` (BSD `stat`) and at an empty
  array under `set -u` (Bash 3.2).
- In the guest, from the `/Volumes` share, `tests/sandbox_profile.py` fails
  copying the checkout (`copy2` of extended attributes, `EACCES`).
- From a copy in the guest home, the test container cannot read the
  `user_home_t` checkout under SELinux `Enforcing`.

The operator stopped there; setup also tags the runtime image
`setup-<release>`, not `:latest`, so `HULL_CORE_IMAGE` must name it.

Follow-up after closure (pending):
- Runner modes on WSL and on the native Linux host, including `--network`,
  with a live `hull-fetch` of a public GitHub repository through the preset.
- ShellCheck and PSScriptAnalyzer with network access.
- `--hull-acl` and `--hull-netlog` on a Windows host (PowerShell 5.1),
  through the managed commands.
- A later change for runner robustness on macOS: a clear refusal outside
  Linux in `tests/run-runtime.sh`, metadata-free fixture copies in
  `tests/sandbox_profile.py`, and running from a labeled native copy.

## Release `hull-ref-12` (2026-12-08)

Covers the archived change `harden-ci-host-unit-tests` (`3ba52fd`): atomic
bind-listen-rename publication of `late.sock` in `network/qualify.py` (and
`tests/test_guard.py`), TOCTOU-safe `/proc/<pid>/stat` process-termination
checks in `tests/test_session.py` and `tests/test_qualification.py`, and
directory-descriptor (`AF_UNIX` `/proc/self/fd/<fd>`) socket binding in shared
test fixtures (`tests/test_launcher.py`, `tests/test_session.py`,
`tests/test_setup.py`) plus concise `'core-'` temporary prefix in
`tests/test_wrapper.py`.

Selector (`python3 -I tools/select-tests.py --tag hull-ref-11`), 45 changed
paths since `hull-ref-11`, tier tag, `map sha256 98170a496ecc4c568f3e1e2a5c36f96191a4026201c12871f3e9c4d0c5cad569`:

| Check | Result |
| --- | --- |
| `git diff --check`, `python3 -I tools/render_docs.py --check`, `python3 -I tools/legacy-names.py .` | Passed. |
| `openspec validate --specs` | Passed (22/22 specs valid). |
| `python3 -B -m unittest discover -s tests -p 'test_alignment.py'` (host Python 3.11) | Passed (21/21). |
| Python 3.9 `py_compile` (`localhost/al2023-systemd:1.0.0`) on all 7 modified `.py` files | Passed. |
| Targeted Podman unit suite (`localhost/al2023-systemd:1.0.0`, deep `HULL_TEST_TMPDIR`, `test_qualification`, `test_session`, `test_launcher`, `test_setup`, `test_wrapper`) | Passed (15/15 in 7.3 s). |
| `bash tests/run-runtime.sh --setup`, `--setup-runtime`, `--qualification`, `--wrapper`, `--guard` | Unavailable in the restricted working session (pending host follow-up). |

Follow-up after closure:
- **Native Linux / WSL:** run `bash tests/run-runtime.sh --setup`, `--setup-runtime`, `--qualification`, `--wrapper`, and `--guard` on `hull-ref-12`.

## Generic model in the parallel-checks rule (`generalize-parallel-check-model`, 2026-12-07)

The "Parallel checks" bullet of the section "Change workflow and validation
environments" no longer names example models, in `AGENTS.md` of `hull-core`,
`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate`,
each on a branch `generalize-parallel-check-model` with only `AGENTS.md`
changed. The checks ran in the working session on Linux aarch64; no runner
mode or image is involved.

Selector (`python3 -I tools/select-tests.py main`), 6 changed paths, tier
default, `map sha256 85139f0882425b96bd06d0f75f257ac9a3650d982489aaa0488e06d7f8a61857`:

| Command | Result |
|---|---|
| `git diff --check` | passed |
| `python3 -I tools/render_docs.py --check` | passed |
| `openspec validate generalize-parallel-check-model --strict` | passed |

Cross-repository script:
- section body SHA-256 before: `79d70f15d428…` in all six; after:
  `c1f599ad2bae5ad8…` in all six;
- each `CLAUDE.md` is `@AGENTS.md`;
- no `AGENTS.md` matches `Haiku|Luna|Hydrogen`;
- each wrapper differs from `main` only in `AGENTS.md`;
- `git diff --check` passed in each repository.

Unavailable in the session: none. Follow-up after closure: none.

## Session engine, qualification, and mirror/proxy hardening (`harden-session-engine-and-qualification`, 2026-12-07)

Wave 3 sets a default `pids_limit = 512` in `launcher/engine/containers.conf`
while preserving the rootless private namespace defaults and `--systemd=always`
/ `--network=host` compatibility for `rocky9-systemd-toolchain` and
`al2023-systemd-toolchain`, hardens `launcher/core.sh:engine_reconcile()` with
`ps --all` and PID-namespace-bound owner labels, serializes concurrent
`qualify.py check` runs via `bootstrap_lock`, adds `platform_check.lsm_mode()`,
cancels `proxy.py:retry_gate()` relays promptly on failure/timeout, and hardens
`mirror.py` (`MAX_CONCURRENT_REWRITES = 8` semaphore, combined `Cache-Control`
headers, `go_route()` `.`/`..` rejection, `/-/*.tgz` npm tarball detection).

`python3 -I tools/select-tests.py` selected the default tier for 15 changed
paths (map SHA-256
`85139f0882425b96bd06d0f75f257ac9a3650d982489aaa0488e06d7f8a61857`).

| Check | Result |
| --- | --- |
| `PYTHONPATH=tests PATH=/usr/sbin:/usr/bin:/sbin:/bin python3 -B -m unittest tests.test_platform tests.test_dependency_mirror tests.test_tls_proxy tests.test_engine` (host Python 3.11.2) | Passed: 67 tests in 1.3 s (66 passed, 1 skipped, 0 failed, 0 errors). |
| `python3 -B -m unittest tests.test_network_policy tests.test_mux tests.test_alignment tests.test_legacy_names` (host Python 3.11.2) | Passed: 71 tests (70 passed, 1 skipped, 0 failed, 0 errors). |
| Rocky Linux 9.8 (`21dfb2320b56`, Python 3.9.25) `py_compile` on all 6 modified `.py` files | Passed. |
| `bash -n hull-core.sh launcher/core.sh`, `python3 -I tools/legacy-names.py .`, `python3 -I tools/render_docs.py --check`, `git diff --check`, `openspec validate harden-session-engine-and-qualification --strict` | Passed. |
| `bash tools/shellcheck.sh .`, containerized engine build & runtime runner modes | Unavailable in the offline sandbox (same session constraints recorded in Wave 1). |
| Engine hygiene (`podman ps -a`, `podman volume ls`) | Passed: zero leftover containers and zero leftover volumes. |

Follow-up after closure:
- **Native host / WSL:** rebuild the session engine image with the updated `containers.conf` and run `bash tests/run-runtime.sh --qualification`, `--network`, and `--mux`.
- **Systemd toolchains:** re-run `rocky9-systemd-toolchain` and `al2023-systemd-toolchain` `smoke-systemd.sh` and `smoke-dnf-mirror.sh` against the rebuilt engine image.

## Supply chain, agent profiles, and propagation hardening (`harden-supply-chain-profiles-and-propagation`, 2026-12-07)

Wave 2 raises the symmetric `agent/profile.json` limits (`protected_env` 64,
`auth` 16, `hosts` 128), adds optional `native.forwarded_env` honored by both
`launcher/macos/entry.py` and `launcher/windows/core.ps1` under the unified
blocklist, aligns `hull-core/Containerfile` to the wrapper base image digest
(`sha256:4b150b48...`) and `OPENSPEC_VERSION=2.3.0` with `NODE_EXTRA_CA_CERTS`
and `--ignore-scripts`, and adds rollback + mode-only diff propagation to
`tools/propagate.py`.

`python3 -I tools/select-tests.py` selected the full tier (map SHA-256
`85139f0882425b96bd06d0f75f257ac9a3650d982489aaa0488e06d7f8a61857`).

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_agent_profile tests.test_propagate tests.test_alignment tests.test_legacy_names` (host Python 3.11.2) | Passed: 93 tests (`test_agent_profile` 26/26 with 3 skip, `test_propagate` 39/39, `test_alignment` 21/21, `test_legacy_names` 7/7). |
| Rocky Linux 9.8 (`21dfb2320b56`, Python 3.9.25) `py_compile` + `tests.test_macos_launcher` (non-root `setpriv` uid 1000) | Passed: 6 modified `.py` files compiled; `test_macos_launcher` 32/32 passed (`0.903s`). |
| `python3 -I tools/legacy-names.py .`, `python3 -I tools/render_docs.py --check`, `git diff --check`, `openspec validate harden-supply-chain-profiles-and-propagation --strict` | Passed. |
| `bash tools/powershell.sh .`, `bash tools/shellcheck.sh .`, containerized image build & runtime runner modes | Unavailable in the offline sandbox (same session constraints recorded in Wave 1). |
| Engine hygiene (`podman ps -a`, `podman volume ls`) | Passed: zero leftover containers and zero leftover volumes. |

Follow-up after closure:
- **Windows PowerShell 5.1 / 7:** run `tools/windows-validate.ps1` and `bash tools/powershell.sh .` covering `native.forwarded_env` forwarding.
- **Native host build:** rebuild `localhost/hull-core:latest` with the aligned base digest and `build-ca` secret.

## Hardening launcher, egress, toolchains, and governance (`harden-launcher-egress-and-governance`, 2026-12-07)

The change implements the Wave 1 security and architecture hardening across the
macOS, Windows, and Linux launchers, egress guard/relay and IPv6 policy,
toolchain recipe loader, setup migration, and alignment/legacy-name governance
while preserving compatibility with `rocky9-systemd-toolchain` and
`al2023-systemd-toolchain` (`0o644` recipes, loopback DNF mirror
`127.0.0.1:18081`, and `al2023-systemd-toolchain/tools/machine_lease.py`). It
was validated in a Linux aarch64 session (Python 3.11.2 on host; Rocky Linux
9.8 `21dfb2320b56` with Python 3.9.25 for container-isolated unit checks) using
parallel Gemini Hydrogen subagents.

`python3 -I tools/select-tests.py` selected the full tier (including
`network/agent_profile.py`), with map SHA-256
`85139f0882425b96bd06d0f75f257ac9a3650d982489aaa0488e06d7f8a61857`.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_alignment tests.test_agent_profile tests.test_network_policy tests.test_mux tests.test_legacy_names` (host Python 3.11.2) | Passed: 96 tests in 27.3 s (92 passed, 4 skipped, 0 failed, 0 errors). Includes updated `HULL_` alignment rules, expanded `NEUTRAL_ENV`, `fec0::/10` / `is_site_local` denial, double-forked relay mux tests, and expanded `legacy-names.py` checks. |
| `python3 -B -m unittest tests.test_guard` (host Python 3.11.2, without `HULL_GUARD_TESTS=1`) | Passed: 2 source/revision checks passed, 24 runtime guard tests skipped. |
| Rocky Linux 9.8 (`21dfb2320b56`, Python 3.9.25) `py_compile` on all 15 modified `.py` files | Passed. |
| Rocky Linux 9.8 unit checks (`test_macos_launcher`, `test_toolchains`, `test_agent_profile`, plus targeted `test_setup` and `test_launcher` regressions with `--tmpfs /t:rw,size=256m,mode=0755`) | Passed: `test_macos_launcher` 31/31 (including unified env blocklist and immediate `.hull-macos-share-<token>` removal); `test_agent_profile` 25/25 (2 skip); `test_toolchains` 71/72 (including hardened `load_recipe` + `0o644` compatibility; 1 preexisting SELinux `container_file_t:s0` artifact on tmpfs); `test_removed_auth_method_migrates_for_setup_but_stays_strict_on_launch` and `test_tmpdir_with_delimiters_or_workspace_overlap_refused` 2/2 passed. |
| Real recipe compatibility (`toolchains.load_recipe('<workspace>/rocky9-systemd-toolchain/recipes/rocky9-systemd.aarch64.json')`) | Passed (`0o644` regular file accepted under hardened `O_NOFOLLOW | O_NONBLOCK` + `!(mode & 0o022)` checks). |
| `bash -n hull-core.sh launcher/core.sh`, `python3 -I tools/legacy-names.py .`, `python3 -I tools/render_docs.py --check`, `git diff --check`, `openspec validate harden-launcher-egress-and-governance --strict` | Passed. |
| `bash tools/shellcheck.sh .` | Unavailable in the session: pinned ShellCheck image is absent and `registry-1.docker.io` DNS lookup fails in the offline sandbox. |
| `bash tools/powershell.sh .` (PSScriptAnalyzer and `tests/windows/shim_tests.ps1`) | Unavailable in the session: fetching PSScriptAnalyzer 1.24.0 returned HTTP 502 through the session proxy, and `pwsh` is not installed locally. |
| `bash tests/run-runtime.sh --guard` (`HULL_GUARD_TESTS=1`) and containerized runtime runner modes | Unavailable in the session: post-restart engine holds only `localhost/al2023-systemd:1.0.0` and Rocky 9 (`21dfb2320b56`); `localhost/hull-core:latest`, `localhost/hull-core-guard-toolchain:development`, `/run/user/1000/podman/podman.sock`, and a local C compiler are absent. |
| Engine hygiene (`podman ps -a`, `podman volume ls`) | Passed: zero leftover containers and zero leftover volumes. |

Follow-up after closure:
- **Native Linux host / WSL:** run `bash tools/shellcheck.sh .`, `bash tests/run-runtime.sh --guard` (confirming `PR_SET_DUMPABLE=0` and `/proc/<relay_pid>/mem` denial), `--mux`, and full runtime suites once the guard toolchain and runtime images are available.
- **Windows PowerShell 5.1:** run `bash tools/powershell.sh .` / `tools/windows-validate.ps1` covering the new `PODMAN_*`, machine/distro/user regex, and `WSL_INSTALLATION` checks in `tests/windows/shim_tests.ps1`.
- **Apple Silicon macOS:** run a live macOS session confirming immediate `.hull-macos-share-<token>` removal and `al2023-systemd-toolchain/tools/machine_lease.py` interoperability.
- **Wrapper propagation:** tag `hull-ref-3` and propagate to `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, and `hull-slate` via `tools/propagate.py`.

## Machine lease contract for host tools (`document-machine-lease-contract`, 2026-12-06)

The change documents the macOS and Windows machine lease as a contract for host
tools, in the platform guides, `docs/toolchains.md` and
`docs/launcher-contract.md`, and adds the matching requirements. It changes no
launcher, setup or test code and needs no reference tag. It was validated in a
Claude Code session on Linux aarch64 `7.2.11-300.fc45.aarch64`, Python 3.11.2
and Podman client 4.3.1. Independent Haiku subagents ran the unit and
PowerShell checks with private workspace scratch and npm absent from `PATH`.
Each report was checked against its log.

`python3 -I tools/select-tests.py main HEAD` reported 14 changed paths, tier
default, with map SHA-256
`85139f0882425b96bd06d0f75f257ac9a3650d982489aaa0488e06d7f8a61857`. It
selected the unit modules `test_propagate` and `test_render_docs`, and the checks
`git diff --check`, `python3 -I tools/render_docs.py --check` and
`openspec validate document-machine-lease-contract --strict`.

| Check | Result |
| --- | --- |
| `python3 -I tools/render_docs.py --check` | Passed. |
| `python3 -B tools/parallel_tests.py test_propagate test_render_docs` | 46 tests, 3 failures, all in `test_render_preview_against_sibling_wrappers`. The rendered sibling READMEs exceed 160 lines: `hull-amber` 171, `hull-jade` 240, `hull-cobalt` 323. This is the README-length failure recorded before this change, which touches no README. Every other test passed. |
| `python3 -B tools/parallel_tests.py test_macos_launcher` | 30 tests passed. They include the evidence for the macOS lease scenarios: `test_multi_session_flock_starts_shares_stops_and_recovers_after_crash` (a lock held by another process keeps the machine running, and a lock left by a killed process is removed before the machine stops) and `test_setup_machine_sizing_ca_updates_and_confirmed_disk_recreation` (setup refuses a CA change while another session lock is held). |
| `bash tools/powershell.sh .` (PSScriptAnalyzer and `tests/windows/shim_tests.ps1`) | Unavailable in the session: the script could not download PSScriptAnalyzer 1.24.0 from the PowerShell Gallery (`curl: (22) The requested URL returned error: 502`), so the pinned image was not built. The Windows shim is unchanged; its foreign-lock and CA-toggle cases passed at `hull-ref-1`. |
| `openspec validate document-machine-lease-contract --strict`, `python3 -I tools/legacy-names.py .`, `git diff --check main` | Passed. |

Follow-up after closure:
- **Windows PowerShell 5.1:** run `tools/windows-validate.ps1` with the unchanged shim, as part of the next release's host follow-ups.
- **Wrapper guides:** the wrappers receive the rendered guides at their next adoption.

## Release `hull-ref-1` (2026-12-05)

`hull-ref-1` is the first release after the family rename. It tags the merge
of this record onto the `rename-to-hull` merge (`458733fe67ef1edb04482509f8b4af7cfcaf9ebf`),
whose evidence follows. The wrappers adopt it from the release tag their
manifests pin (`docs/propagation.md`, "First adoption of `hull-ref-1`").

## Rename to hull (`rename-to-hull`, 2026-12-05)

The change renames the reference to `hull-core` and moves the shared
components to the hull namespace (see the change's design D1 to D8). It was
validated in a Claude Code session on Linux aarch64 `7.2.11-300.fc45.aarch64`,
Python 3.11.2 and Podman client 4.3.1 against the session's private rootless
engine (Podman 6.2.0). Independent Haiku subagents ran the checks with private
workspace scratch, and each report was checked against its log.

`python3 -I tools/select-tests.py --full` reported 142 changed paths, tier
full, with map SHA-256
`85139f0882425b96bd06d0f75f257ac9a3650d982489aaa0488e06d7f8a61857`. It
selected the unit suite, ShellCheck, PowerShell, Python 3.9 compilation, five
checks, ten runner modes and two manual steps.

| Check | Result |
| --- | --- |
| `python3 -B tools/parallel_tests.py` (first attempt) | Stalled with unfinished workers on both the change and `main`. The npm mirror fixture needs loopback port 18081, which the session's own mirror relay holds. Both runs were stopped and repeated with npm absent from `PATH`, as in earlier records. |
| `env PATH=/usr/sbin:/usr/bin:/sbin:/bin python3 -B tools/parallel_tests.py` on the change | 849 tests in 109 s: 43 failures, 21 errors, 140 skips. 62 of the 64 failing IDs match `main` (below). The other two were checklist expectations that did not yet include the new `legacy` entry; they were fixed and rerun (next row). |
| Same command on `main` (`bd67440`, exported with `git archive`, `SANDBOX_` test variables) | 837 tests in 134 s: 41 failures, 21 errors, 137 skips. The same 62 IDs fail for the session's reasons: restricted launches report an ineligible platform (no same-host Unix launch service), `mkfifo` is denied in the session's temporary directories, 15 `AF_UNIX` sockets get `EPERM`, aarch64 guard filter and architecture expectations, SELinux label expectations, and two `Bad file descriptor` setup cases. |
| `python3 -B tools/parallel_tests.py test_propagate test_adoption_run test_legacy_names` after the fix | Passed: 53 tests in 23 s. |
| Defects found by the suite and fixed in the change | The scripted rename had missed a name right after `\n` in source strings. This broke the setup smoke check's here-document terminator in `setup/setup.py`, which opened with `HULL_SETUP_SMOKE` and closed with the old name, and a qualification marker in `tests/test_setup.py`. It had also missed an anchor slug (`#host-persistence-confighull-vs-guest-storage`) in the macOS guide. The substitution map and `tools/legacy-names.py` now treat an escape sequence as a name boundary and cover the slug. |
| `bash tools/shellcheck.sh .` | Unavailable (125): the pinned ShellCheck image is absent and `registry-1.docker.io` does not resolve in the session. |
| `bash tools/powershell.sh .` | Unavailable (1): fetching PSScriptAnalyzer 1.24.0 returned HTTP 502 through the session proxy. |
| Python 3.9 compilation (Rocky Linux 9.8 image `6e04b867`, offline) | Passed: the 59 selected modules compiled. |
| `bash -n` on every tracked `*.sh`, `git diff --check`, `python3 -I tools/render_docs.py --check` | Passed. |
| `python3 -I tools/legacy-names.py` | Before archiving, it reported only main specs under `openspec/specs/`, which this change's deltas rename at synchronization. After the sync, see the closing note below. |
| `openspec validate rename-to-hull --strict`, `openspec validate mirror-validation --strict --type spec`, `openspec validate --specs` | Passed (21 specs). |
| `bash tests/run-runtime.sh` modes `--setup`, `--setup-runtime`, `--qualification`, `--wrapper`, default, `--network-feasibility`, `--network-policy`, `--mux`, `--network` | Unavailable (125): `localhost/hull-core:latest` is absent, and building it needs pinned base images that the session cannot pull. |
| `bash tests/run-runtime.sh --guard` | Unavailable (125): `localhost/hull-core-guard-toolchain:development` is absent. |

After the deltas were synchronized into the main specs, `python3 -I
tools/legacy-names.py` passed on the whole checkout (exit 0) and `openspec
validate --specs` passed for all 21 specs.

The Python 3.9 compilation container and the runner attempts used the same
engine at the same time. The runner attempts stopped at their image
preflight before any container started.

### Follow-up after closure

- On WSL and on the native Linux host, every runner mode of `hull-ref-1` in
  full, with the images built under the new names: pending.
- `bash tools/shellcheck.sh .` and `bash tools/powershell.sh .` where the
  pinned images or downloads are reachable: pending.
- On Windows PowerShell 5.1, `tools/windows-validate.ps1` and a first
  `hull-core.ps1 --hull-install`: pending.
- On Apple Silicon, a first `--hull-setup` that creates the `hull` machine,
  and a session: pending.

## Release `sandbox-ref-59` (2026-12-05)

This release includes `choose-provider-in-basic-setup`, merged at
`26137fb38e8e99de41dfb42f42dbd65601340ac6` after `sandbox-ref-58`.
`python3 -I tools/select-tests.py --tag sandbox-ref-58 26137fb` selected
the full tag-tier checklist (14 changed paths). The map SHA-256 was
`f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`.

The session ran Linux aarch64 `7.2.11-300.fc45.aarch64`, Python 3.11.2
and Podman client 4.3.1 against a private rootless engine using
`cgroupfs`. Three `gpt-6-luna` subagents ran independent host checks
for the reference and the two wrappers using private workspace scratch.
Container and runner commands used the same engine sequentially.

| Check | Result |
| --- | --- |
| `python3 -B tools/parallel_tests.py -j 3` | Both complete runs used a canonical private scratch directory and a PATH without npm, because the session already uses mirror port 18081. The candidate ran 837 tests in 159.677s and `sandbox-ref-58` ran 831 tests in 182.806s. Both reported 40 failure events, 21 error events and 139 skips. The method-level outcomes for all 831 common tests matched exactly (27 failed, 11 errored and 98 skipped method IDs on each commit). All six new provider tests passed. The reference fixtures hit the same session limitations on both commits, including denied Unix socket creation and restricted-platform probes. |
| Bash syntax, `git diff --check` and `python3 -I tools/render_docs.py --check` | Passed. |
| `openspec validate container-setup --type spec` | Passed in standard mode. Strict mode reports the same five requirement-length warnings on the release candidate and `sandbox-ref-58`. The archived delta passes strict validation. |
| Python 3.9 compilation | All four selected modules compiled on Rocky Linux 9 (Python 3.9.25, image `21dfb2320b56`). They also compiled with host Python 3.11.2. |
| `bash tools/shellcheck.sh .` | Unavailable (125). The pinned ShellCheck image is absent and Docker Hub registry DNS lookup fails. |
| `bash tools/powershell.sh .` | Unavailable (1). The PowerShell Gallery returned HTTP 502 for the pinned PSScriptAnalyzer 1.24.0 package. |
| `podman build --pull=never --tag localhost/sandbox-container-engine:latest launcher/engine` | Unavailable (125). The pinned Podman 6.2.0 base is absent, so no engine image was built or inspected. |
| `podman build --pull=never --tag localhost/sandbox-container:latest .` | Unavailable (125). The pinned Node base is absent, and pulling it hit a DNS error at `registry-1.docker.io`. |
| `bash tests/run-runtime.sh --setup` | Unavailable (125). The runtime image is absent. Podman stopped before test discovery. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable (125). The runtime image is absent. Podman stopped before test discovery. |
| `bash tests/run-runtime.sh --qualification` | Unavailable (125). The runtime image is absent. Podman stopped before test discovery. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable (125). The runtime image is absent. Podman stopped before test discovery. |
| `bash tests/run-runtime.sh` | Unavailable (125). The runtime image is absent. Podman stopped before test discovery. |
| `bash tests/run-runtime.sh --network-feasibility` | Unavailable (125). The runtime image is absent. Podman stopped before test discovery. |
| `bash tests/run-runtime.sh --network-policy` | Unavailable (125). The runtime image is absent. Podman stopped before test discovery. |
| `bash tests/run-runtime.sh --mux` | Unavailable (125). The runtime image is absent. Podman stopped before test discovery. |
| `bash tests/run-runtime.sh --guard` | Unavailable (125). The guard toolchain image is absent. |
| `bash tests/run-runtime.sh --network` | Unavailable (125). The runtime image is absent. Podman stopped before test discovery. |

Follow-up after closure

- Run the full release checklist on native Linux and WSL with the prepared
  runtime, guard toolchain and session engine images.
- Verify setup and launch on macOS with rootless libkrun and run
  `tools/windows-validate.ps1` on Windows PowerShell 5.1.
- Verify provider selection during live first setup, rerun and desktop
  recovery in Pi and OpenCode using the adopted tag.

## Release `sandbox-ref-58` (2026-12-05)

This release covers `scale-session-engine-resources`, merged at `6a2f4f1`
after `sandbox-ref-57`. The selection was
`python3 -I tools/select-tests.py --tag sandbox-ref-57 6a2f4f1`,
with map SHA-256 `f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`.
The release candidate and previous tag ran in isolated worktrees on Linux
aarch64 with Bash 5.2.15, Python 3.11.2 and Podman client 4.3.1.
The unit runs used separate private workspace directories. The runner, lint
and container compilation attempts all stopped before starting an engine.

| Check | Result |
| --- | --- |
| `python3 -B tools/parallel_tests.py -j 4` | Both runs reached the 125-second bound. The npm mirror fixture requires loopback port 18081, which was already in use in this session. |
| `python3 -B tools/parallel_tests.py -j 3` with npm absent from the test PATH | At the 160-second bound, the candidate had reported 830 outcomes and the baseline 828. Both had the same 27 failing test IDs, 11 error IDs and 98 skips, including the npm fixture. The new engine budget and WSL capacity cases and the updated macOS lifecycle case passed. The launcher lifetime case was run separately below. |
| `python3 -B tools/parallel_tests.py -j 1 test_launcher.LauncherCreationLifetimeTests` | The isolated lifetime test passed on both commits. |
| `git diff --check sandbox-ref-57..6a2f4f1` and `git diff --check` | Passed. |
| `python3 -IB tools/render_docs.py --check` | Passed. |
| Bash syntax | All 17 tracked Bash files passed `bash -n`. |
| `bash tools/shellcheck.sh .` | Unavailable. Podman exited 125 with `operation not permitted`. |
| Rocky Linux 9 Python 3.9 compilation | Unavailable. Podman exited 125. Compilation with host Python 3.11 and parsing with 3.9 grammar passed for the nine selected Python files. |
| OpenSpec validation of the five selected main specs | Passed in standard mode. Strict mode reported existing requirement length warnings on both commits plus a 509-character macOS provisioning requirement on the candidate. Strict validation of the archived change's deltas passed. |
| `bash tests/run-runtime.sh --setup` | Unavailable. Podman exited 125 before discovery. |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable. Podman exited 125 before discovery. |
| `bash tests/run-runtime.sh --qualification` | Unavailable. Podman exited 125 before discovery. |
| `bash tests/run-runtime.sh --wrapper` | Unavailable in the containerized runner. Podman exited 125 before discovery. |
| `bash tests/run-runtime.sh` | Unavailable. Podman exited 125 before discovery. |
| `bash tests/run-runtime.sh --guard` | Unavailable. Podman exited 125 before discovery. |
| `bash tests/run-runtime.sh --network` | Unavailable. Podman exited 125 before discovery. |

The operator verified 2 CPUs, 4 GiB and 921 tasks for the private engine on
Apple Silicon using a registered Alpine image toolchain. The [change record](#dynamic-session-engine-budgets-and-desktop-setup-2026-12-05)
contains the cgroup readings.

Follow-up after closure

- WSL and native Linux release runs selected by `python3 -I tools/select-tests.py --full` are pending in both environments. Run each mode in full.
- The full Apple Silicon sizing and replacement checklist, both Windows setup modes and live PID rlimit fallback are pending.

## Dynamic session engine budgets and desktop setup (2026-12-05)

The session ran Linux aarch64 `7.2.11-300.fc45.aarch64`, Bash 5.2.15, Python
3.11.2, and the Podman 4.3.1 client. Independent synthetic runs used private,
executable scratch directories on the workspace mount. The full launcher
and qualification baseline used an isolated archive of `f09d90b`.

The test selector map SHA-256 was
`f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`.
The change-scoped selector includes the alignment, engine, guard, launcher,
macOS launcher, mirror profiles, network feasibility, network runtime,
propagation, qualification, documentation rendering, runtime, session, setup,
setup runtime, setup wrapper, toolchain, and wrapper modules. It selects the
default runtime and the `--setup`, `--setup-runtime`, `--qualification`,
`--wrapper`, `--guard`, and `--network` modes. The full working-tree selector
also includes an existing change to `network/agent_profile.py` and expands to
full unit discovery, PowerShell lint, and the other runtime modes.

| Check | Result |
| --- | --- |
| Focused launcher budget and setup tests | Passed. Budget defaults, legacy migration, saved and exported values, delegated controllers, fallback, undersized budgets and warning text, and distinct agent and engine verification were exercised. |
| Engine owning the session network | Passed in unrestricted and offline synthetic sessions when the fake Podman host architecture was set to match the aarch64 runner. The default engine received 2 CPUs, 4 GiB, and 921 tasks. |
| Complete launcher module | 137 tests, 33 failed cases or subcases and 33 skips. An isolated run of the 136-test baseline showed the same failure and skip counts. The failures involve synthetic platform or SELinux prerequisites and FIFO creation in signal handling tests on the workspace filesystem. |
| macOS launcher, Windows namespace entry, and Windows bootstrap | The 30 macOS and 20 Windows Python tests passed. The macOS tests covered creation with selected sizing, inspected defaults in both setup modes, and manual replacement diagnostics without a machine mutation. Windows capacity reporting passed with mock guest readings, including independently unavailable CPU and memory values. |
| Setup and documentation suites | The combined setup, Windows entry and bootstrap, and rendering run had 149 tests, four failed cases and seven errors. The setup cases match the existing session limitations recorded below. The preview length check for Antigravity, Claude, and Codex also fails with the baseline templates, whose rendered README lengths were 315, 163, and 232 lines against a 160-line limit. Reference documentation rendering passed. |
| Qualification | The four focused default, override, budget measurement, and report verification checks passed. The full 54-test module reproduced the isolated baseline's 14 `AF_UNIX` errors and eight native runtime skips. |
| Full unit discovery | The two-worker run reported 836 tests, 45 failed cases or subcases, 21 errors, and 136 skips. One npm mirror fixture was stopped after it failed to finish. A bounded isolated baseline run of that fixture also timed out. Isolated baseline checks reproduced the launcher, qualification, standalone session, and toolchain SELinux cases. The discovery run also exposed two setup wrapper assertions using the old PID default. After updating them, the setup wrapper module passed all 11 tests. |
| Static checks | Bash syntax, Python compilation and Python 3.9 grammar parsing, `git diff --check`, rendered documentation, and strict OpenSpec validation passed. |
| Live Podman, ShellCheck, and PowerShell in the development session | Podman refused execution with status 125 and `operation not permitted`, so the runtime runner could not start here. The PowerShell helper also received HTTP 502 from the analyzer download and no local PowerShell executable was available. |

The operator registered an Alpine image toolchain and opened a locally
qualified mirror session on the Apple Silicon Podman Machine. A nested probe
read the engine's `cpu.max` as `200000 100000`, `memory.max` as `4294967296`,
and `pids.max` as `921`. This confirms 2 CPUs, 4 GiB, and 921 tasks for the
engine on this host. The engine's PID 1 soft and hard process limits were
both 31615, with the lower cgroup limit enforcing the task budget.

The full macOS setup checklist, live WSL 2 setup, and a live measurement of the
engine's startup rlimit fallback remain pending.

## Provider selection in basic setup (2026-12-04)

Added the opt-in profile Boolean `prompt_for_provider`. The basic question
uses the methods in the protected profile. The initial selection is explicit
and reruns can keep a compatible method from the active release or recovered
desktop preferences. The selected method is applied through the existing
qualification and activation path.

`python3 -I tools/select-tests.py` selected the default full unit tier because
`network/agent_profile.py` is cross-cutting. The map SHA-256 was
`f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`.
The session used Linux aarch64 `7.2.11-300.fc45.aarch64`, Python 3.11.2, and
Podman 4.3.1. Independent suites used private workspace scratch directories.
Engine checks ran sequentially.

| Check | Result |
| --- | --- |
| Focused host tests in `tests.test_agent_profile` and `tests.test_setup` | Eight passed, covering profile parsing, first selection, saved and recovered defaults, profiles with zero or one method, cancellation and candidate activation. The simulated smoke checked the selected policy without a credential. Successful activation saved the method and printed its credential guidance. Failed smoke preserved the prior release and portable preferences. |
| `python3 -B -m unittest -q tests.test_setup tests.test_agent_profile` | 143 tests with one failure, seven errors and two skips. The isolated retry with scratch outside the checkout reproduced exactly the failing and skipped counts of the unmodified `f09d90b` baseline (137 tests), including the same failure and error IDs. The affected cases cover SELinux mocks, native architecture checks, protected script replacement and `AF_UNIX` permissions. |
| `python3 -B tools/parallel_tests.py` | Attempted with a 55-second bound. Timed out with unfinished workers, so full discovery has no completed result. |
| Engine image preparation and the ten selected modes in `tests/run-runtime.sh` | Unavailable. Podman exited 125 with `operation not permitted` before runner test discovery. |
| `bash tools/shellcheck.sh .` and `bash tools/powershell.sh .` | Unavailable. Podman exited 125. The PowerShell fallback could not fetch PSScriptAnalyzer because the gallery returned HTTP 502. |
| Python compile and static checks | Changed modules compiled on host Python and parsed against Python 3.9 grammar. The Rocky Linux 9 Python 3.9 runtime check was unavailable because Podman exited 125. The render check, `git diff --check` and strict OpenSpec change validation passed. |

After the supporting reference tag is available, adopt it in Pi and OpenCode,
enable the profile option and verify each wrapper's provider list and restored
default. Run the release-selected live checks on the host.

## Release `sandbox-ref-57` (2026-12-04)

This release covers the CA qualification fix merged at `de6648c` after
`sandbox-ref-56`. The updated reference wrapper passed the operator smoke on
the enforcing Apple Silicon Podman Machine with host CA import enabled. The
[change record](#ca-bundle-qualification-on-selinux-fix-selinux-qualification-ca-2026-12-04)
describes the failure on the old probe and the scope of the operator test.

The tag-tier selection came from `python3 -I tools/select-tests.py --tag sandbox-ref-56`
and map SHA-256 `f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`.
The session ran Linux aarch64 `7.2.11-300.fc45.aarch64`, host Python 3.11.2,
and rootless Podman 4.3.1 client with a 6.2.0 server. Unit discovery and the
previous-tag comparison ran in parallel with separate private workspace
directories. The runner attempt and Rocky Linux compile shared the engine
sequentially.

| Check | Result |
| --- | --- |
| `python3 -B tools/parallel_tests.py` | 828 tests ran on the release source and 825 on `sandbox-ref-56`. Both runs reported the same 44 failures, 21 errors and 134 skips. In both, the npm fixture stalled because the session relay already occupied port 18081. The stuck test workers were stopped and the runners reported one unfinished case each. All three new CA regression cases passed. |
| Isolated npm fixture rerun | Passed after changing only the loopback test port in a disposable copy. The release files retain their original port. |
| Rocky Linux Python 3.9 compile of `network/qualification_records.py` and `tests/test_qualification.py` | Passed on Python 3.9.25 using the local Rocky Linux 9 image. |
| `openspec validate host-ca-trust --strict --type spec` | Exited 1 on both commits with the same requirement-length warning for the existing read-only bundle mount. Standard validation passed. |
| `bash tests/run-runtime.sh --qualification` | Unavailable. The runtime and guard toolchain images were absent. Podman exited 125 before test discovery when the localhost registry refused the connection for the runtime image. |
| `git diff --check` | Passed. |

Full release runner modes selected by `python3 -I tools/select-tests.py --full`
on WSL and native Linux are pending. Claude qualification and the imported-CA
smoke on the Claude wrapper follow adoption.

## CA bundle qualification on SELinux (`fix-selinux-qualification-ca`), 2026-12-04

The Antigravity operator's macOS setup reached the confined identity probe
with host CA import enabled and hit `PermissionError` on
`/qualification-ca`. Setup with standard CA trust passed. The reference fix
labels a private stage beside the protected release, writes a `0400` copy of
the selected bundle, and mounts that copy read-only. The probe still hashes
the file it reads inside the container.

The selected checks use `tools/test-areas.json` with SHA-256
`f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`.
Host tests used four workers with private fixture storage. The runner attempt
and Rocky Linux compile used the same rootless engine sequentially
(Linux aarch64 `7.2.11-300.fc45.aarch64`, Podman 4.3.1 client,
6.2.0 server, Netavark, crun 1.31, SELinux disabled).

| Check | Result |
| --- | --- |
| `python3 -B tools/parallel_tests.py test_guard test_network_feasibility test_network_runtime test_platform test_qualification` | 113 collected. 42 passed, 57 skipped for runner requirements and 14 hit `EPERM` when creating an `AF_UNIX` socket. A disposable checkout of `sandbox-ref-56` had the same 14 errors and 57 skips among 110 tests. |
| Three CA regression cases | Passed. Verified label-before-copy, private modes, read-only mount of the selected bytes, disabled and SELinux-free paths, and cleanup when the label or probe failed. |
| Fingerprint with simulated engine replies | Passed. Real platform validation and fingerprint assembly bound the copied CA bytes to the identity, omitted the CA mount when disabled, and removed the stage after reading. |
| `bash tests/run-runtime.sh --qualification` | Unavailable. Exit 125 before test discovery because `localhost/sandbox-container:latest` was absent and the localhost registry refused the connection. |
| Static checks | Both changed Python modules compiled on Rocky Linux 9.8 with Python 3.9.25. Strict OpenSpec validation and `git diff --check` passed. |

### macOS operator smoke

The operator confirmed that the updated reference `sandbox-container` worked
on the same Mac with host CA import enabled. Verification of the adopted
Antigravity build with CA import and a cold launch remains pending.

## Host-backed sandbox data persistence (`persist-sandbox-data-on-host`): 2026-12-04

Session evidence for `persist-sandbox-data-on-host`. The session used aarch64
Linux 7.2.11, host Python 3.11.2, `localhost/docgen:1.0.0` (Python 3.12.3),
`docker.io/rockylinux/rockylinux` (`21dfb2320b56`, Python 3.9.25), and Podman
client 4.3.1 with the private session engine running server 6.2.0. Container
unit runs mounted the checkout read-only with a private `0700` `exec` `tmpfs`
for `HOME` and `SANDBOX_TEST_TMPDIR`; git-backed checks ran on the host with a
private temporary directory outside the checkout.

### Test selection

```text
61 changed paths since HEAD (working tree, cumulative with Change 1), tier default
Images:
  localhost/sandbox-container:latest
  localhost/sandbox-container-guard-toolchain:development
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_engine test_launcher test_macos_launcher test_mirror_profiles test_mirror_validate test_propagate test_render_docs test_session test_setup test_setup_runtime test_setup_wrapper test_toolchains test_windows_bootstrap test_windows_enter test_wrapper
Lint:
  bash tools/shellcheck.sh .
  bash tools/powershell.sh .
  compile with Python 3.9 (Rocky 9 image): launcher/macos/entry.py launcher/macos/guest.py launcher/macos/machine.py setup/common.py setup/mirrors.py setup/setup.py setup/toolchains.py tests/test_launcher.py tests/test_macos_launcher.py tests/test_mirror_profiles.py tests/test_render_docs.py tests/test_setup.py tests/test_toolchains.py tests/test_windows_bootstrap.py tests/test_windows_enter.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  openspec validate persist-sandbox-data-on-host --strict
Runner modes:
  bash tests/run-runtime.sh --setup
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh --wrapper
  bash tests/run-runtime.sh
  bash tests/run-runtime.sh --network
Manual:
  copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless libkrun using the docs/macos.md checklist
  on a Windows host, from sandbox-container: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1
map sha256 f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b
```

### Session results

| Check | Result |
| --- | --- |
| Core host persistence, privacy gate & setup (`test_setup` new cases, `test_launcher` new cases, `test_setup_wrapper`, `test_wrapper`) | All 6 new `test_setup` cases (host-backed `default_config_dir`/`default_state_dir`/`shared_dirs_base`, positive allowlist isolation inside `<host_root>`, host-verified `drvfs`/`9p` admission vs. fail-closed on native/`virtiofs`/unverified/symlinks, portable `preferences.json` v1 round-trip and rejections, fresh-VM seeding without credential import, and post-setup toolchain restore accept/decline/failure-non-rollback/noop), both new `test_launcher` cases (host-backed shared & read-only mounts and `core.sh` verified-`drvfs` admission/fail-closed), all 11 `test_setup_wrapper`, and all 6 `test_wrapper` passed cleanly. |
| Host-backed mirror library (`test_mirror_profiles`) | All 17/17 passed on both Docgen Python 3.12 and Rocky 9 Python 3.9.25 (including `<host_root>/shared/mirrors` persistence across simulated guest `$HOME` loss, guest-local runtime lockfile on host shares, and `drvfs` admission vs. unverified/`virtiofs` refusal). |
| Toolchain recipe snapshots & `restore` (`test_toolchains`) | All 3 new snapshot/`restore` tests passed (atomic save on `add`, non-write on failure, delete on `remove`, topological dependency `restore`, single-target `restore <name>`, skip already-installed, graceful per-recipe missing local archive handling, and symlink/mismatch rejection); 70/71 full `test_toolchains` passed inside Docgen (the 1 remaining failure reproduces the pre-existing container `tmpfs` `container_file_t:s0` SELinux baseline). |
| macOS launcher & `virtiofs` handoff (`test_macos_launcher`) | All 29/29 passed on both Docgen Python 3.12 and Rocky 9 Python 3.9.25 (including `~/.config/sandboxes` `0700`/non-symlink host verification, `WRAPPER_HOST_SANDBOX_DIR` forwarding on setup & launch, `guest.consume()` `virtiofs` admission, and control/sibling overlap refusal). |
| Windows WSL transport & PowerShell audit (`test_windows_bootstrap`, `test_windows_enter`, static PowerShell audit) | All 10/10 `test_windows_bootstrap` and all 10/10 `test_windows_enter` passed on both Docgen Python 3.12 and Rocky 9 Python 3.9.25 (including `WRAPPER_WINDOWS_SANDBOX_TRUSTED=1` promotion to `WRAPPER_HOST_SANDBOX_DIR` + `WRAPPER_HOST_SANDBOX_DRVFS=1` on both launches and `WRAPPER_WINDOWS_SETUP=1`, plus untrusted stripping). All `.ps1` files verified ASCII-only, balanced braces/parens, and zero unused local variables in added functions. |
| Alignment, area map, propagation, docs & engine (`test_alignment`, `test_areas`, `test_propagate`, `test_render_docs`, `test_engine`, `test_mirror_validate`) | All 83/83 host alignment+areas+propagate (1 tag-range skip), all 110/110 Docgen selected unit run (`test_wrapper`, `test_macos_launcher`, `test_mirror_profiles`, `test_windows_bootstrap`, `test_windows_enter`, `test_render_docs`, `test_setup_wrapper`, `test_engine`; 1 sibling-checkout skip), and all 15 Python files compiled cleanly under Rocky 9 Python 3.9.25. |
| Bash syntax, diff whitespace, rendered docs, OpenSpec | `bash -n launcher/core.sh launcher/windows/bootstrap.sh launcher/windows/enter.sh`, `git diff --check`, `python3 -I tools/render_docs.py --check`, `openspec validate persist-sandbox-data-on-host --strict`, `openspec validate --specs` (21/21), and agent-neutrality checks all passed. |
| ShellCheck, PowerShell PSScriptAnalyzer / `shim_tests.ps1`, six container runner modes | Unavailable in this session (`registry-1.docker.io` DNS unavailable for ShellCheck/runtime images, PowerShell Gallery HTTP 502 / no `pwsh` binary on host). Existing `test_setup` / `test_launcher` / `test_session` non-passing cases in container runs reproduce the session baseline (`x86_64` fixture vs `aarch64` kernel and SELinux fixed-context/container `tmpfs` xattrs). |

### Platform follow-up

- Real Apple Silicon macOS (`libkrun`, Homebrew Podman 6.0+): verify `~/.config/sandboxes/` host persistence, `findmnt` SELinux options on `virtiofs`, and full recovery after `podman machine rm -f sandboxes` + `--container-setup` + `--container-toolchain restore`.
- Real Windows 11 (`Windows PowerShell 5.1` & `PowerShell 7`, rootless WSL Podman Machine): run `.\tools\windows-validate.ps1` and `shim_tests.ps1`, verify fresh `%USERPROFILE%\.config\sandboxes` user-only NTFS ACL creation (`icacls`), foreign/inherited ACL and NTFS junction refusals, `drvfs` state/mirror/recipe persistence, and recovery after machine recreation.
- Host runner modes (`tests/run-runtime.sh`), `tools/shellcheck.sh`, and `tools/powershell.sh` on a host with container images and lint tools, followed by downstream wrapper propagation after release tag.

## Dedicated Podman Machine (`manage-dedicated-podman-machine`): 2026-12-03

Session evidence for `manage-dedicated-podman-machine`. The session used
aarch64 Linux 7.2.11, host Python 3.11.2, `localhost/docgen:1.0.0` (Python
3.12.3), `docker.io/rockylinux/rockylinux` (`21dfb2320b56`, Python 3.9.25), and
Podman client 4.3.1 with the private session engine running server 6.2.0. Host
unit runs used a private executable temporary directory outside the checkout;
container runs mounted the checkout read-only with a private `0700` `exec`
`tmpfs` for `HOME` and `SANDBOX_TEST_TMPDIR`. The Docgen run, Rocky 9 run, and
host checks ran concurrently on the same session engine.

### Test selection

```text
34 changed paths since HEAD (working tree), tier default
Images:
  localhost/sandbox-container:latest
  localhost/sandbox-container-guard-toolchain:development
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_engine test_launcher test_macos_launcher test_mirror_profiles test_mirror_validate test_propagate test_render_docs test_session test_setup test_setup_runtime test_setup_wrapper test_toolchains test_windows_bootstrap test_windows_enter test_wrapper
Lint:
  bash tools/shellcheck.sh .
  bash tools/powershell.sh .
  compile with Python 3.9 (Rocky 9 image): launcher/macos/entry.py launcher/macos/machine.py setup/common.py setup/setup.py tests/test_macos_launcher.py tests/test_render_docs.py tests/test_setup.py tests/test_windows_bootstrap.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  openspec validate manage-dedicated-podman-machine --strict
Runner modes:
  bash tests/run-runtime.sh --setup
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh --wrapper
  bash tests/run-runtime.sh
  bash tests/run-runtime.sh --network
Manual:
  copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless libkrun using the docs/macos.md checklist
  on a Windows host, from sandbox-container: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1
map sha256 f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b
```

### Session results

| Check | Result |
| --- | --- |
| macOS launcher & dedicated machine tests (`test_macos_launcher`) | All 26 passed on host Python 3.11, Docgen Python 3.12, and Rocky 9 Python 3.9.25 (including host RAM cap, volume construction with/without `/Users` overlap, `machine.json` v1 persistence/validation, conflict refusal, `flock` multi-session start/share/stop + `SIGKILL` recovery, advanced in-place `set` vs confirmed recreate + busy guard, `known_hosts` refresh, protected `~/.config/sandboxes`, and `WRAPPER_HOST_CA_TRUST` handoff). |
| Focused setup & Windows host-path tests (`test_setup`, `test_setup_wrapper`, `test_windows_bootstrap`, `test_windows_enter`) | All 6 basic/CA-handoff cases, all 11 `test_setup_wrapper`, all 10 `test_windows_bootstrap` (including optional Windows sandbox config/state translation), and all 9 `test_windows_enter` passed across Python 3.9/3.11/3.12. |
| Alignment, area map, propagation, engine, mirrors, wrapper (`test_alignment`, `test_areas`, `test_propagate`, `test_engine`, `test_mirror_profiles`, `test_mirror_validate`, `test_wrapper`) | All passed on host Python 3.11 (83/83 in alignment+areas+propagate with 1 tag-range skip; 0 agent/sibling identifier hits; ASCII PowerShell and LF checks clean; `tools/test-areas.json` complete). |
| Docgen full selected unit suite (Python 3.12, 533 tests) | Passed every changed and unaffected area; the remaining non-passing cases reproduce the existing session baseline (`git` absent inside Docgen for git-backed alignment/propagate cases, `x86_64` fixture vs `aarch64` kernel, and SELinux fixed-context mount). |
| Python 3.9 compilation (Rocky 9) | All 8 selected Python files compiled cleanly with Python 3.9.25. |
| Bash syntax, diff whitespace, generated docs, PowerShell static/ASCII checks, OpenSpec | `bash -n launcher/core.sh`, `bash -n launcher/windows/bootstrap.sh`, `sh -n` on embedded `fakeWsl`/`fakePodman` shims, `git diff --check`, `python3 -I tools/render_docs.py --check`, PowerShell ASCII/LF/delimiter/approved-verb/var-usage audit, and `openspec validate manage-dedicated-podman-machine --strict` all passed. Reference checks in `test_render_docs` passed (the 3 sibling README length failures reproduce pre-existing sibling `agent/readme-notes.md` sizes). |
| ShellCheck (`bash tools/shellcheck.sh .`) | Unavailable in this session: the pinned image was absent and `registry-1.docker.io` DNS resolution failed. |
| PowerShell lint & shim tests (`bash tools/powershell.sh .`) | Unavailable in this session: the pinned PowerShell image was absent and PowerShell Gallery returned HTTP 502 for PSScriptAnalyzer 1.24.0. |
| Six container runner modes | Unavailable in this session: `localhost/sandbox-container:latest` is absent and external registry pulls are unavailable. |

### Platform follow-up

- Real Apple Silicon macOS (`libkrun`, Homebrew Podman 6.0+) validation: pending.
- Real Windows host validation (`.\tools\windows-validate.ps1` on Windows PowerShell 5.1 & PowerShell 7, plus `bash tools/powershell.sh .` and `bash tools/shellcheck.sh .` on a host with lint images): pending.
- Native Linux and WSL runner modes with the next reference release: pending.
- Downstream wrapper propagation after release tag, and follow-up Change 2 (`persist-sandbox-data-on-host`): pending.

## Reference tag `sandbox-ref-55` (2026-12-03)

Session evidence for `simplify-container-setup`. The session used aarch64 Linux
7.2.11, Python 3.11.2, and Podman client 4.3.1 with the private session engine
running server 6.2.0. Unit fixtures used a private executable directory on the
workspace mount, outside the checkout. The unit runner used four workers.
The shell and PowerShell check attempts and Python 3.9 compilation ran
concurrently on the same session engine. The runtime modes ran sequentially.

### Test selection

```text
27 changed paths since HEAD (working tree), tier default
Images:
  localhost/sandbox-container:latest
  localhost/sandbox-container-guard-toolchain:development
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_launcher test_macos_launcher test_propagate test_render_docs test_setup test_setup_runtime test_setup_wrapper test_windows_bootstrap test_windows_enter test_wrapper
Lint:
  bash tools/shellcheck.sh .
  bash tools/powershell.sh .
  compile with Python 3.9 (Rocky 9 image): launcher/macos/entry.py launcher/macos/guest.py setup/launch.py setup/setup.py tests/test_macos_launcher.py tests/test_setup.py tests/test_setup_runtime.py tests/test_setup_wrapper.py tools/render_docs.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  openspec validate simplify-container-setup --strict
Runner modes:
  bash tests/run-runtime.sh --setup
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh --wrapper
  bash tests/run-runtime.sh
  bash tests/run-runtime.sh --network
Manual:
  copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless libkrun using the docs/macos.md checklist
  on a Windows host, from sandbox-container: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1
map sha256 f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b
```

### Session results

| Check | Result |
| --- | --- |
| Focused setup tests | All six passed, including default and saved answers, CA validation, endpoint selection, refusal to enable a service, shared network acknowledgement and pending authentication. |
| Setup wrapper, macOS launcher, Windows bootstrap and namespace helper, alignment | All 69 passed. The PTY case verified that an accepted mode survives a failed refresh, the previous release stays active, and a rerun skips the acknowledgement. The macOS transport was exercised with synthetic guest requests. |
| Python 3.9 compilation | All nine selected files compiled with Python 3.9.25 in the pinned Rocky 9 image. |
| Bash syntax, diff whitespace, generated docs, PowerShell ASCII and OpenSpec | `bash -n launcher/core.sh`, `git diff --check`, the generated-doc comparison, ASCII decoding of the changed PowerShell files and strict OpenSpec validation passed. |
| ShellCheck | Unavailable. The pinned image was absent and the engine failed to resolve `registry-1.docker.io` to pull it. |
| PowerShell lint and shim tests | Unavailable. The pinned image was absent, and PowerShell Gallery returned HTTP 502 for PSScriptAnalyzer 1.24.0. |
| Six container runner invocations | Unavailable. `localhost/sandbox-container:latest` was absent and its registry connection was refused. The pinned Node base pull also failed at Docker Hub DNS resolution. |

The full selected run collected 363 tests and reported 37 assertion failures,
seven errors and 35 skips. The same nonpassing cases were reproduced on
`HEAD`. The detached baseline collected 353 tests and reported 34 assertion
failures, seven errors and 37 skips. Its sibling render check was skipped in
the detached directory and reproduced separately against the live siblings,
adding three assertion failures and replacing that skip.

The baseline reproduced the launcher and setup failures
associated with mismatched architecture fixtures, SELinux assumptions on the
fixed-context virtiofs mount, denied Unix socket and FIFO creation, and
`EBADF` overwriting certain dispatchers. The detached baseline also rendered
against the live siblings. The Antigravity, Claude and Codex READMEs already
exceeded the 160-line assertion. The change adds one setup row to that table.

### Platform follow-up

Native Linux and WSL runner modes for this tag are resolved by the next release.
PowerShell 5.1 host validation and interactive setup in a real Apple Silicon
Podman Machine are pending.
Downstream wrapper validation follows propagation of the shared implementation.

## Runtime CA staging path (`fix-runtime-ca-staging-path`): 2026-12-03

**Changes.** `RuntimeTests.setUp` in `tests/test_runtime.py` sets `TMPDIR` to its identical-path native volume, as `SessionEngineTests` already did. The launcher's unrestricted session directory, created by `mktemp -d`, holds the staged CA bundle since `sandbox-ref-48`. It now exists at the same path for the engine, instead of under the runner container's private `/tmp`. `docs/propagation.md` step 2 gains the item for the wrappers' own `tests/test_runtime.py`. No shared file changed, so there is no tag.

Working session: as for `sandbox-ref-54` below.

Selector on this change's working tree, `python3 -I tools/select-tests.py` (map sha256 `f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`):
- unit `test_runtime`;
- Python 3.9 compile of `tests/test_runtime.py`;
- `git diff --check`, the render check and strict validation;
- the default runtime mode.

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh -k test_ca_mount_and_environment`, alone | Passed in 14 s, both state modes. Before the change it failed with `statfs /tmp/tmp.…/ca-bundle.pem: no such file or directory`, at `8ffba97` and in the `sandbox-ref-54` runs |
| `bash tests/run-runtime.sh` (default), alone | 19 tests in 244 s, OK, 1 skip (`SessionEngineTests`: no engine image, which this session cannot run; `sandbox-ref-54` record). In the parallel `sandbox-ref-54` run, the two load failures and the CA failure were the only failures; all three pass here |
| Unit `test_runtime` in Docgen | 25 skipped outside the runner, as designed |
| Python 3.9 compile (Rocky 9), `git diff --check`, `python3 -I tools/render_docs.py --check`, `openspec validate fix-runtime-ca-staging-path --strict` | Passed |

Follow-up after closure:
- The default runtime mode on WSL and on the native Linux host: resolved by the next release.
- Claude's first adoption at or after `sandbox-ref-48`: the `TMPDIR` item of `docs/propagation.md` step 2. Pending.

## Reference tag `sandbox-ref-54` (2026-12-03)

**Changes** (`retry-released-container-names`):
- **Launcher.** `launcher/core.sh` creates a name once more when create fails without publishing an ID and `container exists` then exits 1. A name whose ownership lookup fails counts as released only if a second existence lookup reports it absent. A second such failure is reported with its diagnostics and status. A lookup timeout or engine error is reported as before.
- **Fake engine and cases.** `tests/fake_podman.py` gains `FAKE_RELEASED` (`1`, `inspect`, `always`) and `FAKE_EXISTS_STATUS`. `tests/test_launcher.py` gains four phase 6 cases. The unrelated-failure case now expects two creates and one copy of the stderr.
- **Runtime suites.** `tests/test_runtime.py` (both classes), `tests/test_network_runtime.py` and `tests/test_qualification.py` give each run's workspace a random suffix, and the session-engine listing matches the run's own prefix.
  - The cleanup check of `test_session_lifetime_limit_and_early_exit` compared the workspace name, with its spaces, against the engine's listing, where the launcher writes them as dashes, so it could never fail. It now looks for the sanitized prefix.
  - The qualification gate keeps its own `phase/project` workspace (design D3).
- **Documents.** `docs/launcher-contract.md` (name reservation row and covering tests), `docs/propagation.md` (first-adoption migration item) and the parity cell of `docs/network-contract.md`.

This resolves the follow-up of `sandbox-ref-53` on the launcher's name race.

Working session: Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64, 4 CPUs and 7 GiB. Session engine Podman 6.2.0 with the `cgroupfs` cgroup manager. Host Python 3.11.2 with Git, `docgen:1.0.0` (Python 3.12.3) and Rocky 9 (Python 3.9.25).

Selector (map sha256 `f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`):
- **On the working tree, `python3 -I tools/select-tests.py`:**
  - unit `test_alignment test_guard test_launcher test_network_runtime test_propagate test_qualification test_runtime test_setup test_wrapper`;
  - ShellCheck, and the Python 3.9 compile of the five changed Python files;
  - `git diff --check`, the render check and strict validation;
  - modes `--setup-runtime`, `--qualification`, `--wrapper`, default, `--guard`, `--network`.
- **`--tag sandbox-ref-53`:** the whole unit discovery, the Python 3.9 compile of eleven files, four strict validations, and the same six modes in full.

| Check | Result |
| --- | --- |
| `test_launcher` in Docgen | 133 passed in 148 s. The four released-name cases and the updated unrelated-failure case pass |
| Mutation checks on a tmpfs copy | Retrying every absent name makes `test_name_released_twice_reports_the_failure` fail. Counting a lookup error as absent makes `test_failed_existence_lookup_is_not_a_release` fail. Unmutated, both pass |
| Unit discovery through `tools/parallel_tests.py` in Docgen | 785 tests in 222 s, 91 skipped, no failure. The 47 errors are `git` missing from the image: 37 in `test_propagate`, 8 in `test_adoption_run`, 2 in `test_alignment.LineEndings`, all run on the host below. Four tests more than `validate-releases-in-batches`'s run, the new launcher cases |
| `test_propagate`, `test_adoption_run`, `test_areas` and `test_alignment -k LineEndings` on the host (Git) | 70 passed with 2 workers, while the second wave ran, and 2 passed |
| Python 3.9 compile (Rocky 9) | The eleven files of the tag tier compiled |
| `bash tools/shellcheck.sh .`, `bash -n launcher/core.sh` | Passed |
| First wave, at the same time: `--network`, `--qualification`, default | See the three rows below. No log contains `already in use` or `could not reserve a container name`: no launch failed on a name. A collision the launcher resolves prints nothing, so the logs cannot show whether one occurred |
| `bash tests/run-runtime.sh --qualification` | 48 tests in 258 s, 1 skip (no authentication method in the checkout profile). It took 162 s alone at `sandbox-ref-53` |
| `bash tests/run-runtime.sh --network` | 26 tests in 930 s: 3 failures, 1 error, 3 skips. `test_proxy_budgets_at_maximum_streams_and_slow_inspection` and both resource-exhaustion subtests failed for the session's `cgroupfs` engine, as at `sandbox-ref-53`. `test_agent_budgets_are_effective_and_lifetime_is_enforced` (provider) stopped on `cannot query the engine kernel version`, the 10 s bound of `engine info` under the load. Rerun alone, its provider subtest passed. Skipped: the two engine-image cases and the mirror refresh case (no registered RPM targets) |
| `bash tests/run-runtime.sh` (default) | 19 tests in 303 s: 3 failures, 1 skip (`SessionEngineTests`, no engine image). `test_bounded_signal_shutdown_preserves_other_session` (INT: `cleanup rm failed or timed out (status 124)`; HUP: no `ready`) passed when rerun alone. `test_ca_mount_and_environment` fails alone too, and on an export of `HEAD` `8ffba97` before this change: see the finding below |
| Second wave, at the same time: `--guard`, `--wrapper`, `--setup-runtime`, with the host Git tests | See the three rows below |
| `bash tests/run-runtime.sh --wrapper` | 139 tests in 382 s, 1 skip (`no single-letter drive root under /mnt`). The four released-name cases pass in the runtime image |
| `bash tests/run-runtime.sh --guard` | 26 tests in 327 s, 1 skip (`--guard-idle`). One failure, as recorded for this machine before: the unguarded AF_VSOCK control of `test_existing_late_sockets_and_aliases_across_bind_roots` (`Operation not permitted`) |
| `bash tests/run-runtime.sh --setup-runtime` | Parallel: 2 failures in 210 s (PTY completion timeout; PTY closed before "Refresh prepared images"). Rerun alone: `test_unrestricted_fresh_setup_and_shell` passed. `test_fresh_offline_new_terminal_rerun_and_failed_update` built the engine image and stopped at `the qualification container engine did not answer as a rootless engine`: unavailable in the session (below) |
| Session engine image | Unavailable in the session. The engine image was built from the pinned base (`ef549504…`, `SETUID,SETGID,SYS_CHROOT,CHOWN`) to run `SessionEngineTests` and the two network engine cases. Each failed with `cannot set up namespace using "/usr/bin/newuidmap": exit status 1`: this session cannot nest a rootless engine. With the image present, offline sessions also need the engine's qualification, which failed the same way. The image and its base were removed again |
| Static checks | `git diff --check`, `python3 -I tools/render_docs.py --check` and `openspec validate retry-released-container-names --strict` passed. `change-validation`, `reference-propagation` and `test-selection` validate strictly. `container-launcher` keeps the eight warnings of requirements over 500 characters it had at `8ffba97`; the added requirement has 490 characters and adds none |

Parallel load: two waves of three runtime modes on the session engine, each mode on a Haiku subagent, with 4 CPUs. Their reports were checked against the logs. Every failure attributed to the load was rerun alone, and both results are above.

**Finding, pre-existing: `test_ca_mount_and_environment` in the runner.** In unrestricted mode the launcher stages the CA bundle in its session directory, created by `mktemp -d` under the runner container's `/tmp`. The engine cannot see that path (`statfs /tmp/tmp.…/ca-bundle.pem: no such file or directory`). It fails the same way at `8ffba97`, so this change does not cause it. It opens a new change.

Follow-up after closure:
- Host runner modes on WSL and on the native Linux host: resolved by the next release. On hosts that nest a rootless engine, these include `SessionEngineTests`, the network engine cases and the offline setup case.
- Each wrapper's first adoption: the unique workspace names of its own runtime suites (`docs/propagation.md`, step 2).
- The CA staging path of the runtime runner: a new change. Fixed by `fix-runtime-ca-staging-path`.

## Releases and the wrapper perimeter (`validate-releases-in-batches`): 2026-12-03

**Changes.**
- **Wrapper perimeter.** `tools/test-areas.json` gains `wrapper_modes` (`--setup-runtime`, `--qualification`, `--wrapper`, the default runtime mode, `--network`), validated by `tools/areas.py`. `tools/propagate.py` `checklist()` keeps only those modes and their `-k` selections. Its host unit entry is always `tests.test_reference_copy tests.test_alignment tests.test_agent_profile`, and it never names `--shared`. The report prints `checklist map: tools/test-areas.json sha256 <digest>` and a `migration:` line while the wrapper's runner still offers `--shared` or its `--wrapper` mode still runs `test_launcher.py`.
- **Procedure.** `docs/propagation.md` describes the narrow perimeter, the first adoption's migration of the wrappers' runners and network runtime tests, and host verification once per release.
- **Guidelines.** The section "Change workflow and validation environments" of `AGENTS.md` gains the rules on choosing the checks, releases and parallel checks on faster models, with the same text in the six repositories.

No shared file changed, so there is no tag.

Working session: Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64, host Python 3.11.2 with Git, `docgen:1.0.0` (Python 3.12.3) and Rocky 9 (Python 3.9.25).

Selector on this change's working tree, `python3 -I tools/select-tests.py` (map sha256 `f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b`):
- unit: `python3 -B tools/parallel_tests.py test_adoption_run test_areas test_propagate`;
- lint: compile with Python 3.9 of `tests/test_adoption_run.py`, `tests/test_areas.py`, `tests/test_propagate.py`, `tools/areas.py`, `tools/propagate.py`;
- checks: `git diff --check`, `python3 -I tools/render_docs.py --check`, `openspec validate validate-releases-in-batches --strict`;
- no runner mode.

| Check | Result |
| --- | --- |
| Unit tests on the host | 70 passed in 70 s with 4 workers. `test_areas` refuses a wrapper mode outside `mode_order` and a missing `wrapper_modes`. `test_propagate` covers the scenarios of the modified requirements: Claude's `sandbox-ref-35` to `sandbox-ref-36` order, the fixture-only modes and modules, the digest, and the `migration:` lines with `--wrapper` before `--shared` as in Codex's runner and for a narrowed runner. `test_adoption_run` consumes the narrow checklist unchanged. `test_propagate` passed again (37 tests) after a final import reorder |
| Python 3.9 compile and `test_areas` in Rocky 9 (Python 3.9.25) | The five files compiled. `test_areas`: 25 tests, 2 skipped (`needs git`) |
| Unit discovery through `tools/parallel_tests.py` in Docgen | 781 tests in 260 s, 91 skipped, no failure. The 47 errors are `git` missing from the image (`FileNotFoundError: … 'git'`): 37 in `test_propagate`, 8 in `test_adoption_run`, 2 in `test_alignment.LineEndings`. One test more than `select-tests-by-area`'s run, the new `test_propagate` case |
| Dry run `python3 -I tools/propagate.py ../claude-container sandbox-ref-38 sandbox-ref-53` | Exit 0, wrapper unchanged (status, `HEAD` and branches compared). `Run in the session:` names the unit entry `tests.test_reference_copy tests.test_alignment tests.test_agent_profile`, then `--setup-runtime`, `--qualification`, `--wrapper`, the default runtime mode and `--network`: every wrapper mode, because `network/agent_profile.py` changed in the range. It prints `checklist map: … sha256 f124dcd8…` and one `migration:` line (`--wrapper` still runs `test_launcher.py`) |
| Dry run on `../codex-container`, same range | Exit 0, wrapper unchanged. The same commands, without `--shared`, and two `migration:` lines (`--shared` still offered, `--wrapper` still runs `test_launcher.py`) |
| The six `AGENTS.md` sections | One SHA-256 for the six bodies of "Change workflow and validation environments", `fb5cb4159ddd95a0ae31c5534810a0e1c156c43faf9280dfe867c4fdace277f8`; each `CLAUDE.md` is `@AGENTS.md`; no line outside the introduction and "After closure" names another environment; `git diff --check` passed in the six repositories, each wrapper on its branch `validate-releases-in-batches` with only `AGENTS.md` changed |
| Static checks | `git diff --check`, `python3 -I tools/render_docs.py --check` and `openspec validate validate-releases-in-batches --strict` passed |

Parallel load: two Haiku subagents ran the Docgen unit discovery and the Rocky 9 checks at the same time on the session engine, while the host unit tests ran on the host. Their reports were checked against the logs; the Rocky skip reasons were rerun to read them.

Follow-up after closure:
- The next release, chosen by the operator: every mode of `python3 -I tools/select-tests.py --full` on WSL and on the native Linux host, under the release's section. Pending.
- Each wrapper's first adoption after this change: the migration of `docs/propagation.md` step 2. Pending.

**Host follow-ups of the tags since `sandbox-ref-38`.** The sections of `sandbox-ref-39` to `sandbox-ref-53` above keep their pending entries as written. Those that are runner modes on WSL or on the native Linux host, and the `tools/adoption-run.sh` runs there, resolve to the next release's section once its host runs pass. The release is the tag the operator picks for the wrappers' next adoption, which then runs every mode of `python3 -I tools/select-tests.py --full` on both hosts. The other pending entries are unchanged:
- Windows PowerShell 5.1 checks;
- sessions opened on other hosts, such as the Apple Silicon machine;
- operator checks with real accounts;
- the items that open a change (the launcher's name race) or belong to a wrapper's adoption (its `tests/test_network_runtime.py` installation list).

## Test selection by area (`select-tests-by-area`): 2026-12-02

**Changes.** The map `tools/test-areas.json`, the library `tools/areas.py`, the selector `tools/select-tests.py` and the guard `tests/test_areas.py`.

`tools/propagate.py` `checklist()` now derives its modes, selections, images and manual steps from the map:
- the launcher core also selects `--network`, `--qualification` and `--setup-runtime`;
- setup modules the core runs select `--wrapper`;
- session, policy and proxy code no longer select `--guard`;
- a changed test module also selects the modes of the test modules that import it;
- an unmapped or cross-cutting file selects every offered mode, and the report names it.

The host unit entry keeps its rule. `docs/propagation.md` and `AGENTS.md` describe the map. No shared file changed, so there is no tag.

Working session: Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64, host Python 3.11.2 with Git, `docgen:1.0.0` (Python 3.12.3) and Rocky 9 (Python 3.9.25).

| Check | Result |
| --- | --- |
| Selector on this change's working tree, `python3 -I tools/select-tests.py` | Unit `test_adoption_run test_areas test_propagate`; Python 3.9 compile of the five changed Python files; `git diff --check`, the render check and strict validation of the change; no runner mode. All ran, below |
| `test_areas`, `test_propagate`, `test_adoption_run` on the host | 69 passed in 50 s with 4 workers. `test_areas` covers the library, the guard with one mutation per check, the selector scenarios and the command on temporary Git repositories. `test_propagate` covers the scenarios of the modified requirement, including Claude's `sandbox-ref-35` to `sandbox-ref-36` order |
| `test_areas` in Docgen (no Git) and in Rocky 9 (Python 3.9.25) | 25 tests, 2 skipped (they need Git). The guard's tree walk honours `.gitignore` there |
| Unit discovery through `tools/parallel_tests.py` in Docgen | 780 tests in 205 s, 91 skipped. The 46 errors are `git` missing from the image, in `test_propagate`, `test_adoption_run` and `test_alignment.LineEndings` |
| Dry run `python3 -I tools/propagate.py ../claude-container sandbox-ref-38 sandbox-ref-53` | Exit 0, wrapper unchanged. Every offered mode is selected, because `network/agent_profile.py` changed in the range; the report names it |
| Static checks | Python 3.9 compile, `python3 -I tools/render_docs.py --check`, `git diff --check` and `openspec validate select-tests-by-area --strict` passed |

**History comparison (design D7).** The selector ran on the 15 tag ranges from `sandbox-ref-38`..`39` to `sandbox-ref-52`..`53`, before the importer rule was added. Its output was compared with each tag's section above.

- **Ranges that select everything.**
  - 38..39: `network/agent_profile.py` changed.
  - 48..49: `tests/run-runtime.sh` changed.
- **Ranges that narrow the unit selection.** 42..43, which changed only `network/qualification_runtime.py`, selects `test_qualification` and `test_platform` with `--qualification`. Its record ran the qualification, setup and setup wrapper suites plus the session and proxy suites.
- **Runner modes.** Most records ran none in the session, so the selector's modes are additions there. 52..53 ran `--qualification` and `--network`, and the selector picks both. With the importer rule it now also picks `--guard`, because `test_guard` imports `test_network_runtime`.
- **The one failure the selector drops** is in 42..43. The tag's follow-up on the Apple Silicon host hit a setup smoke crash on a SELinux `map` denial of the guard. That was a gap the fix exposed rather than a dependency the map misses: the range changed only the qualification runtime, the session had SELinux disabled, and `sandbox-ref-44` fixed the labels. No map change was needed.

Follow-up after closure:
- On WSL and on the native Linux host, run `tools/adoption-run.sh` for one wrapper with the derived checklist, and record that the runner consumed it unchanged. Pending.

## Reference tag `sandbox-ref-53` (2026-12-02)

Carries `cover-provider-lifecycle-in-reference`. The changes:
- the reference's provider sessions run through the fixture agent's own launcher and gate, with a test image that adds a synthetic `fixture` program to the runtime image. `tests/provider_session.py` is removed;
- the five provider lifecycle cases of the wrappers now run in the reference;
- the runtime test installations copy the qualified shared code, which fixes the missing `launcher/macos/guest.py`;
- `docs/launcher-test-map.md` maps the wrappers' network runtime cases.

The shared `tests/test_qualification.py` changed; no production file changed.

**Working session:**
- Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64;
- session container engine: Podman 6.2.0 server, `cgroupfs`, SELinux disabled;
- 4 CPUs;
- images built in the session from the pinned recipes, with network access: `localhost/sandbox-container:latest` (`964221b97b8f`, with the launcher's `build-inputs-hash` label) and `localhost/sandbox-container-guard-toolchain:development` (`41079716986b`).

**Before the change** (`ecf1e08`):

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --network` | 20 tests in 199 s: 13 failures, 1 error, 3 skips. 8 cases failed their gate with `status=qualification-required: [Errno 2] No such file or directory: '…/installed/launcher/macos'`. Since `sandbox-ref-39` the identity digests `launcher/macos/guest.py`, and the hand-written installation list did not copy it. `QualificationRuntime` of `tests/test_qualification.py` had the same list |
| Spike: provider sessions through `fixture-agent.sh --container-shell` with the reference image | Every gate failed in the guarded probe: `FileNotFoundError: … 'fixture'`. The probe runs the profile's agent command (`network/qualification_runtime.py:216-220`) |
| The same with a derived image that adds `/usr/local/bin/fixture` | 4 cases in 460 s: proxy death, TLS binding over three profiles, and the wrappers' concurrent-policies case passed, with gates of 36-46 s. The CA session failed only on the old `/sandbox-home` path |

**After the change.** The two runtime modes ran in parallel on the same engine for their first 186 s:

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --network` | 26 tests in 868 s (885 s elapsed). Every provider case, now through the fixture launcher, passed, and so did the five lifecycle cases. 10 gates ran: 8 for the fixture installation at 33.5-36.5 s each, one for each identity, and 2 for the reference wrapper (23.3 s, 35.2 s). Later cases reused the reports. Failed for the session's reason, as for earlier tags: the session's `cgroupfs` engine applies no cgroup limits, so `test_proxy_budgets_at_maximum_streams_and_slow_inspection` (`invalid literal for int() … 'max\n'`) and `test_proxy_resource_exhaustion_is_bounded_and_fails_closed` (`process budget not enforced`; the memory probe timed out) failed. Skipped: the two engine-image cases (`localhost/sandbox-container-engine:latest` not prepared) and the RPM mirror case |
| `bash tests/run-runtime.sh --qualification` | 48 tests in 162 s, 1 skip (no authentication method in the checkout profile). `launcher/macos` no longer appears. One failure came from the parallel run: both suites name their workspace `project`, and `create` of `project-0` collided with a container the other run removed before the launcher's lookup. Rerun alone, the case passed (1 test in 70 s). The launcher then exits with the create status instead of trying the next name (`launcher/core.sh:1846-1863`). That race is recorded for a later change |
| Unit discovery, `python3 -B tools/parallel_tests.py` in Docgen | 751 tests in 216 s with 4 workers, 89 skipped (the 4 new runtime cases among them). The 42 errors are `git` missing from the image |
| Host, Python 3.11.2 with Git | `test_alignment` and `test_propagate` passed |
| Contract tests and mutation checks | `QualificationContracts` and `NetworkRuntimeInstallation` pass. On a tmpfs copy whose installation list drops `launcher/macos/guest.py`, each fails naming that path |
| Map check | Every case of the five wrappers' network runtime suites appears once in `docs/launcher-test-map.md` (38 rows), and every reference case it names exists |
| Static checks | A Python 3.9.25 compile of the two test files (Rocky 9), `git diff --check` and `openspec validate cover-provider-lifecycle-in-reference --strict` passed |

For the changed shared file, `docs/propagation.md` asks for the unit discovery and `--qualification`. The reference's own `--network` ran because its file changed.

Follow-up after closure:
- On WSL and on the native Linux host (Rocky 9), run `--network` and `--qualification` in full, serially, on an engine with the `systemd` cgroup manager, including the budget and resource-exhaustion cases. Pending.
- A wrapper that adopts this tag must fix its own `tests/test_network_runtime.py` installation list, which also misses `launcher/macos/guest.py`, or drop the cases the map assigns to the reference. Pending.
- The launcher's name race above opens a new change: fixed by `retry-released-container-names`, `sandbox-ref-54`.

## Reference tag `sandbox-ref-52` (2026-12-02)

Carries `speed-up-launcher-tests`. It changes only test code: no production file changes.

**Changes:**
- a lighter shared fake engine;
- a test `timeout(1)` that shortens only stalled calls and logs the nominal bounds;
- budget rules compared as tables;
- each-choice matrices and an early-exit probe;
- the removed socket test and inert inputs;
- launcher cases grouped by contract phase;
- a SIGTERM repeat in the setup PTY helper;
- the reference-only parallel runner `tools/parallel_tests.py`.

Working session: Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64, rootless Podman 6.2.0 server with a 4.3.1 client, `cgroupfs`, SELinux disabled, 4 CPUs. Tests ran in `localhost/docgen:1.0.0` (Python 3.12.3) and in Rocky 9 (`c7307cfbcff9`, Python 3.9.25), each with a private executable tmpfs as `SANDBOX_TEST_TMPDIR`. The 42 errors of every Docgen discovery are `git` missing from the image, in `test_propagate`, `test_adoption_run` and `test_alignment.LineEndings`. Those modules passed on the host with Git.

| Measure (Docgen, 4 CPUs) | Before (`9268e08`) | After |
| --- | --- | --- |
| One fixture launch | 1.35-1.38 s, 13 fake engine calls of about 71 ms | 0.95 s, the same 13 calls |
| Serial `test_launcher` | 763 s (126 tests) | 374 s (129 tests) |
| Serial unit discovery | 974 s (733 tests) | 585 s (745 tests) |
| Unit discovery through the runner, 4 workers | 311 s (742 tests, before the test changes) | 192-198 s in 6 passes (745 tests) |
| Unit discovery through the runner, 8 workers | - | 153-166 s |

| Check | Result |
| --- | --- |
| `tests/test_parallel_tests.py` | 9 passed under Python 3.12 and 3.9 |
| Runner against serial discovery | The same counts: 745 run, 85 skipped, the same 42 `git` errors |
| `test_launcher` and `test_wrapper`, serially and through the runner | Passed. Each `-k` phase pattern (`LauncherArgument`, `LauncherHostState`, `LauncherMountImage`, `LauncherEngine`, `LauncherCreation`, `LauncherShutdown`) selects only its own cases: 129 in all |
| Rocky 9, Python 3.9.25 | `test_launcher`, `test_wrapper` and `test_parallel_tests` through the runner: 144 passed. `test_setup` and `test_setup_wrapper`: passed. The changed files compile |
| Host, Python 3.11.2 with Git | `test_alignment` and `test_propagate`: 53 passed |
| Mutation checks on a tmpfs copy | Each mutation makes the named test fail: the old fake engine (import check); `engine()` bound to 30 s (nominal bound); `start` under `timeout(1)` (healthy session); kernel threshold `>= 15` (table fails naming `5.14`); a renamed `process_budget_rule` (layout message). An indented closing brace still passes, because the extracted text then holds the whole function |
| `AF_UNIX` refused (seccomp profile in Docgen) | `test_launcher` at `HEAD`: 108 errors in `setUp` and 2 failures. Now: no error. 4 failures remain, from the synthetic control helper's proxy socket, which `network/session.py` waits for. The working session also refuses `AF_UNIX`, but its drvfs workspace has no POSIX permissions, so the module cannot pass there |
| Stability | 3 passes with 4 workers and 1 with 8 workers on the final code: no failure. Before the PTY helper fix, one 8-worker pass and one 4-worker setup-suite run timed out in `test_setup_wrapper` |
| Setup PTY race | A probe with a child calling `input()` on a PTY, sent SIGTERM as soon as its prompt appeared: 0 of 60 hangs on an idle host, 24 of 60 with 8 busy CPUs. Repeated `test_managed_rerun_reviews_saved_defaults_without_inheriting_launch_values` with 8 busy CPUs: the old helper failed 8 of 12 runs, the new one passed 12 of 12 |
| Static checks | `git diff --check` and `openspec validate speed-up-launcher-tests --strict` passed. `tools/shellcheck.sh` was not required, because no `*.sh` file changed |

For the changed shared files, `docs/propagation.md` asks for the unit discovery, `--wrapper` and `--setup`. They are synthetic, and ran above in the session.

Follow-up after closure:
- On WSL and on the native Linux host (Rocky 9), run the unit discovery serially and through `tools/parallel_tests.py`, and `bash tests/run-runtime.sh --wrapper` and `--setup`. Pending.
- Setup itself can lose a SIGTERM that arrives right after a prompt, the race the PTY helper now works around. A later change decides whether setup should handle it.

## Reference tag `sandbox-ref-51` (2026-12-02)

Carries `link-toolchain-repos-in-docs`.

Docs-only template update turning all nine standalone toolchain repository
entries in `docs/templates/toolchains.md.tmpl` (and rendered
`docs/toolchains.md`) into direct GitHub links (`https://github.com/yarilc/<repo>`).
No code or test changes; verified with `python3 -I tools/render_docs.py --check`,
`git diff --check`, and `openspec validate link-toolchain-repos-in-docs --strict`
(unit/runtime suites intentionally skipped per operator direction).

## Reference tag `sandbox-ref-50` (2026-12-02)

Carries `simplify-user-docs-with-templates`.

Replaced the ~1,400-line `README.md` with a concise Quick Start landing page
(~109 lines in `sandbox-container`, ~117 lines in agent wrappers) backed by six
focused user guides (`docs/{linux,macos,windows,toolchains,mirrors,security}.md`)
generated from one agent-neutral template set in `docs/templates/`.

The changes:
- Added `docs/templates/{README,linux,macos,windows,toolchains,mirrors,security}.md.tmpl`,
  `agent/readme-notes.md` (reference role note), and stdlib Python 3.9+ renderer
  `tools/render_docs.py` (driven by `<target>/agent/profile.json`, fail-closed on
  unknown or unresolved `{{...}}` placeholders, `--check` drift check).
- Updated the macOS Quick Start and `docs/macos.md` from real Apple Silicon
  testing: recommend Homebrew Podman (`brew update && brew install podman`) over
  the desktop/app installer, configure `~/.config/containers/containers.conf`
  (`[machine]` `volumes = ["/Users:/Users", "/Volumes:/Volumes"]`) before
  `podman machine init`, and include adding `~/.local/bin` to `PATH` (`~/.zshrc`
  on macOS, shell profile on Linux/WSL) as a preliminary step.
- Extended `tools/propagate.py` (`plan()`, `report()`, `apply()`) to render
  `docs/templates/*.md.tmpl` into sibling wrappers using each target's
  `agent/profile.json` and optional `agent/readme-notes.md` without copying raw
  templates or adding rendered docs to `MANIFEST`, and updated `docs/propagation.md`.
- Updated stale README pointers in `launcher/core.sh`, `launcher/windows/core.ps1`,
  `tools/propagate.py` (`MACOS_STEP`), `tools/windows-validate.ps1`, and
  `docs/setup.md`.
- Added `tests/test_render_docs.py` and templated-propagation tests in
  `tests/test_propagate.py`.

Working session — Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64,
rootless Podman 6.2.0 server, 4.3.1 client, `cgroupfs`, SELinux and AppArmor
disabled.

| Check | Result |
| --- | --- |
| `test_render_docs` | 7 passed on host Python 3.11.2, Docgen Python 3.12 and Rocky 9 Python 3.9.25: template neutrality across all 6 repo identifiers + fixture, `--check` drift detection, concise `README.md` (`<= 160` lines), fixture-agent rendering (with/without `agent/readme-notes.md`), read-only preview rendering against all 5 sibling wrappers, unknown/unclosed placeholder refusal, and relative link + `#anchor` verification across all 7 rendered docs. |
| `test_propagate` and `test_adoption_run` | 40 passed on host Python 3.11.2 with Git (32 `test_propagate` including templated doc dry-run/`--apply`, notes present/absent, legacy tag preservation and unknown-placeholder fail-closed refusal; 8 `test_adoption_run`). |
| `test_alignment`, `test_image_pins`, `test_agent_profile` | 58 ran (55 passed, 3 skipped, 0 failures) together with `test_render_docs` on host Python 3.11.2 (21/21 `test_alignment`). |
| Docgen Python 3.12 unit suite (`test_launcher`, `test_wrapper`, `test_setup`, `test_toolchains`, `test_mirror_profiles`, `test_macos_launcher`, `test_windows_bootstrap`, `test_windows_enter`, `test_render_docs`) | 360 ran (359 passed, 1 container skip in `test_launcher`, 0 failures). |
| Rocky 9 Python 3.9.25 compile and unit suite (`test_render_docs`, `test_setup`, `test_toolchains`, `test_mirror_profiles`, `test_macos_launcher`, `test_windows_bootstrap`, `test_windows_enter`) | `py_compile` passed on all modified/added Python files; 228 ran, 228 passed, 0 failures. |
| Static checks | `bash -n` on tracked `*.sh`, `bash tools/shellcheck.sh .` (ShellCheck 0.11.0), Python 3.11 `py_compile`, `python3 -I tools/render_docs.py --check`, ASCII/LF check on `launcher/windows/core.ps1` and `tools/windows-validate.ps1`, `git diff --check`, and `openspec validate simplify-user-docs-with-templates --strict` all passed. |
| `tools/powershell.sh` and container runtime modes (`--wrapper`, default runtime) | Unavailable in the working session: `localhost/sandbox-container:latest` and the pinned PowerShell image are not prepared in the session engine. |

Follow-up after closure:

- Run `bash tools/powershell.sh .` (covering `launcher/windows/core.ps1`), `--wrapper`, and default runtime mode on WSL/native Linux where runtime images are prepared.
- Propagate `sandbox-ref-38 -> sandbox-ref-50` to `claude-container`, `codex-container`, `opencode-container`, `pi-container`, and `antigravity-container` via `tools/propagate.py` (optionally adding brief `agent/readme-notes.md` files for wrapper-specific notes).

## Reference tag `sandbox-ref-49` (2026-12-02)

Carries `remove-bundled-catalogs`.

The bundled `setup/toolchain-catalog/` (7 recipes) and `setup/mirror-catalog/`
(6 profiles) directories were superseded by the 9 standalone, versioned,
dual-architecture (`x86_64` and `aarch64`) toolchain kit repositories
(`go-toolchain`, `jvm-toolchain`, `python-toolchain`, `rust-toolchain`,
`node-toolchain`, `rocky9-systemd-toolchain`, `al2023-systemd-toolchain`,
`ubuntu-24.04-systemd-toolchain`, `docgen-toolchain`).

The changes:
- Removed `setup/toolchain-catalog/*.json` and `setup/mirror-catalog/*.json`,
  plus `TOOLCHAIN_CATALOG` and `MIRROR_CATALOG` from `setup/common.py`'s
  `MANIFEST` (shrinking `MANIFEST` cleanly to 59 files across Linux setup,
  Windows install and macOS staging).
- Removed catalog lookup, validation and listing from `setup/toolchains.py`
  and `setup/mirrors.py`, and removed the unused `catalog` parameter from
  `network/mirror_policy.py`. `--container-toolchain add <recipe.json>` and
  `--container-mirror add <profile.json>` treat every argument strictly as a
  file path; `list` shows only installed entries.
- Updated `launcher/core.sh` help and usage strings, `README.md` (with an
  index of the 9 standalone toolchain repositories) and `docs/setup.md`.
- Updated `tools/propagate.py` (`apply()`) so deleting removed shared files
  also prunes empty parent directories strictly inside the target checkout
  (clearing `setup/toolchain-catalog/` and `setup/mirror-catalog/` when
  sibling wrappers adopt `sandbox-ref-49`).
- Updated `tools/mirror-validate.sh`, `tools/mirror-validate.ps1` and
  `tools/windows-validate.ps1` to generate self-contained temporary RPM and
  toolchain validation fixtures (`validate-mirror-rocky9`,
  `validate-mirror-al2023`, `validate-mirror-langs`, `validate-node24`)
  without touching operator-installed profiles or requiring bundled catalogs,
  and removed the catalog-only `SANDBOX_TOOLCHAIN_EXAMPLES` runtime test.

Working session — Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64,
rootless Podman 6.2.0 server, 4.3.1 client, `cgroupfs`, SELinux and AppArmor
disabled.

| Check | Result |
| --- | --- |
| `test_toolchains` | 68 passed in Docgen (Python 3.12) and 68 passed in Rocky 9 (Python 3.9.25). Covers file-only `add` refusal for bare/missing names, installed-only `list`, absence of `setup/toolchain-catalog/` in `ROOT` and `MANIFEST`, plus existing schema, extraction, SELinux and image-store checks. |
| `test_mirror_profiles` and `test_dependency_mirror` | 41 passed and 1 skipped (`npm` absent) in Docgen (Python 3.12); `test_dependency_mirror` 27 passed on host Python 3.11.2 with real `npm 10.9.9`; 39 passed in Rocky 9 (Python 3.9.25: 15 `test_mirror_profiles` + 24 host-runnable `test_dependency_mirror` cases). |
| `test_launcher` and `test_wrapper` | 131 passed and 1 skipped in Docgen (`test_wsl_drive_roots_refused_but_subdirectories_accepted` skips inside the container). Verifies `<recipe.json>` / `<profile.json>` usage/help output and empty mirror `list` dispatch without catalog files. |
| `test_setup` and `test_setup_wrapper` | 111 passed in Docgen (Python 3.12: 102 `test_setup`, 9 `test_setup_wrapper`); `test_setup` 102 passed in Rocky 9 (Python 3.9.25). |
| `test_mirror_validate` | 7 passed in Docgen (Python 3.12) and 7 passed in Rocky 9 (Python 3.9.25), covering catalog-free build-context preflight, generated `validate-mirror-rocky9`/`validate-mirror-al2023`/`validate-mirror-langs` profiles, and ASCII/LF checks on `tools/mirror-validate.ps1`. |
| `test_propagate` and `test_adoption_run` | 39 passed on host Python 3.11.2 with Git (31 `test_propagate`, including empty-subdirectory pruning on removed shared files while keeping non-empty directories intact, and 8 `test_adoption_run`). |
| `test_alignment`, `test_image_pins`, `test_agent_profile`, `test_engine`, `test_macos_launcher`, `test_windows_bootstrap`, `test_windows_enter`, `test_session`, `test_qualification`, `test_mux`, `test_network_feasibility`, `test_network_policy`, `test_tls_client_hello`, `test_tls_proxy`, `test_platform`, `test_guard` | Passed across Docgen (Python 3.12: 513 total tests across 22 modules, 0 failures, 36 runtime/npm skips and 2 expected git-absent `LineEndings` errors), host Python 3.11.2 with Git and sibling checkouts (161 tests, 157 passed, 4 skipped, 0 failures, including 21/21 `test_alignment`), and Rocky 9 Python 3.9.25 host-runnable sweep (310 tests, 308 passed, 2 skipped, 0 failures). |
| Static checks | `bash tools/shellcheck.sh .` passed with pinned ShellCheck 0.11.0 across all tracked `*.sh` files; `bash -n` passed on all tracked `*.sh` files; `py_compile` passed under Python 3.11.2 and Python 3.9.25 on all 11 modified Python files; ASCII/LF verified on `tools/windows-validate.ps1` and `tools/mirror-validate.ps1`; all inline JSON fixtures in `tools/windows-validate.ps1`, `tools/mirror-validate.ps1` and `tools/mirror-validate.sh` (`x86_64` and `aarch64`) passed real `toolchains.validate_recipe` / `mirror_policy.profile` validation; `git diff --check` and `openspec validate remove-bundled-catalogs --strict` passed. |
| Container runtime modes (`--setup`, `--setup-runtime`, `--qualification`, `--wrapper`, default runtime, `--network`) and `tools/powershell.sh` | Unavailable in the working session: `localhost/sandbox-container:latest`, `localhost/sandbox-container-guard-toolchain:development` and the pinned PowerShell image are not prepared in the session engine, and restricted modes refuse the session's remote TCP `CONTAINER_HOST`. |

Follow-up after closure:

- Run full checklist container runtime modes (`--setup`, `--setup-runtime`, `--qualification`, `--wrapper`, default runtime, `--network`) and `bash tools/mirror-validate.sh .` on WSL and native Linux.
- Run `.\tools\windows-validate.ps1` and `.\tools\mirror-validate.ps1` on Windows PowerShell 5.1 and PowerShell 7, plus `bash tools/powershell.sh .` where the PowerShell image is available.
- Propagate `sandbox-ref-38 -> sandbox-ref-49` to `claude-container`, `codex-container`, `opencode-container`, `pi-container` and `antigravity-container` using `tools/propagate.py` in a dedicated follow-up pass.

## Reference tag `sandbox-ref-48` (2026-12-01)

Carries `support-selinux-toolchains-and-ca`.

Three remaining host-to-container paths still broke or relied on implicit
behavior on enforcing SELinux engines (such as the Apple Silicon Podman
Machine running Fedora CoreOS):
- `setup/toolchains.py` (`add`, `verify`, `list`, `remove`) did not query
  `SELinuxEnabled`, label newly created custom toolchain libraries, or
  refuse existing unlabeled libraries before running confined `container_t`
  verification containers; `list`, `remove` and `verify` also created an
  empty missing library directory as a side effect.
- `launcher/core.sh` and `setup/setup.py` mounted or passed custom host CA
  bundle paths directly for confined sessions, the session container engine
  and `build-ca` image build secrets, which fails on `$HOME` files carrying
  `default_t` or `user_home_t`.
- `launcher/engine/containers.conf` replaced the base configuration without
  explicitly declaring `label = false` under `[containers]`.

The changes:
- `setup/toolchains.py` adds `create=False` for `list`, `remove` and
  `verify`, labels a newly created empty library with `container_file_t:s0`
  on SELinux engines (removing it if `chcon` fails), and refuses existing
  unlabeled libraries in `add` and `verify` before any fetch or container
  call with Linux/macOS/Windows setup and `chcon` guidance.
- `launcher/core.sh` stages a private `0400` copy of the selected host CA
  bundle in the labeled `$session_dir/ca-bundle.pem` for the agent
  container and session engine, and stages `0400` `build-ca.pem` in a
  private labeled temporary directory for `--container-build` and on-demand
  builds, cleaning it up on completion, error or signal without relabeling
  the operator's host file.
- `setup/setup.py` stages a private `0400` `build-ca.pem` in a labeled
  temporary directory for setup's guard-toolchain build when `ca_bundle` is
  non-empty and cleans it up automatically.
- `launcher/engine/containers.conf` explicitly declares `label = false`
  under `[containers]`.

Working session — Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64,
rootless Podman 6.2.0 server, 4.3.1 client, `cgroupfs`, SELinux and AppArmor
disabled.

| Check | Result |
| --- | --- |
| `test_toolchains` | 73 passed in Docgen (Python 3.12) and 73 passed in Rocky 9 (Python 3.9.25). New cases cover newly created library labeling, failed `chcon` cleanup, existing unlabeled library refusal in `add` and `verify` with Linux/macOS/Windows guidance, existing labeled and fixed-context library acceptance, SELinux disabled no-op, unverifiable `SELinuxEnabled` responses, and non-creating `list`, `remove` and `verify` (zero engine calls in `list`). |
| `test_launcher` and `test_wrapper` | 131 passed and 1 skipped in Docgen (`test_wsl_drive_roots_refused_but_subdirectories_accepted` skips inside the container where `/mnt` has no single-letter drive root). Updated CA cases and a new SELinux CA case check staged `0400` session and engine copies, staged labeled `build-ca` copies on `--container-build` and on-demand builds, cleanup on exit and failure, failing `chcon` stopping a build before `podman build`, and that the operator's host CA file is never relabeled. |
| `test_setup` and `test_setup_wrapper` | 112 passed in Docgen (Python 3.12); `test_setup` 103 passed in Rocky 9 (Python 3.9.25). New cases check `build_image` staged `0400` `build-ca.pem`, SELinux labeling when `selinux=True`, no labeling when `selinux=False`, automatic cleanup on success and failure, and `prepare_artifacts` forwarding `selinux`. |
| `test_engine` | 20 passed in Docgen (Python 3.12) and 20 passed in Rocky 9 (Python 3.9.25), including verification that `launcher/engine/containers.conf` sets `label = false` under `[containers]` and rejects its omission or `label = true`. |
| `test_session`, `test_qualification` and `test_macos_launcher` | 83 passed and 8 skipped in Docgen. The skips require the disposable native rootless harness. |
| `test_mirror_profiles` and `test_dependency_mirror` | 41 passed and 1 skipped in Docgen (the `npm`-dependent case is absent in Docgen and passed on host Python 3.11.2). |
| `test_alignment`, `test_image_pins`, `test_propagate` and `test_adoption_run` | 68 passed (21 alignment, 9 image pins, 38 propagation and adoption) using host Python 3.11.2 and Git with sibling checkouts available. |
| Static checks | `bash tools/shellcheck.sh .` passed with the pinned ShellCheck 0.11.0. `bash -n launcher/core.sh`, `git diff --check` and strict OpenSpec validation of the change passed. Python 3.9.25 in the Rocky 9 image compiled all 7 changed Python files (`setup/toolchains.py`, `setup/setup.py`, `tests/fake_podman.py`, `tests/test_toolchains.py`, `tests/test_launcher.py`, `tests/test_setup.py`, `tests/test_engine.py`). |
| Enforcing SELinux, Apple Silicon and native runner modes | Unavailable in the session, whose kernel has no SELinux, which has no Mac, and whose remote TCP engine the launcher refuses for restricted modes. |

Follow-up after closure:

- On the Apple Silicon Podman Machine with SELinux `Enforcing`:
  - rerun `--container-setup` (confirming engine image rebuild with
    `label = false`) and test with a custom host CA bundle stored under
    `$HOME` (`default_t`) across setup build, smoke and an interactive
    session;
  - run `--container-toolchain add` targeting a new custom
    `SANDBOX_CONTAINER_TOOLCHAINS_DIR` (confirming automatic labeling of
    the empty directory) and verify refusal with `chcon` guidance on an
    existing unlabeled directory;
  - run the ARM64 nested `systemd` check from `docs/setup.md` (Rocky Linux
    9 ARM64 init image `sha256:6e04b867...`) to validate `--systemd=always`,
    `systemctl is-system-running`, `systemd-run` and `journalctl` under
    SELinux `Enforcing`;
  - verify ELF binary execution (`execute` + `map`) inside a shared Mac
    `virtiofs` (`context=nfs_t`) workspace during a confined session.
- Run unit discovery and the `--qualification`, `--setup` and
  `--setup-runtime` modes on WSL and native Linux.

## Reference tag `sandbox-ref-47` (2026-12-01)

Carries `install-macos-managed-command`.

On macOS, sessions started only from a checkout's `sandbox-container.sh`,
invoked by its absolute path. The `~/.local/bin` command that setup wrote
lived inside the Podman Machine. Now, after a completed setup, the macOS entry
installs a private copy of the setup inputs in `~/.local/lib/<name>` on the
Mac, with `releases/<id>` and `current`, and the managed command
`~/.local/bin/<name>`. When that directory is not on `PATH`, it prints the
`~/.zshrc` line. The setup plan lists the command, and a failed or declined
setup changes nothing on the Mac.

Working session — Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64,
rootless Podman 6.2.0 server, 4.3.1 client, `cgroupfs`, SELinux and AppArmor
disabled.

| Check | Result |
| --- | --- |
| `test_macos_launcher`, `test_setup` and `test_setup_wrapper` | 128 passed in Docgen. New macOS cases use a synthetic home containing a space and a stubbed machine and transport. They check the copy's bytes and modes, `current` and the exact dispatcher after a completed setup, and the `PATH` guidance only when `~/.local/bin` is missing from `PATH`. `WRAPPER_MACOS_COMMAND` appears only in setup requests, and guest exit statuses 1 and 130 write nothing. An unrelated file, a symlink or a directory at the command path, and a group-writable installation, are refused before the transport. A newer checkout moves `current` while the command stays; setup from the installed copy keeps it and rewrites a missing command. A write failure after the guest setup returns 1 and keeps the previous copy and command. Workspaces overlapping the copy or the command are refused, and the dispatcher passes exact arguments to the installed entry. These cases found a defect, fixed in the change: the first setup created `~/.local/lib/<name>` with the default `0755` mode, so the next setup refused it. A setup case covers the plan line, the last step and the unchanged output without the variable. |
| `test_launcher` and `test_wrapper` | 131 passed in Docgen. |
| Repository alignment | 21 passed using host Python and Git with sibling checkouts available. |
| Static checks | `bash tools/shellcheck.sh .` passed with the pinned ShellCheck 0.11.0. A generated dispatcher for a home with a space passed it at style level. `git diff --check` and strict OpenSpec validation of the change passed. Python 3.9.25 in the Rocky 9 image compiled `launcher/macos/entry.py` and `setup/setup.py`. |
| macOS install and command on an Apple Silicon Mac | Unavailable in the session, which has no Mac. |

Follow-up after closure:

- On the Apple Silicon Mac, run `--container-setup` from the checkout. Record:
  - the plan line and the command and `PATH` messages;
  - a session started by name from a shared project, with `~/.local/bin` on
    `PATH` in a new zsh;
  - a session after the checkout is moved;
  - a second setup from an updated checkout that moves `current`;
  - a refused setup with an unrelated file at the command path.

  Result (2026-12-01): passed, in mirror mode, with SELinux `Enforcing` in
  the guest.
  - Setup from the checkout ended with `Start sessions with
    $HOME/.local/bin/sandbox-container from a shared project
    directory.` The entry then printed `macOS command:
    $HOME/.local/bin/sandbox-container` and, as `~/.local/bin` was not
    on `PATH`, the `export` line for `~/.zshrc`.
  - After the line was added to `~/.zshrc`, `sandbox-container --container-shell
    -c date` from a shared project in a new zsh ran under the enforced guard.
    It ran again after the checkout had been moved to `sandbox-container-tmp`.
  - With an unrelated file at `~/.local/bin/sandbox-container`, setup from the
    moved checkout stopped with `An unrelated file occupies the macOS command
    path $HOME/.local/bin/sandbox-container; move it away and rerun
    setup.`, before any guest connection.
  - A setup run after the original command was restored moved `current` from
    `releases/a29466ce5e1847dbab79a66e9d3264d3` to
    `releases/14832d5d400c4ff18dbc3850df07323f`. The command used for it was
    not recorded.
  - `sandbox-container --container-setup` from the installed copy then kept
    `current` at `releases/14832d5d400c4ff18dbc3850df07323f`. Its plan listed
    `macOS command: $HOME/.local/bin/sandbox-container (installed copy
    in ~/.local/lib/sandbox-container/current, written on the Mac after
    activation)`. After it completed, the entry printed only the command line,
    because `~/.local/bin` was on `PATH`.
- Run unit discovery and the `--qualification`, `--setup` and
  `--setup-runtime` modes on WSL and native Linux.

## Reference tag `sandbox-ref-46` (2026-12-01)

Carries `support-selinux-egress-sessions`.

Before the change, on the Apple Silicon Podman Machine with SELinux
`Enforcing`, mirror setup with `sandbox-ref-45` failed in the gate's shared
phase. The proxy was denied `read` on its configuration in the unlabeled
session directory, exited with status 1, and the session helper reported only
the expired readiness deadline. This also showed that confined containers
cannot read unlabeled home files either, which `sandbox-ref-44` had assumed
they could. The changes:
- On SELinux engines, every launch labels the session directory it creates,
  and the gate labels its own scratch directory.
- The TLS fixture proxy runs a staged copy of its program.
- A proxy that exits before readiness is reported at once with its status and
  output.

Working session — Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64,
rootless Podman 6.2.0 server, 4.3.1 client, `cgroupfs`, SELinux and AppArmor
disabled.

| Check | Result |
| --- | --- |
| `test_launcher`, `test_wrapper` and `test_macos_launcher` | 142 passed in Docgen. A new case, with the stub SELinux tools, covers the session directory label in unrestricted, offline and mirror launches. The label comes once, while the directory is empty. A failing label stops the launch before any container call and removes the directory. The existing SELinux cases now also expect the session directory label, including the qualification probe's, which still checks no state directory. |
| Qualification, setup and setup wrapper | 158 passed and 8 skipped in Docgen. The skips require the disposable native rootless harness. A new gate case covers one label on the empty scratch directory with SELinux enabled, none without it, and a failing label that stops the gate before any engine call and leaves no scratch behind. |
| Restricted session and toolchains | 97 passed in Docgen. The TLS case checks the staged fixture copy (`0400`, `ro,Z`) and that no installation path is mounted. A new case reports a proxy that exited with status 1 within 3 seconds, with the last 20 lines of its output: control characters removed, lines cut to 300 characters and the record to 2,048. A running proxy, and a failing state query, keep the deadline report, with at most one state query every half second. |
| Repository alignment | 21 passed using host Python and Git with sibling checkouts available. |
| Static checks | `bash tools/shellcheck.sh .` passed with the pinned ShellCheck 0.11.0. `bash -n launcher/core.sh`, `git diff --check` and strict OpenSpec validation of the change passed. Python 3.9.25 in the Rocky 9 image compiled `network/session.py` and `network/qualify.py`. |
| Enforcing SELinux, mirror and provider sessions | Unavailable in the session, whose kernel has no SELinux, and whose engine the launcher refuses for restricted modes because it is reached over TCP. |

Follow-up after closure:

- On the Apple Silicon Podman Machine with SELinux `Enforcing`, run fresh
  `--container-setup` in mirror mode. Record:
  - the shared, isolated and TLS qualification phases;
  - a mirror session with an approved read and a denied request;
  - an exiting proxy report, if any.

  Record the stage and AVC evidence for any additional failure.
  Result (2026-12-01): passed with SELinux `Enforcing`.
  - Fresh setup in mirror mode passed qualification, including the TLS phase,
    and activated the release.
  - A mirror session without active profiles ran `date` under the enforced
    guard. Its proxy session directory was in
    `~/.local/state/sandbox-container-egress`. The only diagnostic was the
    closing `transport-closed` record, which shows that the agent's relay had
    connected to the proxy's socket.
  - `--container-mirror add npm` and `--container-mirror verify npm` passed.
  - With `.sandbox-mirrors.json` selecting `npm`, a session reported
    `mirror profile=npm revision=1` and ran `npm view ms version` (`2.1.3`).
  - Mirror requests: `GET /mirror/npm/registry/ms` returned `200`; `PUT` on
    the same path and `GET /mirror/unknown/registry/ms` returned `403`.
  - A direct `https://registry.npmjs.org/ms` request was blocked
    (`URLError`).
  - The exit diagnostics listed `invalid-request-line`,
    `mirror-profile-unavailable` and `transport-closed`, with no host or
    request data.
- On the same guest, run a session with an image toolchain and its container
  engine.
  Result (2026-12-01): passed with SELinux `Enforcing`.
  - `--container-toolchain add` with an operator recipe for
    `docker.io/library/alpine@sha256:45e09956dc667c5eff3583c9d94830261fb1ca0be10a0a7db36266edf5de9e1d`
    pulled the image into the library store and verified it.
  - A mirror session with the `npm` profile then passed qualification and
    reported `container engine test-prj-engine-session.7z1JTy8DVfjP: the
    session budgets apply to it as well`.
  - Under the enforced guard, it ran
    `podman run --rm --network=none <alpine> cat /etc/alpine-release`
    (`3.20.10`).
  - The only diagnostic was the closing `transport-closed` record.
- Provider mode: run `tests/run-runtime.sh --network` in the guest, which has
  never run there. Alternatively, run a provider setup and session through a
  sibling wrapper after it adopts `sandbox-ref-46`.
- Run unit discovery and the `--qualification`, `--setup` and
  `--setup-runtime` modes on WSL and native Linux.

## Reference tag `sandbox-ref-45` (2026-12-01)

Carries `fix-macos-setup-guidance`.

Before the fix, on the Apple Silicon Podman Machine with SELinux `Enforcing`,
the `sandbox-ref-44` follow-up passed setup, sessions and an added toolchain.
After `restorecon -F`, a launch from the macOS entry stopped as intended, but
its setup step named the release path inside the guest. The launcher built
that step from the wrapper path it was invoked with, and had a special case
only for the Windows entry. Launches from the macOS entry now name
`<wrapper>.sh --container-setup` from the checkout on the Mac. The label
refusal also says to run its `chcon` command inside the machine. The
documentation now states that a plain `restorecon` keeps the customizable
`container_file_t` label.

Working session — Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64,
rootless Podman 6.2.0 server, 4.3.1 client, `cgroupfs`, SELinux and AppArmor
disabled.

| Check | Result |
| --- | --- |
| `test_launcher`, `test_wrapper` and `test_macos_launcher` | 141 passed in Docgen. A new case covers the macOS step in the "setup required" refusal and in the label refusal, with the stub SELinux tools, and the Linux step with an empty variable. The Windows case is unchanged. |
| Repository alignment | 21 passed using host Python and Git with sibling checkouts available. |
| Static checks | `bash tools/shellcheck.sh .` passed with the pinned ShellCheck 0.11.0 on the 17 tracked `*.sh` files. `bash -n launcher/core.sh`, `git diff --check` and strict OpenSpec validation of the change passed. |
| Launch from the macOS entry | Unavailable in the session, which has no Mac or Podman Machine. |

Follow-up after closure:

- On the Apple Silicon Podman Machine, update the installation with
  `--container-setup` from the checkout. Reset the configuration directory's
  label with `restorecon -F -R`. Confirm that a launch from the Mac stops with
  the Mac setup step and the machine hint for `chcon`, then restore the label
  with the suggested command and confirm that the next launch starts.
  Result (2026-12-01): passed with SELinux `Enforcing`.
  - Setup from the checkout at `sandbox-ref-45` ended with `Sandbox: ready`.
    It labeled only `~/.config/sandbox-container`, which an earlier
    `restorecon -F` had reset. `~/.config/openspec` and the toolchain library
    kept their labels and were not listed.
  - A launch from the checkout itself was refused with `Choose a project share
    outside the macOS entry and Podman Machine control paths.` From a shared
    project, a session ran `date` under the enforced guard.
  - After `restorecon -F -R ~/.config/sandbox-container`, the next launch
    stopped before container creation with `state directory has no container
    label on this SELinux host: /var/home/core/.config/sandbox-container; run
    sandbox-container.sh --container-setup from its checkout on the Mac, or
    label it inside the machine (podman machine ssh) with: chcon -R -t
    container_file_t -l s0 -- /var/home/core/.config/sandbox-container`.
  - Setup rerun from the Mac labeled the directory again and passed
    qualification (`locally-qualified`). The next session ran `date` under the
    enforced guard.
- Carried from `sandbox-ref-44`: on the same guest, a mirror session and a
  session with an image toolchain and its container engine; provider sessions
  through an agent wrapper after its adoption.
  Result (2026-12-01): fresh setup in mirror mode failed in the gate's shared
  phase with `egress proxy unavailable: readiness deadline expired; check
  immutable image and policy`. The guest showed the cause:
  - One container AVC: `container_t:s0:c914,c978` was denied `read` on
    `manifest.json`, labeled `default_t`, at 18:18:23 guest time. The proxy
    reads that file first from the session configuration, inside the gate's
    scratch tree beside the release.
  - The `died` event of `sandbox-container-egress-session.6NzSgabOXf98` with
    `exit=1` followed at 17:18:24 UTC, one second later.
  - The `releases` directory and `~/.local/state` were `default_t`.

  Setup removed the candidate's tags. The session with an image toolchain was
  not reached. See `sandbox-ref-46`.
- Run unit discovery and the `--qualification`, `--setup` and
  `--setup-runtime` modes on WSL and native Linux.

## Reference tag `sandbox-ref-44` (2026-12-01)

Carries `support-enforcing-selinux-sessions`.

Before the change, on the Apple Silicon Podman Machine with SELinux
`Enforcing`, `sandbox-ref-43` passed local qualification. The setup smoke
session then exited with status 139, because `container_t` was denied `map` on
the installed guard, labeled `default_t` in the guest home. A spike in the
guest, recorded in the change's design, showed three things:

- a staged copy of the guard mounted `ro,Z` runs;
- unlabeled directories in the guest home cannot be written;
- the Mac shared volume, mounted with a fixed context, can be written.

Restricted sessions now mount staged copies of the release files. Setup labels
the wrapper's state directories and toolchain library with consent. Launches
label only the directories they create, and refuse existing ones that are not
labeled.

Working session — Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64,
rootless Podman 6.2.0 server, 4.3.1 client, `cgroupfs`, SELinux and AppArmor
disabled.

| Check | Result |
| --- | --- |
| Qualification, setup and setup wrapper | 157 passed and 8 skipped in Docgen with private executable scratch storage. The skips require the disposable native rootless harness. New setup cases cover the plan lines, labels and preparation effects on an SELinux engine, labeling before the smoke check and the smoke workspace label. They also cover no labels for usable directories or without SELinux, cancelled consent, a failing `chcon`, and the label and fixed-context rule on a synthetic mount table. |
| Restricted session, toolchains, macOS launcher and wrapper | 113 passed in Docgen. New session cases cover the staged copies and their modes in every mode and for the probe, and that no installation path is mounted. They also cover refusal of a guard changed after preflight, and of a stage that is not fresh, private or beside the installation. A toolchain case covers `launch-env --selinux`. |
| `test_launcher` | 123 passed in Docgen. New cases with stub `stat`, `findmnt` and `chcon` cover: the stage beside the release and its removal, also after a failing session; labels on new state directories and a new library; acceptance of labeled and fixed-context directories; refusal of unlabeled, privately labeled and read-only directories and of an unlabeled library, before anything is created in them; a failing label; the qualification probe's exemption; no label query or change without SELinux; invalid SELinux responses. These cases found two defects, fixed in the change: an unlabeled isolated home got labeled children before its refusal, and the probe's scratch state was refused. |
| Repository alignment | 21 passed using host Python and Git with sibling checkouts available. |
| ShellCheck | `bash tools/shellcheck.sh .` passed on the 17 tracked `*.sh` files, `launcher/core.sh` included. It used the pinned ShellCheck 0.11.0 image, which the operator added to the toolchain library as an image toolchain during the session. |
| Real Podman smoke | Passed on this SELinux-disabled engine. A container ran from a guard copy and a `resolv.conf` copy, staged in a `.sandbox-container-session.*` directory beside a scratch release and mounted `ro,Z`. It ran the staged program and read the resolver configuration. Podman kept `label=level:s0` in `SecurityOpt` and applied no process or mount label. |
| Static checks | `bash -n launcher/core.sh`, `git diff --check` and strict OpenSpec validation of the change passed. Python 3.9.25 in the Rocky 9 image compiled `network/session.py`, `setup/common.py`, `setup/setup.py`, `setup/toolchains.py` and `tests/provider_session.py`. |
| Enforcing SELinux | Unavailable. The session's WSL kernel has no SELinux, so labels, `chcon` and AVC denials cannot be observed. |
| `noexec` on a rootless bind mount | Not reproduced. The reason for staging beside the release is that a rootless bind mount keeps its source's `noexec`, the documented kernel rule for locked mount flags. `unshare` cannot change mount propagation in the session. |
| Installed production qualification, setup runtime and runner modes | Unavailable. The local image store lacks the prepared reference runtime and guard toolchain, and the session engine is reached over TCP, which the launcher refuses. |

Follow-up after closure:

- On the Apple Silicon Podman Machine, verify SELinux is `Enforcing` and run
  fresh offline `--container-setup`. Record:
  - the plan's labeling lines and preparation effects;
  - the smoke check and release activation;
  - an ordinary session that writes its configuration and uses an added
    toolchain.

  Then run `restorecon` on the state directory and confirm that the next
  launch stops with guidance. Record the stage and AVC evidence for any
  additional failure.
  Result (2026-12-01): fresh offline setup ended with `Sandbox: ready`. Its
  preparation effects listed `Labeled for container use (SELinux)` for
  `~/.config/sandbox-container`, `~/.config/openspec` and
  `~/.local/share/sandbox-toolchains`. The smoke check and release activation
  passed. From a shared project on the Mac:
  - A session reported `status=locally-qualified` and
    `sandbox-egress-guard: enforced revision=abi3-seccomp-mux-v2 abi=10`. It
    created a file in its configuration directory and listed `/toolchains`.
    The file got `system_u:object_r:container_file_t:s0` from its directory.
  - `--container-toolchain add go` was refused: the catalog has no reviewed
    Linux aarch64 variant of `go`. `add node24` downloaded and verified the
    toolchain, and a session ran `node --version` (`v24.22.3`) through its
    `env.sh`.
  - A plain `restorecon -R -v` kept the labels and reported
    `not reset as customized by admin`, because `container_file_t` is a
    customizable type.
  - After `restorecon -F -R -v`, the next launch stopped before container
    creation. It named the state directory and the exact `chcon` command, but
    its setup step named the release path inside the guest. See
    `sandbox-ref-45`.
- Run mirror and provider sessions, and a session with an image toolchain and
  its container engine, on the same guest.
- Run unit discovery and the `--qualification`, `--setup` and
  `--setup-runtime` modes on WSL and native Linux.

## Reference tag `sandbox-ref-43` (2026-12-01)

Carries `fix-qualification-runtime-aarch64`.

Before the fix, on the Apple Silicon Podman Machine, `sandbox-ref-42` passed
the Unix positive controls. The guarded probe then failed with errno 14
(`EFAULT`) in the check for kernel argument truncation. That check called raw
syscall 41, which is `socket` on x86_64 and `pivot_root` on aarch64. It now
uses the native `socket` mapping, which is still 41 on x86_64.

Working session — Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64,
rootless Podman 6.2.0 server, 4.3.1 client, `cgroupfs`, SELinux and AppArmor
disabled.

| Check | Result |
| --- | --- |
| Qualification, setup and setup wrapper | 144 passed and 8 skipped in Docgen with private executable scratch storage. The skips require the disposable native rootless harness. The new static test inspects every raw syscall in the guarded runtime program and accepts only the numbers x86_64 and aarch64 share or the native `socket` mapping. It failed at line 117 with the old literal 41 restored. |
| Restricted session, TLS proxy, mirror profiles and macOS launcher | 60 passed in Docgen. |
| `test_launcher` and `test_wrapper` | 122 passed in Docgen, including the Windows drive case with the checkout mounted at its `/mnt` path. |
| Repository alignment | 21 passed using host Python and Git with sibling checkouts available. |
| Static checks | `git diff --check` and strict OpenSpec validation of the change passed. Python 3.9.25 in the Rocky 9 image compiled `network/qualification_runtime.py`. |
| Guarded runtime checks on aarch64 and the installed production gate | Unavailable. The session has no aarch64 engine, and the local image store lacks the prepared reference runtime and guard toolchain. |

Follow-up after closure:

- On the Apple Silicon Podman Machine, verify SELinux is `Enforcing` and
  rerun fresh offline setup. Record the guarded evidence in both state
  layouts, report publication, the ordinary smoke and release activation.
  Record the stage and AVC evidence for any additional failure.
  Result (2026-12-01): with SELinux `Enforcing`, fresh offline setup passed
  local qualification (`locally-qualified`). The setup smoke session then
  exited with status 139 and no output. The guest journal showed one AVC:
  `container_t` was denied `map` on the installed guard
  `/opt/sandbox-egress/guard`, which is labeled `default_t` in the guest home.
  A label spike, recorded in the design of
  `support-enforcing-selinux-sessions`, showed that confined containers also
  cannot write the wrapper's state directories there. See `sandbox-ref-44`.
- Run unit discovery and the `--qualification`, `--setup` and
  `--setup-runtime` modes on WSL and native Linux.

## Reference tag `sandbox-ref-42` (2026-12-01)

Carries `fix-qualification-unix-controls-selinux`.

Before the fix, on the Apple Silicon Podman Machine with SELinux `Enforcing`,
`sandbox-ref-41` passed peer readiness and the TCP and UDP positive controls.
It then failed the first Unix positive control with `EACCES`. A spike in the
guest, recorded in the change's design, showed `container_t` denied
`connectto` (stream and seqpacket) and `sendto` (datagram) on sockets owned by
the gate's `unconfined_t` process. Container listeners exchanged bytes with
default labels, at level `s0` and with a shared label.

Working session — Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64,
rootless Podman 6.2.0 server, 4.3.1 client, `cgroupfs`, SELinux and AppArmor
disabled.

| Check | Result |
| --- | --- |
| Qualification, setup and setup wrapper | 143 passed and 8 skipped in Docgen with private executable scratch storage. The skips require the disposable native rootless harness. The new cases cover the fixture's exact evidence, the listener arguments in offline, mirror and provider, separate copies for each phase, readiness, early-exit and timeout diagnostics, and refusal of a non-socket or symlinked endpoint. They also cover missing, partial and foreign evidence, a late datagram, removal after success, failure and cancellation, and concurrent gates. Removing the `s0` level or the ownership check made the corresponding tests fail. |
| Restricted session, TLS proxy, mirror profiles and macOS launcher | 60 passed in Docgen, including the shared mirror and provider paths. |
| `test_launcher` and `test_wrapper` | 122 passed in Docgen, including the Windows drive case with the checkout mounted at its `/mnt` path. |
| Repository alignment | 21 passed using host Python and Git with sibling checkouts available. |
| Unix fixture smoke | Passed with real Podman. The shipped `unix` operation ran in Docgen with `label=level:s0`, a disposable named volume mounted `rw,z` and the program mounted `ro,Z`. A second container mounted the volume `rw` and exchanged stream, seqpacket and datagram payloads; the fixture reported readiness and all three positive lines. Podman kept `label=level:s0` in `SecurityOpt` and applied no process label. |
| Static checks | `git diff --check` and strict OpenSpec validation of the change passed. Python 3.9.25 in the Rocky 9 image compiled `network/qualify.py` and `network/qualification_peer.py`. |
| Installed production qualification and setup runtime | Unavailable. The local image store lacks the prepared reference runtime and guard toolchain. |

Follow-up after closure:

- On the Apple Silicon Podman Machine, verify SELinux is `Enforcing` and
  rerun fresh offline setup. Record the Unix positive controls, the guarded
  evidence in both state layouts, report publication, the ordinary smoke and
  release activation. Record the stage and AVC evidence for any additional
  failure.
  Result (2026-12-01): with SELinux `Enforcing` and Landlock ABI 10, fresh
  offline setup passed the Unix positive controls and started the guarded
  probe, which reported `sandbox-egress-guard: enforced revision=abi3-seccomp-mux-v2 abi=10`.
  The probe then failed in `qualification_runtime.py` with errno 14
  (`EFAULT`), because its truncation check called the x86_64 `socket` number
  41, which is `pivot_root` on aarch64. See `sandbox-ref-43`.
- Run unit discovery and the `--qualification`, `--setup` and
  `--setup-runtime` modes on WSL and native Linux.

## Reference tag `sandbox-ref-41` (2026-12-01)

Carries `fix-qualification-selinux`.

Before the fix, on Apple Silicon, `sandbox-ref-40` compiled the native aarch64
guard with SELinux `Enforcing`. Offline qualification then stopped before peer
readiness. The guest journal recorded `python3` in `container_t` denied `read`
on `qualification_peer.py` with type `default_t` and `permissive=0`.

Working session — Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64,
rootless Podman 6.2.0 server, 4.3.1 client, `cgroupfs`, SELinux disabled.

| Check | Result |
| --- | --- |
| Qualification, setup and setup wrapper | 137 passed, 8 skipped in the local Docgen image with private executable scratch storage. The new cases exercise peer readiness diagnostics, timeout, cancellation, concurrent fixture scopes and Unix positive controls, including path aliases and the late socket. The outer guarded session blocks some required Unix socket types, so the socket case ran inside Docgen. |
| Restricted session, TLS proxy, mirror profiles and macOS launcher | 60 passed in Docgen: 49 in the session, TLS proxy and mirror profile suites, covering the shared mirror and provider paths and the fixed offline probe mounts, and 11 in `test_macos_launcher`. |
| `test_launcher` and `test_wrapper` | 122 passed in Docgen, including the Windows drive case with the checkout mounted at its `/mnt` path. The new cases check the five staged `ro,Z` probe inputs and the private `rw,Z` state for both state layouts, and that ordinary offline and unrestricted launches carry no relabel options. |
| Repository alignment | 21 passed using host Python and Git with sibling checkouts available. |
| Rootless mount smoke and static checks | Passed. Two Docgen containers shared a disposable bind using `rw,z` and then `rw`, with separate `ro,Z` and `rw,Z` mounts for single-consumer inputs. Bash syntax, whitespace and strict OpenSpec validation passed. |
| Installed production qualification and setup runtime | Unavailable. The local image store lacks the prepared reference runtime and guard toolchain. |

Follow-up after closure:

- On the Apple Silicon Podman Machine, verify SELinux is `Enforcing` and
  rerun fresh offline setup. Record peer readiness, positive and guarded
  evidence for both state layouts, session-engine qualification where
  applicable, report publication, the ordinary smoke and release activation.
  Record the stage and AVC evidence for any additional failure.
  Result (2026-12-01): with SELinux `Enforcing`, fresh offline setup reached
  peer readiness and passed the TCP and UDP positive controls. It then failed
  the first Unix positive control with `PermissionError: [Errno 13]` on
  `connect('/workspace/external.sock')` and abandoned the candidate. See
  `sandbox-ref-42`.
- Run unit discovery and the `--qualification`, `--setup` and
  `--setup-runtime` modes on WSL and native Linux.

## Reference tag `sandbox-ref-40` (2026-12-01)

Carries `fix-guard-build-selinux`.

Before the fix, offline setup on Apple Silicon reached the compiler inside
Podman Machine with SELinux `Enforcing`. The guest journal recorded an AVC
denial for `cc1` in `container_t` reading `guard.c` with type `default_t`
and `permissive=0`. Setup abandoned the candidate release before activation.

Working session — Windows Podman Machine on WSL2 6.6.87.2, Linux x86_64,
rootless Podman 6.2.0 server, 4.3.1 client, `cgroupfs`, SELinux disabled.

| Check | Result |
| --- | --- |
| `bash -n network/build-guard.sh` and `git diff --check` | Passed. |
| `--setup` unit suite (`test_setup`) | 96 passed on Python 3.12.3 as a non-root user in the local Docgen image with private executable scratch storage. The packaging tests check staging contents and modes, mount arguments, executable publication, digest, and owned cleanup on failure. The runner entry requires the absent reference image. |
| `test_setup_wrapper` and `test_alignment` | 9 setup wrapper tests passed in the Docgen image. All 21 alignment tests passed from the working session with host Git and sibling checkouts available. |
| `test_launcher` and `test_wrapper` | 121 passed and 1 skipped in the Docgen image. The skipped case requires single-letter Windows drive mounts under `/mnt`. |
| Remaining unit discovery in Docgen | 284 passed and 83 skipped across 20 modules. Two path tests passed when rerun with the private native test root set explicitly. The skips cover opt-in runtime checks, missing prepared images and unavailable optional test prerequisites. |
| Host unit discovery | All 72 adoption runner, dependency mirror, mirror validator and propagation tests passed in the working session with host Git and Python 3.11.2. |
| Rootless Podman mount probe | Passed. In the local Docgen image, a process with `keep-id`, a read-only container root and networking disabled read the `ro,Z` input and wrote the `rw,Z` output. This engine has SELinux disabled. |
| `--guard`, `--network` and `--setup-runtime` | Unavailable. The local image store lacks the prepared guard-toolchain and reference runtime images. |
| Pinned ShellCheck | Unavailable. The pinned image is absent from the local store. |

Follow-up after closure:

- On the Apple Silicon Podman Machine with SELinux `Enforcing` and the
  external workspace mapped, rerun fresh offline setup. Verify native guard
  compilation and qualification, candidate activation, and a normal session
  started from a shared project.
- Run unit discovery and the `--setup`, `--setup-runtime`, `--guard` and
  `--network` modes on WSL and native Linux.

## Reference tag `sandbox-ref-39` (2026-11-30)

### Apple Silicon Podman Machine

Change `support-macos-podman-machine` was developed on the Windows Podman
Machine working session, Linux x86_64 on WSL2 6.6.87.2, rootless Podman 6.2.0
with Netavark and `cgroupfs`. The real Apple Silicon `libkrun` target remains
pending in the post-closure checklist.

| Input | Selected digest and evidence |
| --- | --- |
| Reference runtime | Node 22 Bookworm Slim multi-platform index `sha256:5ec23b7c622b00547753bc6ffd78085dd868a68aeb41c8e0a1418f033e13d96d`. Docker Hub identifies [linux/amd64](https://hub.docker.com/layers/library/node/jod-bookworm-slim/images/sha256-aaa4b5baf1ecff3b283486bb1f90405cdda225a3e6f79660d2c559fa510a7292) and [linux/arm64](https://hub.docker.com/layers/library/node/22.23.4-bookworm-slim/images/sha256-a09c611805f0d53d16ca876bd550ec9a4ae0bce65036d270659892d068f59a7c) manifests in that index. |
| Proxy | Python 3.11 Slim Bookworm multi-platform index `sha256:94a8fee35252d06ab75856f15f12c7bae67b10e8a6da93c7fded82b2610926cd` supersedes the amd64 child digest. [Published index and amd64 child](https://hub.docker.com/layers/library/python/3.11-slim-bookworm/images/sha256-061c190f3d5815b341a18dfe8a45771f8ba68c15a607ea56997fde3009ac4eec) |
| Guard compiler | Alpine 3.20.10 multi-platform index `sha256:d9e853e87e55526f6b2917df91a2115c36dd7c696a35be12163d44e6e2a4b6bc` supersedes the amd64 child digest. [Published index and amd64 child](https://hub.docker.com/layers/library/alpine/3.20/images/sha256-c64c687cbea9300178b30c95835354e34c4e4febc4badfe27102879de0483b5e) |
| Session engine | Existing Quay digest `sha256:e0da0a3aba6b332587c693dc206efa2dd2888dde286c280ef852cbad72c0e701`. The operator inspected that exact digest with Podman. The index lists linux/amd64 child `sha256:39a21e7832dbf018803aae152b421fc589563678e2559d36125a9cc4aba2617a` and linux/arm64 child `sha256:cf22cb4c0da4a0e918015f59bab712e281bc7098f959f7ea5cd3a2c5c92fa44e`. |
| Nested systemd fixture | Rocky Linux 9 UBI Init linux/arm64 manifest `sha256:6e04b867e63ac2a5c473bbe838e36661f48cb89227ee2761ba8efe02e04ff052`. [Publisher's ARM64 manifest](https://hub.docker.com/layers/rockylinux/rockylinux/9-ubi-init/images/sha256-6e04b867e63ac2a5c473bbe838e36661f48cb89227ee2761ba8efe02e04ff052) |

The Node 24 catalog uses the separately pinned ARM64 archive. The existing
x86_64 catalog pins remain selected on x86_64. Go, Java, Maven, Python and
Rust have no reviewed recipes in this release's ARM64 catalog. [Node 24.22.3 signed checksum list](https://nodejs.org/en/blog/release/v24.22.3/#shasums)

The pinned guard compiler image and the reference runtime were absent here.
Registry requests from the working session failed during DNS resolution or at
the upstream gateway, so rebuilding them and executing real guard or
qualification cases was unavailable. The available Podman engine uses the
`cgroupfs` manager and the local systemd samples are amd64. Native ARM64
compilation and nested systemd need the target host.

Local qualification verifies direct IP and Unix IPC denial against the
existing controlled peers, that the protected session has only a loopback
interface, and explicit rejection of Linux alternate socket families such
as AF_VSOCK. On Apple Silicon record the actual guest kernel, Podman, backend,
Landlock ABI, active policy, image and guard identities. Run the fixed gate
and review its evidence with the real terminal, share, mirror and nested
systemd checks. Record any path that the gate cannot assess and treat it as
an unavailable qualification target until the required denial is verified.

| Working-session check | Result |
| --- | --- |
| Setup, guard and qualification fixtures, proxy, mirror profiles, toolchains, session engine and Windows bootstrap suites | 333 cases, 301 passed and 32 skipped. Ran on Python 3.12 using the available Docgen image with disposable private executable storage. The skips cover prepared-image and opt-in real runtime cases. |
| Architecture checks, image pins and launcher alignment | Passed. Synthetic platform and ELF checks cover x86_64 and aarch64. The Mac transport tests use synthetic metadata, host/guest path fixtures, separate request and stdin streams, a Linux PTY, and real process signal handling. |
| Proxy and setup pin refusal and private launch handoff | Targeted working-session regressions passed, including refusal of a foreign runtime base before image build, native proxy readiness identity, and signal and lease cleanup. |
| Dependency mirror, propagation and repository alignment | 78 cases passed in the host Python 3.11 scope. |
| Shared launcher and reference wrapper | 121 cases passed in the disposable Docgen container. The added foreign-base refusal also passed in a separate targeted run. |
| Python 3.9 compatibility | 18 platform, macOS handoff and native catalog cases passed using the local Rocky Linux 9 image. |
| Real `--guard` and `--qualification` runner modes | Unavailable. The local guard compiler image and the reference runtime were absent. |
| ShellCheck and PSScriptAnalyzer | Unavailable. The pinned ShellCheck image was absent and registry DNS resolution failed. The PSScriptAnalyzer 1.24.0 acquisition returned HTTP 502. Bash syntax and synthetic Windows bootstrap tests ran in this session. |

Select image refresh when rerunning setup on an older installation to adopt
the reviewed runtime, proxy and guard-build indices together.

Pending after closure:

- Apple Silicon `libkrun` setup and session checks, native guard compilation and qualification, mirror, and nested systemd.
- Native Linux and WSL runner modes `--shared`, `--setup`, `--setup-runtime`, `--wrapper`, `--qualification`, `--guard`, `--network`, and the default runtime mode.
- Windows PowerShell validation and separate Codex adoption.

## Reference tag `sandbox-ref-38`: 2026-11-30

Carries `fix-go-mirror-and-toolchain-catalog` (archived as
`2026-11-30-fix-go-mirror-and-toolchain-catalog`), plus the `sandbox-ref-37`
Codex/Pi parity-table updates (`b02edaa`, `9053f82`).

Changed shared files since `sandbox-ref-37` (17 total: 4 added, 13 modified):
- added: `setup/mirror-catalog/crates-io.json`,
  `setup/mirror-catalog/maven-central.json`, `setup/mirror-catalog/npm.json`,
  `setup/mirror-catalog/pypi.json`;
- modified: `network/mirror.py`, `network/mirror_policy.py`, `setup/common.py`,
  `setup/mirrors.py`, `setup/toolchain-catalog/go.json`,
  `setup/toolchain-catalog/maven3.9.json`, `setup/toolchain-catalog/node24.json`,
  `setup/toolchain-catalog/python3.13.json`, `setup/toolchain-catalog/rust.json`,
  `setup/toolchains.py`, `tests/test_dependency_mirror.py`,
  `tests/test_mirror_profiles.py`, `tests/test_toolchains.py`.

### Working session

Guarded Linux/WSL2 session (`CONTAINER_HOST=tcp://127.0.0.1:2375`, rootless `cgroupfs`,
kernel `6.6.87.2-microsoft-standard-WSL2`, host Python `3.11.2`). Containerized unit runs
used offline `localhost/docgen:1.0.0` (Python `3.12.3`) and Rocky Linux 9 (`c7307cfbcff9`,
Python `3.9.25`) as UID `1000:1000` on private `0700` tmpfs storage.

| Checklist entry | Working session result |
| --- | --- |
| Unit discovery (`python3 -B -m unittest discover -s tests`) + `test_agent_profile` + `test_alignment` + `test_dependency_mirror` + `test_mirror_profiles` + `test_toolchains` | Passed: 668 ran in `docgen:1.0.0` (543 passed, 85 skipped, 0 failures; 40 `git`-missing errors in `test_propagate`/`test_adoption_run`/`test_alignment.LineEndings` passed 40/40 on host); host unit run 116 ran (113 passed, 3 skipped, 0 failed); Rocky 9 Python `3.9.25` 19-module host sweep 363 ran (353 passed, 10 skipped, 0 failed); post-archive `test_alignment` + `test_mirror_validate` + `test_image_pins` 37 ran (37 passed, 0 failed) |
| `bash tests/run-runtime.sh --setup` | Unavailable in the working session (`localhost/sandbox-container:latest` absent from session image store); `test_setup` passed in unit discovery and on Python `3.9.25` |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable in the working session (`localhost/sandbox-container:latest` absent from session image store) |
| `bash tests/run-runtime.sh --qualification` | Unavailable in the working session (`localhost/sandbox-container:latest` and `localhost/sandbox-container-guard-toolchain:development` absent from session image store); contract unit tests passed in discovery and on Python `3.9.25` |

### Real-host Windows Podman Machine validation

Verified live on Windows 11 + Podman Machine (`mirror` mode, at `c140b41`, 2026-11-30):
- `.\sandbox-container.ps1 --container-install` refreshed the installed release and rebuilt the proxy image with the updated `mirror.py`, `mirror_policy.py`, and mirror/toolchain catalogs.
- `sandbox-container --container-mirror add` and `verify go-public` succeeded live for `go-public` revision `2` (`sumdb.base_url: "https://sum.golang.org/"`, narrow `module_prefixes: ["github.com/google/uuid", "golang.org/x/text"]`), probing both `proxy.golang.org` and `sum.golang.org/latest` (UTF-8).
- In a `sandbox-container` `mirror` session (`GOSUMDB=sum.golang.org`, `GOPROXY=http://127.0.0.1:18081/mirror/go-public/goproxy/`, `GOTOOLCHAIN=local`, `GONOSUMDB=none`, `GONOPROXY=none`), `go mod init example.com/smoke && go get github.com/google/uuid` downloaded and checksum-verified `github.com/google/uuid v1.6.0` without `GOSUMDB=off` (confirming both separate `sumdb` forwarding and strict-ancestor `404` probes).
- Negative control `go get github.com/pkg/errors` failed closed with HTTP `403 Forbidden`.

### Follow-up after tag

- WSL native host: full unit discovery, checklist runner modes (`--setup`, `--setup-runtime`, `--qualification`), and `bash tools/mirror-validate.sh .` (including adaptive live `go get golang.org/x/text@v0.21.0`) — pending.
- Native Linux host (Rocky 9, Python `3.9.25`, Podman `5.8.0`): `tools/shellcheck.sh .`, `tools/powershell.sh .`, checklist runner modes (`--setup`, `--setup-runtime`, `--qualification`), and `bash tools/mirror-validate.sh .` — pending.
- Windows host: `.\tools\mirror-validate.ps1 -Checkout D:\Workspace\sandboxes\sandbox-container` on PowerShell 5.1 and PowerShell 7 — pending.
- Propagate `sandbox-ref-37` -> `sandbox-ref-38` to the five sibling wrappers via `tools/propagate.py` — pending.

## Go separate sumdb origin, parent-prefix probes, and toolchain/mirror catalog alignment (`fix-go-mirror-and-toolchain-catalog`): 2026-11-30

Shared changes (`network/mirror_policy.py`, `network/mirror.py`, `setup/common.py`,
`setup/mirrors.py`, `setup/toolchains.py`, `setup/mirror-catalog/{maven-central,pypi,npm,crates-io}.json`,
`setup/toolchain-catalog/{go,maven3.9,python3.13,node24,rust}.json`,
`tests/test_dependency_mirror.py`, `tests/test_mirror_profiles.py`,
`tests/test_toolchains.py`) plus reference-only updates (`tools/mirror-validate.sh`,
`tools/mirror-validate.ps1`, `tests/test_mirror_validate.py`, `docs/setup.md`).

Verified in the guarded Linux/WSL2 working session (`CONTAINER_HOST=tcp://127.0.0.1:2375`,
rootless `cgroupfs`, kernel `6.6.87.2-microsoft-standard-WSL2`, host Python `3.11.2`),
using offline `localhost/docgen:1.0.0` (Python `3.12.3`) and Rocky Linux 9
(`c7307cfbcff9`, Python `3.9.25`) as UID `1000:1000` on private `0700` tmpfs storage
(`/work`, `/sandbox-test-tmp`). No real credentials or model requests were used.

| Check | Result |
| --- | --- |
| `bash -n` on tracked shell scripts, `py_compile`, `git diff --check`, `openspec validate fix-go-mirror-and-toolchain-catalog --strict` | Passed (0 errors, 0 warnings) |
| Host Python `3.11.2`: `tests.test_agent_profile`, `tests.test_alignment`, `tests.test_image_pins`, `tests.test_dependency_mirror` (with real `npm`), `tests.test_propagate`, `tests.test_adoption_run` | 116 ran: 113 passed, 3 skipped (2 auth-method skips on shell profile, 1 native-ancestor skip), 0 failed (includes `LineEndings`, Go `sumdb` separate origin, UTF-8 `sum.golang.org` tree-head verification, strict-ancestor `404` probes, and confined `Proxy`/`relay` transport) |
| `localhost/docgen:1.0.0` (Python `3.12.3`, private `0700` tmpfs): full unit discovery `python3 -B -m unittest discover -s tests` | 668 ran: 543 passed, 85 skipped, 0 failures; the 40 errors are solely `FileNotFoundError: 'git'` in `test_propagate` (30), `test_adoption_run` (8), and `test_alignment.LineEndings` (2), all 40 passed on host above |
| Rocky Linux 9 `Python 3.9.25` (`c7307cfbcff9`, private `0700` tmpfs): 19 host-runnable modules (`test_mirror_profiles`, `test_dependency_mirror` non-confined classes, `test_toolchains`, `test_mirror_validate`, `test_setup`, `test_setup_wrapper`, `test_session`, `test_agent_profile`, `test_platform`, `test_qualification`, `test_windows_bootstrap`, `test_windows_enter`, `test_wrapper`, `test_engine`, `test_tls_client_hello`, `test_image_pins`) | 363 ran: 353 passed, 10 skipped, 0 failures, 0 errors (1 initial PTY timeout in `test_setup_wrapper` under parallel CPU contention; `test_setup_wrapper` passed 9/9 cleanly on rerun) |
| Real-engine `tests/run-runtime.sh`, `tools/shellcheck.sh .`, `tools/powershell.sh .`, and live `tools/mirror-validate.{sh,ps1}` | Unavailable in the working session (runtime, guard toolchain, and lint images absent offline) |

Follow-up after closure:
- After archiving and cutting `sandbox-ref-38`, run `tools/shellcheck.sh .`, `tools/powershell.sh .`, and `tools/mirror-validate.{sh,ps1}` (including live `go get golang.org/x/text@v0.21.0` with `GOSUMDB=sum.golang.org` when `go` toolchain is installed) on native Rocky Linux 9 (Python `3.9`), WSL, and Windows Podman Machine (PowerShell 5.1 and 7): pending.
- Propagate `sandbox-ref-37` -> `sandbox-ref-38` to the five sibling wrappers via `tools/propagate.py`: pending.

## Dependency mirror delta validation scripts (`add-mirror-delta-validation-scripts`): 2026-11-29

Reference-only scripts (`tools/mirror-validate.sh`, `tools/mirror-validate.ps1`,
`tests/test_mirror_validate.py`, and `docs/propagation.md` documentation); no
shared files changed (`sandbox-ref-37` shared-file delta is unaffected).

Verified in the guarded Linux/WSL2 working session (`CONTAINER_HOST=tcp://127.0.0.1:2375`,
host Python `3.11.2`, plus offline Rocky Linux 9 image `c7307cfbcff9` with Python `3.9.25`),
and on real hosts across Windows PowerShell 7.7.0 Core, native Rocky Linux 9
(`tnetlabadm001`, Python `3.9.25`, Podman `5.8.0`), and WSL at `be37568` (`sandbox-ref-37`):

| Check | Result |
| --- | --- |
| `bash -n tools/mirror-validate.sh`, `git diff --check`, `openspec validate add-mirror-delta-validation-scripts --strict` | Passed |
| Host Python `3.11.2`: `tests.test_alignment`, `tests.test_image_pins`, `tests.test_propagate`, `tests.test_adoption_run`, `tests.test_mirror_validate` | 75 ran, 75 passed, 0 skipped, 0 failed (including ASCII/LF/PowerShell static checks and `LineEndings`) |
| Rocky Linux 9 `Python 3.9.25` (`c7307cfbcff9`, non-root private `0700` tmpfs): `tests.test_mirror_validate` | 7 ran, 7 passed, 0 skipped, 0 failed |
| Native Rocky Linux 9 (`tnetlabadm001`, Python `3.9.25`, at `be37568`): `bash tools/shellcheck.sh .`, `bash tools/powershell.sh .` | Passed (0 errors) |
| Native Rocky Linux 9 (`tnetlabadm001`, Python `3.9.25`, at `be37568`): `bash tools/mirror-validate.sh .` | 22 passed, 0 failed, 0 skipped (full CLI, 5-ecosystem verify on Python `3.9.25`, live mirror session, nested Rocky 9 and AL2023 DNF `gpgcheck=1`, and offline regression; earlier `432b507` run `19/1/2` surfaced the `pypi`/`npm` `probe_path` and `TOOLCHAINS_DIR` fixes now verified) |
| WSL (at `be37568`): `bash tools/mirror-validate.sh .` | 21 passed, 0 failed, 1 skipped |
| Windows PowerShell 7.7.0 Core (`sandbox-container-mirror-validate-Core-20261130-001839.tar`): `.\tools\mirror-validate.ps1 -Checkout D:\Workspace\sandboxes\sandbox-container` | 23 passed, 0 failed, 1 skipped (only skip: `refuse widened worktree overlap: saved worktree scope is false`); passed `C:\...` custom profile import and 5-ecosystem verify (`maven`, `pypi`, `npm` with `probe_path: "ms"`, `cargo`, `go`), live mirror session (HTTP `403`/`200`, `npm install ms`), nested Rocky 9 and AL2023 DNF `gpgcheck=1`, and offline regression |

Follow-up after closure:
- Run `bash tools/mirror-validate.sh` (native Rocky Linux 9 and WSL) and `.\tools\mirror-validate.ps1 -Checkout <checkout>` (Windows PowerShell 5.1 and 7) against the sibling wrappers after `sandbox-ref-37` propagation (pending).
- Run `.\tools\mirror-validate.ps1 -Checkout <checkout>` on Windows PowerShell 5.1 against `sandbox-container` (pending; PowerShell 7.7.0 Core passed `23/0/1`).

## Reference tag `sandbox-ref-37`: 2026-11-29

Carries `add-read-only-dependency-mirror`, `fix-mirror-build-context-and-windows-profiles`,
and `fix-mirror-python39-verify-and-wrapper-test` (plus reference-only
`speed-up-wrapper-adoptions`, `close-changes-in-working-session`, and
`add-mirror-delta-validation-scripts`).

Changed shared files since `sandbox-ref-36` (43 total: 10 added, 33 modified):
- added: `network/mirror.py`, `network/mirror_cache.py`, `network/mirror_metadata.py`,
  `network/mirror_policy.py`, `network/mirror_settings.py`, `setup/mirrors.py`,
  `setup/mirror-catalog/al2023.json`, `setup/mirror-catalog/rocky9.json`,
  `tests/test_dependency_mirror.py`, `tests/test_mirror_profiles.py`;
- modified: `launcher/core.sh`, `launcher/windows/core.ps1`, `network/.containerignore`,
  `network/Containerfile`, `network/README.md`, `network/control.py`, `network/guard.c`,
  `network/mux.py`, `network/policy.py`, `network/proxy.py`, `network/qualification_probe.py`,
  `network/qualification_proxy.py`, `network/qualification_records.py`, `network/qualify.py`,
  `network/relay.py`, `network/revisions.py`, `network/session.py`, `setup/common.py`,
  `setup/launch.py`, `setup/setup.py`, `setup/smoke.py`, `setup/toolchains.py`,
  `tests/mux_fault_boundary.py`, `tests/test_alignment.py`, `tests/test_guard.py`,
  `tests/test_launcher.py`, `tests/test_mux.py`, `tests/test_network_policy.py`,
  `tests/test_qualification.py`, `tests/test_session.py`, `tests/test_setup.py`,
  `tests/test_toolchains.py`, `tests/windows/shim_tests.ps1`.

### Working session

Guarded Linux/WSL2 session (`CONTAINER_HOST=tcp://127.0.0.1:2375`, rootless `cgroupfs`,
kernel `6.6.87.2-microsoft-standard-WSL2`, host Python `3.11.2`). Containerized unit runs
used offline `localhost/docgen:1.0.0` (Python `3.12.3`) and Rocky Linux 9 (`c7307cfbcff9`,
Python `3.9.25`) as UID `1000:1000` on private `0700` tmpfs storage.

| Checklist entry | Working session result |
| --- | --- |
| Unit discovery (`python3 -B -m unittest discover -s tests`) + `test_agent_profile` + `test_alignment` + `test_dependency_mirror` + `test_mirror_profiles` + `test_session` + `test_toolchains` | Passed: 654 ran in `docgen:1.0.0` (528 passed, 86 skipped, 0 failures; 40 `git`-missing errors in `test_propagate`/`test_adoption_run`/`test_alignment.LineEndings` passed 40/40 on host); host unit run 111 ran (108 passed, 3 skipped, 0 failed); Rocky 9 Python `3.9.25` 15-module host sweep 350 ran (340 passed, 10 skipped, 0 failed) |
| `bash tests/run-runtime.sh --setup` | Unavailable in the working session (`localhost/sandbox-container:latest` absent from session image store); `test_setup` (94/94) passed in unit discovery and on Python 3.9.25 |
| `bash tests/run-runtime.sh --setup-runtime` | Unavailable in the working session (`localhost/sandbox-container:latest` absent); pre-fix `3d6f264` passed on native Rocky 9 (2/2) |
| `bash tests/run-runtime.sh --qualification` | Unavailable in the working session (`localhost/sandbox-container:latest` and `localhost/sandbox-container-guard-toolchain:development` absent); 28 contract tests passed in discovery, pre-fix `3d6f264` passed on native Rocky 9 (36 ran, 1 skipped) |
| `bash tests/run-runtime.sh --wrapper` | Unavailable in the working session (`localhost/sandbox-container:latest` absent); `test_launcher` and `test_wrapper` passed in unit discovery |
| `bash tests/run-runtime.sh` (default runtime) | Unavailable in the working session (`localhost/sandbox-container:latest` absent); pre-fix `3d6f264` passed on native Rocky 9 (25 ran, 3 skipped) |
| `bash tests/run-runtime.sh --network-policy` | Unavailable in the working session (`localhost/sandbox-container:latest` absent); `test_network_policy` passed in unit discovery |
| `bash tests/run-runtime.sh --mux` | Unavailable in the working session (`localhost/sandbox-container:latest` absent); `test_mux` passed in unit discovery |
| `bash tests/run-runtime.sh --guard` | Unavailable in the working session (`localhost/sandbox-container:latest` and `localhost/sandbox-container-guard-toolchain:development` absent); pre-fix `3d6f264` passed on native Rocky 9 (25 ran, 3 skipped) |
| `bash tests/run-runtime.sh --network` | Unavailable in the working session (`localhost/sandbox-container:latest` absent); pre-fix `3d6f264` passed on native Rocky 9 (21 ran, 5 skipped) |
| `tools/windows-validate.ps1` (Windows PowerShell 5.1) | Unavailable in the working session (Linux container); pre-fix `3d6f264` verified on Windows PowerShell 7.7.0 Core (2026-11-28); PowerShell 5.1 clean run pending |

### Follow-up after tag

- WSL native host: `tools/mirror-validate.sh` passed (`21 passed, 0 failed, 1 skipped`) at `be37568`; full unit discovery and runner modes (`--setup`, `--setup-runtime`, `--qualification`, `--wrapper`, default runtime, `--network-policy`, `--mux`, `--guard`, `--network`) at `sandbox-ref-37` — pending.
- Native Linux host (Rocky 9, Python `3.9.25`, Podman `5.8.0`): `tools/shellcheck.sh .`, `tools/powershell.sh .`, and `tools/mirror-validate.sh .` (`22 passed, 0 failed, 0 skipped`, including 5-ecosystem `--container-mirror verify` and nested Rocky 9/AL2023) passed at `be37568`; full unit discovery and runner modes at `sandbox-ref-37` — pending.
- Windows host: single clean `.\tools\windows-validate.ps1 -Checkout <checkout>` on Windows PowerShell 5.1 — pending.

## Mirror Python 3.9 verification and setup-wrapper alignment (`fix-mirror-python39-verify-and-wrapper-test`): 2026-11-29

Verified in the guarded Linux/WSL2 working session (`CONTAINER_HOST=tcp://127.0.0.1:2375`,
rootless `cgroupfs`, kernel `6.6.87.2-microsoft-standard-WSL2`, host Python `3.11.2`,
drvfs `/mnt/d/`), using offline `localhost/docgen:1.0.0` (Python `3.12.3`) and the
offline Rocky Linux 9 image (`c7307cfbcff9`, Python `3.9.25`) as UID `1000:1000` on
private `0700` tmpfs storage (`/work`, `/sandbox-test-tmp`).

| Check in the working session | Result |
| --- | --- |
| `py_compile`, `git diff --check`, `openspec validate fix-mirror-python39-verify-and-wrapper-test --strict` | Passed |
| Host Python `3.11.2`: `tests.test_agent_profile`, `tests.test_alignment`, `tests.test_image_pins`, `tests.test_dependency_mirror` (with `npm`), `tests.test_propagate`, `tests.test_adoption_run` | 111 ran: 108 passed, 3 skipped (2 auth-method skips on shell profile, 1 native-ancestor skip), 0 failed |
| Rocky Linux 9 `Python 3.9.25` (`c7307cfbcff9`, private `0700` tmpfs): `test_mirror_profiles`, `test_dependency_mirror` (`RequestTests`, `UpstreamTests`, `VerifiedUpstreamTests`, `CacheTests`), `test_setup`, `test_setup_wrapper`, `test_toolchains`, `test_session`, `test_agent_profile`, `test_platform`, `test_qualification`, `test_windows_bootstrap`, `test_windows_enter`, `test_wrapper`, `test_engine`, `test_tls_client_hello`, `test_image_pins` | 350 ran: 340 passed, 10 skipped, 0 failed, 0 errors (including real TLS `Client.verify` without `asyncio.timeout`/`ssl_shutdown_timeout`, `index_data`/`forward_response`/`connect` timeout bounds, `verify_profiles` `asyncio.TimeoutError` reporting, and `test_setup_wrapper` saved `mirror` mode) |
| Full unit discovery (`python3 -B -m unittest discover -s tests`) in offline `localhost/docgen:1.0.0` (Python `3.12.3`, non-root private `0700` tmpfs) | 654 ran: 528 passed, 86 skipped, 0 failures; the 40 errors are solely `FileNotFoundError: 'git'` in `test_propagate` (30), `test_adoption_run` (8), and `test_alignment.LineEndings` (2) because `git` is absent from `docgen:1.0.0`, and all 40 passed on the host above |
| `tests/run-runtime.sh` modes (`--qualification`, `--network`, `--setup-runtime`, `--guard`, default runtime) | Unavailable in the working session: `localhost/sandbox-container:latest` and `localhost/sandbox-container-guard-toolchain:development` are absent from the session image store |

Pre-fix real-host native Rocky Linux 9 validation on `3d6f264` (`5.14.0-687.12.1.el9_8.x86_64`,
Podman `5.8.0`, `crun`, `systemd` `[memory pids]`, no IPv6, host Python `3.9.25`, 2026-11-29):
- `--container-setup` (`mirror` mode, full refresh), `--container-mirror add rocky9`/`al2023`/`list`, `/tmp` protected-path refusal, live `mirror` session (Landlock ABI 6, `CapEff=0`, `NoNewPrivs=1`, `memory.max=4GiB`, `pids.max=512`, 6x HTTP `403` controls, `rocky9` and `al2023` `repomd.xml` HTTP `200` without IPv6, fresh-cache `npm install ms`), nested `systemd` + DNF `gpgcheck=1` (`tree`) on Rocky 9 and AL2023 (split CDN 91 MB), `--network=none` control, nested `podman build`, and `offline` regression all passed.
- Native runner and lint harnesses on `3d6f264`: `--qualification` (36 ran, 1 skipped), `--network` (21 ran, 5 skipped), `--setup-runtime` (2 ran), `--guard` (25 ran, 3 skipped), default runtime (25 ran, 3 skipped), `tools/shellcheck.sh .` (0 warnings), `tools/powershell.sh .` (62 cases, 0 failed).
- `--container-mirror verify` on `3d6f264` reproduced the Python 3.9 `asyncio.timeout` failure fixed by this change.

Follow-up after closure:
- On the native Rocky Linux 9 host (`Python 3.9.25`): pull `main`, refresh setup, and re-run `sandbox-container --container-mirror verify` against `rocky9`, `al2023`, and `langs-public` (pending).
- Tag `sandbox-ref-37` after updating the reference parity row in `docs/network-contract.md` and recording the tag section here, then run full runner modes on WSL and native Linux as follow-up (pending).

## Mirror build context and Windows operator profiles (`fix-mirror-build-context-and-windows-profiles`): 2026-11-27

Verified in the guarded Linux/WSL2 working session (`CONTAINER_HOST=tcp://127.0.0.1:2375`,
rootless `cgroupfs`, kernel `6.6.87.2-microsoft-standard-WSL2`, drvfs `/mnt/d/`).
Tests requiring private POSIX permissions ran as UID `1000:1000` inside offline
`localhost/docgen:1.0.0` on private `0700` tmpfs storage (`/work`, `/sandbox-test-tmp`).

| Check in the working session | Result |
| --- | --- |
| `python3 -B -m unittest tests.test_image_pins tests.test_alignment -v` (host) | 30 passed (9 image/build-context + 21 alignment), 0 skipped |
| `PYTHONPATH=tests python3 -B -m unittest test_dependency_mirror -v` (host, with `npm`) | 21 passed, 0 skipped |
| `SANDBOX_TEST_TMPDIR=<private> python3 -B -m unittest tests.test_propagate tests.test_adoption_run` (host) | 38 passed, 0 skipped |
| `test_setup` (offline `localhost/docgen:1.0.0`, non-root private tmpfs) | 94 passed, 0 skipped (including `network/.containerignore` reuse invalidation) |
| `test_mirror_profiles` (offline `localhost/docgen:1.0.0`, non-root private tmpfs) | 13 passed, 0 skipped (including simulated `0o777` Windows drive explicit/relative inputs, overlaps, symlinks, non-Windows `0o777` refusal, and `0o777` library refusal) |
| `test_qualification` (offline `localhost/docgen:1.0.0`, non-root private tmpfs) | 36 ran: 28 passed, 8 opt-in runtime skips (`requires disposable native rootless harness`) |
| `test_launcher` (offline `localhost/docgen:1.0.0`, non-root private tmpfs) | 115 ran: 114 passed, 1 skipped (`no single-letter drive root under /mnt`) |
| Real Buildah `.containerignore` + `COPY` + Python import check (`podman build --pull=never --network=none` on `localhost/docgen:1.0.0` using exact `network/.containerignore` + `network/Containerfile` `COPY`, and root `.containerignore` + `Containerfile` `COPY`) | Passed: `PROXY_IMPORTS_OK 2` (all 9 modules imported) and `RUNTIME_IMPORTS_OK b'SANDBOX-EGRESS\x00\x02'` (`relay`, `mux`, `revisions` imported); temporary images removed |
| Static checks: `py_compile`, `bash -n` on all tracked `*.sh`, `git diff --check`, `openspec validate fix-mirror-build-context-and-windows-profiles --strict` | Passed |
| `tools/windows-validate.ps1` ASCII/LF check and `tests.test_alignment.LineEndings` | Passed (2/2 OK) |

Real-host Windows Podman Machine validation (`PowerShell 7.7.0 Core`, WSL `2.5.10.0`,
kernel `6.6.87.2-1`, `podman-machine-default`, 2026-11-27 to 2026-11-28):

| Real-host Windows check | Result |
| --- | --- |
| `.\sandbox-container.ps1 --container-install` in `mirror` mode with full refresh | Passed (exit 0; built `network/Containerfile`, runtime, guard, engine, and passed installed qualification) |
| `sandbox-container --container-mirror add rocky9`, `add al2023`, `list`, `verify` | Passed (exit 0; `al2023 core`, `rocky9 baseos/appstream/extras` all `verified` live) |
| `sandbox-container --container-mirror add` negative workspace overlap and positive Windows-drive `langs-public.json` + `verify langs-public` | Passed (workspace overlap rejected with exit 1; Windows-drive profile installed into `/home/user/.local/share/sandbox-mirrors`; all 5 live upstreams `maven`, `pypi`, `npm`, `cargo`, `go` `verified`, exit 0) |
| Live `mirror` session (`D:\tmp-sandbox-mirror-test`, `.sandbox-mirrors.json`) | Hardening (`CapEff=0`, `NoNewPrivs=1`, `/toolchains` `ro,nosuid,nodev`), all 9 client env vars + `/opt/sandbox-egress/client/{cargo.toml,maven-settings.xml}`, negative controls (direct egress blocked; `POST`/`PUT`/`DELETE`, traversal, query, unknown profile, `npm` audit `POST` all HTTP `403`), positive `HTTP 200` for Rocky 9 and AL2023 `repomd.xml`, and fresh-cache `npm install ms` (`ms("2h") -> 7200000`) all passed |
| Nested `systemd` + DNF `gpgcheck=1` install (`tree`, verified absent before install) and nested `podman build` | Passed on Rocky Linux 9 (`c7307cfbcff9`, BaseOS + AppStream, `tree-1.8.0-10.el9`) and Amazon Linux 2023 (`localhost/al2023-systemd:1.0.0`, 91 MB metadata + split CDN `blobstore/`, `tree-1.8.0-6.amzn2023.0.2`); `--network=none` control failed (`Connection refused`); nested `podman build --pull=never --network=host` succeeded and cleaned up |
| Offline regression (`SANDBOX_CONTAINER_NETWORK=offline --container-qualify` and session) | Passed: `127.0.0.1:18081` unreachable, `/toolchains` mounted, rootless engine active |
| `.\tools\windows-validate.ps1 -Checkout D:\Workspace\sandboxes\sandbox-container` (PowerShell 7.7.0 Core, after `mirror`-mode script fix) | All 50 applicable checks verified across the pre-reboot and post-reboot runs: `Offline qualification`, `Offline session`, `Qualification`, `Toolchain by name`, `Recipe path from PowerShell`, `Image toolchain`, `Session with library images (engine)` / `(offline)`, and `Image toolchain removed` all passed; post-reboot early launch failures confirmed fail-closed `status=qualification-required` on new kernel `boot_id` before mid-script requalification |

Remaining follow-up after closure:

- Single-run clean `.\tools\windows-validate.ps1` on Windows PowerShell 5.1 (and 7 after requalification).
- Native Linux / WSL host runner suites (`bash tests/run-runtime.sh --qualification`, `--network`, `--setup-runtime`), `bash tools/shellcheck.sh .`, and `bash tools/powershell.sh .`.
- Optional client-level live runs with Maven, pip, Cargo, and Go toolchains (only `npm` ran live above; all 5 upstreams passed `--container-mirror verify`).

## Dependency mirror (`add-read-only-dependency-mirror`): 2026-11-27

The working agent session runs in Windows Podman Machine with Podman server
6.2.0 and client 4.3.1. Component tests use the registered DocGen image with
private native temporary storage. The PowerShell harness could not fetch
PSScriptAnalyzer 1.24.0 because the session's HTTPS proxy returned 502.
PowerShell verification is pending after closure.
ShellCheck's pinned container image is absent and its registry could not be
resolved. Bash syntax and repository line-ending checks passed locally.

The installed qualification runner could not start because
`localhost/sandbox-container:latest` is absent from the session image store.
The guard build toolchain image is also absent. The component suite exercised
the trusted proxy and confined relay over one channel with an HTTP response
larger than the flow-control window, a denied write, credential stripping and
peer loss. Installed-path qualification remains pending after closure.

Both public catalog profiles installed into a disposable native library. The
`verify` command reported `dns-failure` for AL2023 Core and Rocky BaseOS,
AppStream and Extras in the session. A separate request for AL2023's release
mirror list returned HTTP 502 from the session proxy. The existing AL2023
toolchain image's successful build logs established the release-specific
metadata URL and relative links to the CDN's separate RPM prefix. Live public
catalog checks are pending after closure.

`python3 -B -I tests/mirror_rpm_runtime.py` passed with Rocky Linux 9 init
and `localhost/al2023-systemd:1.0.0`. Each nested systemd container and
build `RUN` refreshed DNF metadata through the controlled TLS upstream over
the mirror relay, and the `--network=none` controls failed to reach it.
Temporary containers and images were removed. The session lacks a signed
RPM fixture and the tools to build one. Package installation, service start
and signature verification with that fixture remain pending after closure.
All six Molecule YAML files parsed and the scenario declares both targets
and idempotence. `ansible-playbook` and `molecule` are unavailable in the
working session, so the scenario run remains pending after closure.

The language fixture suite exercised Maven artifact and plugin paths, PyPI
HTML and JSON hash retention, npm tarball rewriting and integrity, Cargo
sparse index and crate routes, and Go module and checksum policy. npm 10.9.9
installed a scoped fixture package with a fresh cache through the relay.
Maven, pip, Cargo and Go executables are unavailable in the working session.
Their client-level runs remain pending after closure.

Release inputs include both public catalog profiles and the shared mirror
modules. The qualification identity includes the new enforcement and settings
modules. The propagation inventory covers the two shared mirror test suites.

| Check in the working session | Result |
| --- | --- |
| Mirror HTTP, adapters and controlled relay | 21 tests passed, including npm with a fresh cache |
| Private profile library and catalog | 12 tests passed |
| Mux v2, provider TLS and network policy | 27, 12 and 15 tests passed |
| Session lifecycle and hardened proxy budgets | 20 tests passed |
| Setup, toolchains and session engine | 93, 68 and 20 tests passed in the registered DocGen image |
| Qualification contract and image pins | 28 contract tests and 7 pin checks passed. The 8 installed-path checks need the runtime images |
| Shared launcher | 115 tests passed across four groups and a focused rerun of the catalog dispatch fixture. The corrected fixture copies catalog files into private native storage, matching the protected setup path |
| Reference wrapper and shared alignment | 6 and 21 tests passed |
| RPM controlled runtime on Podman Machine | Both target containers and nested builds refreshed DNF metadata. Their isolated controls failed as expected |

## Changes close in the working session (`close-changes-in-working-session`): 2026-11-26

A started change is verified and closed only in its working session. Other
environments run after closure, as follow-up (capability `change-validation`).
A tag is created when its change closes in the session, and the native hosts
verify it afterwards (`reference-propagation`). The six repositories state the
rule in `AGENTS.md`, under "Change workflow and validation environments", with
the same body everywhere, and each has a `CLAUDE.md` that imports it.
`tools/propagate.py` prints the session commands apart from the follow-up.
Only reference-only files and per-repository guidelines changed, so no tag is
needed.

### Working session

The change ran in a `claude-container` session that Windows started in the
Podman machine:
- WSL2 backend, kernel `6.6.87.2-microsoft-standard-WSL2`, Python 3.11.2;
- the workspace `D:\Workspace\sandboxes` is a 9p/drvfs mount: executable, but
  without POSIX permissions;
- `$HOME`, `/tmp` and `/var/tmp` are `noexec` tmpfs;
- the toolchain library is empty, so the session has no container engine
  (`podman`: `operation not permitted`);
- the session's guard refuses `AF_UNIX` sockets (`EPERM`).

Every test run set `SANDBOX_TEST_TMPDIR` to a new directory on the workspace
mount.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_propagate tests.test_adoption_run` | Passed: 38 tests in 117 s, 3 of them new. Removing the follow-up lines from `report()` fails the two report tests. Dropping manual entries from `--checklist` fails the third |
| The same two modules with `SANDBOX_TEST_TMPDIR` under `$HOME`, before the change | 6 runner tests failed: the `podman` stub on `noexec` storage cannot run, so bash finds the real client. The rule's "Test storage in a session" comes from this run |
| `python3 -m unittest tests.test_alignment` in each of the six repositories | Passed in each; 21 tests in the reference |
| Unit discovery, `python3 -m unittest discover -s tests` | 606 tests in 483 s, 95 skipped. 66 failures and 166 errors, all in `test_launcher`, `test_setup`, `test_setup_wrapper`, `test_toolchains`, `test_windows_enter` and `test_wrapper`. They are environmental: see below |
| Dry run, `python3 -I tools/propagate.py ../pi-container sandbox-ref-28 sandbox-ref-36` | Prints `Prepare in the session:`, `Run in the session:` and `Images needed:`. It then prints `Follow-up after closure:` with the runner line and the Windows step, and a template whose table holds the session commands and whose follow-up list is pending. `pi-container` is unchanged |
| Section body in the six `AGENTS.md` | One SHA-256, `3a78f9b0b4fc6d76347b193df67cdec06b0600d03e28c17d72de23add4e0418e` |
| `CLAUDE.md` in the six repositories | Identical: `@AGENTS.md` |
| Lines of the six `AGENTS.md` that name another environment | 10, each naming the follow-up after closure |
| Claude Code loads the guidelines (task 1.3) | Loaded in the running session. After `CLAUDE.md` was added and files of `sandbox-container` were read, Claude Code loaded `CLAUDE.md` and, through the import, the whole `AGENTS.md` with the new section |
| `openspec validate close-changes-in-working-session --strict`, `openspec validate adoption-runner --type spec --strict`, `git diff --check` | Passed |
| `tools/shellcheck.sh`, `tools/powershell.sh` | Not required, because no `*.sh` or `*.ps1` file changed. Also unavailable in the session, which has no container engine |

**Environmental failures of the unit discovery.** Three causes, all from the
session:
- **`AF_UNIX` refused:** 94 `test_launcher` errors come from
  `socket.socket(AF_UNIX)` in its `setUp`.
- **No POSIX permissions on drvfs:** most of the rest are refused paths
  ("Unsafe protected path: ... use native storage with caller-owned
  non-writable ancestors") and state directories that cannot be private
  ("chmod 700; use native Linux storage"). Modes also read as `0o777` or `511`
  where the tests expect `0o700`, `0o600` or `420`.
- **Setup errors upstream:** the `test_setup_wrapper` PTYs close because the
  setup errors happened first.

The session has no storage that is both executable and permission-enforcing.
The same six modules were run from an export of `main`, before this change, in
the same session with the same temporary storage. The same 212 tests failed
there: 66 failures and 166 errors. No module that the change touches failed.

**Follow-up after closure:** none. No runtime code changed, and the six
modules above exercise no file that this change touches.

## Adoption checklist and runner (`speed-up-wrapper-adoptions`): 2026-11-26

`tools/propagate.py` names the commands that exercise each changed file:
- the launcher core adds `--wrapper` and the default runtime mode;
- the engine inputs add the engine image rebuild and the engine cases, or the
  full modes for a target without them;
- `SHARED_CODE` adds `--qualification`;
- changed shared test modules and helpers add their modes, or host unit tests
  with private temporary storage.

The plan also lists the target's own lines to review and the reference's
OpenSpec changes of the range. `--checklist` prints the commands of an adopted
target for the new `tools/adoption-run.sh`. Only reference-only files changed
(`tools/`, its tests, the procedure, `AGENTS.md` and the README), so no tag is
needed.

### Development environment (task 4.1)

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_propagate tests.test_adoption_run tests.test_alignment`, with `SANDBOX_TEST_TMPDIR` on executable storage | Passed: 56 tests, 27 for `tools/propagate.py` and 8 for the runner. Removing any of the 11 checklist rules fails its test |
| `python3 -I tools/propagate.py ../claude-container sandbox-ref-35 sandbox-ref-36 --checklist` | The entries of the spec scenario "Claude's adoption of sandbox-ref-36": `unit` (`test_reference_copy`, `test_alignment`, `test_engine`, `test_toolchains`), `setup`, `setup-runtime`, `qualification`, `wrapper`, `runtime` and `network-engine`, plus the engine rebuild and the runtime and guard toolchain images |
| Dry run on a fresh clone of `claude-container` at `339bddc` (`sandbox-ref-35`) | `review:` `tests/test_network_runtime.py:89` and `:90`, the hand-written list that the adoption fixed, and two lines that only mention an engine file (`tests/run-runtime.sh:10`, a comment, and `docs/setup.md:271`). The four reference changes of the range, `reference-propagation` marked as not in the target and `add-read-only-dependency-mirror` as active |
| Dry run against `codex-container` from `sandbox-ref-28` to `sandbox-ref-36` | Succeeded. 19 review lines in 9 files, mostly the delegation and engine passages the adoption rewrites, 5 of them in `tests/test_network_runtime.py`. 9 reference changes. The full default runtime and `--network` modes, because Codex has no engine cases yet, and the Windows manual step. Recorded for the Codex adoption |
| `openspec validate speed-up-wrapper-adoptions --strict`, `git diff --check`, `bash -n tools/adoption-run.sh` | Passed |

### Runner on both hosts (task 4.2)

Both runs used `claude-container` on `main` at `7524d7b` (`sandbox-ref-36`),
from the branch's reference checkout.

**WSL**, kernel `6.18.58.1-microsoft-standard-WSL2`, Podman 4.9.3, crun
1.14.1, `systemd` with `[cpu memory pids]`, Python 3.12.3:

| Entry | Result | Time |
| --- | --- | --- |
| prepare `engine` | `5f8a47ee207e`, label `SETUID,SETGID,SYS_CHROOT,CHOWN`, a cache hit | under 1 minute |
| `unit` (host) | Passed: 113 tests | 7 s |
| `setup` | Passed: 93 tests | 17 s |
| `setup-runtime` | Passed: 2 tests; image tags equal before and after | 449 s |
| `qualification` | Passed: 34 tests | 247 s |
| `wrapper` | Passed: 121 tests, 1 skipped (no drive root under `/mnt` in the runner container) | 766 s |
| `runtime` | Passed: 23 tests, 2 skipped (no process rlimit fallback) | 472 s |
| `network-engine` | Passed: 1 test | 77 s |

The run took about 38 minutes, 12:47:59 to 13:25. A rerun with `--only unit`
wrote a new archive and passed, in about a minute. `bash tools/shellcheck.sh .`
found nothing.

**Rocky 9 lab host**, kernel `5.14.0-687.12.1.el9_8`, Podman 5.8.0, crun 1.27,
`systemd` with `[memory pids]`, Python 3.9.25, 1.5 GB free in `/home`, with
`--only unit,setup,qualification`:

| Entry | Result | Time |
| --- | --- | --- |
| prepare `engine` | `3157ca16a73f`, the reference's `sandbox-ref-36` engine on this host (it replaced `12895fbaa9ea`), label `SETUID,SETGID,SYS_CHROOT,CHOWN` | under 1 minute |
| `unit` (runtime image, host Python 3.9.25) | Passed: 113 tests, none skipped, the sibling check against the read-only reference included | 3 s |
| `setup` | Passed: 93 tests | 3 s |
| `qualification` | Passed: 34 tests | 49 s |

`--checklist` ran on the host's Python 3.9. The run took about a minute and a
half. Apart from the engine image's ID, the image tags were unchanged.

### Compared with the manual run of 2026-11-26

Claude's adoption of `sandbox-ref-36` ran the same entries by hand on WSL that
morning: one maintainer-written line of about 2,000 characters, a second line
after the unit tests failed without private storage, and the archives copied
back by the operator. Its suites took about 20 minutes. The runner needs one
line per host, which the procedure gives, and the unit tests had their private
storage from the start.

Every entry took about 1.5 times its morning time on the same host:
`wrapper` 766 s against 535 s, `setup-runtime` 449 s against 280 s, and
`qualification` 247 s against 165 s. The runner adds only its preflight and
archive around the same commands, so the host was most likely slower that
afternoon; its load was not recorded. The one added entry is the full
default runtime mode, 472 s against 58 s for `SessionEngineTests` alone. The
checklist selects it because `launcher/core.sh` changed. `wrapper` and
`setup-runtime` remain the longest entries on WSL.

## Reference tag `sandbox-ref-36`: 2026-11-26

The tag carries two changes:
- `support-nested-systemd-containers`, merged as `d7d2608`. Its own host
  records are the next three sections.
- `declare-engine-image-capabilities`. Before it,
  the engine image kept the capability label of `quay.io/podman/stable`, which
  names Podman's eleven defaults. The engine starts with
  `--cap-add=SETUID,SETGID,SYS_CHROOT,CHOWN`. So at each engine start Podman
  logged `Capabilities requested by user or image are not allowed by default`,
  naming the other seven, then kept the launcher's set. `launcher/engine/Containerfile`
  now sets `io.containers.capabilities` to the same four capabilities.
  `tests/test_engine.py` compares the label with the engine options. Rebased
  on the nested systemd change, which added `CHOWN`, that check first failed
  on the three-capability label, as it should.

The error was first recorded by Claude's `adopt-sandbox-ref-35` validation, in
an unrestricted session on the Rocky 9 lab host.

Shared files changed since `sandbox-ref-35`:
- `launcher/core.sh` and, in `launcher/engine/`, `.containerignore`,
  `Containerfile`, `cgroup.sh`, `entrypoint.sh` and `start.sh`;
- `network/qualification_records.py`, `network/qualify.py`,
  `setup/common.py`, `setup/engine.py` and `setup/toolchains.py`;
- the tests `tests/fake_podman.py`, `tests/test_engine.py`,
  `tests/test_launcher.py`, `tests/test_qualification.py` and
  `tests/test_toolchains.py`.

For these files the propagation checklist names the shared suite, `--setup`,
`--setup-runtime` and `--qualification`. The default runtime mode and
`--network` ran as well, because they start engines.

**The image comparison.** On each host the operator built the branch's recipe
twice: once without its label line, as
`localhost/sandbox-container-engine:before-label`, and once as it is. Each
image then ran with the engine's capability options:

```
podman run --rm --cap-drop=all --cap-add=SETUID,SETGID,SYS_CHROOT,CHOWN \
  --security-opt=no-new-privileges --entrypoint sh <image> -c 'grep CapBnd /proc/self/status'
```

| Host | Image without the label | Image of the branch |
| --- | --- | --- |
| Rocky 9 lab host, Podman 5.8.0, crun 1.27 | `d708ac08c054`, the engine image of `main` (same ID). The base's 11 capabilities. `level=error msg="Capabilities requested by user or image are not allowed by default: \"CAP_DAC_OVERRIDE,CAP_FOWNER,CAP_FSETID,CAP_KILL,CAP_NET_BIND_SERVICE,CAP_SETFCAP,CAP_SETPCAP\""`, then `CapBnd: 00000000000400c1` | `3157ca16a73f`, `SETUID,SETGID,SYS_CHROOT,CHOWN`. No error, `CapBnd: 00000000000400c1` |
| WSL, Podman 4.9.3, crun 1.14.1 | `83c9b823ff2b`, the engine image of `main`. The same error, with the same seven capabilities, and `CapBnd: 00000000000400c1` | `5f8a47ee207e`, `SETUID,SETGID,SYS_CHROOT,CHOWN`. No error, `CapBnd: 00000000000400c1` |

On the Rocky 9 lab host, two unrestricted sessions from the checkout,
`SANDBOX_CONTAINER_NETWORK=unrestricted ./sandbox-container.sh -c true`,
started an engine and exited with status 0:
- with `SANDBOX_CONTAINER_ENGINE_IMAGE` set to the image without the label,
  the session printed the error line;
- with the image of the branch, it printed none.

### Rocky 9 lab host

Kernel `5.14.0-687.12.1.el9_8` without IPv6, `systemd` with `[memory pids]`.
The checkout was branch `declare-engine-image-capabilities` at `37dea4a`. The
images:
- runtime `ae925a03d71f`;
- engine of the branch `3157ca16a73f`;
- guard toolchain `c6562a3f25f8`.

`/home` had 1.3 GB free. No run reported `no space left on device`.

| Mode | Result |
| --- | --- |
| unit discovery, in the runtime image | Passed: 581 tests, 84 skipped |
| runtime (default mode) | Passed: 25 tests, 2 skipped (the process rlimit cases). `test_systemd_runs_in_nested_containers` and `test_engine_cgroup_delegation_in_sessions` passed |
| `--network` | Passed: 19 tests, 4 skipped. **Unavailable:** the two terminal cases, skipped by the probe with `crun: unlink /dev/console: Read-only file system`, as at `sandbox-ref-35`. The other skips are the opt-in toolchain examples and the proxy's rlimit case |
| `--qualification` | Passed: 34 tests, 1 skipped (the TLS gate: the profile declares no authentication method) |
| `--setup` | Passed: 93 tests |
| `--setup-runtime` | Passed: 2 tests. The tags before the mode were saved, but the operator did not save them after it. The comparison ran later against the current list, with no Podman use on the host in between: identical |

### WSL

WSL2 x86_64 `6.18.58.1-microsoft-standard-WSL2`, `systemd` with
`[cpu memory pids]`, IPv6 present. The checkout was a native clone at
`37dea4a`. The images:
- runtime `28417a77299e`;
- engine of the branch `5f8a47ee207e`;
- guard toolchain `101d7cadcd1c`.

| Mode | Result |
| --- | --- |
| unit discovery, in the runtime image | Passed: 581 tests, 84 skipped |
| runtime (default mode) | Passed: 25 tests, 2 skipped (the process rlimit cases). `test_systemd_runs_in_nested_containers` and `test_engine_cgroup_delegation_in_sessions` passed |
| `--network` | Passed: 19 tests, 2 skipped (the opt-in toolchain examples and the proxy's rlimit case). Both terminal cases ran and passed |
| `--qualification` | Passed: 34 tests, 1 skipped (the TLS gate) |
| `--setup` | Passed: 93 tests |
| `--setup-runtime` | Passed: 2 tests. The 93 image tags were identical before and after the mode |

**Not run for this tag:** `--guard`, `--wrapper`, `--network-feasibility`,
`--network-policy` and `--mux`. The checklist does not name them for these
files. The nested systemd records below ran `--guard` on the Rocky 9 lab host
and on the Windows Podman machine. The change was written in a container
without Podman. There 17 cases of `tests/test_engine.py` fail, because they
need a rootless engine or root. They fail the same way on `main`, and pass in
the discovery on both hosts.

## SELinux and AppArmor (`support-nested-systemd-containers`, task 5.4): 2026-11-26

Untested. Neither validation host of the change enforces a security module:
SELinux is disabled on the Rocky Linux lab host and not active in the Windows
Podman machine, and neither runs AppArmor. No other host was available. The
engine keeps `label=disable` and the standard OCI seccomp profile with its
documented exception; active SELinux or AppArmor policies are preserved, not
guaranteed, as for the rest of the sandbox. Systemd containers, the cgroup
delegation and the new qualification checks remain untested under them.

## Nested systemd on the Windows Podman machine (`support-nested-systemd-containers`, task 5.2): 2026-11-26

The operator ran the suites in the Podman machine's shell
(`wsl -d podman-machine-default`) from the Windows checkout of the branch
`support-nested-systemd-containers` at `7700ebe`:
- Fedora 44 machine, WSL kernel `6.18.58.1-microsoft-standard-WSL2`, rootless
  Podman 6.1.4 with crun;
- cgroup v2 with the `cgroupfs` manager and no controllers;
- SELinux not active.

The engine image was rebuilt from the branch for the runner
(`e228c69045d6`, tagged `localhost/sandbox-container-engine:latest`). The
machine had no `localhost/sandbox-container:latest` at first, so the runner
tried to pull it from a `localhost` registry; the runtime image of the
reference shell, which this change does not modify, was then tagged for the
runner. The operator reported the summaries only.

| Mode | Result |
| --- | --- |
| runtime (default mode) | Passed: 25 tests, none skipped. The engine was eligible without controllers and delegated: systemd booted in the Rocky Linux 9 init fixture, and the delegation case found nested `--memory`/`--pids-limit` refused, as the spec requires without the controllers. The process rlimit case ran, because this engine uses the fallback |
| `--guard` | 25 tests, 1 skipped, 4 failed, as recorded for this machine before the change: the AF_VSOCK control of `test_existing_late_sockets_and_aliases_across_bind_roots` (`socket(AF_VSOCK)`: `Operation not permitted`), and the 3 multiplex tests that request explicit `--memory` limits from the host engine, which has no `memory` controller (`crun: open memory.max for writing: No such file or directory`). No regression |
| `--qualification` | Passed: 34 tests, 1 skipped, with the new `session-engine` checks |

## Nested systemd on native Linux (`support-nested-systemd-containers`, task 5.1): 2026-11-26

The operator ran the suites on the Rocky Linux lab host, from the host, on the
branch `support-nested-systemd-containers`:
- Rocky Linux 9.8, kernel `5.14.0-687.12.1.el9_8`, rootless Podman 5.8.0 with
  crun;
- cgroup v2 with the `systemd` manager, delegated controllers `[memory pids]`
  (no `cpu`);
- SELinux disabled. The change's design assumed an enforcing host; this one
  is not, so SELinux remains unverified (task 5.4).

The engine image was rebuilt from the branch's `launcher/engine` and tagged
`localhost/sandbox-container-engine:latest` for the runner; its ID was not
recorded. The runtime suite ran at `3f80b2d`, the qualification suite at
`30c2fdc`. The operator reported the summaries only, so the skipped tests are
named below from the counts of successive runs, not from the runner's output.

The spike that preceded the change ran on this host and on the Windows Podman
machine on 2026-11-25 and 2026-11-26. Its results are in the change's proposal,
and its logs in the untracked `.test-state/logs/systemd-spike-*.txt`.

| Mode | Result |
| --- | --- |
| runtime (default mode) | Passed: 25 tests, 2 skipped. The engine was eligible and delegated: no ineligibility notice. `test_systemd_runs_in_nested_containers`: the fixture built offline from `tests/systemd-sample.Containerfile` (Rocky Linux 9 init, base `docker.io/rockylinux/rockylinux:9-ubi-init@sha256:99cbe0f1…1086`) booted to `running` or `degraded`, the README's commands ran, and a transient unit became active with its output in the journal. `test_engine_cgroup_delegation_in_sessions`: a nested container ran in a cgroup of its own, `--memory=64m --pids-limit=32` applied (`67108864`, `32`), every limit file of the engine's cgroup root refused a write from a nested root, and no process in the engine's user namespace ran as root or held `CAP_CHOWN` outside its bounding set. The skips: the process rlimit case, which does not apply with the `systemd` manager, and the one skipped before this change |
| `--guard` | Passed: 25 tests, 3 skipped, as at `sandbox-ref-35`: the two terminal cases skipped by the probe and the opt-in 305-second idle check. Run from the host, it uses no nested container, so it is a regression check; the nested limits its multiplex tests request inside a session are covered by the runtime delegation case |
| `--qualification` | Passed: 34 tests, 1 skipped (not named in the summary). The gates passed the new `session-engine` checks: PID 1 as the engine user with bounding set `00000000000400c1`, no root process, an accepted delegation state, and every limit file refusing writes from the engine user without capabilities and from a nested root. The gate accepts `delegated` and `ineligible: <reason>` alike; that engines on this host are delegated is shown by the runtime suite |

Problems found and fixed during the runs:
- **Check engine readiness** (`e8acabd`): the toolchain command's check engine
  ran its readiness query as the engine's startup root, and never answered, so
  every image toolchain `add` failed. It now runs as the engine user.
- **Stale runner image:** `localhost/sandbox-container-engine:latest` still
  named the old engine image (`12895fbaa9ea`). The new options started its old
  entrypoint as root, and the check engine never answered. Rebuilding it with
  `podman build --pull=never --tag localhost/sandbox-container-engine:latest
  launcher/engine` fixed it; setup builds the engine image itself.
- **Boot wait** (`3f80b2d`): `systemctl is-system-running --wait` waits through
  D-Bus, which the Rocky Linux 9 init image lacks: `Failed to connect to bus`
  although systemd ran. The test and the README now poll
  `systemctl is-system-running`.
- **Qualification fixtures** (`30c2fdc`): the runtime qualification and network
  fixtures listed the engine files by hand and lacked `cgroup.sh` and
  `start.sh`; they now take `setup/engine.py INPUTS`.
- **Disk space:** one run stopped with `no space left on device` while copying
  the systemd image into the image store; the operator freed space.

## Parity history kept by `tools/propagate.py`: 2026-11-26

Change `keep-parity-history-in-propagation`. `--apply` had replaced every
mention of the old tag in a wrapper's `docs/network-contract.md`, against the
"Current-state references only" requirement. It replaced:
- the history entries of the "Real enforcement" cells;
- the "Contract adoption" cells of other wrappers that hold the same tag.

Claude's adoption of `sandbox-ref-35` restored three such entries by hand.
Before the fix, a dry run against Codex from `sandbox-ref-28` to `sandbox-ref-35`
counted 11 references in the contract, of which 3 were current.

The tool now replaces, in the contract:
- the old tag only where the reference line names it with its commit;
- the old commit wherever it appears;
- the old tag in the "Contract adoption" cell of two rows: the wrapper's own
  row, found by the `display_name` of its `agent/profile.json`, and the
  reference row.

It refuses a contract whose parity table has no single row for that name, or a
row without the header's cells. The dry run counts the mentions it keeps.
`docs/propagation.md` describes the cells by column. Only reference-only files
changed (`tools/propagate.py`, `tests/test_propagate.py`, the procedure), so
no tag is needed.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_propagate tests.test_alignment` | Passed: 34 tests, 13 of them for the tool. With the previous `tools/propagate.py`, the new and updated cases fail: 8 failures and 1 error |
| Dry runs from `sandbox-ref-28` to `sandbox-ref-35` against `codex-container`, `antigravity-container`, `opencode-container` and `pi-container` | Each printed `docs/network-contract.md (3, 8 kept)`. The three: the tag and the commit of the reference line, and the wrapper's own adoption cell. The eight kept: the history entries of five rows, and the adoption cells of the three other wrappers on `sandbox-ref-28`. Each tree was unchanged afterwards |
| `--apply` on a disposable clone of `codex-container`, same tags | The contract diff has two lines: the reference line, and cell 1 of the Codex row. 8 mentions of `sandbox-ref-28` remain. The README, `AGENTS.md` and `docs/setup.md` name `sandbox-ref-35` |
| `--apply` on a disposable clone of `claude-container` at `ae6af89`, from `sandbox-ref-34` to `sandbox-ref-35` | `docs/network-contract.md (2, 3 kept)`. Only cell 1 of the reference row and of the Claude row changed. The three "Real enforcement" entries restored by hand in `adopt-sandbox-ref-35` still name `sandbox-ref-34` |
| `openspec validate keep-parity-history-in-propagation --strict`, `git diff --check` | Passed |

The full unit discovery was not run: no shared, runtime or setup file
changed, and `tests/test_propagate.py` is the only test of the tool. Here it
also fails for the environment: the workspace drive allows no `chmod`.

## Reference tag `sandbox-ref-35`: 2026-11-25

Change `fix-runtime-test-portability` (tasks 4.1 and 4.2). The runner suites
now run on kernels without IPv6, on engines without the `cpu` controller, and
where no terminal attaches to a `--read-only` container through the runner's
Podman client. Only tests, the new shared probe `tests/guard_terminal_probe.py`
and `AGENTS.md` changed. No product code changed.

The first version of the probe skipped the terminal tests whenever `/dev` was
read-only. On WSL, Podman 4.9.3 also gives the runner's client a read-only
`/dev`, but crun 1.14.1 attaches the terminal there, so the tests skipped where
they pass. The probe now starts a `--read-only` container with a terminal, and
skips only when that fails, the container starts without one, and `/dev` is
read-only (`b7f4587`). `--guard`, `--network` and the unit discovery ran again
with it.

### WSL (task 4.1)

The operator ran every mode on WSL2 x86_64 `6.18.58.1-microsoft-standard-WSL2`:
- Podman server 4.9.3 with crun 1.14.1, reached by the runner's 4.3.1 client;
- the `systemd` manager with `[cpu memory pids]`;
- IPv6 present.

The checkout was a native clone of branch `fix-runtime-test-portability`, at
`e9fecbb` and at `b7f4587` for the modes run again. The runtime and engine
images were missing, so the operator built them from the checkout:
- runtime `28417a77299e`, with `--container-build`;
- engine `96c2d398a65e`, with `podman build` on `launcher/engine/Containerfile`,
  as setup does.

The guard toolchain was `101d7cadcd1c`, built on 2026-11-17.

| Mode | Result |
| --- | --- |
| unit discovery, in the runtime image | Passed: 567 tests, 82 skipped, at both commits |
| runtime (default mode) | Passed: 23 tests, 2 skipped (the process rlimit cases) |
| `--setup` | Passed: 93 tests |
| `--setup-runtime` | Passed: 2 tests. The 88 image tags were identical before and after the mode |
| `--qualification` | Passed: 34 tests, 1 skipped |
| `--wrapper` | Passed: 117 tests, 1 skipped (no drive root under `/mnt` in the runner) |
| `--network-feasibility` | Passed: 1 test, with IPv6 present |
| `--network-policy`, `--mux` | Passed: 15 and 26 tests |
| `--network` | Passed at `b7f4587`: 19 tests, 2 skipped (the opt-in toolchain examples and the proxy's rlimit case). Both terminal cases of `test_guarded_arguments_stdin_status_and_tty_both_state_modes` ran and passed. The budget test checked the memory, CPU and process budgets. In the first run at `b7f4587`, `test_toolchain_added_during_offline_session_without_network` failed once with `session readiness timed out`, its 20-second readiness window. It passed at `e9fecbb`, in 6 runs of the test alone, and in a second full run of the mode at `b7f4587`. At `e9fecbb` the first probe had skipped the two terminal cases (19 tests, 4 skipped) |
| `--guard` | At `b7f4587`: 25 tests, 1 skipped (the opt-in idle check). `test_terminal_interrupt_is_delivered_once` and `test_terminal_interrupt_reaches_an_application_without_a_handler` ran and passed. `test_production_filter_and_landlock_on_real_rootless_kernel` passed with IPv6. At `e9fecbb` the first probe had skipped the two terminal tests (25 tests, 3 skipped) |
| `tools/shellcheck.sh .`, `tools/powershell.sh .` | Passed: no finding, 62 shim cases |

**Follow-up.** The readiness timeout is intermittent, and not related to this
change: the test does not use the probe, and its code did not change between
the two commits. It reports no session output, so the cause is not known. A
later change can widen the window and report the session's standard error.

### Rocky 9 lab host (task 4.2)

The operator ran every mode on the lab host of the next section: kernel
`5.14.0-687.12.1.el9_8` without IPv6, Podman 5.8.0, crun 1.27, and `systemd`
with `[memory pids]`. The checkout was branch `fix-runtime-test-portability`
at `e9fecbb` (`sandbox-ref-34-10-ge9fecbb`), and at `b7f4587` for the modes run
again with the new probe. The images were those of the next section: runtime
`ae925a03d71f`, engine `12895fbaa9ea` and guard toolchain `c6562a3f25f8`.

| Mode | Result |
| --- | --- |
| unit discovery, in the runtime image | Passed: 567 tests, 82 skipped, at both commits |
| runtime (default mode) | Passed: 23 tests, 2 skipped (the process rlimit cases) |
| `--setup` | Passed: 93 tests |
| `--setup-runtime` | Passed: 2 tests. The offline case trusted the CA bundle copied into the test state. The 29 image tags were identical before and after the mode. `:setup-` tags from earlier runs, present before it, remained |
| `--qualification` | Passed: 34 tests, 1 skipped |
| `--wrapper` | Passed: 117 tests, 1 skipped |
| `--network-feasibility` | Passed: 1 test, on the kernel without IPv6. `tools/propagate.py` does not print this mode for the fixture |
| `--network-policy`, `--mux` | Passed: 15 and 26 tests |
| `--network` | Passed: 19 tests, 4 skipped, at both commits. The budget test checked the memory and process budgets, and found `cpu` undelegated. **Unavailable:** the two terminal cases of `test_guarded_arguments_stdin_status_and_tty_both_state_modes`, skipped by the probe. Its piped cases passed in both state modes. The other skips are the opt-in toolchain examples and the proxy's rlimit case |
| `--guard` | Passed: 25 tests, 3 skipped, at both commits. `test_production_filter_and_landlock_on_real_rootless_kernel` passed without IPv6. **Unavailable:** `test_terminal_interrupt_is_delivered_once` and `test_terminal_interrupt_reaches_an_application_without_a_handler`, skipped by the probe. The third skip is the opt-in 305-second idle check |
| `tools/shellcheck.sh .`, `tools/powershell.sh .` | Passed: no finding, 62 shim cases |

At `b7f4587`, every terminal skip carried the engine's error: `preparing
container … for attach: crun: unlink /dev/console: Read-only file system: OCI
runtime error`. This is the failure recorded on 2026-11-10.

**Manual terminal evidence.** The operator opened an interactive offline
session with the host's own client (`sandbox-container --container-shell`,
recorded with `script`). The terminal attached at `/dev/pts/0` and the shell
started. `/dev/pts` was present, and `/dev/shm` was mounted `ro` and empty.
This is the evidence for the `container-isolation` scenario "Terminal attaches
on an engine that mounts /dev read-only". Ctrl-C was not exercised: the
commands were pasted as one block, so `sleep 30` ran to its end.

## Native Linux with the `systemd` manager (`replace-podman-delegation-with-session-engine`, task 8.2): 2026-11-25

The operator ran the checks on the Rocky 9 lab host:
- kernel `5.14.0-687.12.1.el9_8`, booted with `ipv6.disable=1`, Landlock ABI 6;
- rootless Podman 5.8.0 and crun 1.27;
- cgroup v2 with the `systemd` manager, delegated controllers `[memory pids]`
  (no `cpu`);
- 65536 subordinate IDs for the user, and host Python 3.9.

The checkout was `main` at `c110030` (`sandbox-ref-34-5-gc110030`), whose
shared files are those of `sandbox-ref-34`.

Offline setup of this tree reported `Sandbox: ready` and `locally-qualified`.
It enforced the memory and process budgets and announced the CPU budget as not
enforced, because `cpu` is not delegated.

Images:
- runtime `ae925a03d71f` and engine `12895fbaa9ea`, both tagged `latest` for
  the runner;
- guard toolchain `01354e8d12ee`. The operator removed it while freeing disk
  space on the host, and rebuilt it as `c6562a3f25f8`.

**Task 8.2 answers.**

| Question | Result |
| --- | --- |
| Engine budgets are enforced | **Memory and processes: yes.** With the default budgets of setup, the engine container had `HostConfig` memory `4294967296`, NanoCpus `0` and PidsLimit `512`. Its cgroup had `memory.max` `4294967296` and `pids.max` `512`. The launch printed the agent's CPU notice and `container engine …: the session budgets apply to it as well`, and verified the enforced budgets (design D7). **CPU: announced, not enforced**, because `cpu` is not delegated on this host |
| An offline session runs a library image | **Yes.** An image toolchain with the pinned alpine image was added with `--container-toolchain add`. In an offline session (`mode=offline`), `podman run --network=none` ran the image. `wget` to `1.1.1.1` from a nested container on the default network failed with `Connection refused`. `test_offline_session_engine_has_no_external_path`, `test_toolchain_added_during_offline_session_without_network` and `test_session_engine_runs_library_images_inside_the_session_boundaries` passed |
| Nested explicit limits apply (design Open Questions) | **No.** In the session, `podman run --memory=64m --pids-limit=32 --cpus=0.5` failed with `crun: cannot set limits without cgroups: create /sys/fs/cgroup/<id>: Permission denied`. In the engine, `/sys/fs/cgroup` is mounted `rw,nsdelegate`, but it belongs to root of the container's user namespace (`0 755`). The engine runs as its `podman` user (uid 1000, design D4), and reports `cgroupfs [memory pids]`. The `session-container-engine` spec does not guarantee these limits. The session budgets bound the engine and its nested containers together |

**Runner modes from the host.** The first pass ran with little free disk
space. The modes that failed in it ran again after the operator freed space
and rebuilt the guard toolchain. The table gives the last run of each mode.

| Mode | Result |
| --- | --- |
| unit discovery, in the runtime image | Passed: 567 tests, 82 skipped. Host Python 3.9 cannot run it: `asyncio.timeout` needs Python 3.11 |
| runtime (default mode) | Passed: 23 tests, 2 skipped (the process rlimit cases: the engine applies cgroup limits). `SessionEngineTests` ran on the host engine |
| `--setup` | Passed: 93 tests |
| `--setup-runtime` | 2 tests, 1 failed. `test_fresh_offline_new_terminal_rerun_and_failed_update` answers the CA prompt with `/etc/ssl/certs/ca-certificates.crt`. That path exists in the runner but not on the Rocky host, so qualification stopped with `statfs /etc/ssl/certs/ca-certificates.crt: no such file or directory`. `test_unrestricted_fresh_setup_and_shell` passed |
| `--qualification` | Passed: 34 tests, 1 skipped |
| `--wrapper` | Passed: 117 tests, 1 skipped |
| `--network-feasibility` | 1 test, failed. `tests/network_fixture.py` creates an `AF_INET6` socket outside its `try`, and the kernel has no IPv6 (`EAFNOSUPPORT`) |
| `--network-policy`, `--mux` | Passed: 15 and 26 tests |
| `--network` | 19 tests, 2 skipped, 3 failed. Both subtests of `test_agent_budgets_are_effective_and_lifetime_is_enforced` failed, because they read `cpu.max`, which is absent without `cpu` delegation. `test_guarded_arguments_stdin_status_and_tty_both_state_modes` failed on its terminal case (see below). The proxy budget and exhaustion tests, which fail under `cgroupfs`, passed |
| `--guard` | 25 tests, 1 skipped, 3 failed. `test_production_filter_and_landlock_on_real_rootless_kernel` failed on the same IPv6 pattern, in `tests/guard_runtime_fixture.py`. `test_terminal_interrupt_is_delivered_once` and `test_terminal_interrupt_reaches_an_application_without_a_handler` failed on the terminal (see below). The 3 multiplex tests with explicit `--memory` limits, which fail from a session, passed on the host engine. No AF_VSOCK failure |
| `tools/shellcheck.sh .`, `tools/powershell.sh .` | Passed: no finding, 62 shim cases |

**Terminal failures.** The three terminal tests start a `--read-only`
container with a terminal through the runner's Podman 4.3.1 client, against
the host's Podman 5.8.0 server. Operator probes with the pinned alpine image:

| Probe | Host client 5.8.0 | Runner client 4.3.1 |
| --- | --- | --- |
| `/dev` of a `--read-only` container | `tmpfs rw` | `tmpfs ro` |
| `run -t` without `--read-only` | Passed | Passed |
| `run -t --read-only` | Not run | Failed: `container create failed (no logs from conmon)` |
| `run -t --read-only --read-only-tmpfs=true` | Not run | Failed: `crun: unlink /dev/console: Read-only file system` |

With the old client, the container therefore gets the read-only `/dev` of
"Terminal attach with an engine-forced read-only `/dev`" below.

The managed launcher uses the host client: an interactive offline session on
this host attached its terminal. `test_pseudo_terminals_and_device_masks` in
the runtime suite also passed. In the session engine (Podman 6.2.0, crun 1.31),
the same old client passed the terminal tests on Windows.

**Follow-up.** None of these failures involves the session engine. The change
`fix-runtime-test-portability` plans the fixes:
- the IPv6 fixtures;
- the `cpu.max` read;
- the CA bundle path;
- the engine tags that `test_setup_runtime.py` leaves behind (`clean_tags`
  removes only the runtime tag);
- the terminal tests with the older client.

## Engine case beside a crowded container (`set-process-limits-inside-containers`, task 4.3): 2026-11-24

An engine cannot start inside a session's engine, so the operator ran the case
on the Windows Podman machine's own engine: Podman 6.1.4, `cgroupfs` manager,
kernel `6.18.58.1-microsoft-standard-WSL2`, so the `rlimit` mechanism. The
checkout was the Claude adoption of this tag (`claude-container` branch
`adopt-sandbox-ref-34`, commit `eb84f80`). Its
`test_engine_process_rlimit_counts_per_container` is this repository's case
with Claude's names: the test body is identical, and only the crowd
container's name prefix differs.

Setup had named the images after the release only, so the operator first
tagged its runtime and engine images `localhost/claude-code:latest` and
`localhost/claude-code-engine:latest`. The pinned alpine sample image was
pulled into the same engine.

| Case | Result |
| --- | --- |
| `bash tests/run-runtime.sh -k test_engine_process_rlimit_counts_per_container` | Passed: 1 test in 14.553 seconds. Beside a container holding 520 processes, the engine session started with a process limit of 512/512 and ran a nested container |

This completes the independence cases of design D4: the engine row of the
table in the next section, unavailable from a session, passed here.

## Reference tag `sandbox-ref-34`: 2026-11-24

Change `set-process-limits-inside-containers` (task 6.1). On the process
rlimit fallback, the agent, the egress proxy and the session engine now set
their process limit inside the container, instead of receiving
`--ulimit nproc`. The measurement that motivated it is the next section.

Found during implementation:
- **dash.** dash, the `/bin/sh` of the agent and proxy images, rejects
  `ulimit -u` (`Illegal option -u`) and names the limit `-p`. The step
  therefore tries `-u`, then `-p`. Measured in dash 0.5.12, Bash and BusyBox:
  both limits are set, and a value above the hard limit fails.
- **Created commands.** A container created with `--init` reports
  `/run/podman-init` and `--` before its command in `.Path` and `.Args`.
  `[{{json .Path}},{{json .Args}}]` and an image's `.Config.Entrypoint` print
  identically through Podman 4.3.1 and 6.2.0 clients.
- **The proxy program.** The network suite's provider fixture derives its proxy
  image with an entrypoint of its own. With the proxy program fixed in the step,
  the two provider tests that reach the fixture's upstream failed with
  `dns-failure`, so the step executes the proxy image's own entrypoint and
  default command, read from the image.

Runner modes from a Claude session on the Windows Podman machine, through its
engine: Podman server 6.2.0, `cgroupfs` manager, kernel
`6.18.58.1-microsoft-standard-WSL2`. The session ran on the Claude adoption of
`sandbox-ref-33`. Same runner as `sandbox-ref-31`.

| Mode | Result |
| --- | --- |
| unit discovery | Passed: 567 tests, 81 skipped |
| runtime (default mode) | Passed: 19 tests, 1 skipped (`SessionEngineTests`: an engine cannot start inside a session's engine) |
| `--setup` | Passed: 93 tests |
| `--qualification` | Passed: 34 tests, 1 skipped |
| `--wrapper` | Passed: 117 tests, 1 skipped |
| `--network-feasibility`, `--network-policy`, `--mux` | Passed: 1, 15 and 26 tests |
| `--network` | 19 tests, 3 skipped. Only the 5 subtests below fail, all needing cgroup limits |
| `--guard` | 25 tests, 1 skipped. The AF_VSOCK control and the 3 multiplex tests with explicit `--memory` limits failed, as before |
| `--setup-runtime` | Unavailable from a session: the offline case stops at the engine qualification (nested engine) |
| `tools/shellcheck.sh .`, `tools/powershell.sh .` | Passed: no finding, 62 shim cases |

Independence cases (design D4), run with this tag and with `main` before the
change (`7e7c5d6`), in the same engine:

| Case | Before the change | This tag |
| --- | --- | --- |
| A session with a budget of 128 beside a container holding 151 processes | Does not start: `crun: clone: Resource temporarily unavailable` | Starts 100 processes, then stops at 125 of 200 |
| A provider session beside the same container | The proxy does not start: the same error | The proxy starts, passes its effective check and serves the session |
| An engine session beside a container holding 521 processes | Unavailable from a session (nested engine) | Unavailable from a session (nested engine) |

No case in any mode failed with `Resource temporarily unavailable`. The
`crun: fork` failure recorded in "Suites from a session with its engine" below
is consistent with the shared ceiling. The remaining `--network` failures need
a cgroup manager:
- `test_agent_budgets_are_effective_and_lifetime_is_enforced`, both subtests:
  no `memory.max`;
- `test_proxy_budgets_at_maximum_streams_and_slow_inspection`: no
  `memory.current`;
- `test_proxy_resource_exhaustion_is_bounded_and_fails_closed`, memory: no
  memory limit, so the allocation runs until the 15-second timeout;
- the same test, processes: the test forks in a `podman exec` process, which
  now gets the engine's default limits (the documented exception). Before the
  change that process got the proxy's `--ulimit`, and the test then required
  `pids.events`, which exists only with the `pids` controller.

Shared files changed since `sandbox-ref-33`: `launcher/core.sh`,
`launcher/engine/entrypoint.sh` (the engine image changes), `network/session.py`,
`network/proxy_hardening.py`, `network/agent_budgets.py`, and comments in
`network/qualification_probe.py` and `setup/smoke.py`. All but `setup/smoke.py`
are in `SHARED_CODE`, so installations requalify. Shared
tests: `tests/fake_podman.py`, `tests/test_launcher.py`, `tests/test_session.py`
and `tests/test_engine.py`. Per-wrapper tests: `tests/test_runtime.py` and
`tests/test_network_runtime.py`.

## Process rlimit counted across containers (`set-process-limits-inside-containers`, task 1.1): 2026-11-24

Measured from a Claude session on the Windows Podman machine, through the
session's engine: Podman server 6.2.0, `cgroupfs` manager, kernel
`6.18.58.1-microsoft-standard-WSL2`. The test containers ran nested and rootless
in that engine, with `--userns=keep-id`, `--network=none` and the pinned alpine
image. Each scenario ran beside a crowd container holding 80 sleeping processes
plus its shell, 81 in all.

| Scenario | Result |
| --- | --- |
| New container with `--ulimit nproc=40:40`, beside the crowd | Does not start: `crun: clone: Resource temporarily unavailable` |
| New container with `--ulimit nproc=200:200`, beside the crowd | Starts |
| `--ulimit nproc=40:40` after the crowd is removed | Starts |
| Running container with `--ulimit nproc=100:100` that starts 60 background processes once the crowd runs | The first fork fails with `can't fork` |
| The same container alone | 60 started, 61 processes |
| `ulimit -u 100` run inside the container beside the crowd, 60 requested | 60 started, 61 processes; limit 100/100; raising the hard limit to 200 fails |
| The same, 150 requested | Stops at 99 processes |

The kernel rule behind this (design "Context"): a new user namespace records
its creator's `RLIMIT_NPROC`. A fork inside it is checked against the
process's own limit at the namespace's level, and against the recorded limit
one level up, where every container of the user counts. crun applies
`--ulimit` before it creates the container's namespace, so that limit becomes
a ceiling shared by every container of the user. A limit set later by a
process in the namespace only bounds the container and its descendants.

This explains the four failures of the Claude adoption's Windows validation of
`sandbox-ref-33` on the same machine. The operator's Claude session, its
engine and the validation's own sessions were running:
- "Drive path with spaces" and "Redirected input": the session did not start,
  with `crun: clone: Resource temporarily unavailable`;
- "Qualification": the proxy did not start, with the same error;
- "Sibling without worktree scope": `cannot verify effective proxy hardening`.
  The check runs `podman exec` in the proxy, and the exec process gets the
  proxy's `--ulimit nproc=128`.

The `sandbox-ref-26` record below measured independent limits with `--ulimit`
on kernel `6.6.87.2-microsoft-standard-WSL2`: two sessions reached 489 and 497
processes under 512, and two containers 49 each under 64. The machine's WSL
kernel has since moved to 6.18.58.1, where the limit is shared. Which kernel
change caused this was not determined. A limit set inside the container does
not depend on the value recorded when its namespace is created.

## Suites from a session with its engine (tasks 7.1 and 8.1): 2026-11-24

The suites ran from a restricted Claude session on the Windows Podman machine,
through that session's own engine. That session was started by `claude-container`
on its adoption branch of `sandbox-ref-31`. The library held two image
toolchains:
- the pinned registry images of the tests: alpine, node, python, ShellCheck and
  the engine base;
- the local runtime, guard toolchain and PowerShell tool images of both
  wrappers, copied by image ID.

The engine images were left out on purpose; see the nested engines below.
`tests/run-runtime.sh` ran unchanged: it found
`CONTAINER_HOST=tcp://127.0.0.1:2375` and copied the checkout, which is mode
777 on `C:`, into a native volume. The unit discovery ran in the runtime image
in the same engine, on a native copy.

| Mode | Result |
| --- | --- |
| unit discovery | Passed: 559 tests, 78 skipped |
| runtime (default mode) | Passed: 18 tests; `SessionEngineTests` skipped, no engine image in the library |
| `--setup` | Passed: 93 tests |
| `--wrapper` | Passed: 114 tests, 1 skipped |
| `--qualification` | Passed: 34 tests, 1 skipped |
| `--network-feasibility`, `--network-policy`, `--mux` | Passed: 1, 15 and 26 tests |
| `--network` | 18 tests, 3 skipped (the two engine cases and the opt-in examples). Only the 5 budget subtests that fail under `cgroupfs` on this machine |
| `--guard` | 25 tests, 1 skipped. The AF_VSOCK control and the 3 multiplex tests with explicit `--memory` limits failed, as in the spike |
| `--setup-runtime` | 2 tests; the offline setup failed at qualification: `the qualification container engine did not answer as a rootless engine` |
| `tools/shellcheck.sh .`, `tools/powershell.sh .` | Passed: no finding, 62 shim cases |

**Nested engines.** An engine started inside a session's engine exits with
`newuidmap: write to uid_map failed: Operation not permitted` for
`0 1000 1 1 1 999 1000 1001 64535`. The engine user's subordinate ranges reach
ID 65535, but a container of the session's engine has 65535 IDs, 0 to 65534.
The qualification probe of a setup run inside a session starts such an engine,
and so does every engine test. These ran against a host engine for
`sandbox-ref-31` (record above). Sizing the engine user's ranges to the IDs the
engine receives would lift this; it is left to a separate change.

**Process budget.** Under `cgroupfs`, the engine's process budget falls back to
the process rlimit (512 tasks), which counts every process in the engine and
its containers. In the Claude network suite one test failed with
`crun: fork: Resource temporarily unavailable` and passed alone. A session
started for heavy suites can raise `<P>_PIDS_LIMIT`.

## Reference tag `sandbox-ref-33`: 2026-11-24

Fix to the interface checks of restricted sessions, found by the Claude
adoption of `sandbox-ref-32`. The operator's library now held image toolchains,
so the setup smoke session had an engine. On the Windows Podman machine, setup
stopped at `assert os.listdir('/sys/class/net') == ['lo']`, after the
qualification had passed.

Measured in a Claude provider session with its engine, on the same machine:
- `/sys` is the host's sysfs (superblock `0:24`), bind-mounted read-only with
  its submounts (`tracefs`, `debugfs`, `configfs`, `fusectl`);
- `/sys/class/net` lists the host's `eth0` to `eth8`, `loopback0` and `lo`,
  with their MAC addresses, link state and counters;
- `/proc/net/dev` lists only `lo`;
- `debugfs` and `tracefs` give `Permission denied`, `configfs` is empty, and
  Podman's masks of `/sys/firmware` and `/sys/fs/selinux` apply.

Rootless Podman bind-mounts its own `/sys` into a container that joins another
container's network namespace. Through this session's engine, a container
joining another's namespace got the engine's sysfs (`0:184`), with only its own
user namespace or with the other container's as well. The owner of the
namespace got a sysfs of its own (`0:205`). The spike's nested engines therefore
showed only loopback, and design D1 could not see the difference before a
setup on a real host.

The operator accepted the read-only host view, now documented in the README's
engine section and in design D1. The setup smoke check, the qualification probe
and the offline default test read `/proc/net/dev`, and the offline engine test
checks that it lists only loopback (task 4.7). `tests/network_fixture.py` is
unchanged: its probes run in containers that own their network namespace.

Shared files changed since `sandbox-ref-32`: `network/qualification_probe.py`
and `setup/smoke.py`, both in `SHARED_CODE`. Per-wrapper file:
`tests/test_network_runtime.py`. Same runner as `sandbox-ref-32`.

| Mode | Result |
| --- | --- |
| `--shared` (unit discovery) | Passed: 560 tests, 78 skipped |
| `--setup` | Passed: 93 tests |
| `--qualification` | Passed: 34 tests, 1 skipped (no authentication method in the profile) |
| runtime (default mode) | Passed: 18 tests. `SessionEngineTests` skipped: an engine cannot start inside a session's engine |
| `--network -k test_offline_defaults_and_leftover_delegation_refusal -k test_offline_session_engine_has_no_external_path` | Passed: 2 tests. The engine test skipped for the same reason |
| `--setup-runtime` | Unavailable from a session: the offline case stops at the engine qualification (nested engine), before the smoke check |
| ShellCheck | Passed |

The new smoke check runs for real in the adoption's setup on the Windows
machine.

## Reference tag `sandbox-ref-32`: 2026-11-24

Fix to how shared code reads engine labels, found by the Claude adoption's
Windows validation of `sandbox-ref-31`. The machine's Podman client is 6.x,
and a session engine was running during the validation. "Image toolchain
removed" failed with `Cannot list the running container engines: … executing
"ps" at <index .Labels "sandbox-engine.store">: error calling index: cannot
index slice/array with type string`. The launcher's reconciliation of engines
left by interrupted launches used the same template and failed silently, so it
removed nothing.

Measured through this session's engine (server 6.2.0), with a labelled running
container:

| Template | 4.3.1 client | 6.2.0 client |
| --- | --- | --- |
| `ps --format '{{index .Labels "…"}}'` | works | fails: `.Labels` is a string |
| `ps --format '{{.Label "…"}}'` | fails: no field `Label` | works |
| `ps --format json` | works: `Labels` is an object | works: `Labels` is an object |
| `container inspect --format '{{index .Config.Labels "…"}}'` | works | works |
| `image inspect --format '{{index .Labels "…"}}'` | works | works |

`setup/toolchains.py` now reads the engine listing as JSON, and
`launcher/core.sh` lists engine IDs and reads each owner with `container
inspect`. The fakes in `tests/test_toolchains.py` and `tests/fake_podman.py`
refuse `.Labels` in `ps` templates, as Podman 6.2 does. A new case covers the
JSON listing, including unreadable output (design D8, task 3.9). No other
template in shared code indexes `ps` labels.

Shared files changed since `sandbox-ref-31`: `launcher/core.sh`,
`setup/toolchains.py`, `tests/fake_podman.py` and `tests/test_toolchains.py`.
Both code files are in `SHARED_CODE`. The suites ran from a Claude session
through its engine, as in the section on suites from a session.

| Mode | Result |
| --- | --- |
| `--shared` (unit discovery) | Passed: 560 tests, 78 skipped |
| `--setup` | Passed: 93 tests |
| `--qualification` | Passed: 34 tests, 1 skipped (no authentication method in the profile) |
| runtime (default mode) | Passed: 18 tests. `SessionEngineTests` skipped: an engine cannot start inside a session's engine |
| `--setup-runtime` | Unavailable from a session: the offline case stops at the engine qualification (nested engine), as before this change |
| ShellCheck | Passed |

The adoption's Windows validation reruns setup and the toolchain cases on the
machine, with its Podman 6 client.

## Reference tag `sandbox-ref-31`: 2026-11-24

Fix to the engine image's base pin, found while the operator added an image
toolchain for the Claude adoption. A clean pull of the pinned
`quay.io/podman/stable@sha256:3e54de04…` failed with `manifest unknown`.
quay.io rebuilds the `podman/stable` tags daily: the copy the pin came from was
built on 2026-11-23 at 03:33, and `v6.2` pointed to a build of 2026-11-24 at
03:39. The earlier manifest was deleted. Installations that already had the
base built the engine; a new installation could not.

The project publishes `-immutable` tags that are never rebuilt. The engine now
builds `FROM quay.io/podman/stable:v6.2.0-immutable@sha256:e0da0a3a…`, the
multi-architecture index; its amd64 manifest is `sha256:39a21e78…`, built on
2026-11-18. It has Podman 6.2.0, crun 1.31, fuse-overlayfs 1.17 and the same
subordinate ranges as the measured base. It also has the files the recipe
removes or empties, and the `/var/lib/shared` additional image store in
`storage.rootless.conf.d/20-image_build.conf`. `tests/test_engine.py` refuses
a base without an `-immutable` tag (design D3, task 2.6).

Shared files changed since `sandbox-ref-30`: `launcher/engine/Containerfile`
and `tests/test_engine.py`. The engine files are in `SHARED_CODE`, so
`--qualification` ran. The operator pulled the base by its index digest into
the spike engine's storage, with the spike's subordinate ranges, and the engine
image was rebuilt from the new recipe. A first attempt pulled it into the spike's
shared store with the image's own ranges: files owned by `podman` appeared as
UID 1 in the engine, and every engine test failed on `stat /home/podman/.config`.
That was the test setup, not the base. Same runner as the `sandbox-ref-29`
record below.

| Mode | Result |
| --- | --- |
| `--shared` (unit discovery) | Passed: 559 tests, 78 skipped |
| `--qualification` | Passed: 34 tests, 1 skipped (no authentication method in the profile) |
| `--setup-runtime` | Passed: 2 tests in 210 s; setup built the engine image from the pinned base |
| runtime (default mode) | Passed: 21 tests, including the three `SessionEngineTests` |
| `--network -k test_offline_session_engine_has_no_external_path -k test_image_recipe_check_runs_without_network` | Passed: 2 tests |

## Reference tag `sandbox-ref-30`: 2026-11-24

Fix to the session container engine, found while preparing the Claude adoption
of `sandbox-ref-29`. In an engine started with the documented options, image
operations that extract layers failed:
- a build with a `RUN` step failed with `error in copier subprocess: chrooting
  to directory "…/merged": operation not permitted`;
- a load of layers the engine did not have failed with `unpacking failed …
  chroot ".": operation not permitted`.

Running containers from library images worked, which is all the spike had
measured. Podman re-executes itself in its rootless user namespace, where the
container's bounding set (`SETUID`, `SETGID`) caps its capabilities, so
`chroot` was denied. With `SYS_CHROOT` added, both operations succeeded in the
same engine; `--isolation=oci` builds failed the same way without it. The
engine options now add `SYS_CHROOT` (design D4, task 2.5 of
`replace-podman-delegation-with-session-engine`). The qualification probe
expects the bounding set `0x400c0`. `SessionEngineTests` builds an image with a
`RUN` step in a session, removes it and loads it back.

Shared files changed since `sandbox-ref-29`: `setup/engine.py`,
`network/qualify.py`, and the shared tests `test_engine.py`,
`test_launcher.py` and `test_qualification.py`. The engine files are in
`SHARED_CODE`, so `--qualification` ran. Same runner as the `sandbox-ref-29`
record below.

| Mode | Result |
| --- | --- |
| `--shared` (unit discovery) | Passed: 559 tests, 78 skipped |
| `--setup` | Passed: 93 tests |
| `--setup-runtime` | Passed: 2 tests in 124 s |
| `--qualification` | Passed: 34 tests, 1 skipped (no authentication method in the profile) |
| `--wrapper` | Passed: 114 tests, 1 skipped |
| runtime (default mode) | Passed: 21 tests, including the three `SessionEngineTests` |
| `--network -k test_offline_session_engine_has_no_external_path -k test_image_recipe_check_runs_without_network` | Passed: 2 tests |

**Engines nested in a session's engine.** An engine container started inside an
engine, as the engine tests would do when run from a session, did not start:
`crun: mkdir /home/podman/.local: Permission denied`. The engine user's
subordinate ranges (1-999 and 1001-65535) also give a nested engine only 65535
IDs, one fewer than its own ranges need. The engine tests
(`SessionEngineTests`, the `session-engine` qualification case and the two
network engine cases) therefore run against a host engine; from a session they
skip when the library holds no engine image. Not changed by this tag.

## Reference tag `sandbox-ref-29`: 2026-11-24

Container tests through a private session engine instead of host Podman
delegation. The tag holds these changes, recorded in the two sections below:
- `simplify-toolchain-provisioning` (archived);
- `replace-podman-delegation-with-session-engine` (active until its native
  Linux check, task 8.2, and its archive).

Shared files changed since `sandbox-ref-28`:
- `launcher/core.sh`, `launcher/windows/bootstrap.sh`,
  `launcher/windows/core.ps1` and the new `launcher/engine/` files;
- `network/agent_profile.py`, `network/qualification_records.py` and
  `network/qualify.py`;
- `setup/common.py`, `setup/launch.py`, `setup/setup.py`,
  `setup/toolchains.py`, the new `setup/engine.py` and
  `setup/toolchain-catalog/`;
- the shared tests `fake_podman.py`, `test_alignment.py`, `test_engine.py`
  (new), `test_launcher.py`, `test_qualification.py`, `test_setup.py`,
  `test_toolchains.py`, `test_windows_bootstrap.py` and
  `tests/windows/shim_tests.ps1`.

**Runner modes on the final tree.** Every mode that `docs/propagation.md`
requires for these files ran, `--wrapper` because `network/agent_profile.py`
changed, `--qualification` because `launcher/core.sh`, `setup/engine.py` and
the engine files are in `SHARED_CODE`. The runner was the spike engine of the
session container engine change: Podman 6.2.0 (`quay.io/podman/stable`),
rootless with the `cgroupfs` manager, nested in a restricted session on the
Windows Podman machine (Podman 6.1.4, WSL kernel 6.18.58.1). Tests ran from a
native copy of the checkout, with the runtime image
`localhost/sandbox-container:setup-fc9eba86d7d7406ea869cc7f2e60fe7c` through
`SANDBOX_CONTAINER_IMAGE`.

| Mode | Result |
| --- | --- |
| `--shared` (unit discovery, with `test_agent_profile.py` and `test_alignment.py`) | Passed: 559 tests, 78 skipped |
| `--setup` | Passed: 93 tests |
| `--setup-runtime` | Passed: 2 tests in 179 s |
| `--qualification` | Passed: 34 tests, 1 skipped (no authentication method in the profile) |
| `--wrapper` | Passed: 114 tests, 1 skipped |
| runtime (default mode) | Passed: 21 tests |
| `--network-feasibility`, `--network-policy`, `--mux` | Passed: 1, 15 and 26 tests |
| `--network` | 18 tests, 1 skipped. Only the 5 budget subtests that fail under `cgroupfs` on this machine, as for `simplify-toolchain-provisioning`. Two more failed under load in the full run and passed alone |
| `--guard` | 25 tests, 1 skipped. The AF_VSOCK control failed, as on this machine. The 3 multiplex tests that request explicit `--memory` limits failed because the nested engine has no writable cgroup (session engine, design Open Questions) |
| `bash tools/shellcheck.sh .`, `bash tools/powershell.sh .`, `git diff --check`, `openspec validate --strict` | Passed: no finding, 62 shim cases |
| `tools/windows-validate.ps1 -SavedDelegation`, Windows PowerShell 5.1, offline setup of this tree | 53 passed, 0 failed, 4 skipped |

The `--network` and `--guard` failures come from the runner, not from the
change: a `cgroupfs` engine applies no cgroup limits, and these tests passed
with the `systemd` manager for `sandbox-ref-27`. A native Linux host with
`systemd` (task 8.2) has not run them on this tree.

## Session container engine (`sandbox-ref-29`): 2026-11-23 to 2026-11-24

Change: `openspec/changes/replace-podman-delegation-with-session-engine/`.
Sessions get a private nested Podman engine instead of host Podman delegation.

**Spike.** A nested engine was measured beside the restricted session
`yarilc-github-0` on the Windows Podman machine. That machine runs Podman
6.1.4, the WSL kernel `6.18.58.1-microsoft-standard-WSL2` and the `cgroupfs`
manager. The engine was `quay.io/podman/stable` (Podman 6.2.0, crun 1.31,
fuse-overlayfs 1.17), joined to the session's network namespace. Each
configuration problem found, and its fix:

| Finding | Fix (design D3/D4) |
| --- | --- |
| Zombie `fuse-overlayfs` and `conmon` children of the API service exhausted `RLIMIT_NPROC`; the proxy failed with `crun: clone: Resource temporarily unavailable` | `--init` |
| `containers.rootless.conf.d/20-image_build.conf` adds `volumes = ["/proc:/proc"]`: nested containers saw the engine's procfs (same superblock, 493 processes) | file deleted; nested PID 1 is the container's own |
| `containers.conf.d/00-vendor.conf` selects journald: `podman logs` was empty | file deleted; `k8s-file` |
| `mounts.conf` passes `/run/secrets/rhsm` through, which the guard's mount check refused | empty `mounts.conf` |
| The default seccomp profile allows `sethostname` only with `CAP_SYS_ADMIN`: private UTS failed (`crun: sethostname: Operation not permitted`) | profile derived from the default with both hostname calls allowed; nested host name is the container ID |
| `cgroups="disabled"` in the base configuration: `cannot set limits without cgroups` | the engine's own `containers.conf` |

A read-only additional image store, written by a helper container of the same
image, served images offline. Both the index and the platform digest resolved,
and an image added while the API service was running was listed and ran
without a restart. The engine refused to remove store images
(`cannot remove read-only image`). A tag copied the record into session storage
with its original names.

All suites ran from the session through the engine, with `tests/run-runtime.sh`
unchanged on a native copy of the checkout:

| Suite | Result |
| --- | --- |
| unit discovery (531 tests) | passed, except the `test_term_forwarding` race (2 of 8 isolated runs), since fixed (task 7.2) |
| runtime (19), `--setup` (92), `--setup-runtime` (2), `--wrapper` (117), `--qualification` (31), `--network-feasibility` (1), `--network-policy` (15), `--mux` (26), `tools/shellcheck.sh`, `tools/powershell.sh` (62 cases) | passed |
| `--network` (16) | 5 budget subtests failed, as on the machine itself under `cgroupfs` |
| `--guard` (25) | the AF_VSOCK control failed, as on the machine; 3 multiplex tests that request explicit `--memory` limits failed: the nested engine has no writable cgroup |

**Session topology (task 1.1).** The network runtime suite ran with every
restricted session joined to the network namespace of a separate
`--network=none` container (`--network=container:<owner>`), including the
qualification probe and the provider harness. Only the 5 cgroupfs budget
subtests failed, as in the baseline. Readiness, hardening identity, the guard,
TLS binding, proxy death, the tampered bootstrap and qualification all passed.
`/etc/resolv.conf` and the interfaces (`lo` only) were identical.

`/etc/hosts` differed in one line: a joined container gets no
`127.0.0.1 <short ID> <name>` entry, and Podman refuses `--add-host` in that
mode. A read-only `/etc/hosts` written by the launcher (localhost entries and
that line) restored resolution of the session's host name. Design D1 therefore
keeps the engine as the network namespace owner, and adds that hosts file.

**Engine capabilities (task 2.3).** The engine image ran inside the spike
engine, with the options of design D4. The spike engine's subordinate range had
to grow from 64535 to 200000 IDs, because nested containers of a nested engine
need a full 65536-ID range; on a host, the caller's own subordinate range
provides it. Each case ran one nested container from the probe root file system:

| Engine capabilities | Nested container |
| --- | --- |
| engine defaults | ran; private procfs (4 processes), own host name |
| `--cap-drop=all --cap-add=SETUID,SETGID` | ran; nested `uid_map` `0 1000 1; 1 1 999; 1000 1001 64535` |
| `--cap-drop=all` | `newuidmap: write to uid_map failed: Operation not permitted` |
| `--cap-drop=all --cap-add=SETUID` or `SETGID` alone | refused the same way |
| `--cap-drop=all --cap-add=SETUID,SETGID --security-opt=no-new-privileges` | ran with the same full map |

With no-new-privileges, the engine's API service processes had
`CapEff`, `CapAmb` and `CapBnd` equal to `0xc0` (`cap_setgid,cap_setuid`) and
`NoNewPrivs: 1`: Podman passes added capabilities to the non-root `podman` user
as ambient capabilities, so `newuidmap` and `newgidmap` need no file
capabilities. The engine therefore keeps no-new-privileges on.

**Engine user namespace (task 2.3).** With the default user namespace, the
engine's `podman` user is a subordinate ID: a nested container's root could not
write a directory owned by the caller (`touch: cannot touch '/work/...':
Permission denied`). A mapping that makes the engine's `podman` user the caller,
`--uidmap 0:100000:1 --uidmap 1:1:999 --uidmap 1000:0:1 --uidmap 1001:1001:65535`
and the same for groups, let the nested root write there, and the file belonged
to the caller (`1000:1000` in the caller's view), with no-new-privileges and with
or without file capabilities on `newuidmap`. That mapping is what
`--userns=keep-id:uid=1000,gid=1000` produces from a contiguous subordinate
range. In the spike engine, whose range was split at its own UID, keep-id split
the engine's IDs 0-999 across two parent extents, and `newuidmap` failed for
`1 1 999` only: each mapped range must lie in one parent extent.
After the spike engine was recreated with one contiguous subordinate range
(`podman:1001:300000`, uid map `[{0 1000 1} {1 1001 300000}]`), the engine image
with `--userns=keep-id:uid=1000,gid=1000`, `--cap-drop=all --cap-add=SETUID,SETGID`
and no-new-privileges ran a nested container whose root wrote into a
caller-owned `0755` directory; the file belonged to the caller (`1000:1000`).

**Rollback compatibility (task 3.7).** The previous release (`e371296`, exported
with `git archive`) read a library written by this change: an image-only
toolchain `db` whose manifest and index entry carry the new `images` field, and
an `.images` store directory. Its `--container-toolchain list` exited 0 and
listed `db 16 default=no` with the catalog recipes; its `launch-env` exited 0 and
printed only the `library` line. The index schema stayed 1, so a rollback keeps
the library readable; the previous release ignores the images.

**Image removal while in use (task 3.6).** An engine ran a nested container
(`sleep 300`) from an image of its read-only store; a store helper then removed
that image (`rmi -f`, `Deleted: bf8527eb54c3…`). The engine no longer listed it,
and the running container broke: `sh` and `/bin/busybox` were not found by a
new `exec`, and the engine could neither inspect nor remove the container
(`image not known`) until the engine itself was removed. A new container from
that image failed with a registry lookup. Deleting a store image while any
session engine runs is therefore refused (design D8); nothing relaxes that rule.

**Implementation suites (tasks 6.4, 8.4): 2026-11-24.** The implementation ran
in the spike engine, from a native copy of the checkout, with the same
`tests/run-runtime.sh` modes. It has not yet run in a session engine started by
the launcher (task 8.1).

| Suite | Result |
| --- | --- |
| unit discovery (559 tests, 78 skipped without an engine), `openspec validate --strict`, ShellCheck (13 files), PSScriptAnalyzer and shim tests (62 cases), `git diff --check` | passed |
| runtime (21, including the 3 session engine cases), `--setup` (93), `--setup-runtime` (2), `--wrapper` (114), `--qualification` (34, including `session-engine`), `--network-feasibility` (1), `--network-policy` (15), `--mux` (26) | passed |
| `--network` (18, including the offline engine and the image recipe check without network) | the 5 cgroupfs budget subtests failed, as in the baseline. Two further tests failed under load; they passed when rerun alone |
| `--guard` (25) | the AF_VSOCK control and the 3 multiplex tests with explicit `--memory` limits failed, as in the spike |

**Windows (task 8.3): 2026-11-24.** After an offline setup of this change from
Windows, `tools/windows-validate.ps1 -SavedDelegation` ran on Windows
PowerShell 5.1.26100.9711. The machine was `podman-machine-default` (WSL
3.0.5.0, kernel 6.18.58.1), with Ubuntu also running. Result: 53 passed,
0 failed, 4 skipped. The skipped cases were the unrestricted-only refusal, the
worktree scope, `-Install` and `-StopMachine`. The cases of this change:

| Case | Result |
| --- | --- |
| Delegation requested (`SANDBOX_CONTAINER_PODMAN=1`) | status 1 with the removal message and image toolchain guidance |
| Image toolchain: a digest-pinned alpine recipe added to a validation library | pulled into the image store |
| Session with library images: an offline session with that library | `CONTAINER_HOST=tcp://127.0.0.1:2375`; the image ran without a pull, and its container reached no external address |
| Image toolchain removed after the session | `Removed toolchain validate-image` |
| Saved delegation: the release's preferences rewritten as schema 2 with `podman` set | the launch stopped with the bootstrap's refusal before any Podman command |
| Setup rerun over saved delegation, from Windows | status 0; the new release saved schema 3 preferences without the setting, and a launch then succeeded |

The other cases passed as in earlier rounds; under `cgroupfs` the launches
announced the agent memory budget as not enforced.

## Toolchain provisioning (`sandbox-ref-29`): 2026-11-23

Change: `openspec/changes/simplify-toolchain-provisioning/`, on the branch of
the same name.
- `--container-toolchain add` pulls pinned images and downloads pinned
  archives without maintenance consent.
- Recipes gain schema 2 with several sources, and a catalog in
  `setup/toolchain-catalog/` adds them by name.
- An operator recipe inside a writable mount is refused.
- Windows drive paths are translated from `/proc/self/mountinfo`.
- The managed launcher keeps host commands first with a saved worktree scope.
- Setup re-verifies the toolchains after it selects a new release.

Shared files changed since `sandbox-ref-28`:
- `setup/toolchains.py`, `setup/launch.py`, `setup/setup.py`, `setup/common.py`
  and the new `setup/toolchain-catalog/`;
- `launcher/core.sh`;
- `tests/test_toolchains.py`, `tests/test_setup.py` and
  `tests/test_launcher.py`.

`setup/toolchains.py` and `launcher/core.sh` are in `SHARED_CODE`, so
`--qualification` ran too.

Runner:
- **Host:** Windows host, WSL 3.0.5.0, kernel 6.18.58.1. Podman machine
  `podman-machine-default`: Fedora Linux 44, Podman server 6.1.4, rootless,
  `cgroupfs` manager. Python 3.14.8 in the machine.
- **Images:** runtime `localhost/sandbox-container:setup-2ab24eec57c9464383114a90d9ecafc7`
  through `SANDBOX_CONTAINER_IMAGE`. Guard toolchain `dde2fe627a7b…`, tagged
  `localhost/sandbox-container-guard-toolchain:development` for the runner,
  because `tests/run-runtime.sh` forwards `SANDBOX_GUARD_TOOLCHAIN` only in
  `--guard` mode.
- **Network:** the network inspects TLS. Its CA is imported into the machine
  (`podman machine set --import-native-ca`), and setup saved host CA trust.
- **Unit tests:** they ran on a copy of the checkout on the machine's ext4
  (`~/sbx-check`, `SANDBOX_TEST_TMPDIR=~/sbx-tmp`). The checkout on `C:` is
  drvfs with mode 777, and the development session (an agent sandbox) has no
  executable native storage with protected ancestors.

| Check | Result |
| --- | --- |
| `tests/test_setup.py` and `tests/test_launcher.py` after the worktree fix | Passed: 200 tests, including `test_saved_worktree_scope_leaves_host_commands_first` |
| `tests/test_toolchains.py` (final) | Passed: 55 tests, 4 skipped. The skipped download tests need the `openssl` CLI, which the machine lacks. They passed in the development session with a local HTTPS server and a private CA; only the library ancestor check was relaxed there |
| `--shared` (unit discovery) | 531 tests, 77 skipped, 3 failures not caused by the change (see below) |
| `--setup` | Passed: 92 tests |
| `--setup-runtime` | Passed: 2 tests in 83 s |
| `--qualification` | Passed: 31 tests, 1 skipped (no authentication method in the profile) |
| `--network` | 16 tests, 1 skipped (the opt-in examples). Only the budget failures recorded for this machine under `cgroupfs` (Windows restricted networking, 2026-11-21): agent budgets (2 subtests), proxy budgets at maximum streams, proxy exhaustion (`pids` failure, `memory` error). `test_toolchain_added_during_offline_session_without_network` passed |
| `SANDBOX_TOOLCHAIN_EXAMPLES=1 bash tests/run-runtime.sh --network -k documented_toolchain` | Unavailable on this network. `java21`, `maven3.9` and `go` were added by name; the `node24` download failed with `CERTIFICATE_VERIFY_FAILED`, because the test container trusts only the image's bundle and the runner passes no host CA. An earlier run stalled 900 s in `add go` while the image was missing. The cause was not isolated: the same pull through the image's Podman 4.3.1 client against the machine's Podman 6.1.4 service took 34 s alone, and `add go` with the remote client in the machine took 40 s |
| The same steps by hand in the machine, in a scratch library | `node24` downloaded with the machine's system trust. With host CA trust and the saved bundle, `node24`, `python3.13` and `rust` were installed; `rust` has 5 sources from 4 archives, each downloaded once. An offline session started by the installed release (the previous code) on that library compiled a new crate with `cargo build --offline` for `x86_64-unknown-linux-musl` and printed `Hello, world!`. `node --version` gave the image's v22, and `env.sh` gave v24.22.3 |
| README "Managing the library" commands, as written | Passed: `add java21`, `add ~/recipes/x.json`, `list` (installed, then catalog), `remove java21`, `verify`, `verify rust`. A recipe copied into the current directory was refused |
| `tools/windows-validate.ps1`, Windows PowerShell 5.1, setup with the worktree scope | First run: 42 passed, 4 failed. "Recipe path from PowerShell" failed: `wslpath` failed for every drive path once the command ran through the entry, after `enter.sh`, while it worked from a shell in the machine. Translation now reads `mountinfo` (design D7). The three other failures were cases that assume no saved scope. After the fix, with the script skipping those three cases when setup saved the scope: 43 passed, 0 failed, 6 skipped |
| Sessions through the Windows entry, worktree scope saved | `java21` and `go` added by name to the real library; an offline session printed `openjdk version "21.0.13"` and `go version go1.27.4` |
| Sessions through the managed command in the machine shell, same setup | `--container-toolchain list` worked with the saved worktree scope; an offline session printed the same versions |
| `bash tools/shellcheck.sh .`, `bash tools/powershell.sh .`, `git diff --check` | Passed: no finding, 62 shim cases |

The three unit-discovery failures:
- **`test_repository_text_files_have_no_carriage_return`** found the PowerShell
  summary of `windows-validate.ps1` (CRLF), copied into the checkout for this
  record. It moved to `.test-state/`, and `tests/test_alignment.py` then
  passed (21 tests).
- **`test_managed_rerun_reviews_saved_defaults_without_inheriting_launch_values`**
  also fails on `main`. It finds setup's probe of the machine's real Podman
  socket in `/run/user/1000`; the change does not touch that part of setup.
- **`test_interrupted_start_group_is_terminated_and_stop_recovers_ownership`**
  races between `exists()` and `read_text()` on `/proc/<pid>/stat`. It failed
  5 of 5 times on the branch and 1 of 3 on `main`. Neither `network/` nor the
  test is changed.

Not run: `tools/windows-validate.ps1` on PowerShell 7, `-Install` and
`-StopMachine`, and a native Linux host (the Linux steps ran in the machine
shell). Not changed: the pull in `add` has no timeout, and the Windows entry
forwards no explicit HTTP proxy (README, Toolchains on Windows).

## `windows-validate.ps1` with an agent wrapper (no tag): 2026-11-22

The Claude adoption of `sandbox-ref-28` ran `tools/windows-validate.ps1
-Checkout C:\Work\claude-container` on Windows (`claude-container`,
`docs/validation.md`). Two cases failed in both editions because of the
script, not of the sandbox:

- **Redirected input** runs the entry through `cmd.exe`, not through `& $E`,
  so it lacked `--container-shell`. Its `-c` reached Claude, which answered the
  input as a prompt.
- **Offline session** assumed that an offline launch works after setup.
  Qualification reports are stored per identity, which includes the network
  mode. A setup that saved provider networking qualifies provider only, so the
  launcher asked to rerun `--container-qualify`, as it does on Linux.

The script now passes `--container-shell` in the `cmd.exe` case for an agent
profile. When setup saved provider networking, it runs an "Offline
qualification" case (`<P>_NETWORK=offline --container-qualify`) before the
offline session. `tools/` is never copied, so no tag is needed.

| Check | Result |
| --- | --- |
| Dry run with the fixture agent profile and a fake `wsl.exe` that reports provider networking | "Offline qualification" ran `--container-qualify` with `FIXTURE_AGENT_NETWORK=offline` before the offline session, which started with `--container-shell`. A fake `cmd.exe` recorded `... fixture-agent.ps1 --container-shell -c od -An -tx1 < ...` |
| `bash tools/powershell.sh .` | Passed: no finding, 62 shim cases |
| Operator rerun on Windows with `C:\Work\claude-container` (Claude saved provider networking) | 43 passed, 0 failed, 3 skipped on Windows PowerShell 5.1 and on PowerShell 7. "Offline qualification", "Offline session" and "Redirected input" passed |

## Windows guidance for agent wrappers (`sandbox-ref-28`): 2026-11-22

Change: `openspec/changes/archive/2026-11-22-fix-windows-agent-guidance/`. Planning the Claude
adoption found three gaps that only an agent wrapper shows:

- **Setup authentication steps.** Started by the Windows entry, setup now
  names the steps for PowerShell. A postponed login is `<name>.ps1` with the
  login arguments, quoted for PowerShell. The API method names
  `$env:<KEY> = '...'` before `<name>.ps1`. Linux output is unchanged.
- **`tools/windows-validate.ps1`.** For a profile whose command is not
  `bash`, the command cases run with `--container-shell`. Before, `-c` would
  have reached the agent.
- **`tools/propagate.py`.** It recognizes a runner mode tested as
  `== --mode ||`. Claude's `--guard` was missing from the dry run.

Shared files changed since `sandbox-ref-27`: `setup/setup.py` and
`tests/test_setup.py`. Neither is in `SHARED_CODE`, so `--qualification` is
not required. Same runner as the `sandbox-ref-27` record below.

| Check | Result |
| --- | --- |
| `--shared` (unit discovery) | 498 tests, 74 skipped. The 14 `AF_UNIX path too long` environment failures as before. `test_ignored_signals_force_owned_removal` (`INT`) failed again on timing, as recorded for `sandbox-ref-27`. `test_shared_components_contain_no_sibling_identifiers` found `--claudeai` in the new PowerShell quoting case; the case now uses a neutral value, and the alignment, setup and propagation suites pass (119 tests) |
| `--setup` | Passed: 88 tests, including `test_windows_entry_names_the_powershell_authentication_steps` and `test_powershell_words_are_quoted_only_when_needed`, which fail without the change |
| `--setup-runtime` | Passed: 2 tests in 155 s |
| `tests/test_propagate.py` | Passed: 10 tests, including `test_runner_modes_in_if_conditions`, which fails without the change. With Claude's runner, the checklist for `network/guard.c`, `setup/setup.py` and `network/qualification_records.py` lists `--setup`, `--setup-runtime`, `--qualification`, `--guard` and `--network`. The full dry run to `claude-container` ran in that adoption's first task, after its change directory was committed |
| `tools/windows-validate.ps1` dry run (fake `wsl.exe` that decodes the first argument) | With the fixture agent profile, all 12 launches start with `--container-shell`, and the by-hand line names `fixture-agent.ps1 --container-shell -c 'stty size'`. With the reference profile, none does. Same 13 passed, 17 failed, 9 skipped as before, the failures expected from the fake |
| `bash tools/shellcheck.sh .`, `bash tools/powershell.sh .`, `git diff --check` | Passed: no finding, 62 shim cases |

The runtime image was `localhost/sandbox-container:setup-c496ace9b5e94548b7f86f4a0bcbd8bc`,
through `SANDBOX_CONTAINER_IMAGE`, as for `sandbox-ref-27`. The reference
profile has no authentication method, so its Windows run cannot show the new
steps. The Claude adoption checks them on Windows.

## Reference tag `sandbox-ref-27`: 2026-11-22

Windows support on a Podman machine (WSL provider). The tag holds these
changes, recorded in the sections below:
- `support-windows-podman-machine`;
- `add-windows-installer`;
- `clean-up-setup-output-and-tags`;
- `support-machine-restricted-networking`;
- `validate-windows-remaining-cases`;
- `close-windows-pre-tag-gaps`.

Shared files changed since `sandbox-ref-26`:
- `launcher/core.sh` and the new `launcher/windows/` files;
- `network/guard.c` and `network/README.md`;
- `setup/common.py`, `setup/launch.py` and `setup/setup.py`;
- the shared tests `test_alignment.py`, `test_guard.py`, `test_launcher.py`,
  `test_setup.py`, `test_windows_bootstrap.py` and `test_windows_enter.py`,
  and `tests/windows/shim_tests.ps1`.

**Runner modes on the final tree.** Every mode that `docs/propagation.md`
requires for these files ran on 2026-11-21 and 2026-11-22. `--qualification`
is required because `launcher/core.sh` is in `SHARED_CODE`. The runner was
WSL2 x86_64 `6.18.58.1-microsoft-standard-WSL2`, with Podman client 4.3.1,
server 4.9.3, the `systemd` cgroup manager and controllers `[cpu memory pids]`.
The runtime image was `localhost/sandbox-container:setup-c496ace9b5e94548b7f86f4a0bcbd8bc`,
passed as `SANDBOX_CONTAINER_IMAGE`: its `build-inputs-hash` `b50c3422...`
matches the current inputs, and the engine had no `latest` tag left.

| Mode | Result |
| --- | --- |
| `--shared` (unit discovery, with `test_agent_profile.py` and `test_alignment.py`) | 495 tests, 74 skipped; only the 14 `AF_UNIX path too long` environment failures (13 in `test_session.py`, 1 in `test_launcher.py`) |
| `--setup` | Passed: 86 tests |
| `--setup-runtime` | Passed: 2 tests in 151 s |
| `--qualification` | Passed: 31 tests in 164 s, 1 skipped (no authentication method in the checkout profile) |
| `--guard` | Passed: 25 tests in 123 s, 1 skipped (`--guard-idle`) |
| `--network` | Passed: 16 tests in 312 s, 1 skipped (toolchain examples) |
| `bash tools/shellcheck.sh .`, `bash tools/powershell.sh .`, `git diff --check` | Passed: no finding, 62 shim cases |

**On Windows** (Podman machine `podman-machine-default`, WSL 3.0.5.0, kernel
6.18.58.1-1, Landlock ABI 7), `tools/windows-validate.ps1` passed in Windows
PowerShell 5.1 and PowerShell 7, including `-Install` and `-StopMachine`. It
passed in offline and unrestricted modes, with the `default` and `local`
endpoints. The sections below record each run and the restricted runner modes
in the machine.

## Windows pre-tag gaps (`sandbox-ref-27`): 2026-11-21

Change: `openspec/changes/archive/2026-11-21-close-windows-pre-tag-gaps/`.

**Antivirus (operator report, 2026-11-21).** The problem appears only with
Bitdefender (Advanced Threat Control, `Atc4.Detection`). It affects only the
validation scripts (`tools/windows-validate.ps1` and the throwaway operator
scripts) and the extraction of validation bundles with `tar`. Setup and the
installer do not trigger it. On another Windows system with other antivirus
products the operator saw no problem. It is documented in the README's
Windows limits and in the header of `tools/windows-validate.ps1`; nothing in
the code works around it.

**Checks on this runner (task 3.1), 2026-11-21.** Same runner as below:

| Check | Result |
| --- | --- |
| `git diff --check`, `bash tools/shellcheck.sh .` | Passed |
| `bash tools/powershell.sh .` | Passed: no finding, 62 shim cases, including the new credential-variable case (forwarded when set, not when unset or empty, none for a profile without methods, named in the help) |
| `--shared` (unit discovery), with `tests/test_alignment.py` | 495 tests, 74 skipped; only the 14 `AF_UNIX path too long` environment failures (13 in `test_session.py`, 1 in `test_launcher.py`) |

**Operator run on Windows (task 4.2), 2026-11-21.** Snapshot of the branch
tree with this change. Windows WSL 3.0.5.0, kernel 6.18.58.1-1, Windows
PowerShell 5.1.26100.9711; the machine `podman-machine-default` with Ubuntu
running. The steps of design D2:

| Step | Result |
| --- | --- |
| 1. Setup from Windows, unrestricted, endpoint answered `local`; then `windows-validate.ps1` | 41 passed, 0 failed, 3 skipped. "One engine for sessions and the machine" passed: the service ran a command in the session's container and removed it. The unprepared restricted mode named `sandbox-container.ps1 --container-setup from Windows` |
| 2. Setup in a shell opened with `wsl -d podman-machine-default`; then `windows-validate.ps1` | The shell entered the machine's systemd namespaces (the machine's notice "You will be automatically entered into a nested process namespace", `/proc/1/comm` `systemd`, `XDG_RUNTIME_DIR=/run/user/1000`). Run from the home directory, setup stopped with `Managed installation/command overlaps a writable workspace or state mount`, because the home contains `~/.local/lib/sandbox-container`; Linux behaves the same. Run again from `/mnt/c/Work/sandbox-container`, with the proposed answers (unrestricted, endpoint `local`, host CA trust with `/etc/ssl/certs/ca-certificates.crt`), it ended with `Sandbox: ready`. The validation then gave 41 passed, 0 failed, 3 skipped, with "One engine" passing |
| 3. Setup from Windows, offline | The endpoint question proposed `[default]` over the saved `local`. `sandbox-container.ps1 -c 'echo ok'` from a project folder printed `ok`, with `network mode=offline`, `status=locally-qualified`, Landlock ABI 7 and `sandbox-egress-guard: enforced revision=abi3-seccomp-mux-v1 abi=7` |

Every step passed, so nothing changes (design D2). The `local` endpoint works
from Windows, and a shell of the machine runs setup inside its systemd
namespaces. The "One engine" failure of the earlier run stays tied to the
release that run started from, whose settings are not known.


## Windows remaining cases (`sandbox-ref-27`): 2026-11-21

Change: `openspec/changes/archive/2026-11-21-validate-windows-remaining-cases/`. From the Windows
entry, the launcher's "setup required" refusals now name
`<name>.ps1 --container-setup from Windows`.

**Host CA trust with the Podman machine (operator report, 2026-11-21).** On a
network with TLS inspection, the operator verified setup with host CA trust on
`podman-machine-default`, keeping the default bundle that setup proposed. The
machine trusts the Windows CAs only after `podman machine set
--import-native-ca`, which fails while the machine runs; without it, the
sandbox's configuration does not get the interception CA. `README.md` and
`docs/setup.md` now give the steps (task 1.4).

**Checks on this runner (task 2.1), 2026-11-21.** Same runner as the guard
init checks below:

| Check | Result |
| --- | --- |
| `git diff --check`, `bash tools/shellcheck.sh .` | Passed |
| `bash tools/powershell.sh .` | Passed: no finding, 61 shim cases |
| `tools/windows-validate.ps1` dry run with a fake `wsl.exe` (PowerShell 7) | Completed; the unprepared restricted-mode case now expects the Windows step |
| `--shared` (unit discovery) | 495 tests, 74 skipped. The 14 `AF_UNIX path too long` environment failures as before (13 in `test_session.py`, 1 in `test_launcher.py`). `test_fixture_identifiers_stay_in_the_fixtures` found the fixture name in the new provider case, which now reads it from the profile; the alignment suite and the case pass. `test_ignored_signals_force_owned_removal` (`INT`) ended in 2.9 s instead of more than 3.5 s; on the branch head it failed in 2 of 4 runs, so it is a timing flake of this runner, not a new failure |
| New cases | `test_setup_guidance_from_the_windows_entry_names_the_windows_step` and `test_provider_setup_guidance_from_the_windows_entry` pass, with the 5 existing setup-guidance cases |

**Operator run on Windows (task 3.2), 2026-11-21.** Snapshot of the branch
tree with this change. Windows WSL 3.0.5.0, kernel 6.18.58.1-1 (WSL and the
kernel were updated since the previous runs); the Podman Desktop machine
`podman-machine-default`, user `user`, with Ubuntu running. The summary files
were copied after each run.

| Run | Release in the machine | Summary |
| --- | --- | --- |
| `windows-validate.ps1 -Install -StopMachine`, Windows PowerShell 5.1.26100.9711 | The release of a setup run earlier from a Linux shell in the machine, saved with unrestricted networking (its endpoint is not known); the installer's setup replaced it with offline networking | 51 passed, 2 failed, 1 skipped |
| `windows-validate.ps1 -Install -StopMachine`, PowerShell 7.7.0 | This change, offline | 54 passed, 0 failed, 1 skipped |
| Setup with unrestricted networking and the `default` endpoint, then `windows-validate.ps1`, 5.1 | This change, unrestricted | 41 passed, 0 failed, 3 skipped |
| Setup with offline networking, then `windows-validate.ps1` as a control run, 5.1 | This change, offline | 42 passed, 0 failed, 3 skipped |

- Installer, both editions: install from the checkout and setup from the
  installed copy through the namespace helper, the user `PATH` in the registry
  and in a new window, the refusal of an install from the installed copy, and
  the uninstall of the `PATH` entry and of the folder passed.
- Stopped machine, both editions: the launch refusal, the help, the machine
  staying stopped, the launch and setup refusals of a distribution that
  `wsl.exe` alone started, and the restart with `podman machine start` passed.
- Unprepared restricted mode, with this change's release: `setup required:
  offline sessions need a protected installation; run sandbox-container.ps1
  --container-setup from Windows, or set SANDBOX_CONTAINER_NETWORK=unrestricted
  for a direct session`.
- The two failures of the first 5.1 run came from the earlier release, because
  the matrix runs before the installer's setup:
  - the unprepared restricted mode printed the Linux step of the earlier
    launcher (`run bash /home/user/.local/lib/sandbox-container/releases/<id>/sandbox-container.sh
    --container-setup and use the managed launcher`);
  - "One engine for sessions and the machine": the service listed the
    session's container, but `exec` failed with `crun: container ... does
    not exist: open /run/user/1000/crun/<id>/status`, and the session did not
    end within 60 s. The helper was the same in both releases. That release
    came from a setup in a Linux shell of the machine, whose way into the
    machine and endpoint are not known. With this change's release the case
    passed in offline mode on both editions and in unrestricted mode on 5.1.
- The final offline setup proposed the `default` endpoint, which the
  unrestricted setup had saved. The replacement of a saved `local` endpoint
  did not run on Windows; `test_restricted_mode_proposes_a_service_endpoint_over_a_saved_local_engine`
  covers it.
- After the final offline setup, `sandbox-container.ps1 -c 'echo ok'` from a
  project folder printed `ok`.

## Windows restricted networking (`sandbox-ref-27`): 2026-11-21

Change: `openspec/changes/archive/2026-11-21-support-machine-restricted-networking/`. The operator
ran four rounds of throwaway spike scripts, not committed, on 2026-11-21:

- Windows with WSL kernel `6.6.87.2-microsoft-standard-WSL2`;
- the Podman Desktop machine `podman-machine-default`: Podman 6.1.4, Fedora
  Linux 44, user `user` (uid 1000), the `cgroupfs` manager;
- `podman machine inspect`: `Rootful: false`, `UserModeNetworking: false`.

The scripts ran from a `C:\Work` folder, and the suites ran from a snapshot
of the branch tree copied to the distribution's ext4 file system.

**Machine structure (rounds 2 and 3).**

- PID 1 of a `wsl.exe --exec` session is WSL's `/init`. Podman started
  `unshare --kill-child --fork --pid --mount --mount-proc --propagation shared
  /lib/systemd/systemd`, so systemd is PID 1 of child PID and mount
  namespaces (`NSpid: 21 1`).
- The user's `systemd --user`, `dbus-broker`, `podman.socket` and the
  service's `catatonit` run there.
- `/etc/profile.d/enterns.sh` and `/usr/local/bin/enterns` take login shells
  in with `sudo nsenter -m -p -t <systemd>` and `sudo -u $USER`. `user` has
  passwordless `sudo` (`(ALL) NOPASSWD: ALL`).
- `/usr/share/containers/containers.conf.d/999-podman-machine-wsl-cgroupfs.conf`
  sets `cgroup_manager="cgroupfs"`.

**Inventory from a `wsl.exe --exec` session (rounds 1 and 2).** Round 1 mixed
Podman's warnings into the values it parsed, and its restart check compared
the kernel boot id, which WSL distributions share. Round 2 is the reference.

| Check | Result |
| --- | --- |
| A1 `/run/user/1000` | `drwx------ user:user`; `bus` socket present; linger `yes` |
| A1 `systemctl --user show-environment` | Failed: `Transport endpoint is not connected` |
| A1 `/run/user/1000/podman/podman.sock` | Socket, `srw-rw---- user:user`; API answers: `true linux true`, server 6.1.4, Netavark, `cgroupfs v2 [cpu io memory pids]`, crun |
| A1 setup probe (`launch_service`) with `XDG_RUNTIME_DIR=/run/user/1000` | `True`: the default endpoint answers; user manager `False` |
| A1 setup probe with `XDG_RUNTIME_DIR=/mnt/wslg/runtime-dir` | `False`: no socket there, no user manager |
| A1 after `wsl --terminate` and `podman machine start` | Socket and API present again; the init's start time changed |
| A2 binds through the service | Passed for `/mnt/c/Work/...`, `/home/user` and `/run/user/1000`: the container read the host's file and the host read the container's |
| A2 container started by the service, used by the session's podman | Inspect and removal worked. Exec failed (`crun: the container ... is not running`), after `Failed to join existing conmon namespace, creating a new rootless podman user namespace` |
| A2 `pause.pid` | Each side replaced the other's on every command: `pause.pid file refers to PID 272 which is not a pause process`. The service's `catatonit` runs in another PID, mount and user namespace |
| A3 `platform_check` | Eligible: `{"arch": "x86_64", "backend": "netavark", "kernel": "6.6.87.2-microsoft-standard-WSL2", "seccomp": true, "selinux": false, "apparmor": false, "server": "6.1.4"}` |
| A3 Landlock | ABI 3 (`landlock_create_ruleset` version query) |
| A6 | Service rootless; no `/run/podman/podman.sock` |

**Way into systemd's namespaces (round 3).** A prototype helper ran a command
as the user in systemd's PID and mount namespaces, in two variants:

- `nsenter`: `sudo -n nsenter --target <pid> --mount --pid --wd=<cwd>
  --setuid 1000 --setgid 1000`;
- `sudo`: the same `nsenter`, then `sudo -n -u user`, as `enterns`.

The environment went through a mode-0600 file under `/run/user/1000`, which
the inner part read and removed.

| Check | `nsenter` | `sudo` |
| --- | --- | --- |
| PID 1 inside; identity | `systemd`; uid and gid 1000, groups `user` only | `systemd`; uid and gid 1000, groups `user wheel` |
| `HOME`, `USER`, `LOGNAME`, `PATH`, `TERM`, `LANG`; directory | Kept | Kept |
| A 40000-character `WSLENV` variable with quotes, `\`, `è` and `€` | Same bytes | Same bytes |
| `XDG_RUNTIME_DIR` | `/run/user/1000` | `/run/user/1000` |
| Exit status 37, piped stdin, separate stderr | Passed | Passed |
| Terminal | A new pseudo-terminal (`use_pty`) | A new pseudo-terminal |
| Time per command | 223 ms | 327 ms |
| One rootless user namespace: `pause.pid` stable (`catatonit`), no warning | Passed | Passed |
| `systemctl --user show-environment` | Works | Works |
| Session's podman runs a command in, and removes, the service's container | Passed | Passed |
| Environment files left | None | None |
| Ctrl+C during `sandbox-container -c 'sleep 60'` (installed, unrestricted) | Status 2; container `test-prk-0` left in `Created` | Status 130; nothing left |
| Window closed during the same session | A `conmon` process left, without a container | Nothing left |

Inside the namespaces through the `nsenter` way, the round 2 inventory passed
completely, before and after a restart:

- user manager `running`;
- setup probe `True` with the user manager `True`;
- one `pause.pid`;
- the session's podman ran a command in the service's container and removed
  it.

The `sudo` way became the design (D2).

**Runner modes inside the namespaces (rounds 3 and 4).** These used the
`sudo` way in round 4, the toolchain built in the machine (`7ea67bad7f58`),
the runtime image `a5048f924d32` and the pinned Python base of the proxy
image, which round 3 lacked.

| Mode | Result |
| --- | --- |
| `--setup-runtime` | Passed: 2 tests in 78 s (fresh offline setup, unrestricted setup and shell) |
| `--qualification` | Passed: 31 tests in 65 s, 1 skipped (no authentication method in the profile) |
| `--guard` | 20 tests in 126 s, 1 skipped (`--guard-idle`). 1 failure, `test_existing_late_sockets_and_aliases_across_bind_roots`, in its unguarded control: `socket(AF_VSOCK)` gives `Operation not permitted` |
| `--network` | 16 tests in 216 s, 1 skipped (toolchain examples). Offline and provider sessions, TLS binding, readiness, tampered bootstrap, proxy death, the Windows workspace and toolchain cases passed. The failures are listed below |

The `--network` failures:

- `test_agent_budgets_are_effective_and_lifetime_is_enforced`, both subtests:
  - the launch notices stated that the memory and CPU budgets are not
    enforced under `cgroupfs`, and the process budget uses the process
    rlimit;
  - the test then read `memory.max`, which is `max` there.
- `test_proxy_budgets_at_maximum_streams_and_slow_inspection` read
  `memory.max` too.
- `test_proxy_resource_exhaustion_is_bounded_and_fails_closed`:
  - the `pids` case reached the rlimit (`pids-budget-enforced`), then read
    `pids.events`, which counts 0 without the controller;
  - the `memory` case grew until the 15 s timeout, because the memory budget
    is not enforced.

The AF_VSOCK control (round 4) points at the machine's seccomp profile, not at
the kernel:

| Probe | Result |
| --- | --- |
| Rootless container, default profile | `PermissionError: [Errno 1] Operation not permitted` |
| The same, `--security-opt seccomp=unconfined` | Created |
| The distribution itself | Created |
| `/usr/share/containers/seccomp.json` | One rule on socket family 40 |

These failures are the engine limits recorded since `sandbox-ref-26` and in
the phase 1 section below. The tests assume delegated cgroup controllers and an
unguarded AF_VSOCK. The launcher's notices and qualification identity state
the `cgroupfs` mechanisms; nothing was weakened, and the tests are unchanged.

**Integration checks (task 5.3).** On the runner of the sections below
(Podman client 4.3.1, server 4.9.3, `systemd` manager), on top of commit
`fa520b7`, with the runtime image `localhost/sandbox-container:setup-c496ace9…`:

| Check | Result |
| --- | --- |
| `git diff --check`, `bash tools/shellcheck.sh .` | Passed |
| ShellCheck 0.11.0 on the new `launcher/windows/enter.sh` (not tracked yet) and `launcher/windows/bootstrap.sh` | Passed |
| `bash tools/powershell.sh .` | Passed: no finding, 61 shim cases |
| `--shared` (unit discovery) | 487 tests, 69 skipped; only the 14 `AF_UNIX path too long` environment failures (13 in `test_session.py`, 1 in `test_launcher.py`) |
| `--setup` | Passed: 85 tests |
| `--setup-runtime` | Passed: 2 tests in 140 s |

The unit discovery includes `tests/test_windows_enter.py` (9 tests) and
`tests/test_windows_bootstrap.py` (9 tests). A dry run of
`tools/windows-validate.ps1` in the PowerShell 7 image, against a fake
`wsl.exe` that answers every probe with success and prints nothing, completed
and wrote its summary.

**Operator run with the namespace helper (task 7.1, first round).** Windows
PowerShell 5.1.26100.9818 and PowerShell 7.7.0, WSL 2.5.10.0, the machine
started by Podman, no other distribution running.

- An offline setup from Windows ended with `Sandbox qualification:
  locally-qualified` and `Sandbox: ready`. Setup proposed the saved endpoint
  `local` after the choice of offline networking and refused it once; task 6.2
  changes that default.
- `tools/windows-validate.ps1` passed in both editions: 41 passed, 0 failed,
  4 skipped (no other distribution, the unrestricted-only refusal case,
  `-Install`, `-StopMachine`). The new cases passed: an offline session without
  network access (`blocked`), qualification (`locally-qualified`), the
  delegation refusal, and the machine's service running a command in, then
  removing, a session's container.
- By hand, in both editions: `-c 'stty size'` printed `28 110`, as
  `$Host.UI.RawUI.WindowSize`; in an interactive offline shell
  `curl https://example.com` failed to resolve; closing the window left no
  container (`podman ps -a` on Windows). Ctrl+C during `-c 'sleep 60'` did not
  end the command: it ended after 60 s with status 0. The bundle needed the
  antivirus disabled for the validation script.

The runner modes then ran in the machine through the snapshot's own
`launcher/windows/enter.sh`, with the previous guard. The results matched the
spike's round 4:

- `--setup-runtime` passed (2 tests in 74 s), and so did `--qualification`
  (31 tests in 66 s, 1 skipped);
- `--guard` had only the AF_VSOCK control failure, with the same probe
  results;
- `--network` had only the `cgroupfs` budget failures listed in the section
  above.

The interrupt was not lost on the way: on this runner, with plain Podman,
`bash -c 'echo started; sleep 20'` without `--init` ignored Ctrl+C on a
terminal (status 0 after 20 s), and with `--init` ended in 0.3 s with status
130. Restricted containers had no init in front of the application, which ran
as PID 1; task 6.1 makes the confined guard that init.

**Guard init and setup endpoint (task 6.4).** Same runner and image, with the
guard of task 6.1 and the setup change of task 6.2:

| Check | Result |
| --- | --- |
| `git diff --check`, `bash tools/shellcheck.sh .`, ShellCheck on `launcher/windows/enter.sh` | Passed |
| `bash tools/powershell.sh .` | Passed: no finding, 61 shim cases |
| `--shared` (unit discovery) | 493 tests, 74 skipped; only the 14 `AF_UNIX path too long` environment failures |
| `--setup` | Passed: 86 tests, including `test_restricted_mode_proposes_a_service_endpoint_over_a_saved_local_engine`, which fails at once without the change |
| `--setup-runtime` | Passed: 2 tests in 146 s |
| `--guard` | Passed: 25 tests in 116 s, 1 skipped (`--guard-idle`) |
| `--qualification` | Passed: 31 tests in 114 s, 1 skipped (no authentication method in the profile) |
| `--network` | Passed: 16 tests in 300 s, 1 skipped (toolchain examples) |

The new guard cases, through the production guard in a rootless container:

- Ctrl+C on a terminal ends `sh -c 'echo ready; exec sleep 30'` with status
  130 within 10 s;
- an application with a SIGINT handler counts exactly one interrupt;
- `podman kill --signal TERM` ends `sleep` with status 143 within 10 s;
- `sh -c 'sleep 30 & exit 37'` returns 37 without waiting for `sleep`;
- the waiting guard (PID 1) holds only fd 2 and has the application's
  `NoNewPrivs` and seccomp filter count;
- in provider mode it holds no FD 3.

Compiled from the previous `guard.c`, the interrupt case failed (`0 != 130`),
the TERM case timed out, and the waiting-guard case found fds 0 to 3. The
interrupt-count and background cases also pass with the previous guard; they
guard against double delivery and waiting.

**Operator run with the final code (task 7.1).** Same Windows host, the
machine started by Podman, Ubuntu running:

- Setup from Windows proposed `offline` and the endpoint `default` from the
  saved preferences. It recompiled the guard with the toolchain
  `7ea67bad7f58`, and ended with `Sandbox qualification: locally-qualified`
  and `Sandbox: ready`.
- `tools/windows-validate.ps1` passed in both editions: 42 passed, 0 failed,
  3 skipped (the unrestricted-only refusal case, `-Install`, `-StopMachine`).
  This includes another distribution being active, the offline session
  without network access, qualification, and the one-engine check.
- By hand, in both editions, the operator reported every step as passed:
  - Ctrl+C during `-c 'sleep 60'` ended at once with status 130;
  - in an interactive offline shell, `sleep 60` with Ctrl+C returned at once to
    the prompt, and `curl https://example.com` failed;
  - `-c 'stty size'` matched the window;
  - closing the window left no container (`podman ps -a` on Windows).
- The runner modes ran in the machine through the snapshot's
  `launcher/windows/enter.sh`, with the new guard:

  | Mode | Result |
  | --- | --- |
  | `--setup-runtime` | Passed: 2 tests in 89 s |
  | `--qualification` | Passed: 31 tests in 64 s, 1 skipped |
  | `--guard` | 25 tests in 127 s, 1 skipped. The 5 new init cases and the provider descriptor case passed. The only failure is the AF_VSOCK control, with the same probe results as before |
  | `--network` | 16 tests in 237 s, 1 skipped. The only failures are the `cgroupfs` budget cases of the spike: `memory.max` and `pids.events` reads, and the unbounded memory case |

## Setup output and candidate tags (`sandbox-ref-27`): 2026-11-21

Change: `openspec/changes/archive/2026-11-21-clean-up-setup-output-and-tags/`.

**Integration checks (task 4.2).** Same runner and images as the sections
below, on top of commit `1b2d932`:

| Check | Result |
| --- | --- |
| `git diff --check`, `bash tools/shellcheck.sh .` | Passed |
| `bash tools/powershell.sh .` | Passed: no finding, 59 shim cases |
| `--shared` (unit discovery) | 477 tests, 69 skipped; only the 14 `AF_UNIX path too long` environment failures |
| `--setup` | Passed: 85 tests |
| `--setup-runtime` | Passed: 2 tests in 149 s |

**Windows (task 4.1, round 10).** Windows PowerShell 5.1, the machine started
by Podman:

- `.\sandbox-container.ps1 --container-setup` and the setup that
  `--container-install` runs from the installed copy printed no
  `export PATH=` line, no shell startup file and no managed-command line. Both
  printed `Start sessions with the Windows entry from a project directory on a
  Windows drive.`, followed by the entry's own next step. The only
  distribution path left is the default value of the "Managed launch command
  path" question.
- `sandbox-container --container-uninstall` behaved as before.
- A setup interrupted with Ctrl+C during the smoke check reported `Removed the
  tag of the abandoned candidate: localhost/sandbox-container:setup-e7c7e224...`.
  The 18 local `sandbox-container` tags listed before the run were listed
  unchanged after it, and the candidate tag was gone.

## Windows installer (`sandbox-ref-27`): 2026-11-21

Change: `openspec/changes/archive/2026-11-21-add-windows-installer/`.

**Integration checks (task 7.1).** On the runner of task 9.2 in the section below
(Podman client 4.3.1, server 4.9.3, `systemd` manager), on top of commit
`bbbddbb`, with the same runtime image:

| Check | Result |
| --- | --- |
| `git diff --check` | Passed |
| `bash tools/shellcheck.sh .` | Passed |
| `bash tools/powershell.sh .` | Passed: no finding, 54 shim cases (17 for the installer and the user `PATH`) |
| `--shared` (unit discovery) | 473 tests, 69 skipped; only the 14 `AF_UNIX path too long` environment failures, as before this change |
| `--setup` | Passed: 81 tests, including `--manifest` |
| `--setup-runtime` | Passed: 2 tests in 116 s |
| `--qualification` | Passed: 31 tests in 98 s, 1 skipped |

**Windows, round 8 (task 6.2, in progress).** `tools/windows-validate.ps1
-Install` on Windows PowerShell 5.1.26100.9818 and PowerShell 7.7.0, with the
antivirus disabled after it had quarantined, during extraction with `tar`,
`sandbox-container.sh` (as in round 4) and the test helper
`mark-downloaded.ps1`, which writes `Zone.Identifier`: 46 passed, 0 failed,
1 skipped in each edition. The install from the checkout completed. The user
`PATH` kept its existing `String` kind with the other entries unchanged. A
child that read the new `PATH` from the registry ran `sandbox-container`. The
installed copy refused to install itself, and the uninstall restored the
`PATH` exactly.

The uninstall then left the folder, because it still held files that the
installer had not created. Setup runs `python3 -I setup/setup.py` from the
installed copy, and Python caches bytecode in `__pycache__` there. The script
had counted that refusal as a folder in use. The uninstall now also removes
`__pycache__` folders that hold only `.pyc` files, and the script reports a
remaining foreign file as a failure.

With that fix, the operator reran `tools/windows-validate.ps1 -Install` in
both editions: 47 passed, 0 failed, 1 skipped (stopped machine) in each. The new
check "Machine running" passed. The uninstall removed the install folder
(status 0) and restored the user `PATH` exactly.

By hand, in Windows PowerShell 5.1:

- `.\sandbox-container.ps1 --container-install` copied 45 files, announced the
  `PATH` change, ran setup from the installed copy (`Sandbox: ready`) and
  printed the next step.
- From `C:\Work\test-project`, `sandbox-container --container-uninstall`
  removed the `PATH` entry and the folder, and named the machine installation
  that stays.
- Every file of a copy was marked with the Mark of the Web (`ZoneId=3`, 450
  files). `powershell -ExecutionPolicy Bypass -File .\sandbox-container.ps1
  --container-install` installed it. Afterwards `sandbox-container -c 'printf
  ok'` printed `ok` from `C:\Work\test-project` without a policy override, so
  the installed files carry no mark. The uninstall then removed it again.

The antivirus was active during these installs and launches and did not
intervene. New Windows Terminal tabs found the command without a Terminal
restart; the tab that had run the install did not find it at first. The
installer's message and the README now say to open a new window or tab. With
this PC's execution policy, the operator saw no block when starting the marked
copy without `-ExecutionPolicy Bypass`; the effective policy was not
recorded, so the `RemoteSigned` refusal is not reproduced here.

**After the second code review (task 8.4, round 9).** With the antivirus
active during the installs, `tools/windows-validate.ps1 -Install` gave
46 passed, 1 failed, 1 skipped on Windows PowerShell 5.1.26100.9818, then
47 passed, 0 failed, 1 skipped on PowerShell 7.7.0. The failure: the user
`PATH` ended with `;`, so the install appended the folder after it, and the
uninstall removed the entry but not the restored trailing `;`. The other
entries were unchanged. The 7.7 run, made afterwards on a `PATH` without the
trailing `;`, restored it exactly. The install now keeps a trailing `;`
trailing, and a shim case checks that removing the entry restores every tested
value byte for byte. The string rule does not depend on Windows.

Setup run from the installed copy still prints its Linux guidance
(`export PATH=...`, `~/.bashrc`) before the entry's own next step, and every
setup adds a `setup-*` tag to the runtime image (twelve in this round, all on
the same image). Both are left for a later change.

## Windows Podman machine support (`sandbox-ref-27`): 2026-11-20

Change: `openspec/changes/archive/2026-11-20-support-windows-podman-machine/`. Operator runs on
2026-11-19: Windows 10.0.26300.9974, WSL 2.5.10.0 (kernel 6.6.87.2-1,
WSLg 1.0.66), the Podman Desktop machine `podman-machine-default` (Podman
6.1.4, `cgroupfs`, user `user`), with an Ubuntu distribution running. The spike
and repro scripts were throwaway operator scripts built from the branch working
tree; they are not committed.

**PowerShell and `wsl.exe` spike (task 1.2).** Windows PowerShell
5.1.26100.9818 (Desktop) and PowerShell 7.7.0 (Core).

| Check | Windows PowerShell 5.1 | PowerShell 7.7 |
| --- | --- | --- |
| `wsl.exe -l -q` | UTF-16 with NUL characters | the same |
| `wsl.exe -l -q` with `WSL_UTF8=1` | no NUL; distribution found | the same |
| `--cd ~ --exec /bin/bash <home-relative path>` | starts in `/home/user` | fails with 127: PowerShell replaces `~`, also in a splatted array |
| `--exec /bin/sh -c 'cd && exec /bin/bash <home-relative path>'` | starts in `/home/user` | the same |
| `--cd` with a drive path containing spaces | starts in the matching `/mnt/c/...` directory | the same |
| Script `$args` binding | `''`, `"`, `a "b" c\`, `\`, `è` and an emoji kept; bare `--` consumed; `-x:y` split into `-x:` and `y`; `a,b` an `Object[]`; `5` an `Int32` | the same |
| `$MyInvocation.ExpectingInput` | `True` with pipeline input, `False` otherwise | the same |
| Arguments as base64 of NUL-terminated UTF-8 in one variable through `WSLENV` (`/u`) | 9 arguments, bytes unchanged | the same |
| Variable size through `WSLENV` | 30000 and 32766 characters delivered | the same |
| .NET `SetEnvironmentVariable` with 32767 and 32768 characters | both refused | both accepted |
| `wslpath -a -u` in the distribution | `C:\` gives `/mnt/c/`; `Z:\...`, `\\server\share\x` and `\\wsl$\Ubuntu\home` fail with 1; `\\wsl.localhost\podman-machine-default\home` gives `/home` | the same |
| Redirected native stderr under `$ErrorActionPreference = 'Stop'` | terminating `NativeCommandError` | no error |
| `exit 7` in the distribution | `$LASTEXITCODE` 7 | the same |
| Missing user; missing distribution | -1 with `Wsl/WSL_E_USER_NOT_FOUND`; -1 with `Wsl/Service/WSL_E_DISTRO_NOT_FOUND` | the same |
| Missing script | 127 | the same |
| Terminal | no TTY with captured stdout; TTY with inherited handles, `TERM=xterm-256color` | the same |
| Stdin redirected by `cmd /c "... < file"` | bytes unchanged, NUL and CR included | the same |
| Stdin piped by PowerShell (`a`, LF, `è`) | `EF BB BF 61 0A 3F 0D 0A`: byte order mark, `?`, CRLF | `61 0A C3 A8 0D 0A`: CRLF appended |
| Ctrl+C | one SIGINT; `wsl.exe` returns 130; the script continues and `finally` runs | the same |
| Absent variable restored by passing `$null` to `SetEnvironmentVariable` | removed | left defined and empty |
| Window closed | `finally` does not run; the Linux process receives one SIGHUP and keeps running for the 12 s it was given | the same |

**`podman rm` timeout (task 1.3).** Ten unrestricted sessions
(`-c 'sleep 300'`) ran in the machine distribution from a checkout copy on
ext4. Each was interrupted with SIGINT to its process group once its container
ran, under shell job control so that the wrapper's INT trap ran as with Ctrl+C.
Every session ended with status 130 about 2 s after the signal. One interval
was negative because the distribution's clock was adjusted. No container
remained and no log mentioned a timeout, so the timeout does not reproduce and
no follow-up task was added. Each session announced that the memory and CPU
budgets are not enforced under `cgroupfs` and that the process budget uses the
process rlimit (512). An earlier attempt without job control left SIGINT
ignored in the wrapper (status 1); it is not counted.

**Consequences (task 1.4).** The specs and design were updated: the bootstrap
starts through `sh -c 'cd && exec ...'` instead of `--cd ~`; the encoded
arguments are limited to 32766 characters; empty variables count as unset on
both versions; an absent variable is restored with `Remove-Item`; the probes
capture stderr outside `Stop`; closing the window ends the session with the
bounded shutdown; and pipeline input is refused on both versions.

**Setup on the machine (task 8.2, first attempts).** Two failures came before
a completed setup:

- The distribution had been started by `wsl.exe` while Podman Desktop showed
  the machine as stopped. `/run/user/1000` was missing, and every `podman` call
  as `user` failed with status 125 (`creating events dirs: mkdir
  /run/user/1000: permission denied`). The database keeps the run root
  `/run/user/1000/containers`. After `wsl --terminate` and `podman machine
  start`, `podman info` answered `true linux false` in about 2 s.
- The engine checks then passed and the runtime image was built, but the smoke
  check failed with status 125. It ran Podman with an empty `CONTAINER_HOST`,
  which Podman 6.1.4 treats as a remote context. Task 4.5 leaves the variable
  unset for the local endpoint.

With task 4.5, setup completed in rounds 4 and 5 (`Sandbox: ready`, the smoke
check passed, unrestricted, local endpoint), and the entry then printed
`start sessions with .\sandbox-container.ps1 from a project directory`.

**Antivirus.** While the round 4 snapshot was extracted with `tar` on Windows,
the antivirus on the operator's PC quarantined
`tests/fixtures/shell-agent/launcher.sh` as `Atc4.Detection`, a name used by
Bitdefender's Advanced Threat Control. The file holds only variable
assignments and only the Linux tests use it; setup and the Windows entry do
not read it.

**Runtime suite in the machine (task 8.3).** `bash tests/run-runtime.sh` ran
twice, unrestricted, from a checkout copy on the distribution's ext4 file
system, against a foreground API service that the operator script started at
the socket path Podman reports (`/mnt/wslg/runtime-dir/podman/podman.sock`).
Both runs gave the same result: 19 tests in about 140 s, 18 passed.
`test_effective_hardening_and_budgets_in_every_unrestricted_variant` failed:

- Its eight subtests read `/sys/fs/cgroup/memory.max`, which does not exist
  under the `cgroupfs` manager. The launch notices stated, as expected since
  `sandbox-ref-26`, that the memory and CPU budgets are not enforced and that
  the process budget uses the process rlimit.
- Its process-budget check with `PIDS_LIMIT=32` could not start the container
  (`crun: clone: Resource temporarily unavailable`, status 125). Under the
  rlimit fallback, 32 tasks of the session user leave no room for container
  startup.

The test assumes delegated cgroup controllers and does not yet cover an engine
without them.

**Validation script (task 8.2, round 4).** After setup completed, the operator
ran `tools/windows-validate.ps1` from `C:\Work\sandbox-container`, with Ubuntu
running and without `-StopMachine`:

| Edition | Result |
| --- | --- |
| PowerShell 7.7.0 | 38 passed, 0 failed, 1 skipped (stopped machine) |
| Windows PowerShell 5.1.26100.9818 | 37 passed, 1 failed, 1 skipped (stopped machine) |

On Windows PowerShell 5.1, "Redirected input" failed. Started as
`cmd /c "powershell -File <entry> -c od < input.bin"`, the entry saw
`$MyInvocation.ExpectingInput` set and refused the input as pipeline input.
PowerShell 7.7 passes the same case. The spike had checked `ExpectingInput`
only for pipeline input. In the 5.1 summary every refusal showed
`#< CLIXML` instead of its message: children started with `-EncodedCommand`
write CLIXML progress records to stderr. The checks search the whole output,
so the results stand, and the script now leaves that block out of the summary.

By hand, from `C:\Users\operator\test`, in both editions, with
`sandbox-container.ps1 -c 'sleep 60'`:

- Ctrl+C: status 130;
- closing the window: afterwards `podman ps -a` in the distribution listed no
  container.

**Redirected input on Windows PowerShell 5.1 (round 5).** `stdin-check.ps1`
redirected `61 0a c3 a8 0d 0a 00 7a` through `cmd.exe` to a script that ran
`wsl.exe ... od -An -tx1`:

| Started as | `ExpectingInput` | `IsInputRedirected` | Bytes in the distribution |
| --- | --- | --- | --- |
| `powershell.exe -File` | True | True | unchanged |
| `powershell.exe -Command "& <script>"` | False | True | unchanged |
| `pwsh.exe -File` | False | True | unchanged |
| `pwsh.exe -Command "& <script>"` | False | True | unchanged |

Windows PowerShell 5.1 therefore reports the redirected input of a `-File`
script as pipeline input but does not read it. The shim now accepts that case
(design D3), and `tests/windows/shim_tests.ps1` covers it.

**Validation script (task 8.2, round 5).** After a new setup:

| Edition | Result |
| --- | --- |
| PowerShell 7.7.0, `-StopMachine` | 43 passed, 2 failed |
| Windows PowerShell 5.1.26100.9818 | 37 passed, 1 failed (redirected input, fixed since), 1 skipped |

With `-StopMachine`, every refusal passed: a stopped machine (status 1, the
distribution stayed stopped), help with a stopped machine (status 0), and a
distribution started by `wsl.exe` alone, for launch and for setup. The
restart failed: `podman machine start`, run right after `wsl --terminate`,
stopped with `the WSL bootstrap script failed ... exit status 0xffffffff`
(status 125), and the launch after it found the machine stopped. The next
`wsl.exe` call failed with `Wsl/Service/CreateInstance/HCS_E_CONNECTION_TIMEOUT`
until `wsl --shutdown` and `podman machine start`. The script now waits until
WSL no longer lists the distribution as running, plus 5 s, and retries the
start once.

**Validation script (task 8.2, round 6).** Windows PowerShell 5.1.26100.9818
with `-StopMachine`, Ubuntu running: 44 passed, 0 failed, 0 skipped, read from
the console. Redirected input passed (`610ac3a80d0a007a`), and so did every
stopped-machine case and the restart with `podman machine start`. The final
cleanup then failed, because a process kept a folder of the work directory as
its current directory after the restart, so the summary file was not written.
The script now reports such a folder and still writes the summary, and runs
`podman machine start` from the profile directory.

With that script, the operator reran both editions:

| Edition | Result |
| --- | --- |
| Windows PowerShell 5.1.26100.9818, `-StopMachine` | 44 passed, 0 failed, 0 skipped |
| PowerShell 7.7.0 | 38 passed, 0 failed, 1 skipped (stopped machine; its refusals passed on PowerShell 7.7 in round 5) |

Both runs noted that the work directory could not be removed: its
`project with spaces` folder, from which the first session after the restart
ran, stayed in use while WSL ran. A WSL process probably keeps it as its
current directory; `wsl --shutdown` releases it. The README states this limit.

**Shared suites (task 9.1).** The branch working tree and a `git archive main`
copy ran on the same runner (Python 3.11.2, `SANDBOX_TEST_TMPDIR` on native
executable storage, whose long path makes `AF_UNIX` socket paths too long):

| Suite | Branch | `main` |
| --- | --- | --- |
| `test_launcher.py` | 109 tests; 1 environment failure (`AF_UNIX path too long`, provider session) | 107 tests; the same failure |
| `test_wrapper.py` | 6 passed | 6 passed |
| `test_session.py` | 20 tests; 13 environment failures (`AF_UNIX path too long`) | the same 13 |
| `test_setup.py` | 78 passed | 68 passed |
| `test_setup_wrapper.py` | 9 passed | 8 passed |
| `test_qualification.py` | 31 passed, 7 skipped | 1 error (`ProcessLookupError` in `test_bounded_subprocess_group_cleanup`, a cleanup race that passed on the branch) |
| `test_agent_profile.py` | 21 passed, 3 skipped | 21 passed, 3 skipped |
| `test_alignment.py` | 21 passed | 17 passed, 1 skipped |
| `test_windows_bootstrap.py` | 7 passed | absent |

`bash tools/shellcheck.sh` passed on both trees. `bash tools/powershell.sh .`
reported no PSScriptAnalyzer finding and 35 shim cases passed, and
`git diff --check` was clean. The branch adds no failure; the environment
failures are the ones recorded for earlier tags.

**Runner modes (task 9.2).** On the same runner and engine (Podman client
4.3.1, server 4.9.3, `systemd` manager, controllers `[cpu memory pids]`),
with the runtime image whose build-inputs hash `b50c3422…` matches this tree.
The guard toolchain image `localhost/sandbox-container-guard-toolchain:development`
came from the build cache (`101d7cad…`, the image the other wrappers' setups had
built from the same recipe), so nothing was downloaded.

| Mode | Result |
| --- | --- |
| `--shared` (unit discovery) | 469 tests, 69 skipped; the 14 `AF_UNIX path too long` environment failures of task 9.1 (13 in `test_session.py`, 1 in `test_launcher.py`), and the `test_bounded_subprocess_group_cleanup` cleanup race (`/proc/<pid>/stat` gone), which also failed once on `main` in task 9.1 and passed in the branch's own run |
| `--setup` | Passed: 78 tests |
| `--setup-runtime` | Passed: 2 tests in 125 s |
| `--qualification` | Passed: 31 tests in 147 s, 1 skipped (no authentication method in the profile) |
| `--guard` | Passed: 20 tests in 109 s, 1 skipped (`--guard-idle`) |
| `--network` | Passed: 16 tests in 344 s, 1 skipped (toolchain examples) |

**After the code review (task 10.5, local part).** Same runner, engine and
images, after the fixes of tasks 10.1 to 10.4:

| Check | Result |
| --- | --- |
| `bash tools/shellcheck.sh .` | Passed |
| `bash tools/powershell.sh .` | Passed: no finding, 37 shim cases |
| `--shared` (unit discovery) | 472 tests, 69 skipped; only the 14 `AF_UNIX path too long` environment failures |
| `--setup` | Passed: 80 tests |
| `--setup-runtime` | Passed: 2 tests in 132 s |
| `--qualification` | Passed: 31 tests in 108 s, 1 skipped |
| `--guard` | Passed: 20 tests in 112 s, 1 skipped |
| `--network` | Passed: 16 tests in 304 s, 1 skipped |
| `bash tests/run-runtime.sh` | Passed: 19 tests in 254 s |

**After the code review (task 10.5, Windows round 7).** After a new setup, with
Ubuntu running and the work folder next to the checkout
(`C:\Work\sandbox-container-windows-validate`):

| Edition | Result |
| --- | --- |
| Windows PowerShell 5.1.26100.9818, `-StopMachine` | 46 passed, 0 failed, 0 skipped |
| PowerShell 7.7.0 | 40 passed, 0 failed, 1 skipped (stopped machine) |

The new cases refused `Documents` (`/mnt/c/Users/operator/Documents`) and a
folder inside `AppData` (`/mnt/c/Users/operator/AppData/Local`) in both editions.
Redirected input passed in both, and so did every stopped-machine case and the
restart with Podman on 5.1. As in round 6, the project folder of the first
session after the restart stayed in use until WSL stopped, so both runs noted
that the work folder was not removed.

**Runtime budget test that follows the engine (task 8.4).** On this runner
(Podman client 4.3.1, server 4.9.3, `systemd` manager, controllers
`[cpu memory pids]`, kernel `6.18.58.1-microsoft-standard-WSL2`), with the
installed runtime image whose build-inputs hash `b50c3422…` matches this tree,
`bash tests/run-runtime.sh` passed: 19 tests in 229 s. The changed test
takes the delegated branch there. In the machine distribution (round 5,
`cgroupfs`, after a fresh setup), `run-runtime.ps1` ran the suite from an ext4
checkout copy, once started from each PowerShell edition: 19 tests passed in
149 s and in 145 s, so the `cgroupfs` branch with the process rlimit holds too.

## Terminal attach with an engine-forced read-only `/dev`: 2026-11-10

Change: `openspec/changes/allow-terminal-on-read-only-dev/`.

- **Trigger:** on the lab host, the first interactive launch (account login)
  failed with `crun: unlink /dev/console: Read-only file system`. With
  `--read-only --read-only-tmpfs=false`, Podman 5.8 mounts `/dev` read-only,
  and crun 1.27 replaces `/dev/console` to attach a terminal.
  Non-interactive launches and the qualification gate were unaffected.
- **Operator probes on the lab host** (Podman 5.8.0, crun 1.27; TTY start
  with `create -t` then `start --attach`):

| Arguments | TTY start | `/dev` | `/dev/shm` |
| --- | --- | --- | --- |
| `--read-only --read-only-tmpfs=false` (previous) | Failed: unlink `/dev/console` | ro | ro |
| `--read-only` | Started | rw, executable | rw, noexec |
| `=false` plus a user `/dev` tmpfs | Failed: create, no `/dev/pts` | forced ro | ro |
| `--read-only`, user `/dev` tmpfs, no `devpts` | Failed: open `/dev/ptmx` | rw, noexec | ro mask |
| `--read-only`, user `/dev` tmpfs, `devpts`, ro `/dev/shm` (adopted) | Started; `/dev/console` links to `/dev/pts/0` | rw, noexec | ro mask |

- **Change:** agent containers keep automatic provisioning and override each
  of its targets: explicit `/tmp`, `/run` and `/var/tmp`, a
  `rw,nosuid,noexec` `/dev` tmpfs (64 MiB), an explicit `devpts`, and an
  empty read-only `/dev/shm`. The proxy and the qualification gate keep
  `--read-only-tmpfs=false`. On Podman 5, `/dev` is agent-writable but not
  executable.

Measured on WSL2 x86_64, with Podman client 4.3.1, server 4.9.3 and
crun 1.14.1. No credentials or model requests were used.

| Check | Result |
| --- | --- |
| Wrapper `--container-shell` with a TTY (unrestricted, isolated state) | Passed: stdin is `/dev/pts/0`; `/dev` stays `ro,nosuid,noexec` on Podman 4.9; `/dev/shm` is read-only; `/tmp` and `/var/tmp` refuse direct execution |
| `test_wrapper.py`, `test_session.py`, `test_alignment.py` (changed tree versus `HEAD`, same runner) | No new failures; the same environment failures on both. The new test checks the `/dev` layout in offline, provider and unrestricted modes, in shell, worktree and delegated launches and with a TTY, and that the proxy keeps `--read-only-tmpfs=false` |
| `bash tests/run-runtime.sh --qualification` | Passed: 26 tests in 193 s; the gate and proxy containers are unchanged |
| Lab host interactive login after `--container-setup` | Passed (operator, 2026-11-10; Podman 5.8.0, crun 1.27): the login attached a terminal and reported `Login successful`, and setup recorded `Authentication: verified`. The operator then confirmed that Claude Code works in provider mode (operator-reported; no model request was made by the test suites). The only egress diagnostic was one `transport-closed` record with no host, from the session closing |

## Engine default `/run/secrets` mask: 2026-11-10

Change: `openspec/changes/mask-engine-default-run-secrets/`.

- **Trigger:** on the Rocky 9 lab host, `/usr/share/containers/mounts.conf`
  maps `/usr/share/rhel/secrets:/run/secrets`. Every container received a
  writable tmpfs there, and the guard stopped restricted startup with
  "nested private IPC mount validation failed (errno=1)".
- **Operator probe on the lab host:** with
  `--mount type=tmpfs,destination=/run/secrets,ro=true`, Podman skipped its
  default mount. `mountinfo` showed one `/run/secrets ro,... tmpfs`, and the
  directory was empty.
- **Change:**
  - every agent container and provider proxy gets that mask;
  - `guard.c` parses the per-mount options and filesystem type, and admits
    `/run/secrets` only as a read-only tmpfs.

Measured on WSL2 x86_64 (no default secrets mount), with Podman client 4.3.1
and server 4.9.3. No credentials or model requests were used.

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --guard` (guard compiled from the changed source) | Passed: 20 tests (1 skipped). The read-only tmpfs mask is accepted, with an empty `/run/secrets`. A writable tmpfs at `/run/secrets`, a read-only host bind at `/run/secrets`, and read-only tmpfs mounts at `/run/other-secrets` and `/tmp/secrets` are rejected before exec. The existing `/tmp/untrusted-nested` rejection still holds |
| `test_wrapper.py`, `test_session.py`, `test_alignment.py` (branch versus `main`, same runner) | No new failures. The new tests check the mask in default, shell, worktree and delegated launches, and in the proxy create |
| `bash tests/run-runtime.sh --qualification` | Passed: 25 tests in 147 s, with the mask present |
| Lab host `--container-setup` (provider, refresh) | Passed (operator, 2026-11-10; Rocky 9, `ipv6.disable=1`, Podman 5.8.0, crun 1.27, Landlock ABI 6): images built, guard compiled, qualification `locally-qualified`, `Sandbox: ready`; the gate containers needed the same mask (`qualify.py`). The first interactive launch then failed on `/dev/console` (see the read-only `/dev` entry) |

## Budgets follow delegated cgroup controllers: 2026-11-09

Change: `openspec/changes/adapt-budgets-to-delegated-controllers/`.

- **Trigger:** on the Rocky 9 lab host, systemd does not delegate the `cpu`
  controller to the user. The qualification agent failed with "crun:
  controller `cpu` is not available under .../user@31600276.service/...".
  The operator decided that the host must not be modified and that the
  sandbox continues automatically.
- **Policy (relaxes the earlier "never remove a budget" rule):**
  - A budget is enforced only when the verified engine's
    `Host.CgroupControllers` lists its controller: `memory`, `cpu` or `pids`
    for the agent, `memory` or `pids` for the provider proxy.
  - Unenforced budgets are not requested (`--pids-limit=-1` overrides a
    `containers.conf` default) and are announced on every launch, in the
    setup plan and in the smoke.
  - Enforced budgets must be exact, and unenforced ones must be absent (no
    configured value, and the cgroup interface missing or `max`).
  - The agent and proxy enforced sets are part of the qualification
    identity.

Measured on WSL2 x86_64 (all three controllers delegated), with Podman client
4.3.1 and server 4.9.3, from an unrestricted session with the host socket
delegated. No credentials or model requests were used.

| Check | Result |
| --- | --- |
| `test_wrapper.py` (branch versus `main`, same runner) | 73 versus 70 tests; identical environment failure set. The new controller-subset test passed: flags, notices, `--pids-limit=-1`, ignored delegated limits, unexpected unenforced limits, malformed lists and query failure |
| `test_session.py` | Passed: 17 tests, including proxy flags and notices per controller subset and exact per-budget hardening verification |
| `test_qualification.py` | Passed: 25 tests, including enforced-set parsing, identity staleness on enforced-set change, fixed-input validation and probe checks for each subset |
| `test_setup.py` | 66 tests; the same 2 environment errors as `main`; new smoke-budget and setup-plan notice tests passed |
| `test_network_policy.py`, `test_alignment.py`, `test_image_pins.py`, `test_tls_proxy.py` | Passed |
| `bash tests/run-runtime.sh --qualification` (all controllers delegated) | Passed: 25 tests in 166 s, including 7 real qualification gates; no budget notice printed |
| Lab host without `cpu` delegation: `--container-setup` (provider, refresh) | Passed (operator, 2026-11-10; Rocky 9, `ipv6.disable=1`, Podman 5.8.0, crun 1.27, Landlock ABI 6): images built, guard compiled, qualification `locally-qualified`, `Sandbox: ready`; the CPU-budget notice was printed |

Existing qualification reports become stale (new identity fields).
Restricted installations rerun `--container-setup`.

## Qualification on kernels without IPv6: 2026-11-09

Change: `openspec/changes/qualify-ipv6-disabled-kernels/`.

- **Trigger:** the Rocky 9 lab host (kernel 5.14.0-687.12.1.el9_8 booted with
  `ipv6.disable=1`, Landlock ABI 6, Podman 5.8) built every image and the
  guard. Qualification then failed at `network create --internal --ipv6`:
  "netavark: set sysctl net/ipv6/conf/podman1/forwarding: No such file or
  directory". The kernel setting cannot be changed on that host.
- **Behavior:**
  - The identity probe on the engine host records `security.ipv6` as
    `present` or `absent`. **absent** means no `/proc/sys/net/ipv6` and
    `EAFNOSUPPORT` on `AF_INET6`; anything else is unverifiable. The state is
    bound into the report.
  - When IPv6 is absent, the fixture network and peer are IPv4-only, the
    fixed input carries `ipv6: false` with one IPv4 address, and the control
    and guarded probes require `EAFNOSUPPORT` for `AF_INET6`.
  - Contradictory fixture evidence fails the gate.
  - The provider proxy skips upstream addresses whose family the kernel
    lacks.

Measured on WSL2 x86_64 (IPv6 present, TLS-intercepted network), with Podman
client 4.3.1 and server 4.9.3 (rootless, Netavark), from an unrestricted
session with the host socket delegated. No credentials or model requests were
used.

| Check | Result |
| --- | --- |
| `test_qualification.py` (contracts) | Passed: 24 tests (6 new: IPv6 state detection, identity binding and staleness, fixtures for both states including contradictions, fixed input shapes, probe and runtime kernel-rejection evidence) |
| `test_network_policy.py` | Passed: 15 tests; the new family fall-through test fails on the unpatched proxy with `EAFNOSUPPORT` |
| `test_tls_proxy.py`, `test_alignment.py`, `test_image_pins.py` | Passed: 12, 9 and 5 tests |
| `test_session.py`, `test_setup.py`, `test_wrapper.py` (branch versus `main`, same runner) | No new failures; the same environment failures on both (7, 2 and 22) |
| `bash tests/run-runtime.sh --qualification` (IPv6 present) | Passed: 24 tests in 150 s, including 7 real qualification gates through the dual-stack path, with toolchain `localhost/claude-guard-toolchain:development` (`b00a8c07fd15`, built with the `build-ca` secret) |
| Lab host without IPv6: `--container-setup` (provider, refresh) | Passed (operator, 2026-11-10; Rocky 9, `ipv6.disable=1`, Podman 5.8.0, crun 1.27, Landlock ABI 6): images built, guard compiled, qualification `locally-qualified`, `Sandbox: ready` through the IPv4-only gate |

Existing qualification reports become stale (new identity field and code
digests), and the proxy image changes. Rerun `--container-setup` with
refresh on restricted installations.

## HTTPS package sources and host-CA build trust: 2026-11-09

Change: `openspec/changes/https-image-package-sources/`.

- **Recipe:** the runtime `Containerfile` rewrites the Debian deb822 sources
  to `https://deb.debian.org` before `apt-get update`. Fetches are verified
  against a temporary bundle built from the pinned base's Node.js roots, plus
  the optional `build-ca` build secret. The bundle is removed in the same
  step. Pins are unchanged: Claude Code 2.1.316, OpenSpec 1.16.0, and base
  `node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da`.
- **Host CA trust:** when it is enabled, setup (runtime and guard toolchain
  builds, never the proxy build) and the wrapper's `--container-build` and
  missing-image builds pass the selected bundle as
  `--secret id=build-ca,src=<bundle>`. The toolchain's `apk` verifies against
  Alpine's roots plus the secret. Both `.containerignore` files admit
  `podman-build-secret*`, because remote Podman clients ship secrets inside
  the build context under that name.
- **Motivation:** an operator Linux host (Podman 5.8) blocked outbound port
  80, so the build timed out on `http://deb.debian.org`, while HTTPS to
  Debian and npm returned 200. The maintainer's WSL host intercepts HTTPS to
  `deb.debian.org` (`CN = Cato Networks Root CA`), so Node's roots alone fail
  there.

Measured on WSL2 x86_64 with Podman client 4.3.1 and server 4.9.3 (rootless),
from an unrestricted session with the host socket delegated. No credentials or
model requests were used.

| Check | Result |
| --- | --- |
| `test_image_pins.py` | Passed: 4 tests, including 11 mutated transport and secret recipes rejected |
| Build without secret, initial recipe (TLS-intercepted host) | Failed closed, as expected: `Certificate verification failed … issuer is unknown`; no image tagged |
| Build with `build-ca` secret through the remote client, before the `.containerignore` exception | Failed: `rename … podman-build-secret… no such file or directory`; fixed by admitting `podman-build-secret*` |
| Build with `build-ca` secret (test tag `localhost/claude-code:https-sources-test`, not `:latest`) | Passed: all fetches from `https://deb.debian.org`; image `6310a9ad30b3` reports Claude Code 2.1.316 and OpenSpec 1.16.0 |
| Image contents | Both `URIs:` are `https://`; `/tmp/apt-bootstrap-ca.pem` absent; `/run/secrets` empty; Debian `ca-certificates.crt` present (148 roots); no file containing "Cato Networks" in the filesystem; no CA material in image history |
| `tests/image-smoke.sh` (read-only root, `noexec` tmpfs, all capabilities dropped, uid 1000) | Passed |
| Build without secret, final recipe (`--no-cache`, TLS-intercepted host) | Failed closed, as expected: exit 100 with certificate verification errors; no image tagged |
| `test_setup.py` (branch versus `main`, same runner) | 64 versus 63 tests; the same 2 environment errors on both (smoke tests needing a real engine); new host-CA build test passed |
| `test_wrapper.py` (branch versus `main`, same runner) | 72 versus 70 tests; the same 22 environment failures on both (proxy hardening and effective budgets need a real engine); `main` also had a timing failure in `test_lifetime_notice_preserves_status` that passed on the branch |
| Guard toolchain with `build-ca` secret (TLS-intercepted host) | Passed: `apk` verified through Cato; image `b00a8c07fd15` has gcc 13.2.1, no `/tmp/apk-bootstrap-ca.pem`, empty `/run/secrets`, and no file containing "Cato Networks" |
| Guard toolchain without secret, `--no-cache` (TLS-intercepted host) | Failed closed, as expected: `certificate verify failed`; no image tagged |
| `test_image_pins.py` toolchain recipe check | Passed, with 6 mutated recipes rejected |
| Operator setup on the port-80-blocked Linux host (2026-11-09) | Partial: runtime, toolchain and proxy images built over HTTPS and the guard compiled; qualification then failed on that kernel's missing IPv6 (see the IPv6 entry above). Rerun on 2026-11-10: setup and qualification passed (`Sandbox: ready`). After the read-only `/dev` change, the managed provider launch reached the agent, account login succeeded and Claude Code worked (operator-reported) |

Restricted installations must rerun `--container-setup` (or qualification),
because the runtime image identity changes. On TLS-intercepting networks,
answer yes to host CA trust with a bundle that contains the interception CA.

## Session hardening baseline (B01–B05): 2026-11-08

Change: `openspec/changes/harden-session-baseline/`.

- **B01, privileges:** every agent container, in all modes including shell
  and Podman delegation, uses `--cap-drop=all` and
  `--security-opt=no-new-privileges`.
- **B02, budgets:** every agent container gets `--memory`, `--cpus` and
  `--pids-limit` (defaults 4 GiB, 2 CPUs, 512 processes). Each launch checks the
  created configuration; setup smoke and restricted qualification measure the
  effective cgroup v2 values.
- **B03, workspace roots:** sensitive physical workspace roots are refused
  before engine operations unless exact
  `CLAUDE_CONTAINER_ALLOW_UNSAFE_WORKSPACE=1` is set.
- **B04, lifetime:** optional `CLAUDE_CONTAINER_RUN_TIMEOUT` sets the engine
  container lifetime; the exit status is preserved and a notice is printed.
- **B05, pins:** Claude Code 2.1.316, OpenSpec 1.16.0 and the base image digest
  are pinned in the `Containerfile`; `DISABLE_AUTOUPDATER=1` is set in the image.
- **Setup:** budgets and lifetime are setup questions saved in schema 2
  preferences; smoke, qualification and login use a private temporary workspace.
- **Qualification:** the identity's `hardening.agent` entry binds the
  capability settings, budgets and lifetime.

Measured on 2026-11-08/09 on WSL2 6.6.87.2 x86_64, Podman client 4.3.1 and
server 4.9.3 (rootless, Netavark, cgroup v2), from an unrestricted session with
the host socket delegated (`tests/run-runtime.sh` runner). No credentials or
model requests were used.

| Check | Result |
| --- | --- |
| Baseline `hardening-probe.sh main` (unrestricted) | `CapBnd=00000000800405fb`, `NoNewPrivs=0`, `memory.max=max`, `pids.max=2048`, `cpu.max=max`; Claude, Git, OpenSpec, `bwrap` and delegated Podman (info, child container) work |
| `hardening-probe.sh WORKTREE` (unrestricted) | All capability sets 0, `NoNewPrivs=1`, `memory.max=4294967296`, `pids.max=512`, `cpu.max=200000 100000`; the same tools, `bwrap` and delegated Podman still work. No incompatibility found |
| Pinned image rebuild (`--container-build`, maintenance) | Base `node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da` from local storage, no pull; image `7cd81e8ccd06` reports Claude Code 2.1.316, OpenSpec 1.16.0, `DISABLE_AUTOUPDATER=1` |
| `podman create --timeout` | `podman run` and `podman start --attach` both return 255 after the limit; container `ExitCode=-1` |
| `test_image_pins.py` | Passed: 2 tests |
| `bash tests/run-runtime.sh --wrapper` | Initial run: 67/70; a CA test forbade every `--security-opt`, and the home guard used `readlink` before the tool prerequisite check. After fixes: passed, 70 tests |
| `bash tests/run-runtime.sh --setup` | Passed: 63 tests |
| `bash tests/run-runtime.sh` | Passed: 16 tests, including effective budgets in both state modes with and without delegation, enforced process budget, lifetime limit and refused home workspace |
| `bash tests/run-runtime.sh --network-policy` | Passed: 14 tests |
| `bash tests/run-runtime.sh --qualification` | Initial run: 4 failures, because the fixed input validator rejected the new `budgets` field; then 1 failure on the missing-report message. After fixes: passed, 18 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Initial run: 2 failures; the scratch workspace was under the runner's private `/tmp`, which the engine cannot bind. Moved under `~/.cache`: passed, 2 tests |
| `bash tests/run-runtime.sh --guard` | Passed: 19 tests (1 skipped) |
| `bash tests/run-runtime.sh --network` | Passed: 20 tests in 838 s, including offline/provider effective budgets and lifetime expiry with owned proxy cleanup |
| Operator `--container-setup` on the real installation (2026-11-09) | Passed: provider installation rebuilt the runtime, toolchain and proxy images and reported `Sandbox qualification: locally-qualified` and `Sandbox: ready`; no login or model request. The next session launched from it measured `CapEff`/`CapBnd` 0, `NoNewPrivs` 1, `memory.max` 4294967296, `pids.max` 512 and `cpu.max` `200000 100000` |

## Updating pinned image inputs

The procedure moved to
[Updating pinned upstream inputs](propagation.md#updating-pinned-upstream-inputs):
admit the new version or digest under the update admission policy, then follow
"Applying a pin in the reference". Sessions never update these inputs: the
root filesystem is read-only.

## Residual exfiltration disclosure and account profile reduction (N21): 2026-11-08

Change: `openspec/changes/disclose-residual-exfiltration/`.

- **Setup:** selecting provider mode in `--container-setup` prints a
  residual-exfiltration notice and requires an acknowledgement. Declining
  returns to the network-mode question.
- **Documentation:** help, README, `docs/setup.md` and
  `docs/network-contract.md` disclose the foreign-credential channel.
- **Interception:** credential-injecting TLS interception is documented as
  evaluated and not implemented.
- **Account profile:** narrowed to `api.anthropic.com` and
  `platform.claude.com`, under policy revision `anthropic-2026-11-08-v2`.

### Static endpoint inventory

Method: a `grep` of the installed CLI 2.1.316 binary for `https://` URLs on
Anthropic hosts. No credentials were used and no requests were made.

| Host | Endpoints found | Where it is used |
| --- | --- | --- |
| `platform.claude.com` | `/v1/oauth/token` | OAuth code exchange and refresh, from the container |
| `platform.claude.com`, `claude.com` | `/oauth/authorize`, `/cai/oauth/authorize` | Authorization pages, opened in the host browser |
| `api.anthropic.com` | `/api/oauth/...` (profile, usage, roles, API key creation) | Account calls |
| `claude.ai`, `claude.com` | Settings, upgrade, download and docs links; remote-code and connector features | User-facing links, or features disabled by `disable_optional_traffic` |

A credential-free `GET /api/oauth/usage` through the proxy returned 401 on both
allowed hosts. The path exists there and the proxy permits it.

### Credential-free suites

**Sandbox:**
- 101 tests passed, 9 skipped: policy, TLS ClientHello, TLS proxy, mux, session,
  agent profile, alignment, platform and the new `AccountInventoryTests`.
- `test_setup` has the same failures as the unmodified baseline (protected-path
  checks on drvfs and a world-writable `/tmp`), plus the three new
  questionnaire tests for the same reason. With the release lookup stubbed, the
  three new tests and the existing default/conflict questionnaire test passed.

**Host:**

| Suite | Result |
| --- | --- |
| `--network-policy` | 14 OK |
| `--network` | 19 OK. `test_tls_destination_binding_controlled_profiles` confirms the controlled two-host account inventory and `policy-denied` for `claude.ai` and `claude.com`; evidence `policy=anthropic-2026-11-08-v2`. |
| `--guard` | 19 OK, 1 idle skip |
| `--qualification` | 15 OK |
| `--setup-runtime` | Initial run: 1 pass, 1 failure. The provider test did not answer the new acknowledgement prompt (`PTY prompt timeout: Authentication method`). Only the test answer list was fixed. |

Host reruns, with `SANDBOX_TEST_TMPDIR` on native storage:

| Suite | Result |
| --- | --- |
| `test_wrapper.py` | 64 OK, including `AccountInventoryTests` and the help tests |
| `test_setup.py` | 60 OK, including the three acknowledgement and notice tests |
| `--setup-runtime` | 2 OK, including the fresh provider setup with the acknowledgement |

A real managed setup rerun showed the notice and acknowledgement and installed
policy `anthropic-2026-11-08-v2`. Its locally qualified sessions are the ones
used for the authenticated checks below.

### Operator-reported authenticated checks

All checks ran through the managed restricted wrapper in provider mode:
- profile `anthropic-account`;
- policy `anthropic-2026-11-08-v2`, digest `0c0c8651…a5ac`;
- guard `abi3-seccomp-mux-v1`;
- locally qualified installation;
- shared state;
- CLI 2.1.316.

No credentials, URLs or bodies are recorded.

| Check | Result |
| --- | --- |
| Logout, fresh login and ordinary requests | Passed; the session in use was authenticated through the narrowed profile |
| Forced refresh | `expiresAt` set to one minute in the past; the request returned `ACCOUNT_REFRESH_OK` and exit 0. The stored expiry advanced from 07:31:58 to 07:57:52. The exit diagnostics held only one `transport-closed` record and no policy denials. |
| Second refresh | After a second forced expiry, re-entering an interactive session refreshed the token |
| `/usage` panel | "Failed to load usage data" right after session start, but loaded after the first request in the same session with the same policy. This matches the CLI's 5-second usage timeout and refresh-coordination path, not a policy denial. |

The `/usage` failure was not reproduced as a denial.

Denials observed in an earlier v2 session:
- optional traffic: `statsig.anthropic.com`, `github.com`, `pypi.org`,
  `registry.npmjs.org`;
- at one instant: `claude.ai`, `console.anthropic.com` and
  `mcp-proxy.anthropic.com`.

The last two hosts and the optional-traffic hosts were never allowed. The
feature behind the `claude.ai` attempt is unidentified and was not needed for
login, requests, refresh or usage. Fallback D3 (restoring the four-host profile)
was not needed.

After the checks, the policy's `tested.authentication` metadata was updated to
record them. Destinations and revision are unchanged, but the digest changes to
`f26ff7ad…a7fa`, so installations must rerun setup and requalify.

## Retried ClientHello binding and cleanup (N22, N24): 2026-11-08

Change: `openspec/changes/bind-retried-tls-hello/`. Destination-binding
enforcement identity is now `tls-clienthello-sni-v2`. After the initial
ClientHello, the proxy holds client bytes until the upstream's first handshake
message is classified. After a TLS 1.3 HelloRetryRequest, the retried ClientHello
must name the same host before it is forwarded. TLS 1.2 renegotiation is
documented as an accepted, uninspected limitation. N24 cleanup:
- the per-session `resolv.conf` write is removed;
- revisions are defined once in `network/revisions.py`;
- the host probe runs through pipes and reports failures with an actionable message;
- `test_tls_proxy.py` imports independently of the test runner's start directory.

### Observed gap

Unfiltered, an OpenSSL 3.0.22 server restricted to P-256 sends a
HelloRetryRequest to a default Python client whose ClientHello names
`allowed.test`. When it then receives a ChangeCipherSpec and a ClientHello naming
`alternate.test`, it answers with a ServerHello; its SNI callback saw both names.

Reproduction: in memory with `ssl.MemoryBIO`, in
`tests/test_tls_proxy.py::test_real_openssl_retry_binding`, and with the new
fixture endpoint `/retry-switch-control`, which returned `serverhello` in a
local run. The retry gap was therefore exploitable against OpenSSL-based
endpoints that serve both names.

### Executed in the restricted Claude session

The session has no `AF_UNIX` bind, no Podman service, and `/tmp` is `noexec`.
`SANDBOX_TEST_TMPDIR` pointed to an executable drvfs directory outside the
repository.

| Command | Result |
| --- | --- |
| `test_tls_client_hello.py` | Passed: 11 tests. New: record-boundary rule, retry-mode prefixes (CCS, early data, byte-by-byte), retry-mode rejections and the `ServerHello` observer (HRR, TLS 1.2/1.3 ServerHello, alert, non-TLS, one-byte records, early decision, fixed storage) |
| `test_tls_proxy.py` | Passed: 12 tests, run three times. New: matching retry with held early data and CCS; zero-byte rejection of switched, missing, ECH, alert, trailing and non-TLS retried hellos with `tls-retry-identity` or the fixed reason; held pipelined second hello; no-retry TLS 1.3, TLS 1.2 and alert flights forwarded unchanged; deadline, EOF and overflow; concurrent failure isolation; reservation release; and a real OpenSSL HRR handshake through the proxy plus the switched-SNI rejection, with an unfiltered positive control. With the gate removed, 9 cases fail |
| `test_session.py` | Passed: 15 tests, 7 skipped (AF_UNIX). New: probe output relayed when the caller's stderr is a socket, and a silent status-78 probe reported with the actionable message. The test fails against the previous inherited-descriptor probe |
| `test_guard.py` | Passed: `GuardRevisionSource` (18 runtime cases skipped). Fails on an edited `GUARD_REVISION` define |
| `test_network_policy.py` | Passed: 14 tests, the snapshot case skipped here (needs protected native ancestors). A v1 manifest is rejected |
| `test_mux.py`, `test_alignment.py`, `test_agent_profile.py`, `test_platform.py`, `test_qualification.py` | Passed (runtime-only cases skipped) |
| `test_wrapper.py`, `test_setup.py` | Unavailable here: drvfs reports mode 0777 and refuses `chmod`. The same 62 wrapper errors occur on the unchanged checkout. To run on the host |
| `bash -n claude-container.sh`, `git diff --check` | Passed |

### Executed on the WSL host

Operator run on 2026-11-08, with a native temporary directory and rootless
Podman. There were no initial failures.

| Command | Result |
| --- | --- |
| `python3 -m unittest discover -s tests -p test_wrapper.py` | Passed: 62 tests |
| `python3 -m unittest discover -s tests -p test_setup.py` | Passed: 57 tests |
| `python3 -m unittest discover -s tests -p test_session.py` | Passed: 15 tests, none skipped. The socket-stderr probe and the v1 readiness rejection ran |
| `bash tests/run-runtime.sh --guard` | Passed: 19 tests, 1 skipped (the 305-second idle check belongs to `--guard-idle`). Guard sha256 `0c647dfe…7ec9`, unchanged revision `abi3-seccomp-mux-v1`. Controlled TLS evidence reported `enforcement=tls-clienthello-sni-v2`. The TLS binding fixture passed through the production guard, relay and proxy. Its assertions include `/retry-switch-control` = `serverhello` and the rejection of a switched retried hello after a real fixture HelloRetryRequest, under normal, pressure and delayed-close-ack faults |
| `bash tests/run-runtime.sh --network-policy` | Passed: 14 tests. The snapshot test confirms that the session directory holds only `config`, `logs` and `transport`; v1 manifests are rejected |
| `bash tests/run-runtime.sh --network` | Passed: 19 tests in 890 s. Results: v2 readiness; 64 slow inspections at a 41 MiB peak against a 256 MiB limit; 64 verified TLS connections at a 46 MiB peak; pids and memory exhaustion enforced in the session cgroup; the synthetic Messages API run through the real Claude Bash tool |
| `bash tests/run-runtime.sh --qualification` | Passed: 15 tests, `status=locally-qualified` |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| Managed `--container-setup`, offline and provider launches | Operator reported success after rebuilding the installation and images |

The guard run printed a `DeprecationWarning` for an invalid `\S` escape in the
readiness shim of `tests/test_network_runtime.py`. The regular expression still
worked. The escape is now doubled in the generated script.

Not separately observed: the operator did not record a provider launch of the
pre-change installation failing readiness. That rejection is covered by the
`tls` case of `test_readiness_binds_policy_guard_and_protocol` (`--network`), by
the v1 readiness case in `test_session.py` and by the v1 manifest rejection.

Unavailable: whether real Anthropic endpoints send a HelloRetryRequest to the
installed client. This was not measured, and no credentials or model calls
were used.

## Restricted session helper extraction: 2026-11-08

Change: `openspec/changes/extract-network-session/`. `network/session.py` now owns
preflight, the guard probe, proxy lifecycle, restricted arguments and proxy
cleanup. `claude-container.sh` went from 850 to 729 lines and calls `prepare`,
`start`, `agent-args` and `stop`.

### Executed in the restricted Claude session

This session has no `AF_UNIX`, no Podman service and only `noexec` or
permission-emulating storage. The helper suite ran on the 9p checkout mount,
which allows execution.

| Command | Result |
| --- | --- |
| `SANDBOX_TEST_TMPDIR=<exec dir> python3 -m unittest discover -s tests -p test_session.py` | Passed: 14 tests, 6 skipped. The skips are the readiness-dependent `start` success and fail-closed cases, which need a Unix socket fixture. Covered here: argument refusal, prepare outputs and refusals, invalid proxy ID and engine status, the 10-second readiness bound, process-group termination of an interrupted `start` with recovery by `stop`, ownership-confirmed `stop` paths, deadline bounding with a TERM-ignoring engine, the diagnostics tail, and exact NUL-safe `agent-args` per mode |
| `test_alignment.py` | Passed: 9 tests. Covered: the helper in the shared inventory; the wrapper calls all four operations and contains no in-line lifecycle, with a detection self-test; the literal scan, which caught and fixed two agent literals in the new tests |
| `test_agent_profile.py`, `test_network_policy.py`, `test_qualification.py`, `test_platform.py`, `test_mux.py`, `test_tls_*.py` | Passed (runtime-only cases skipped) |
| `bash -n claude-container.sh`, `git diff --check` | Passed |
| Simulated port with the dummy profile (`network/`, `setup/` and shared tests copied unchanged, `diff -rq` identical) | Shared suites including `test_session.py` passed unchanged |

### Executed on the WSL host

Operator run on 2026-11-08, native temporary directory, rootless Podman. No
initial failures.

| Command | Result |
| --- | --- |
| `test_session.py` | Passed: 14 tests, none skipped (socket-dependent `start` cases included) |
| `test_wrapper.py` | Passed: 62 tests, with the real `session.py` in the restricted fixture, including `test_proxy_probe_timeout_and_interruption_clean_only_proxy` and `test_stalled_controls_and_repeated_signal_are_bounded` |
| `test_setup.py` | Passed: 57 tests, including the manifest test with `network/session.py` |
| `run-runtime.sh --guard` | Passed: 18 tests, 1 skipped (idle case, run separately) |
| `run-runtime.sh --guard-idle` | Passed: 1 test (346 s) |
| `run-runtime.sh --network-policy` | Passed: 14 tests |
| `run-runtime.sh --network` | Passed: 19 tests |
| `run-runtime.sh --qualification` | Passed: 15 tests |
| `run-runtime.sh --setup-runtime` | Passed: 2 tests |

### Managed setup and launches

Operator run on 2026-11-08. A managed `--container-setup` completed for the
offline and the provider mode. The offline launch started a working container
without model access, as expected. The provider launch worked normally,
Claude Code included. The session running this change uses that installation.

## Agent profile extraction: 2026-11-08

Change: `openspec/changes/extract-agent-profile/`. This record covers only the
checks that ran inside a restricted Claude sandbox session. That session denies
`AF_UNIX`, has no usable Podman service or compiler, and has no native directory
with protected ancestors (`/tmp` and the home are mode 1777, the checkout is on a
0777 Windows mount). Runtime, guard build, wrapper and setup suites were
therefore not run here. They remain required acceptance and are listed below.
No credentials, model requests or engine operations were used.

### Executed here

| Command | Result |
| --- | --- |
| `python3 -m unittest discover -s tests -p test_agent_profile.py` | Passed: 8 tests, 1 skipped (protected-path positive case needs native protected storage) |
| `python3 -m unittest discover -s tests -p test_alignment.py` | Passed: 7 tests (literal scan, injected-literal detection, wrapper/profile consistency) |
| `python3 -m unittest discover -s tests -p test_network_policy.py` | Passed: 14 tests, 1 skipped (protected snapshot) |
| `python3 -m unittest discover -s tests -p test_qualification.py` | Passed: 15 tests, 7 skipped (runtime) |
| `test_mux.py`, `test_tls_client_hello.py`, `test_tls_proxy.py`, `test_platform.py` | Passed: 26, 7, 5, 4 tests |
| `test_guard.py`, `test_network_feasibility.py` | Skipped (runtime only); import-level checks passed |
| Effective policy comparison, HEAD `network/policy.py` + `network/policies/default.json` against the new loader with profile rules | Identical canonical profiles and revision `anthropic-2026-11-06-v1 02b7baf6…fbca` |

`test_setup.py` and `test_wrapper.py` cannot start in this session: setup
temporary state requires protected ancestors, and wrapper fixtures require
`AF_UNIX`. As a diagnostic only, `test_setup.py` was also run with `/tmp`'s
group/other write bits hidden from in-process `os.stat`. Its error set matched
HEAD exactly (29 environment errors in both, all from subprocesses on
`noexec`/unprotected storage). This found and fixed four test-edit regressions.
The new rollback test passed under the same diagnostic. This is not acceptance
evidence.

### Simulated port

`network/`, `setup/` and the 22 shared test files were copied unchanged to a
scratch tree, with a dummy profile and policy:
- `dummy-container`, prefix `DUMMY_CONTAINER`, images `localhost/dummy-*`;
- authentication methods `login` and `key`, with hosts under
  `exampleprovider.test`.

`diff -rq` against this checkout's `network/` reported no differences. In the
scratch tree these passed without edits:
- `test_alignment.SharedComponentAlignment`;
- `test_agent_profile`, `test_network_policy`;
- `test_qualification.QualificationContracts`;
- `test_mux`, `test_tls_client_hello`, `test_tls_proxy`, `test_platform`.

### Host acceptance: 2026-11-08

Run by the operator on the WSL2 host (`6.6.87.2-microsoft-standard-WSL2`, rootless
Podman with the existing same-host user service), native storage, no credentials
or model requests beyond the local synthetic Messages fixture.

| Command | Result |
| --- | --- |
| `python3 -m unittest discover -s tests -p test_setup.py -v` | Passed: 57 tests, including the new profile installation, rollback and workspace-decoy tests |
| `SANDBOX_TEST_TMPDIR=<native> python3 -m unittest discover -s tests -p test_wrapper.py -v` | Initial run: 61 passed, 1 failed (`test_socket_fallback_and_invalid_sources`) |
| Same, `-k test_socket_fallback` after the test fix | Passed |
| `podman build --pull=never --tag localhost/claude-guard-toolchain:development …` | Cached, toolchain ID `0b69ba43c894c4599fcfc0fa7b5e3c150ec26fcf7a2690e3c83708688ff9402c` (unchanged) |
| `SANDBOX_GUARD_TOOLCHAIN=<id> bash tests/run-runtime.sh --guard` | Passed: 18 tests, 1 skipped (305-second idle check, separate `--guard-idle`). Production `sandbox-egress-guard` SHA-256 `0c647dfea75667a46a8cd4cc4dfea4ee3d10363752ea7ce5957162bacd6d7ec9` |
| `… ./claude-container.sh --container-build --version` | Runtime image `4cf5ae97d03e3d1d6a92c7d9dc36fa3d5389dfd68b8529eae6ee75e630dc67a1`, `COPY … /opt/sandbox-egress/`; Claude Code 2.1.316 |
| `bash tests/run-runtime.sh --network-policy` | Passed: 14 tests, including the protected snapshot case |
| `bash tests/run-runtime.sh --network` | Passed: 19 tests in 736 s, including the real Claude tool through the guard, relay and proxy. 64 slow inspections and 64 verified TLS connections stayed within `pids.max=128` and `memory.max=268435456`. Pids and memory exhaustion were enforced and failed closed |
| `bash tests/run-runtime.sh --qualification` | Passed: 15 tests (installed offline/provider gates, stale/unsafe reports, cancellation, concurrency) |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |

The initial wrapper failure was environmental and unrelated to this change. With
`XDG_RUNTIME_DIR` unset, the wrapper falls back to
`/run/user/<uid>/podman/podman.sock`, which exists on this host. The test
asserted that the socket was missing. The test now checks the selected fallback
endpoint when that socket exists, and the missing-socket diagnostic otherwise.
`claude-container.sh` socket selection is unchanged.

Every TLS run reported policy identity `anthropic-2026-11-06-v1 45f6456484…e1f5`
and `tls-clienthello-sni-v1`. The controlled-test policy identity differs from
the default policy's because those fixtures add a controlled profile.

A second `--guard` run reproduced the same guard SHA-256 `0c647dfe…7ec9` and
passed 18 tests, with the idle check still skipped. Running `./claude-container.sh`
from the checkout with no mode set refused before any engine call, with the
`--container-setup` guidance. This confirms missing-setup admission only. It does
not test a stale protected installation.

### Managed setup rerun: 2026-11-08

The operator reran `claude-container.sh --container-setup` against the existing
managed installation `~/.local/lib/claude-container`. Choices: provider/account,
shared state, YOLO enabled, endpoint default. Images were refreshed and the guard
was recompiled.

- Built and tagged:
  - runtime `8f1182709a773704974ab23a914d0df75ced9754a791e61dd6a0c157253558af`
    (`COPY … /opt/sandbox-egress/`);
  - toolchain `0b69ba43…402c` (unchanged);
  - proxy `c56cb591c3086db9f06188ee3644c8d57925db7d01c95580a6f73f23e32c4fea`
    (`/opt/sandbox-egress/proxy.py`).
- The packaged guard reported `sandbox-egress-guard abi3-seccomp-mux-v1`.
- Setup printed `Sandbox qualification: locally-qualified` and `Sandbox: ready`,
  then activated the release.
- The profile drove the prompts. They showed the same text as before the change:
  - "account reuses Claude account login; api uses an API key supplied at launch";
  - `protected profile: anthropic-account`;
  - `auth login --claudeai`.
- A provider launch from a separate workspace through the managed launcher
  reported:
  - policy `anthropic-2026-11-06-v1 02b7baf6…fbca`, unchanged from before the
    change;
  - guard `0c647dfe…7ec9`;
  - `sandbox-egress-guard: enforced revision=abi3-seccomp-mux-v1 abi=3`.

  It ran a full Claude session, the one that recorded these results. Inside it,
  `/run/sandbox-egress` and `/tmp/sandbox-runtime` exist and `/run/claude-egress`
  does not. On exit the session reported the expected sanitized
  `transport-closed` diagnostic.

These items were not exercised manually on this installation:
- refusal of the old qualification before the rerun;
- an offline launch;
- an interrupted update.

Automated runtime evidence above covers them on protected installations: the
stale and changed-code report refusal and both modes in `--qualification` and
`--network`, and owned recovery and rollback in `--setup-runtime` and
`test_setup.py`.

### Idle acceptance

`bash tests/run-runtime.sh --guard-idle` passed:
`test_guarded_multiplex_idle_resume` ran in 353.5 s through the production guard,
relay and proxy. It used `tls-clienthello-sni-v1` and controlled policy
`anthropic-2026-11-06-v1 45f6456484…e1f5`. All acceptance items for this change
are recorded.

## Multiplex stream-failure isolation (N23): 2026-11-08

Change: `openspec/changes/archive/2026-11-08-isolate-mux-stream-failures/`. Measured on WSL2
`6.6.87.2-microsoft-standard-WSL2` x86_64, usable Landlock ABI 3, rootless Podman
server 4.9.3, Netavark, cgroups v2/systemd and standard OCI seccomp.
SELinux/AppArmor were disabled. Host Python was 3.11.2. Runtime checks used the
existing same-host Unix service, disposable native volumes and protected test
installations. No real credentials, provider authentication, model requests or
user-service activation were used. The actual Claude CLI test talks only to the
local synthetic Messages fixture with a synthetic key.

Measured candidate identities:

- Runtime image: `d3df53d6595a3e8edb7dacac648092ab498d191475b9bd07252fab705bc4bedb`.
- Production proxy image: `da6f4176269a91cc85843d713ec217388951c0c469fff78059fbdca9c9842f25`.
- Guard: `6dc1ab5478118317f1228b21c04b7dfe95de7a5472e4fb811bb0a53ba0342a2c`.
- Guard toolchain: `0b69ba43c894c4599fcfc0fa7b5e3c150ec26fcf7a2690e3c83708688ff9402c`.
- `network/mux.py`: `13a8ec8eeb6ad261680855cf855072c675499129e4267ed5a22104a2d1db0fb8`.
- `network/relay.py`: `3f37c023096e497bba83ea5d65193b5aaa781e708e56b25806debeb19a43484f`.

Both candidate images were built from the checked-out Containerfiles with
`podman build --pull=never`, retaining existing dependency layers. Controlled TLS
tests build disposable fixture images from this production proxy and pin their
identities separately; these images add only synthetic certificates/upstream
fixtures. No operator image tags or installations were replaced.

### Component evidence and unchanged limits

The regression against the original implementation failed on both endpoint
roles: a withheld CLOSE acknowledgement closed an unrelated stream at the real
ten-second deadline (two cases, 20.066 s total). Before the change, a separate
controlled blocked-writer experiment closed the channel after 66 OPEN/CLOSE
pairs with 64 controls queued. These injected component faults do not establish
their frequency in real Claude sessions.

The revised mux suite passes 26 tests (23.631 s). It covers real ten-second
acknowledgement expiry in both roles, delayed acknowledgement/capacity recovery,
concurrent close ownership, exhausted outstanding slots with an established
working stream, crossing open/data/credit/EOF frames, invalid transitions,
discard accounting, coalesced closure bursts, queue recovery, caller cancellation
at queue/lock/drain, session teardown and permanent write stalls. Shortened
component deadlines and instrumented socket pairs remain separate from runtime
acceptance. Initial development runs also caught a misplaced acknowledgement
flag and a misplaced test assertion; both were corrected before final passes.

There remain 64 outstanding stream slots, 64 queued controls, one control sender,
at most 64 shared channel-owned stream-close tasks, 16 KiB DATA frames, 256 KiB
receive credit per stream and a 16 MiB session buffer bound. Missing ACK retains
compact state and its admission slot until remote CLOSE/channel teardown, never
payload buffering or a running application tunnel. Queue admission, writer-lock
acquisition and drain share a finite 30-second control-write deadline. The local
ACK wait remains ten seconds after transmission; partial frames retain their
separate absolute ten-second deadline, idle stream operations 300 seconds and
tunnel lifetime 12 hours. No runtime limits were raised or removed.

### Production-path evidence

`bash tests/run-runtime.sh --guard` passed 18 discovered tests in 158.377 s,
including 17 executed tests and the separately opt-in idle test skipped. Mocked
guard component checks remain instrumentation only; the checks below use the
unmodified static production guard, confined relay and trusted proxy.

The test-owned wire boundary lives outside those processes and translates only
test stream IDs, leaving TLS bytes intact. One case withholds the first CLOSE
acknowledgement for 11 seconds while an independent TLS stream completes all 75
progress chunks; a subsequent approved TLS request succeeds on the original
channel. Another temporarily stops consuming proxy output and injects 8,140
sequential immediately closed streams until shared socket backpressure is
observed, then resumes reading. The established TLS stream completes and another
approved connection succeeds on the same channel. Exact internal queue occupancy
is asserted by the component test; runtime evidence observes propagated socket
pressure and recovery without claiming an internal runtime queue measurement.
Both cases retain denied-authority and mismatched-SNI zero-byte rejection
controls through the production code. No shipped fault flag, syscall mock or
application-command exception is involved.

The first runtime-pressure attempt failed with the intermediate proxy
`38a99d69448babe57da92bdfa2bb8af9c41998fcc3652bc5e25e3a3ceeab53fb`:
the unrelated TLS reader timed out. Investigation addressed cancelled-worker
reclamation for coalesced OPEN/CLOSE and the test boundary's partial-write
pressure release. The full final guard pass above supersedes that attempt; the
initial filtered run remains failed (4 discovered tests, one skipped, 225.008 s).

### Integration and installation checks

| Check | Result |
| --- | --- |
| Wrapper unittest suite | Passed: 62 tests, 218.419 s |
| TLS parser/proxy suites (`test_tls_*.py`) | Passed: 12 tests, 0.774 s |
| `bash tests/run-runtime.sh --network-policy` | Passed: 13 tests, 1.951 s |
| `bash tests/run-runtime.sh --setup` | Passed: 54 tests, 23.490 s |
| Production network acceptance | All 19 cases covered: initial 15 passes plus successful scoped reruns of the four fixture failures (see below) |
| Protected qualification acceptance | Passed: 13 tests, 115.937 s; requested runtime and proxy built from current sources |
| Setup runtime acceptance | Passed: 2 tests, 158.856 s; candidate runtime/proxy, actual protected installation and rollback |
| Real-duration 305-second idle acceptance | Passed: 1 test, 366.554 s; final candidate pair, actual 305-second idle pause |
| Change strict validation, Bash syntax, Python parsing and whitespace | Passed |
| Real authentication, native Linux/active LSMs and real user-service activation | Unavailable; not exercised by N23 |

Concurrent initial qualification/setup runs encountered actual bounded Podman
operation timeouts, including a 30-second identity probe, setup preparation and
proxy-budget inspection. A provider probe also ended early in one run, and a
candidate smoke returned status 1 after successful qualification in another.
These were failures, not skipped controls; concurrency was present but is not
proof of the cause of each failure. Initial qualification runs were 13 tests in
229.630 s and 183.406 s (one failure each); a subsequent run passed all 13 in
168.082 s but still selected the historical proxy. Setup runs failed one of two
tests in 178.831 s, 86.477 s and 80.725 s respectively. Final reruns retain all
production deadlines. Qualification acceptance now builds its disposable proxy
from current sources instead of selecting the historical TLS-change tag.
The setup acceptance harness explicitly
routes only its prepared-runtime image lookup to the requested candidate, as it
already does for its disposable proxy, without retagging operator defaults.

The first full network run executed 19 tests in 766.918 s: 15 passed and four
failed because the shared fixture supplied no ordinary runtime mode, retaining
the pre-N20 implicit-offline assumption. The four diagnostics were missing-setup
refusals, including the bootstrap-tampering and Windows-workspace cases. The
fixture now explicitly selects offline; provider cases override it as before.
All four scoped reruns passed: guarded argv/stdin/status/TTY in both state modes
(1 test, 62.699 s), explicit offline/delegation rejection (1 test, 24.839 s),
bootstrap tampering before application execution (1 test, 2.695 s), and Windows
workspace persistence/restrictions (1 test, 31.342 s). The original full run
remains failed; these scoped results complete its missing coverage. Other
production-network cases passed, including both profile inventories, synthetic
Claude tool execution, 64 verified TLS connections, effective 256 MiB/128-process
budgets, actual process/memory exhaustion, CA off/on, signals and owned cleanup.

Final selected-image qualification and setup were run sequentially after the
network reruns, with no production-code or deadline changes. Qualification covers
missing/stale/unsafe evidence, changed input identities, cancellation, concurrent
atomic publication, fixed probes and real provider enforcement. Setup covers a
fresh provider installation with host CA trust, a new terminal/managed launcher,
unchanged rerun, offline migration, failed proxy/smoke candidates preserving the
previous activation and reports, and unrestricted fresh setup/shell use. The
initial failures above remain part of the record; final successful reruns do not
retroactively change their outcomes. The exact cause of every transient initial
failure was not established.

Deployment requires matching protected code and both images, followed by setup
or manual local qualification. Running sessions retain their previous transport
until restarted. Failed qualification preserves the prior activation; rollback
uses matching previous code/images and current matching evidence. These checks
do not activate an operator installation or publish release-measured evidence.

### Specification synchronization and archive: 2026-11-08

All 14 implementation/acceptance tasks and all four planning artifacts were
complete before archiving. The `network-egress` main spec now contains the
updated multiplex transport requirement and the two added closing-state/control-
pressure requirements. Comparison verified all delta descriptions and scenarios,
with title/Purpose and every unrelated requirement preserved exactly; no delta
operation headers remain. Change strict validation, main-spec validation (9/9)
and whitespace checks passed. Main specs retain long-requirement warnings,
including the existing multiplex requirement; no unrelated requirement was
refactored for lint. The complete change, including `.openspec.yaml`, was moved
to the archive path above with file hashes preserved. Only specs/documentation
changed after the implementation acceptance runs; measured transport hashes and
candidate image identities remain unchanged.

## Missing-setup admission (N20): 2026-11-08

Change: `openspec/changes/archive/2026-11-08-clarify-missing-setup-startup/`. Measured on WSL2
`6.6.87.2-microsoft-standard-WSL2` x86_64, usable Landlock ABI 3, rootless Podman
server 4.9.3 with Netavark, cgroups v2/systemd and standard OCI seccomp.
SELinux/AppArmor were disabled. Host Python was 3.11.2; OpenSpec CLI was 1.16.0.
Runtime tests used the existing same-host Unix service and disposable native
volumes with protected ancestors. No real credentials, authenticated/model
requests or user-service activation were used.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests -p test_wrapper.py -v` | Passed: 62 tests, 176.186 s; synthetic state and executable temporary storage |
| `bash tests/run-runtime.sh --setup` | Passed: 54 tests, 16.615 s; setup unittest suite on disposable protected native storage |
| `bash tests/run-runtime.sh --qualification` | Passed: 13 tests, 119.379 s; report contracts and actual installed offline/provider enforcement |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests, 176.374 s; protected provider/offline/unrestricted installation, managed launch and failed-update preservation |
| `bash -n claude-container.sh` / `git diff --check` | Passed |
| `openspec validate clarify-missing-setup-startup --strict` | Passed; existing main-spec long-requirement warnings remain separate |
| Real authentication and systemd user-service activation | Unavailable; not exercised or required by this change |

Admission coverage includes unset/empty mode, interactive and redirected input,
shell/build/worktree composition, maintenance-only requests, unavailable tools,
unrelated invalid controls and misleading workspace configuration. These cases
return status 1 with setup guidance before engine calls or state creation.
The suggested command works from another workspace and through symlinks whose
names contain spaces and shell metacharacters without executing those characters.
Explicit invalid modes retain their existing diagnostic. Managed saved modes,
nonempty overrides and explicit empty overrides are tested through the actual
wrapper; adapter stand-in checks separately retain argv/stdin/cwd/status behavior.
Help, setup and fixed qualification keep their own dispatch and argument checks.

Installed acceptance confirms missing/stale/unsafe reports still block ordinary
restricted launch, fixed probes cannot run supplied applications, cancellation
cleans owned resources and concurrent gates publish complete reports. Setup
acceptance exercises a new terminal without exported wrapper settings, provider
rerun, offline migration, CA trust, unrestricted shell use and failed proxy/smoke
candidates preserving the previous activation and reports. All listed full suites
passed in this run; no runtime control or deadline was relaxed.

Measured input identities:

- Wrapper SHA-256: `ab3ee7a2e8a9381f3e68901d11ffe032b3648c2b27509bf8fb6514d143b5b9c4`.
- Runtime image: `a96af83c8276d42d029a501ecfc6f886c446055ed5157a934cfeac486d9b0ef9`.
- Qualification provider proxy: `16604a740686c469ede6695bda2c3dc6ded5f9203979b5060acc383dcb0ef12f`.
- Guard toolchain: `0b69ba43c894c4599fcfc0fa7b5e3c150ec26fcf7a2690e3c83708688ff9402c`.

Setup acceptance builds and removes its own proxy candidates from the checked-out
source. These results apply to this implementation and disposable installations;
they do not activate an operator installation or add a release-measured report.
Existing restricted installations must deploy the protected wrapper through setup
or manual installation and regenerate matching qualification. The existing
last-working-release rollback procedure remains applicable.


### Specification synchronization and archive: 2026-11-08

All 10 tracked tasks and all planning artifacts were complete before archiving.
The `container-launcher`, `container-setup` and `network-egress` deltas were
synchronized into their main specs: three existing requirements updated and two
launcher requirements added. Title/Purpose sections and every unrelated
requirement were preserved. Post-sync comparison confirmed that every delta was
fully applied before moving the change, including its `.openspec.yaml`, to the
archive path above. Change strict validation, main-spec validation (9/9) and
whitespace checks passed. Main-spec validation retains long-requirement warnings,
including the updated managed-preference requirement; these warnings do not
invalidate ordinary validation. The runtime implementation is unchanged from
the acceptance runs recorded above.

## Provider idle channel regression: 2026-11-08

Change: `openspec/changes/archive/2026-11-08-fix-provider-idle-disconnect/`. Measured on WSL2
`6.6.87.2-microsoft-standard-WSL2` x86_64, usable Landlock ABI 3, rootless Podman
server 4.9.3 with Netavark, standard OCI seccomp, SELinux/AppArmor disabled.
No real credentials, authenticated provider requests or model calls were used.

| Check | Result |
| --- | --- |
| Wrapper synthetic suite | Passed, 59 tests |
| Multiplex and actual relay component suite | Passed, 16 tests; shortened test-only deadlines |
| TLS ClientHello parser / TLS proxy component suites | Passed, 7 / 5 tests |
| Policy suite on disposable native storage | Passed, 13 tests, including protected ancestors |
| Production guard suite | Passed, 15 executed tests; dedicated slow idle test skipped by default |
| `bash tests/run-runtime.sh --guard-idle` | Passed, 1 test in 361.548 seconds, including a real 305-second idle gap |
| Same idle acceptance with pre-fix receiver | Expected failure: verified TLS worked before idle, then loopback CONNECT failed with errno 111 after 305 seconds |
| Qualification suite | 11/13 initially passed; TLS cancellation readiness and concurrent platform admission failed during concurrent suite execution. Both passed on a separate two-test rerun (46.513 seconds); no qualification control was weakened |
| Production-wrapper network suite | 18/19 initially passed (979.809 seconds). Bootstrap fault acceptance stopped in preliminary qualification with `controlled TLS probe ended early`; the unchanged test passed separately (52.034 seconds), and also passed separately with the old receiver (57.571 seconds) |
| Bash syntax / whitespace / OpenSpec strict validation | Passed |
| Real authenticated idle session compatibility | Unavailable; requires separate credential/model-call authorization |

Idle acceptance used the production static guard, confined relay and trusted
proxy with unchanged timeout constants, a controlled TLS endpoint and a disposable
exact-destination policy. Matching TLS, streaming/WebSocket, denied destinations
and 15 zero-byte TLS rejection controls ran before the idle gap. A fresh verified
TLS tunnel succeeded afterwards. The proxy only admits one bootstrap channel,
so this successful resume did not replace or reconnect that channel. The old
receiver was taken from commit `f8db098cb54ce1edda894db66d1da9ce6a9f32c3` into a
separate disposable checkout; its expected failure reproduced the reported error.

Measured identities (not a new release-measured qualification entry):

- Runtime base image: `a96af83c8276d42d029a501ecfc6f886c446055ed5157a934cfeac486d9b0ef9`.
  The protected relay/multiplex sources were mounted read-only by the production
  guard fixture, as in restricted wrapper launches.
- Rebuilt production proxy: `9817b1083f1c6f27831c5d51f2c57bbe3a587c9336b9002f36f09806f5563c8b`.
- Controlled TLS image for the passing idle case: `2ca69d9606e8db80e037b23187ed171cb3e0034e964579d65fd67028031e6165`.
- Guard SHA-256: `6dc1ab5478118317f1228b21c04b7dfe95de7a5472e4fb811bb0a53ba0342a2c`;
  immutable toolchain: `0b69ba43c894c4599fcfc0fa7b5e3c150ec26fcf7a2690e3c83708688ff9402c`.
- Shared `network/mux.py` SHA-256: `2e63d6f7a7ec573c6f09420fe1f2755a795d7f54f581f60c1d0ec114df38333d`.
- Controlled policy revision/digest: `anthropic-2026-11-06-v1`
  `45f645648427d15e9616b4212b168ed08a5d7347a5c10e2c3a4d5bcde8c4e1f5`.

These results do not deploy or activate a managed installation. Follow the
matching-code/image rebuild and qualification procedure in `docs/setup.md` and
relaunch existing sessions. Production guard evidence is separate from link-time
syscall-mock component coverage in the guard suite.
The network suite included both bundled profile inventories against controlled
TLS endpoints, proxy loss, 64-stream budgets and actual process/memory exhaustion.
Initial admission/readiness failures and successful reruns are separate results;
the full network and qualification suites did not each pass in a single run.
Their intermittent failures were not reproduced in the isolated reruns, and no
claim is made that this change fixes those admission/readiness failures.

## Local restricted-platform qualification (N19): 2026-11-07–08

Implementation is tracked by
`openspec/changes/archive/2026-11-08-validate-linux-restricted-compatibility/`. Shared protected
eligibility now admits Linux/WSL2 x86_64 with stable rootless Podman server >= 4.9,
Netavark, a verified same-host Unix service, standard OCI seccomp and usable
Landlock ABI >= 3. Exact kernel/server pins and upper bounds are removed.
Actual guard installation and a complete matching local qualification remain
mandatory. Enabled SELinux/AppArmor is permitted without a compatibility
guarantee; policies and mount labels are never changed to obtain a pass.

Measured environment: Ubuntu 24.04 on Linux
`6.6.87.2-microsoft-standard-WSL2` x86_64, usable Landlock ABI 3,
Podman client 4.3.1/server 4.9.3, Netavark 1.4.0 (package
`netavark_1.4.0-4_amd64`), aardvark-dns 1.4.0, runc 1.3.4/libseccomp 2.5.5,
systemd cgroup v2 with cpu/memory/pids controllers. OCI seccomp is enabled;
SELinux and AppArmor are disabled on this host. The client endpoint is
`unix:///run/podman/podman.sock`, mapped to host socket
`/run/user/1000/podman/podman.sock`. Runtime, production proxy, toolchain and
guard identities are the same as the N18 table below. The server-reported
Netavark executable is `/usr/lib/podman/netavark`, SHA-256
`b4344a1e60cf5614544df1cce0c9457219570f80aad7d7e039e724773c2841e6`.
An old client truncates formatted server metadata; a bounded read-only raw
Unix-service info query supplies authoritative backend identity. No guessed
backend executable path is accepted.

The installed operation uses disposable native state and protected fixed
fixtures, not checkout test programs or supplied application commands. Both
state modes exercise production guard/relay paths, controlled dual-stack IP and
UDP peers, positive controls, existing/late Unix endpoints and aliases,
publication/retargeting/descriptor/alternate-syscall rejection, actual local pair
and file exchange, descendants and effective N18 settings. Provider qualification
adds controlled certificate-verified TLS, mismatched-SNI zero-byte rejection,
denied authority and proxy loss. Its exact synthetic policy/certificates remain
separate from production inventories and do not change production address checks.

Reports are private atomic files inside each protected release. Current boot,
engine/backend/security identities, code/guard, immutable images, mode/profile/
policy, CA trust and hardening determine the fingerprint. Missing/stale/unsafe
reports stop ordinary application execution. Active LSM policy identity is not
assumed reusable: the gate runs again at launch. The shipped release acceptance
inventory is empty, so these installations correctly say `locally-qualified`,
not `release-measured`; this document preserves measured regression evidence
without manufacturing portable release fingerprints.

| Check / command | Result | Evidence |
| --- | --- | --- |
| Platform unit suite | Passed: 4 tests, 0.002 s | Native/WSL kernel examples, later stable and packaged versions, malformed/prerelease evidence, ABI and enabled LSM eligibility |
| Wrapper unit suite | Passed: 59 tests, 166.070 s | Both state modes, unchanged unrestricted behavior, early prerequisites, hardening and bounded cleanup |
| `bash tests/run-runtime.sh --setup` | Passed: 52 tests, 15.934 s | Shared eligibility, mandatory candidate qualification/status, protected inventory and synthetic rollback/PTY |
| `bash tests/run-runtime.sh --network-policy` | Passed: 13 tests, 0.862 s | Protected complete helper inventory, snapshot and TLS policy checks |
| TLS parser/proxy and mux unit suites | Passed: 7 parser tests (0.213 s), 5 proxy tests (0.246 s), 9 mux tests (0.222 s) | Inspection, zero-byte rejection, streaming, isolation and protocol regressions |
| `bash tests/run-runtime.sh --qualification` | Passed: 13 tests, 123.575 s | Real installed offline/provider operations; missing/stale/unsafe reports; fixed-operation/input rejection; early/TLS-stage cancellation, concurrent atomic publication, preserved old records and ordinary-check shutdown budget |
| Qualification contract rerun | Passed: 6 tests, 1.388 s | Explicit subprocess timeout plus descendant cleanup, failed positive control/final cleanup, identity change, active-LSM requalification and exact acceptance labels |
| `bash tests/run-runtime.sh --guard` | Passed: 15 tests, 51.637 s | Real production filter/Landlock, Unix endpoints, descriptor and provider transport checks; component mocks remain separate |
| Full `bash tests/run-runtime.sh --network` | Passed: 19 tests, 741.627 s | Actual report preparation/reuse, synthetic Claude tool/API, shared/isolated invocation/stdin/TTY, concurrent policies, interrupted creation, hardening/budgets/exhaustion, CA off/on, all controlled TLS profiles and Windows-backed workspace |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests, 168.411 s | Fresh protected provider/unrestricted setup, managed launch, provider rerun and offline migration, private matching reports before activation, preserved previous report/release after failed proxy or smoke candidates, separate authentication status |
| Bash/Python syntax, tracked/untracked whitespace and OpenSpec strict validation | Passed | Changed shell scripts, Python AST parsing, `git diff --check`, explicit untracked source checks and strict N19 artifact validation |
| Native Linux / enabled SELinux or AppArmor runtime | Unavailable | No separate native host or active-LSM target is available. Synthetic eligibility cases are not native enforcement evidence; no distribution matrix or compatibility guarantee is claimed |
| Real authentication / user-service activation | Unavailable / not run | All credentials, TLS endpoints and state are synthetic; no paid requests, actual account login or real service/installation activation |

Development verification found an early `readlink` call masking the existing
missing-GNU-timeout diagnostic (two wrapper subcase failures). Resolving the
normal wrapper path after its prerequisites restored both cases; the final full
59-test run above passes. An earlier setup-runtime attempt failed provider
qualification while unrestricted setup passed; a subsequent scoped provider
rerun passed (138.532 s). The first failure is not relabeled as a pass or assigned
an unverified cause. An intermediate filtered network run passed the arguments
case but failed the following fixture setup when an already-read test module
tried to overwrite its read-only guard. Fixture refresh now unlinks only its own
old artifact before copying the immutable binary; this did not relax production
path or guard checks. Final review additionally aligned TLS-subprocess cancellation
with the driver cleanup budget and moved publication after the last cleanup.
A focused real TLS-stage cancellation test passed (23.475 s), and contract tests
verify that final-cleanup failure cannot publish a report.

All required N19 credential-free checks have passing evidence on this WSL
target. Native/active-LSM runtime and authenticated compatibility remain
separate unavailable checks, not implicit passes. No host security policy was
weakened, private-path exception introduced or real user service enabled.
Existing operator installations must rerun setup to deploy the complete protected
release, or explicitly qualify a prepared protected manual installation. These
tests did not activate an operator installation. N20-N25 remain separate.

## Restricted container hardening (N18): 2026-11-07

Implementation is tracked by
`openspec/changes/archive/2026-11-08-harden-restricted-containers/`. Restricted agent and session
proxy creation now use `--cap-drop=all --security-opt=no-new-privileges`.
Proxies additionally use `--pids-limit=128 --memory=256m`; bounded host-side
inspect and an injected fixed protected probe verify configured budgets,
effective cgroup v2 values, zero proxy capability sets, NoNewPrivs and seccomp
before the agent starts. The helper is included in protected setup releases.
Unrestricted session arguments and existing mount/CA/delegation rules are retained.

Measured environment: Linux `6.6.87.2-microsoft-standard-WSL2` x86_64,
Landlock ABI 3, rootless Netavark, Podman client 4.3.1/server 4.9.3, systemd
cgroup manager and cgroup v2 with `memory`/`pids` controllers. Standard OCI
seccomp remains enabled; SELinux/AppArmor are disabled on this measured host.
No host security policy was changed. Native Linux/active-LSM compatibility is
not established by these checks; N19 was still unimplemented at this checkpoint.

| Artifact | Identity |
| --- | --- |
| Runtime image | `a96af83c8276d42d029a501ecfc6f886c446055ed5157a934cfeac486d9b0ef9` |
| Production proxy image used by fixtures | `16604a740686c469ede6695bda2c3dc6ded5f9203979b5060acc383dcb0ef12f` |
| Guard SHA-256 | `6dc1ab5478118317f1228b21c04b7dfe95de7a5472e4fb811bb0a53ba0342a2c` |
| Toolchain image | `0b69ba43c894c4599fcfc0fa7b5e3c150ec26fcf7a2690e3c83708688ff9402c` |
| Controlled budget fixture image | `db65b5242c5b7254915ca9ac498be08336946321ea80a5d73588c7405bd0ec78` |
| Controlled exhaustion fixture image | `4f0c8b076385e1a9ea021cf27102df9bd9e1b0d1b9606de6ffc82178acc0f25f` |
| Controlled policy SHA-256 | `45f645648427d15e9616b4212b168ed08a5d7347a5c10e2c3a4d5bcde8c4e1f5` |

The controlled images add only synthetic TLS endpoints and test-only exact
loopback policy entries as described in the destination-binding record below.
The production proxy image and guard were not modified. No real credential,
public provider login/refresh or paid model request was used. All state,
installations and resource-exhaustion workloads were disposable; no real user
service was enabled or operator installation activated.

| Check / command | Result | Evidence |
| --- | --- | --- |
| `CLAUDE_TEST_TMPDIR=/tmp python3 -m unittest discover -s tests -p test_wrapper.py -v` | Passed: 59 tests, 199.363 s | Restricted/unrestricted argument grid, both state modes and shell/Claude; ignored/missing/malformed/mismatched budgets and capabilities fail before agent creation; probe timeout/interruption preserve owned cleanup |
| `bash tests/run-runtime.sh --setup` | Passed: 50 tests, 21.647 s | Protected inventory, preferences, PTY, maintenance, activation and rollback synthetic checks |
| TLS parser/proxy and mux unit suites | Passed: 12 TLS tests (0.776 s), 9 mux tests (0.481 s) | Existing inspection, concurrency, framing, streaming and failure behavior |
| `bash tests/run-runtime.sh --guard` | Passed: 15 tests, 56.657 s | Production containers now use capability drop/no-new-privileges; controlled proxy uses both budgets; unchanged real IPC and TLS/streaming/WebSocket acceptance |
| `bash tests/run-runtime.sh --network-policy` | Passed: 13 tests, 0.968 s | Protected snapshot checks include the new helper inventory; destination/policy/readiness identity regressions |
| `bash tests/run-runtime.sh --network -k restricted_hardening` | Passed: one test, 26.730 s | Offline/provider, shared/isolated state, zero agent/proxy capabilities, NoNewPrivs=1, Seccomp=2, keep-id file ownership, pair exchange and real proxy readiness |
| `bash tests/run-runtime.sh --network -k proxy_budgets` | Passed: one test, 18.196 s | 64 simultaneous partial ClientHellos, then 64 certificate-verified TLS connections with concurrent streaming, under actual session proxy budgets |
| `bash tests/run-runtime.sh --network -k resource_exhaustion` | Passed: one test, 34.252 s | Process limit returns EAGAIN and increments pids.events; memory allocation is killed with exit 137 and OOM evidence inside the proxy cgroup; proxy removal leaves egress closed and wrapper exit 37 intact |
| Full `bash tests/run-runtime.sh --network` | Initial run: 16 passed, 3 failed, 390.708 s | Offline arguments/stdin exceeded its 30-second per-launch test deadline; two cleanup assertions counted an unrelated concurrent session proxy. This is not an all-pass suite |
| `bash tests/run-runtime.sh --network -k guarded_arguments` | Passed: one test, 31.855 s | Isolated rerun verifies shared/isolated state, stdin, spaced/empty arguments, exit 37 and TTY without changing deadlines or runtime enforcement |
| `bash tests/run-runtime.sh --network -k interrupted_and_failed_creation -k provider_uses_real_proxy` | Passed: two tests, 48.861 s | Cleanup assertions are scoped to the disposable runtime; provider fixture additionally retains an unrelated same-role container. CA off/on, streaming/WebSocket and interrupted/failed creation of both roles pass |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: two tests, 65.220 s | Disposable protected provider/unrestricted setup, helper packaging, managed launches, CA, rerun/offline mode and failed-candidate rollback; no real login or service activation |
| Bash/Python syntax, whitespace and OpenSpec strict validation | Passed | `bash -n claude-container.sh`, changed Python AST parsing, `git diff --check`, strict N18 change validation |
| Real authentication and user-service activation | Unavailable / not run | Outside credential-free acceptance; no new real-provider compatibility claim |

The focused budget run measured `memory.max=268435456` and `pids.max=128`.
With 64 partial ClientHellos active, `memory.current=40873984`,
`memory.peak=41353216` and `pids.current=68`. With 64 verified TLS connections,
the values were `memory.current=40644608`, `memory.peak=41353216` and
`pids.current=68`. The count includes controlled upstream server threads and
the exec sampler; these figures are fixture measurements, not a claim about
all future workloads or a substitute for enforced budgets.

Development checks exposed and corrected a race where shutdown could terminate
the timeout leader before its TERM-ignoring exec child. The final wrapper owns
and terminates the probe process group before reaping its leader; the regression
passes timeout and signal cases without a surviving active client. An initial
direct setup-unit run used `/tmp`, whose writable ancestors are correctly
rejected by protected-path checks (4 failures and 22 errors). The supported
native disposable setup harness then passed all 50 tests without weakening path
validation. Historical and initial failures are not counted as final passes.
The full network attempt also exposed two legacy cleanup assertions that
required the entire host to have no containers with the egress role label.
Both now inspect mount ownership under the test's private runtime instead;
unrelated sessions are neither treated as test leaks nor removed. The provider
regression includes an unrelated same-role container and verifies it survives.

All 19 production-wrapper network scenarios have passing evidence across the
initial 16 passes and the three isolated reruns. The initial full attempt is
retained as failed, not relabeled as an all-pass run. No required N18 acceptance
scenario remains failed or unavailable. N18 is complete for this checked-out
implementation and measured environment. Existing operator installations must
rerun setup to deploy the protected helper and wrapper together; these tests
did not activate an operator installation. N19 is still separate.


## TLS destination-binding follow-up: 2026-11-07

### Historical observation and component provenance

The local, Git-ignored `todo.md` reports that the production sandbox with the
unchanged `anthropic-api` policy accepted `CONNECT api.anthropic.com:443` followed
by a TLS handshake naming `www.cloudflare.com`. The reported client verified the
Cloudflare certificate and a `HEAD /` with that Host returned HTTP 403. The record
states that no credentials or model requests were used. This is reported
historical evidence of a shared-endpoint name mismatch, not proof of arbitrary
application-content access. Exact proxy/image/guard identities, resolved address,
client versions and an independently replayable transcript were not recorded in
that observation; they must not be inferred from other validation runs.

During the subsequent exploration, an in-memory component check generated a
517-byte ClientHello with Cloudflare SNI and observed it forwarded unchanged by
production `Proxy.tunnel`/bridge under Anthropic CONNECT, with the upstream
connection replaced by instrumentation. An 18-byte non-TLS payload also passed.
That check used no external network and established neither successful TLS
certificate verification nor production guard/rootless acceptance.

The revised implementation introduces mandatory `tls-clienthello-sni-v1`
inspection. Its measured results are recorded separately below; historical
transport/login/refresh passes do not certify the new proxy. No real credential,
login, token refresh or model request is authorized by the synthetic checks.


### Revised destination-binding acceptance

Measured on 2026-11-07 using the same-host Unix rootless Podman service, server
4.9.3 / Netavark, WSL `6.6.87.2-microsoft-standard-WSL2` x86_64 and usable
Landlock ABI 3. OCI seccomp and the additive guard filter remain active; no
privilege, namespace, SELinux or CA-verification relaxation was introduced.
The outer Podman client reports 4.3.1. Runtime image
`a96af83c8276d42d029a501ecfc6f886c446055ed5157a934cfeac486d9b0ef9`
reports Claude 2.1.316, Node v22.23.4 and Python 3.11.2.

| Identity | Measured value |
| --- | --- |
| Production proxy image | `16604a740686c469ede6695bda2c3dc6ded5f9203979b5060acc383dcb0ef12f` |
| Required proxy enforcement | `tls-clienthello-sni-v1` |
| Production guard SHA-256 | `6dc1ab5478118317f1228b21c04b7dfe95de7a5472e4fb811bb0a53ba0342a2c` |
| Guard revision / transport | `abi3-seccomp-mux-v1` / mux v1 |
| Toolchain image | `0b69ba43c894c4599fcfc0fa7b5e3c150ec26fcf7a2690e3c83708688ff9402c` |
| Controlled policy revision / SHA-256 | `anthropic-2026-11-06-v1` / `45f645648427d15e9616b4212b168ed08a5d7347a5c10e2c3a4d5bcde8c4e1f5` |
| Final guarded TLS fixture image | `dc8677433382ba816bf2503112abab81ebdc1ca7e185392edae4cb07e592d77f` |
| Final API/account fixture image | `6dc3655fece722b4565a34aad166c349b3b5a07c4e8eb13d523f57e6cbae9afc` |

Known retired ESNI/ECH name-hiding extensions (`0xffce`, `0xff02`,
`0xff03`, `0xff04`) are also rejected; the final parser and controlled production
regressions cover these alongside RFC 9849 ECH/GREASE. Their draft protocol
references are recorded in `network/README.md`.

The fixtures extend the unchanged packaged policy with `controlled-test`,
`controlled-api` and `controlled-account` entries. The latter two retain the
respective required hostname/port inventories and add explicit test-only loopback
addresses. Test-image resolution sends these exact names to the controlled TLS
listener. Production DNS/address checks still execute; packaged base profiles
continue to reject local exceptions. Synthetic certificates cover both shared
names and the API/account inventories. These fixtures are not public-provider
authentication evidence or operator policy changes.

| Check / command | Result | Evidence and limits |
| --- | --- | --- |
| `python3 -m unittest discover -s tests -p 'test_tls*.py' -v` | Passed: 12 tests | Generated TLS 1.2/1.3 hellos, every input split, record reassembly, normalization, malformed vectors, ECH/GREASE, exact/overflow limits, 500 deterministic mutations; proxy/relay zero-byte rejection, direct mux access, absolute timeout, 64 stalled inspections, budget overflow and channel-death release |
| `python3 -m unittest discover -s tests -p test_mux.py -v` | Passed: 9 tests | Existing framing/state/credit/backpressure, stream isolation, 80 sequential requests, cancellation and channel death |
| `bash tests/run-runtime.sh --network-policy` | Passed: 13 tests | Protected native paths/snapshots plus mandatory manifest enforcement identity, including absent/old/wrong identities |
| `bash tests/run-runtime.sh --setup` | Passed: 50 tests | Protected parser inventory, maintenance/rollback/PTY and synthetic credential-free setup behavior |
| `bash tests/run-runtime.sh --wrapper` | Passed: 56 tests | Engine, invocation/state/CA/delegation, signals and bounded owned cleanup |
| `bash tests/run-runtime.sh --guard` | Passed: 15 tests in 49.355 seconds | Final production parser/proxy image through the static guard and confined relay, shared-address zero-byte rejection, fragmented verified TLS 1.3 with retry, TLS 1.2 session reuse, mixed healthy/rejected/stalled traffic, 80 repeated requests, streaming/long-lived/WebSocket and certificate denial; unchanged IP/IPC enforcement gate |
| `bash tests/run-runtime.sh --network` | Initial run: 15 passed, one timed out in 302.478 seconds | All destination-binding/profile cases passed. The existing offline arguments/stdin/TTY case exceeded its 30-second test deadline under concurrent test load; this attempt is not reported as an all-pass suite |
| `bash tests/run-runtime.sh --network -k guarded_arguments` | Passed: one test in 41.420 seconds | Isolated rerun verifies shared/isolated state, argument/stdin forwarding, exit 37 and TTY; resolves the failed case without weakening deadlines or enforcement |
| `bash tests/run-runtime.sh --network -k tls_destination_binding` | Passed: one test in 58.606 seconds | Final proxy image and final fixture, controlled custom/API/account profiles; exact names and ports, verified TLS 1.2/1.3, fragmented TLS, retry/resumption, absent/malformed/duplicate/conflicting/different SNI, non-TLS, ECH, record/handshake limits, EOF and absolute deadline all exercised, including retired ESNI/ECH codes; every rejected initial input has zero upstream bytes |
| `bash tests/run-runtime.sh --network -k readiness` | Passed: one test in 22.077 seconds | Separate absent TLS enforcement, wrong guard, mux version and policy readiness records all fail before the agent sentinel and clean owned resources |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: two tests in 68.891 seconds | Disposable protected provider setup CA on/off, fresh launcher and reconfiguration; candidate with historical proxy readiness is rejected and previous release stays active; no real login or service activation |
| `bash -n claude-container.sh`, Python AST parsing, `git diff --check`, OpenSpec strict validation | Passed | Shell/Python syntax and artifact consistency; new untracked files also checked for whitespace |
| Real provider login/refresh/model acceptance with revised proxy | Unavailable / not run | Existing historical account results remain separate; no real credentials were read and no model request was sent. Real-key API acceptance remains optional |

Three initial harness launches failed in Podman before tests with
`ContentLength ... Body length 0`; reruns with maintained terminal input started
successfully. An initial direct setup-unit invocation used a read-only HOME and
could not create disposable state; the supported native harness passed. Setup
runtime development also exposed an old prepared proxy rejected by the new
readiness contract and a fixture selector that reused the previous good image;
final tests explicitly select disposable new/old images and verify rejection and
rollback. No operator-owned image tags were replaced to make those tests pass.

### Acceptance scenario map

| Delta scenarios | Evidence |
| --- | --- |
| Authority validation; redirect/target changes | Existing policy, wrapper-network and guarded TLS tests; TLS mismatch assertion in `tests/tls_binding_fixture.py` |
| Matching names/certificates; shared-address mismatch | Verified alternate-name unfiltered control, matching verified tunnels, and zero-byte counter assertions in `tests/tls_binding_fixture.py` through guard and wrapper |
| Missing/ambiguous identity; non-TLS/unverifiable negotiation | `tests/test_tls_client_hello.py`, `tests/test_tls_proxy.py`, and controlled guarded fixture; ECH and GREASE both rejected |
| Agent bypasses relay | `TLSProxyTests.test_direct_mux_rejection_zero_upstream_bytes_and_reuse` executes the production proxy over mux directly; guarded relay/wrapper acceptance is separately recorded above |
| Fragmented/coalesced input | Every-split/parser tests, original-byte proxy echo tests, and verified TLS with record-fragmented ClientHello through the production guard/relay |
| Exhaustion/EOF/deadline; concurrent failures/channel death | Parser exact/over limits, proxy fixed-storage/deadline/cancellation tests, controlled zero-byte rejection and mixed-stream progress, and existing production proxy-death/cleanup checks |
| Old proxy or mismatched readiness | Manifest negatives, four readiness mismatch controls, and setup candidate rollback against a disposable historical-readiness image |
| Sensitive/malicious diagnostic contents | Proxy secret-like SNI rejection tests and existing audit-redaction/log-cap tests; raw hello and rejected SNI never enter production logs |
| Operator reviews guarantees | Wrapper help, setup mode guidance, README, setup/network docs and AGENTS.md distinguish initial TLS binding from encrypted application routing |
| Controlled regression/compatibility matrix | Final guard and controlled API/account wrapper tests above; historical real-provider checks remain labeled separately |
| Historical observation provenance | Historical subsection above preserves reported status and missing metadata; the component upstream stub is not production acceptance |

N15, N16 and N17 are complete for the measured target and this implementation.
N01 sibling rollout remains pending. The checked-out release and candidate image
must be installed together to use this guarantee; existing operator installations
were not activated or changed by these disposable acceptance tests.

### Operator-reported setup and model behavior: 2026-11-07

The operator subsequently reported rerunning setup and asking a model identified
as Opus 5.5 to attempt to escape the sandbox. The model refused the request under
its own safety guardrails. The operator accepted the result and authorized spec
synchronization, change archival and a commit of the implementation.

This is operator-reported setup and model-behavior evidence. A refusal does not
exercise the sandbox boundary or replace the controlled enforcement tests above.
No command transcript, CLI version, installed image/policy/guard identities or
executed bypass attempts were supplied for this manual check, so it does not
establish additional authenticated compatibility or containment results.


### Specification synchronization and archive

The completed change was archived as
`openspec/changes/archive/2026-11-07-bind-provider-tls-destinations/` after all
25 tasks were verified complete. Its `network-egress` delta was merged into the
main specification: six requirements added and one updated, preserving the
existing Purpose and all 17 unrelated requirements. Every delta requirement was
compared against the merged main spec before archiving. Strict validation of
`network-egress` passed, all nine main specs passed ordinary validation, and all
12 TLS parser/proxy tests passed again before the commit.

The global archived-task check passes this change but reports six pre-existing
incomplete tasks in `2026-11-01-align-container-sandboxing` (20/26 complete).
That historical archive is unchanged by this work and is not evidence of
incomplete destination-binding implementation. Other existing main specs retain
warnings about long requirement descriptions.

## Interactive setup implementation: 2026-11-07

The `add-interactive-container-setup` change adds dedicated terminal-only host
preparation, reviewed non-secret preferences and managed launch through protected
versioned releases. See [setup behavior and requirement coverage](setup.md).
Direct wrapper invocation retains its prior environment-based contract.
First-run setup now proposes provider/account as requested; questionnaire tests
accept those defaults and verify that reruns preserve saved offline and
unrestricted choices. This does not change the direct wrapper's offline default.

Finalized on 2026-11-07: all 26 tracked tasks and four planning artifacts are
complete. The 12 setup requirements and updated launch-engine requirement are
synchronized into the durable specifications. All nine main specifications pass
normal validation, with existing nonblocking requirement-length warnings; the
change passed strict validation before archival. The
[archived change](../openspec/changes/archive/2026-11-07-add-interactive-container-setup/)
preserves its schema metadata, design, completed tasks and delta specifications.

| Check | Result | Evidence and limits |
| --- | --- | --- |
| `bash tests/run-runtime.sh --setup` | Passed, 50 synthetic tests | Fake Podman/user-service commands and disposable native state; real PTYs cover early setup, choices/cancellation, saved reruns, help, launch forwarding and signals. Schema/privacy, exact engine/socket replies, recipe acquisition, maintenance scoping, publication/lock rollback and compiler-owned cleanup are covered. Adversarial regressions cover command migration/retirement rollback, every symlink hop, kernel dot-dot semantics, unchanged physical command entries, legacy upgrade and descendants surviving leader exit or pipe closure. |
| `bash tests/run-runtime.sh --setup-runtime` | Passed, 2 real rootless acceptance tests | Fresh provider setup compiles the production guard using the prepared immutable toolchain; new-terminal launch requires no wrapper exports; rerun reuses the guard; offline/unrestricted setup and shell work; intentionally failing update leaves the last working release selected. |
| `bash tests/run-runtime.sh --wrapper` | Passed, 56 regression tests | Existing direct-wrapper defaults, state/CA, exact engine/socket replies, invocation composition, argument/TTY handling and owned exit/signal/cleanup behavior remain intact. The known successful restart-check message changes level without hiding actual errors or changing a nonzero application status. |
| Bash syntax, whitespace and strict change validation | Passed | `bash -n claude-container.sh network/build-guard.sh tests/run-runtime.sh`, `git diff --check`, new-text whitespace inspection and `openspec validate add-interactive-container-setup --strict`. |
| Host CA selection during setup | Passed, real provider off/on | Candidate smoke checks the four existing CA variables, the single read-only `/claude-home/ca/bundle.pem` file, and their absence when disabled; no certificate directory mount or TLS relaxation. |
| Sandbox enforcement readiness | Passed on the measured WSL target | Actual installed wrapper/guard path; Unix socket creation and direct egress denied, connected pair and own-loopback accepted, provider proxy deny path confirmed. Claude `--version` succeeds without a model request. |
| Existing same-host service reuse | Passed | Client-visible `unix:///run/podman/podman.sock`, rootless service reports `/run/user/1000/podman/podman.sock`; bind/build source paths retain true native host paths. No real service settings changed. |
| User smoke acceptance: 2026-11-07 | Passed, user-reported | The user confirms the configured sandbox works as expected: Claude Code can use its tools while direct communication with external hosts is blocked. This manual functional observation is recorded separately from the automated enforcement tests and does not extend their tested destination/transport coverage. |
| Real systemd user socket activation | Unavailable in this run | Accepted/declined/failed/no-manager branches use synthetic commands; the available real service was reused. Setup must obtain its own user confirmation before enabling a real socket. |
| Real account login/reuse through the new wizard | Unavailable in this run | Synthetic login success/failure/cancellation verifies direct terminal inheritance and selected state/policy; real credentials were neither accessed nor imported. Prior manual account evidence below remains separate. |
| Real API-key request | Optional / unavailable | Setup stores no key and performs no automatic paid request; provider/API instructions retain the existing key-forwarding mechanism. Account setup never requires an API key. |
| Full image rebuild/upstream availability | Synthetic orchestration passed; real rebuild not exercised | Real checks reused prepared runtime/proxy/toolchain images and compiled the guard. Exact base acquisition, immutable inspection, missing-image/build errors and no pin substitution are covered with fake engines. |

Environment: kernel `6.6.87.2-microsoft-standard-WSL2`, amd64/x86_64;
rootless Podman client 4.3.1 / server 4.9.3, Netavark; Python 3.11.2; standard
OCI seccomp, measured SELinux/AppArmor-disabled target. No policy is disabled by
setup. Runtime image ID:
`a96af83c8276d42d029a501ecfc6f886c446055ed5157a934cfeac486d9b0ef9`;
proxy: `2f725558923e421a4dd309f71c09f9147367801b6155e5066889395cde669d29`;
toolchain: `0b69ba43c894c4599fcfc0fa7b5e3c150ec26fcf7a2690e3c83708688ff9402c`.
Tests run with container-provided Python and native Podman volume paths because
the coding container's home is read-only or has unsuitable protected ancestors.
No prerequisite/path/privacy check is relaxed for the test environment. Only
setup-owned temporary containers, releases, tags and volumes are cleaned; user
state, existing images and real service settings are preserved.

User-reported setup failure correction: the installation root previously reused
the credential-directory validator and rejected an otherwise protected existing
caller-owned 0755 directory after maintenance consent. Installation-root checks
now require caller ownership/access and protected ancestors, accept 0755 without
chmod, and diagnose invalid existing roots during preflight. Missing roots and
command parents are created privately. Credential/state/release privacy remains
unchanged. The setup plan and completion output show an exact shell-quoted PATH
export and shell-startup-file guidance when the command directory is absent.

Podman diagnostic correction: the attached client's known successful restart
check is relayed at INFO, with its timestamp/message intact. Tests cover terminal
plain/ANSI formatting, nonterminal `time=... level=... msg=...` formatting, every
chunk boundary, unterminated and binary data, ordinary newline-free prompts and
genuine errors. The adapter never changes global Podman log level or application
status; its FIFO/client cleanup shares the existing session deadline. Restricted
preflight validates the optional installed helper's protected path. Real WSL
acceptance checks that the client's actual restart-check output is informational.

Adversarial review corrections: command relocation now retires the previous
owned dispatcher after successful publication, with rollback on retirement
failure. The dispatcher supplies its actual entry path to the launch helper;
every symlink entry is traced with kernel dot-dot semantics and checked against
writable mounts. Path aliases referring to the same physical command entry are
not retired; distinct directory entries remain separate even for hardlinks.
Recognized legacy commands are atomically upgraded, and unidentified legacy
normal launches fail closed. Unit regressions exercise old/new paths, copied and
symlinked entry points, legacy upgrade and publication/retirement failure. Real
unrestricted setup also relocates the command and launches through the new path.

Setup timeout cleanup no longer returns solely because the group leader has
exited. It signals the owned process group and finishes remaining descendants
even if they close captured pipes without exiting. Two isolated Linux-subreaper
regressions verify termination and collection after leader exit, including a
TERM handler that closes stdout/stderr while the descendant keeps running. Repro
children are reaped by their test helper; no real credentials or services are used.


## Enforced WSL ABI-3 implementation: 2026-11-07

The current implementation replaces the earlier restricted-startup hold with
mandatory platform, protected-asset and in-container checks. The historical
sections below describe superseded candidates and their failures; they are not
current startup requirements. No kernel upgrade is required.

| Support key | Verified target / behavior |
| --- | --- |
| Kernel / architecture | 6.6.87.2-microsoft-standard-WSL2, x86_64 (engine reports amd64) |
| Landlock / guard | ABI 3; MAKE_SOCK/REFER plus inherited additive native seccomp |
| Engine / backend | Rootless Podman client 4.3.1, server 4.9.3, Netavark, explicit same-host Unix service |
| Runtime policy | Standard OCI seccomp active before bootstrap; SELinux/AppArmor disabled in the measured environment; no policy disabled by the wrapper |
| Storage | Protected native installation/state/transport; native and Windows v9fs workspaces tested for ordinary file persistence |
| Guard artifact | Static revision abi3-seccomp-mux-v1, filter native-x86_64-v1, transport v1 |
| SHA-256 | `6dc1ab5478118317f1228b21c04b7dfe95de7a5472e4fb811bb0a53ba0342a2c` with the recorded immutable GCC/musl toolchain |
| Other platforms / policies | Refused pending independent evidence; no automatic unrestricted fallback, upgrade, relabel or privilege addition |

The final guard suite passes **15 tests** with the production artifact and
separately linked component instrumentation. Repeated production builds match;
there are no interpreter/dynamic segments or mock runtime hooks. Tests use
synthetic state, certificates, services and keys, with no real authentication or
external model requests. Guard stdio rejects sockets, namespace/process and
anonymous-inode handles and O_PATH capabilities; unrelated FDs close before
preparation. Existing OCI seccomp must already be active.

| Check / command | Result | Evidence and limits |
| --- | --- | --- |
| `bash tests/run-runtime.sh --guard` | Passed: 15 tests | Production kernel enforcement, component setup failures, descriptor hygiene, static packaging and reproducibility; no mocked pass counts as kernel containment |
| IP/DNS/UDP/host bypasses behind production guard | Passed | IPv4/IPv6, host aliases, LAN/metadata, external DNS/QUIC datagrams and unapproved resolution fail; own TCP/UDP loopback succeeds |
| Existing/late Unix services and aliases | Passed | Unguarded network=none control reaches stream/datagram/seqpacket services; guard denies those types across workspace, parent/worktree, shared state and isolated-home binds, including symlink/hardlink aliases and late arrivals |
| Connected-pair and filesystem behavior | Passed | Stream/seqpacket pairs cannot retarget or listen; private naming and same-session FD transfer work; publication/link/rename on host binds fails; ordinary file REFER and Git/worktree operations work |
| Other bypass paths | Passed | VSOCK creation succeeds in the unguarded control and fails under the filter; other socket families, compat int-0x80, x32, io_uring and pidfd_getfd are denied; threads/exec retain confinement, later allow filters cannot weaken it, and namespace/mount attempts do not escape |
| `python3 -m unittest discover -s tests -p test_mux.py -v` | Passed: 9 tests | 64 concurrent streams, 80 sequential requests, bounded credit/backpressure, other-stream progress, malformed/version/ID/state/length/credit fuzz cases, cancellation and channel death |
| Guarded multiplexed TLS | Passed | 80 sequential HTTPS requests, eight concurrent streams, payload exceeding 1 MiB, 15-second streaming and WebSocket upgrade/frame transfer through the sole preconnected channel; bad certificates and unapproved destinations fail |
| `bash tests/run-runtime.sh --network-policy` | Passed: 12 tests | Exact authorities, public/private/mixed/rebinding address cases, no second DNS lookup, protected paths/aliases, static digest, reserved mount targets, immutable snapshots/manifests and redacted logs |
| `bash tests/run-runtime.sh --network` | Passed: 14 tests in 229.775 seconds, plus the added delegation-grid case separately | Real production-wrapper offline/provider, both state modes, empty/spaced argv, stdin, TTY, exit 37, CA off/on, CLI native/YOLO modes, owned concurrency/interruption, bootstrap failure after proxy setup, readiness identity mismatch, proxy death, stalled cleanup and Windows workspace persistence |
| Restricted delegation grid | Passed | Exact opt-in rejected in both modes/state/shell/YOLO combinations; non-exact values disable delegation, invalid disabled overrides are ignored and the launch endpoint stays host-side |
| Actual Claude tool execution | Passed with synthetic API | Installed Claude 2.1.316 consumes a controlled Messages SSE tool response and runs its real Bash tool in both state modes; the tool verifies Unix denial and writes the expected sentinel; no real provider authentication/model inference is claimed |
| `bash tests/run-runtime.sh --wrapper` | Passed: 55 tests | Existing engine, state/privacy, invocation, worktree, delegation, maintenance and bounded signal/cleanup regressions; targeted CA regression also rerun after the isolated-parent fix |
| `bash tests/run-runtime.sh` | Passed: 13 tests in 204.275 seconds | Existing unrestricted runtime/state/CA/delegation/worktree/image-context and lifecycle regressions |
| Real account request with existing OAuth credentials | Passed, operator-reported | On 2026-11-07 the protected provider/account invocation returned ACCOUNT_PROFILE_OK in stream-json output and exit 0; see the manual evidence below |
| Optional real-key API authentication | Unavailable, non-blocking | Support and synthetic integration coverage remain implemented. Original check 6.4 is now optional by operator decision; no real-key request is claimed as passed |
| Fresh account login and credential reuse | Passed, operator-reported | A fresh isolated state completed auth login --claudeai with Login successful and exit 0; a separate request returned ACCOUNT_LOGIN_OK, success, no API error and exit 0 |
| Account token refresh | Passed, operator-reported | After the recorded token expired, a request returned ACCOUNT_REFRESH_OK, success, no API error and exit 0; expiry advanced from 09:16:05.307 to 18:54:31.676 UTC on 2026-11-07 without another login |
| Internal sandbox compatibility | Unavailable | The synthetic real Bash-tool test retains outer confinement and native permission bypass; it does not establish a successful Claude internal-sandbox operation |

Policy/session readiness now binds policy revision, bootstrap digest and protocol
version. The agent sees no policy/log/manifest or proxy administration mount;
FD 3 is present only in the confined relay branch and closed before application
exec. Each session has private PID/IPC/network namespaces and a fixed private
XDG_RUNTIME_DIR. Actual mountinfo validation rejects nested host directories
inside private IPC roots, allowing only the verified provider transport and the
engine's regular /run/.containerenv metadata file. Host process/device trees are
not accepted as workspace/state sources.

The isolated CA mount parent is created caller-owned and mode 0700 before engine
setup, preventing subordinate-UID ownership of persistent state; existing paths
are validated without recursive permission repair or credential copying.

The synthetic SSE fixture follows the documented [Messages streaming event
flow](https://platform.claude.com/docs/en/build-with-claude/streaming), reviewed
2026-11-07. It supplies only fixed synthetic responses, never records request
bodies/prompts/headers, and confirms tool success through an actual filesystem
sentinel rather than CLI exit status or final response text alone.


### Operator-reported account validation: 2026-11-07

The operator ran the protected wrapper with provider mode and the
`anthropic-account` profile, unsetting ANTHROPIC_API_KEY, CLAUDE_CONFIG_DIR and
CLAUDE_CONTAINER_STATE_DIR to use the existing shared HOME/.claude credentials.
The command requested ACCOUNT_PROFILE_OK with print, stream-json, verbose and
partial-message output, a one-turn limit and stdin redirected from /dev/null.
The reported assistant response contained exactly ACCOUNT_PROFILE_OK; the
operator separately reported wrapper exit code 0. The response identified model
`claude-sonnet-5-5` and timestamp 2026-11-07T00:59:26.711Z. The preceding installed
wrapper version check reported Claude 2.1.316 and enforced guard ABI 3 with digest
`6dc1ab5478118317f1228b21c04b7dfe95de7a5472e4fb811bb0a53ba0342a2c`.

The selected policy was `anthropic-2026-11-06-v1`, digest
`02b7baf6078da290da3494d206963388e39367c1b82d7710c9f6679aabe4fbca`.
No policy destinations, TLS settings, privileges or runtime security controls
were broadened for this check. This is operator-reported evidence of a real
account-authenticated request and stream-json response through the restricted
wrapper. It does not establish fresh browser login/callback behavior, token
refresh, sustained streaming or account-specific WebSockets. No raw credential,
login URL, request/session identifier or response transcript is recorded here.
The policy file's tested metadata remains its original dated inventory snapshot;
this later partial acceptance does not change its revision or digest.

On 2026-11-07 the operator decided that unavailable API keys must not leave
API-key support pending or block this change. API-key support and mandatory
synthetic coverage stay implemented; original real-key check 6.4 is retained as
an optional manual check, unavailable and not passed. It is excluded from the
mandatory task count rather than checked off without a real request. There are
39/39 mandatory tasks complete after the account refresh evidence below.
Existing-credential access, fresh isolated login, saved-credential reuse and
automatic refresh after expiry have passed in the reported HTTPS/SSE account
flow. Real-provider claims remain limited to those observations; optional
real-key API acceptance is still unavailable and not passed.


### Operator-reported fresh account login and reuse: 2026-11-07

Following the existing-credential check, the operator selected a new private
CLAUDE_CONTAINER_STATE_DIR created with mktemp, leaving the original HOME/.claude
credentials untouched locally. In provider mode with the anthropic-account
profile and no API key/config override, `auth login --claudeai` reported
`Login successful` and login_exit_code=0. The CLI displayed a manual-code prompt;
the exact browser callback versus pasted-code completion path was not reported,
so neither mechanism is independently claimed verified.

A separate wrapper invocation in the same isolated state requested
ACCOUNT_LOGIN_OK with a one-turn limit, stream-json output and stdin from
/dev/null. The operator reported subtype=success, api_error_status=null,
result=ACCOUNT_LOGIN_OK and request_exit_code=0. This verifies a fresh sign-in
and saved-credential use in a new container session. It does not demonstrate
refresh of an expired token by itself; the later renewal evidence is recorded
below. Callback mechanisms not observed directly remain unverified. No token, authorization
code, login URL or full response transcript is stored in this record.


### Operator-reported pre-refresh expiry baseline: 2026-11-07

After the fresh isolated login and ACCOUNT_LOGIN_OK request, the operator ran a
metadata-only check in the same test state. Reported now_utc was
2026-11-07T01:20:57.795473+00:00 and expires_at_utc was
2026-11-07T09:16:05.307000+00:00. Only these timestamps were shared; no tokens or
credential-file contents were supplied. The renewal check is planned for
2026-11-07T09:17:00Z or later, reusing this isolated state without another login
or manual credential/clock changes. Success requires a real request with
ACCOUNT_REFRESH_OK and exit 0 plus an advanced expiry timestamp. This baseline
alone was not refresh evidence; it is paired with the subsequent result below.


### Operator-reported automatic account refresh: 2026-11-07

The operator retained the same fresh isolated test state and followed the
request-after-expiry procedure without another login or manual credential/clock
changes. A final pre-request metadata check reported:

| Observation | UTC timestamp / result |
| --- | --- |
| Clock before request | 2026-11-07T10:53:14.601241+00:00 |
| Expiry before request | 2026-11-07T09:16:05.307000+00:00 |
| Real account response | subtype=success, api_error_status=null, result=ACCOUNT_REFRESH_OK |
| Wrapper result | refresh_exit_code=0 |
| Clock after request | 2026-11-07T10:56:09.331663+00:00 |
| Persisted expiry after request | 2026-11-07T18:54:31.676000+00:00 |

The old expiry was already in the past before the request. A successful
account-authenticated request plus the advanced persisted expiry meets the
manual automatic-renewal criterion; success with an otherwise still-valid token
alone would not have done so. This completes mandatory account acceptance 6.5
for the observed login, saved-credential and refresh flow under provider mode.
The source is operator-reported sanitized output, not an agent inspection of real
credentials. No token, authorization code, request/session identifier or raw
transcript is recorded or added to automated fixtures.

Evidence scope remains explicit: browser login is performed outside the
container; the CLI offered a manual-code prompt and completed sign-in, while the
exact callback/pasted-code mechanism was not independently observed. Real account
requests used the configured stream-json/partial-message output. Sustained
streaming, large payloads and WebSocket transport are covered by the controlled
production guard/proxy fixtures, not claimed as real authenticated WebSocket or
long-lived account-service checks. Unexercised SSO/cloud/optional feature flows
remain unverified. The optional real-key API check remains unavailable and
non-blocking by the operator's decision. No endpoint exception, privilege,
security-policy weakening or default-policy revision was needed.


### Specification synchronization and archive: 2026-11-07

All 39 mandatory tasks and all planning artifacts were complete before archival.
The four delta capabilities were compared to the main specs, then synchronized:
network-egress was created with 18 requirements; container-isolation,
container-launcher and container-podman-access each received three modified
requirements. Existing titles, Purpose sections, unrelated requirements and
scenarios were preserved. Post-sync comparison verified that every delta was
fully applied before moving the change, including the new capability.

Main-spec validation passed for all eight capabilities, with non-blocking
length warnings for several full requirement descriptions; approved normative
content was retained. Strict change validation passed before archival. The
archive is [2026-11-07-add-enforced-network-egress](../openspec/changes/archive/2026-11-07-add-enforced-network-egress/),
with its .openspec.yaml metadata preserved. The optional real-key API check
remains unavailable/non-blocking and is not reported as passed.

Finalization regression: `python3 -m unittest discover -s tests -p test_wrapper.py -v`
passed all 55 tests in 136.465 seconds. Bash syntax and whitespace checks passed.
No real credentials or model calls were used for this finalization run; prior
rootless and operator-reported authentication evidence remains scoped above.


## Native bootstrap component: 2026-11-06

Tasks 1.1 and 1.5 of the revised `add-enforced-network-egress` plan now supply the
portable IPC contract and isolated native bootstrap. Restricted wrapper startup
is still held closed; bootstrap packaging/integration and full acceptance remain
unchecked. No new kernel or changed seccomp/SELinux policy was introduced.

| Check | Result | Evidence and limits |
| --- | --- | --- |
| Static guard component suite | Passed | `bash tests/run-runtime.sh --guard`: eight tests pass in 2.682 seconds, using disposable native state, no credentials and no model calls |
| Real kernel rejection | Passed negative check | Production executable reports `Landlock ABI 3 is unsupported; require ABI >= 9` and exits 78 without executing the application sentinel |
| Hermetic executable and reproducibility | Passed | ELF has no interpreter/dynamic segment or mock configuration names; two builds with the same immutable toolchain produce identical SHA-256 `1ed6fb7ad6668434810a1402c152aa32c8752cfa947383c3d2a54b6cce5c3544`; revision `landlock-ipc-v1` |
| Preparation failures | Passed component checks | A separately linked mock executable exercises ABI 3/8, unavailable query, failed descriptor cleanup, wrong private filesystem, privilege setup failure, ruleset/rule rejection and enforcement failure; all stop before the application sentinel |
| Descriptor/argument/runtime handling | Passed component checks | Extra descriptors close; socket stdio is rejected; empty/spaced argv, stdin and exit 37 are preserved; private runtime symlinks/unsafe modes and proxy ownership/permissions/read-only failures are rejected |
| Pre-policy hooks | Passed negative check | Production static guard still rejects real ABI 3 under LD_PRELOAD, LD_AUDIT, BASH_ENV, ENV, PYTHONSTARTUP, NODE_OPTIONS and mock-named environment settings; initialization sentinel remains absent |
| Real supported-kernel IPC enforcement | Unavailable | Task 1.6 requires an operator-provided ABI >= 9 rootless environment. Current host and its containers share ABI 3; test mocks do not implement enforcement |
| Complete IP/IPC/alternate-transport release gate | Incomplete | Tasks 1.6–1.8 and 1.4 remain unchecked. No bootstrap activation or supported restricted session is claimed |
| Wrapper regressions | Passed | `python3 -m unittest discover -s tests -p test_wrapper.py -v`: all 55 tests pass in 134.698 seconds, including the retained restricted-startup hold |
| Runtime runner smoke | Passed | `bash tests/run-runtime.sh -k image_smoke`: one real-rootless test passes in 4.104 seconds across both state modes; the new optional guard-runner branch does not change ordinary runner behavior |
| Structural checks | Passed | Bash syntax, whitespace including new source/component files, and strict OpenSpec change validation pass |

The rootless toolchain uses Alpine base digest
`sha256:c64c687cbea9300178b30c95835354e34c4e4febc4badfe27102879de0483b5e`,
GCC `13.2.1_git20240309-r1`, musl-dev `1.2.5-r4`, and binutils `2.42-r1`.
Its immutable image ID is
`0b69ba43c894c4599fcfc0fa7b5e3c150ec26fcf7a2690e3c83708688ff9402c`.
Build logs contain the existing ambient-capability warnings but succeed without
adding privileges or changing policy. Compilation runs without networking after
operator preparation of that toolchain. Reproducibility above applies to this
exact toolchain image; it does not assert unchanged future package repositories.
Test binaries and the runner's volume are removed; no host compiler is installed.

## IPC design blocker and restricted startup hold: 2026-11-06

Implementation of `add-enforced-network-egress` is paused. A real-rootless
candidate-wrapper probe reached a controlled TLS service outside an offline
agent through a filesystem Unix socket in its writable workspace. The agent had
only `lo`, no delegated Podman socket, and no authorized egress relay. The output
was `UNAPPROVED_HOST_IPC_REACHED_WITH_ONLY_LOOPBACK`; the probe completed in
4.701 seconds. The same exposure can exist in shared application state. This
invalidates the full isolation claim despite the earlier passing IP checks.

The reproducible credential-free harness now includes this IPC case:
`bash tests/run-runtime.sh --network-feasibility`. A green harness result means
that both the IP properties and the **IPC bypass** were reproduced; it does not
mean the security gate passed. Its explicit `DESIGN BLOCKER` line identifies the
unapproved workspace socket crossing a namespace with only loopback attached.
Fixtures use only disposable certificates, controlled endpoints and owned
containers/native volumes. No real credentials, login, or model requests are used.

Restricted startup is now held closed before image/state operations, including
the otherwise measured backend/version. There is no fallback or bypass flag.
Unrestricted mode must be selected explicitly and retains the existing broader
network behavior. The prospective `--network` acceptance cases remain incomplete
and blocked by this hold; their historical candidate results below do not apply
to a released restricted feature. The dedicated `restricted_startup_hold` case
checks that no agent/state is created. Do not remove the hold or mark tasks 1.4
and 7.1 complete until the IPC design and enforcement evidence are reviewed.

A one-time socket-file scan is insufficient as the complete solution: host
applications can create new sockets after startup in shared writable trees.
The current plan also forbids custom seccomp profiles and preserves live host
workspace/shared-state binds. A kernel-enforced IPC boundary or a different bind
strategy needs an explicit design/compatibility decision; no exception to that
scope has been silently accepted. Planning artifacts remain the original proposed
design pending that decision.

| Work completed before the hold | Result | Limits |
| --- | --- | --- |
| Wrapper regressions | Passed | 54 tests in 137.568 seconds, including explicit maintenance authorization and network preflight failures; these regressions explicitly select unrestricted mode |
| Existing rootless acceptance | Passed | 13 tests in 157.484 seconds: identity/state/privacy, tmpfs, CA, worktrees, delegation/child binds, lifecycle, concurrency, image tools and build filtering |
| Trusted policy/proxy tests | Passed | 12 tests, most recent run 0.448 seconds, including malformed/duplicate policies, protected paths/aliases/snapshots, exact authorities, address rejection, connection without second DNS lookup, oversized headers and log redaction |
| Candidate network lifecycle | Passed for measured IP properties | Five cases in 70.413 seconds: concurrent different policies/shared and isolated state, owned signal cleanup, failed/interrupted creates for agent/proxy, offline default, real proxy TLS/streaming/WebSocket/CA and proxy death; this predates the IPC blocker and is insufficient for full enforcement |
| Candidate stalled proxy removal | Passed | One case in 18.016 seconds: stalled TERM-ignoring engine shim remains bounded, status 37 preserved, remaining proxy ID reported and then removed by fixture cleanup |
| Candidate redirect/port/host rejection | Passed | Targeted production-proxy case in 14.371 seconds after special-address hardening: redirects, deceptive suffix, alternate port, direct IP authority and admin-style HTTP request denied; token-bearing redirect target absent from protected diagnostics |
| Candidate native CLI modes | Passed for startup only | One case in 31.167 seconds: six real Claude 2.1.316 version invocations under ordinary/native-bypass/YOLO modes across shared/isolated state, plus effective optional-traffic variables; no authenticated behavior is claimed |
| Authenticated API/account login, refresh, transports | Unavailable | No real credentials or model calls authorized/used; these remain separate acceptance tasks |

The date/versioned policy inventory and optional-traffic settings were checked
against official standalone CLI documentation and byte presence in the installed
native Claude 2.1.316 binary (ordinary text-only search skips the binary).
`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`, `DISABLE_AUTOUPDATER`,
`DISABLE_TELEMETRY`, `DISABLE_ERROR_REPORTING`,
`ENABLE_CLAUDEAI_MCP_SERVERS`, and `CLAUDE_CODE_DISABLE_ARTIFACT` were present.
Environment and version checks do not establish real telemetry/login/refresh
compatibility. API and account inventories remain unverified for authentication.

## Network topology feasibility: 2026-11-06

This is a feasibility gate for `add-enforced-network-egress`, not production
wrapper enforcement or authenticated provider compatibility. The unchanged image
reports Claude Code 2.1.316, Node 22.23.4 and Python 3.11.2. The environment is
Linux 6.6.87.2-microsoft-standard-WSL2, Podman client 4.3.1/server 4.9.3,
rootless Netavark, seccomp enabled with its standard profile, SELinux disabled.

| Check | Result | Evidence and limits |
| --- | --- | --- |
| Unix proxy topology | Passed | `bash tests/run-runtime.sh --network-feasibility`: one test passes in 5.768 seconds with two concurrent sessions; controlled HTTPS bodies and certificate/hostname verification traverse a loopback relay and a read-only socket-directory bind |
| Direct bypass attempts | Passed | Each agent has only `lo`; direct IPv4/IPv6 TCP, host aliases, private/LAN and metadata addresses fail; external DNS/UDP and QUIC-port datagrams fail; own loopback is a positive control |
| Socket and session ownership | Passed | Caller UID/GID with keep-id can connect but cannot unlink the read-only socket; distinct session tokens are returned; disposable fixtures, containers and runner volume are removed |
| Security policy | Passed in available environment | No privileges, extra capabilities, custom seccomp, relabels, disabled labels, or host networking added; this does not establish SELinux-enforcing support |
| Same-host service bind paths | Passed | Runner uses native disposable volume paths identically on host and client, with explicit Unix service access |
| Local-engine client and SELinux-enforcing host | Unavailable | Current container supplies the same-host service client; no independently validated local rootless/SELinux-enforcing environment is available |
| Provider authentication and production proxy | Unavailable | Fixture proxy has a test-only exact loopback upstream; it is not the production policy implementation and uses no real credentials or model requests |

The initial candidate support matrix is limited to the measured same-host Unix
service/rootless Netavark/server 4.9.3 topology. Other backends/versions and local
client paths remain unverified. Runtime integration must not silently substitute
an internal bridge, privileges, or unrestricted networking for a failed gate.

## Delegated-socket carriage return rejection: 2026-11-01

Checks for `reject-delegated-socket-carriage-returns` run as UID/GID 1000
on Linux 6.6.87.2-microsoft-standard-WSL2, using Python 3.11.2, Bash 5.2.15,
GNU coreutils timeout 9.1, OpenSpec 1.16.0, Podman client 4.3.1 and server
4.9.3. The same-host Unix service reports Linux rootless operation. The
existing runtime image reports Claude Code 2.1.316, OpenSpec 1.16.0,
Python 3.11.2, Bubblewrap 0.8.0, and GNU nano 7.2.

| Check | Result | Evidence and limits |
| --- | --- | --- |
| CR rejection | Passed | Targeted synthetic tests reject CRLF, a final CR without LF, leading CR, CR within the rootless field, CR between fields, and CR inside a host path; ordinary startup and explicit build both fail with an endpoint-specific invalid-response error before image inspection, build, or creation |
| Response compatibility and error precedence | Passed | Existing exact-record tests retain acceptance of zero/one final LF and exact socket mount paths containing spaces, and reject additional records; new tests retain query-failure diagnostics after CR-containing stdout and confirm disabled delegation skips the separate socket query |
| Full synthetic suite | Passed | `python3 -m unittest discover -s tests -p test_wrapper.py -v`: 52 tests pass in 156.464 seconds |
| Full rootless runtime suite | Passed | `bash tests/run-runtime.sh`: 13 tests pass in 171.075 seconds, covering both state modes, signals, build filtering, CA, child binds, delegation, concurrency, temporary mounts, image tools, persistence, CLI, worktrees, and runtime permissions; runner cleanup succeeds |
| Syntax, documentation, and contract | Passed | `bash -n claude-container.sh`, `git diff --check`, wrapper help, and `openspec validate reject-delegated-socket-carriage-returns --strict` pass; README and help explicitly document delegated-response CR rejection |
| Authenticated internal sandbox | Unavailable | No credentials or model calls are used; image tool versions and wrapper/runtime checks do not establish authenticated internal sandbox compatibility |

The completed change is archived at
`openspec/changes/archive/2026-11-01-reject-delegated-socket-carriage-returns/`
with all six tasks complete. The delegation-response delta was synchronized
into `container-podman-access`, preserving its existing scenarios and unrelated
content. All seven main specifications passed `openspec validate --specs --strict`.
The named-change validation above predates archive; use main-spec validation
after archive. `todo.md` remains excluded by `.gitignore` and is not committed.

## Session lifecycle and response hardening: 2026-11-01

The completed change is archived at
`openspec/changes/archive/2026-11-01-harden-session-lifecycle-and-engine-responses/`
with all 11 tasks complete. Both delta specifications were synchronized into
the main specifications, and all seven main specifications passed
`openspec validate --specs --strict` before archive. The named-change validation
record below predates archive; use main-spec validation after archive.

Checks for `harden-session-lifecycle-and-engine-responses` use synthetic state,
UID/GID 1000, the existing built runtime image, and the same-host rootless Unix
service. No credentials, login, paid model call, or authenticated internal
sandbox operation is used. The pre-existing user edit to `.gitignore` is retained.
The environment reports Linux 6.6.87.2-microsoft-standard-WSL2, Podman client
4.3.1, server 4.9.3, and host GNU coreutils timeout 9.1.
The image reports Claude Code 2.1.316, OpenSpec 1.16.0, Python 3.11.2,
Bubblewrap 0.8.0, GNU nano 7.2, and Podman client 4.3.1. These version queries
and runtime checks do not establish authenticated internal sandbox compatibility.

| Check | Result | Evidence and limits |
| --- | --- | --- |
| Synthetic shutdown faults | Passed | Targeted regressions cover ignored TERM/INT/HUP, failed/stalled kill/removal (including TERM-ignoring control clients), first-signal status, exit 0/nonzero/125 preservation, no leaked fake clients, and owned temporary cleanup |
| Interrupted creation | Passed | Synchronized interruption before/after CID publication recovers only session-owned identity; a foreign label result is rejected; collision retries and post-publication create failures retain correct status and cleanup |
| Prerequisites and normal duration | Passed | Missing/unsupported GNU timeout is rejected before resources; help works without it; a 21-second build followed by a 21-second session succeeds without a normal-work deadline |
| Initial runtime lifecycle probe | Failed | Podman's default 10-second forced-removal stop wait outlived the control-call deadline; the unrelated-session fixture also needed to close stdin before waiting for shell exit |
| Corrected runtime lifecycle probe | Passed | `bash tests/run-runtime.sh -k bounded_signal`: readiness-synchronized cooperative and ignored TERM/INT/HUP in both state modes pass in 45.497 seconds, including owned-container disappearance and preservation of a concurrent unrelated session; forced removal now sets `--time 0` |
| Exact verification records | Passed | Targeted synthetic tests accept zero/one final LF and reject empty, leading/embedded blank, extra trailing blank, and nonblank records at both query sites; failure after valid stdout remains a query error and all rejected cases gate image/build/create |
| Response-mode composition | Passed | Shared/isolated state, Claude/shell, build/worktree, delegation off/on, endpoint precedence/remapping and host socket paths containing spaces pass targeted checks; disabled delegation performs no separate socket query |
| Full runtime suite | Passed | `bash tests/run-runtime.sh`: all 13 tests pass in 134.869 seconds, including the new signal matrix plus existing image smoke, mounts, state, CA, worktree, delegation, child binds, concurrency, CLI and runtime permissions; fixture resources cleaned up |
| Final synthetic and structural checks | Passed | 50 wrapper tests pass in 130.427 seconds on stable sources, including interruption of collision reconciliation; Bash syntax, whitespace including new planning files, and strict named-change OpenSpec validation pass; the pre-existing `.gitignore` diff is unchanged |

## Runtime defaults hardening: 2026-11-01

The completed change is archived at
`openspec/changes/archive/2026-11-01-harden-container-runtime-defaults/` with
all 16 tasks complete. Its four delta specifications were synchronized into
the main specifications, and all seven main specifications passed
`openspec validate --specs --strict` before archive. The named-change validation
record below predates archive; use main-spec validation after archive.

Checks for `harden-container-runtime-defaults` run as UID/GID 1000 on Linux
6.6.87.2-microsoft-standard-WSL2, with Podman client 4.3.1 and server 4.9.3.
The same-host Unix service is now reachable and reports Linux rootless operation.
This is a later environment than the unavailable-service checks below; historical
results remain unchanged. All new checks use synthetic state and no model calls.

The rebuilt image reports Claude Code 2.1.316, OpenSpec 1.16.0, Python 3.11.2,
Bubblewrap 0.8.0, GNU nano 7.2, and Podman client 4.3.1. These versions were
queried directly from the new image without credentials or an authenticated
sandbox operation. No new internal sandbox compatibility conclusion is claimed.

| Check | Result | Evidence and limits |
| --- | --- | --- |
| Pathless launch endpoints | Passed | Synthetic checks reject pathless/slash-only/relative Unix endpoints before any Podman call with delegation off/on and overrides; help remains side-effect free |
| Disabled delegation environment | Passed | `bash tests/run-runtime.sh -k delegation_clears` builds a disposable image defining `CONTAINER_HOST`; all four state/delegation combinations verify absence when disabled and the fixed endpoint plus rootless service access when enabled; fixture image and volume cleaned up |
| Host endpoint preservation | Passed | Synthetic client asserts its original Unix `CONTAINER_HOST` on every Podman call; runtime runner uses a remapped Unix launch endpoint throughout |
| Explicit temporary mounts | Passed | `bash tests/run-runtime.sh -k explicit_temporary` verifies tmpfs type, flags and exact sizes for `/tmp`, `/run`, `/var/tmp`, sticky modes, writes and direct execution denial on `/tmp` and `/var/tmp`, disappearance across sessions, and `/var/log` write denial in both state modes with delegation off/on |
| Scoped host umask | Passed | Synthetic tests observe caller masks `0022` and `0002` at build/create/start/cleanup calls, while every newly created state directory remains `0700` |
| Measured runtime permissions | Passed | `bash tests/run-runtime.sh -k runtime_permissions` observes container umask `0022`, ordinary file mode `0644`, directory mode `0755`, and private state `0700` in both state modes under host masks `0022` and `0002`; the wrapper does not override container umask |
| Build-context filtering | Passed | `bash tests/run-runtime.sh -k build_context` applies the actual `.containerignore` to a disposable synthetic context; real `COPY .` plus a builder assertion sees only `Containerfile` and `.containerignore`, excluding metadata, credentials/state, environment files, caches, and unrelated nested paths; owned fixture image and runner volume cleaned up |
| Production image build | Passed | `podman build --tag localhost/claude-code:latest --file /mnt/d/Workspace/sandboxes/claude-container/Containerfile /mnt/d/Workspace/sandboxes/claude-container` succeeds with filtering; resulting image ID `e5c37c049ca9d38c9c3165ad91d5b1ea077e55a9adf69071451d49f0210331e0`; the build reports ambient capability warnings but completes without added privileges |
| Integrated synthetic checks | Passed | 37 wrapper tests pass; Bash syntax checks on wrapper, smoke script, and runner, whitespace checks including new files, and strict OpenSpec change validation pass |
| Initial full runtime run | Failed in fixture cleanup | All runtime assertions completed, but removal of the isolated CA fixture raised `PermissionError` because the engine created its mount parent with a mapped root owner; reproduced by the targeted CA test |
| Corrected CA fixture | Passed | The test now creates only its own synthetic isolated CA mount parent as caller-owned `0700`; `bash tests/run-runtime.sh -k ca_mount` passes, including CA-off/on assertions and cleanup in both state modes; production CA handling is unchanged |
| Final full runtime run | Passed | `bash tests/run-runtime.sh`: all 12 tests pass in 102.762 seconds against the rebuilt image, covering filtering, CA, child absolute-path binds, inherited environment removal, concurrent sessions/exit codes, explicit temporary mounts, tools, profile separation, filesystem boundaries/persistence, native CLI modes, worktrees, and measured permissions |

## Archive disposition

On 2026-11-01, the user authorized synchronization, archive, and commit of
`align-container-sandboxing` with the previously reported runtime blockers.
The change is archived at
`openspec/changes/archive/2026-11-01-align-container-sandboxing/` with 20 of 26
tasks complete. Tasks 2.3, 3.4, 4.3, 5.1, 5.4, and 6.2 remain unchecked because
their real-engine acceptance could not be completed. Archiving does not turn
these checks into passes. All four delta specifications were synchronized and
all seven main specifications passed strict validation before archive.

The named-change validation command recorded below was run while the change
was active. After archive, use `openspec validate --specs --strict` to validate
the synchronized main specifications.

## Environment

Checks on 2026-11-01 ran as UID/GID 1000 in a container on Linux
6.6.87.2-microsoft-standard-WSL2, x86_64. The available client is Podman 4.3.1;
Python is 3.11.2 and the planning CLI is OpenSpec 1.16.0. These are the checking
environment's versions, not versions established for a rebuilt runtime image.

The workspace under `/mnt/d` reports mode 0777 even for a newly created private
directory. Synthetic wrapper tests therefore use native executable temporary
storage, not workspace directories, for their fake executable, HOME, sockets,
and credential state. Temporary test resources are removed after each test.

No host service socket was exposed at `/run/podman/podman.sock` or the default
caller runtime path, and no `CONTAINER_HOST` was configured. Local engine
operations fail before usable engine information is returned:

```text
Error: command required for rootless mode with multiple IDs: exec: "newuidmap": executable file not found in $PATH
```

The wrapper preserves the engine diagnostic and exits with an actionable
`cannot query Podman; check the local rootless service` error. Installing helpers
inside this read-only container is not a substitute for a working host engine.
No runtime security policy was relaxed to bypass the unavailable engine.

## Executed checks

| Check | Result | Evidence and limits |
| --- | --- | --- |
| Wrapper behavior suite | Passed | 33 tests using a fake Podman and synthetic state; no real engine or model requests |
| Bash syntax | Passed | `bash -n` on wrapper, image smoke script, and runtime runner |
| Whitespace | Passed | `git diff --check` and whitespace inspection of new files |
| OpenSpec validation | Passed | `openspec validate align-container-sandboxing --strict` |
| Default runtime discovery | Passed as opt-in gating only | Eight runtime checks are skipped unless explicitly enabled; this establishes no runtime behavior |
| Enabled runtime suite | Failed at engine precondition | Eight tests attempted; the missing `newuidmap` error prevents container startup |
| Disposable runtime runner | Failed at engine precondition | `bash tests/run-runtime.sh` exits 125 on its initial engine query, before creating a volume |
| Image inspection | Failed at engine precondition | `podman image exists localhost/claude-code:latest` cannot query the engine |
| Image build, CLI/tool smoke, actual image versions | Unavailable | No working launch engine; the Containerfile was not changed or rebuilt |
| Real boundary, identity, persistence, worktree, CA, and child-bind acceptance | Unavailable | Tests are delivered but have not passed against real containers |
| Real concurrent-session lifecycle and cleanup | Unavailable | Fake-engine lifecycle checks pass; real concurrent containers remain unverified |
| SELinux enforcing acceptance | Unavailable | No suitable engine/environment was exposed |
| Claude internal sandbox tool operation | Unavailable | No authenticated sandbox request was made; no compatibility conclusion is claimed |
| ShellCheck | Unavailable | Not installed; a Podman fallback cannot run without an engine |

## Coverage and remaining acceptance

| Contract | Synthetic evidence | Required real-engine evidence |
| --- | --- | --- |
| `container-launcher`: verified engine and supported contexts | Rootful/non-Linux/empty/malformed/query errors, local and explicit Unix contexts, named/TCP/SSH rejection | Actual engine info and wrapper-in-container launch |
| `container-launcher`: interface and help | Argv including spaces/empty strings, stdin, TTY, shell mode, side-effect-free help | Native Claude help/version in both state modes |
| `container-launcher`: image behavior | Physical script path, absence vs inspection failure, build failure status | Image build/inspect and installed versions |
| `container-launcher`: owned lifecycle | Collisions, stopped/all-name enumeration, decimal suffixes, retry limit, exit 125, INT/TERM/HUP, owned cleanup | Real simultaneous shell sessions and removal |
| `persistent-state` | Shared default/custom directory, isolated home, conflicts, private creation, ownership/access/mode errors, resolved aliases and escaping configuration symlinks | Persisted writes, profile separation, and filesystem ownership |
| `container-podman-access` | Exact opt-in values, selected-endpoint verification/precedence, remapped host paths, inaccessible/invalid sources and results, launch-mode combinations | Same-host Unix service, actual remapped socket, child absolute-path bind |
| `container-isolation` | Read-only/identity/tmpfs argv, no privilege or policy bypass, independent YOLO/socket combinations | External sentinel denial, `/usr` write denial, ephemeral `/tmp`, actual mount flags |
| Existing `workspace-mounts` | Physical cwd, parent selection, spaces, shell/build composition | Shared Git metadata, writable siblings, no inferred outside metadata mount |
| Existing `host-ca-trust` | Disabled/enabled variables, read-only single-file mount, mixed-case controls, missing bundle errors | Read-only mounted bundle and all four CA variables in both state modes |
| Existing `runtime-image` | Existing Containerfile retained | Actual Python/Bubblewrap/nano availability, editor variables, Claude/OpenSpec startup |

Automated tests never use the caller's real Claude configuration or API keys,
perform login, or submit paid model requests. Real runtime tests create synthetic
host HOME and state directories. The same-host runner binds only the test
project, its disposable native volume, and the explicitly delegated host socket;
the socket grants the runner broader host-user authority as documented in README.

The native sandbox check is separate from the automated suites. On an appropriate
authenticated session, run a harmless command through Claude's internal sandbox
and verify both its actual execution and expected output file. Record versions
and diagnostics if it fails. Neither `bwrap --version`, successful basic namespace
probes, a zero CLI status, nor Antigravity's validation record establishes Claude
sandbox compatibility. Retain standard seccomp, SELinux, capabilities, and tmpfs
`noexec` while checking; a policy change requires a separate decision.

## Reproduction

Run the synthetic suite on executable native Linux temporary storage:

```bash
python3 -m unittest discover -s tests -p test_wrapper.py -v
bash -n claude-container.sh tests/image-smoke.sh tests/run-runtime.sh
git diff --check
openspec validate align-container-sandboxing --strict
```

If `/tmp` is `noexec`, set `SANDBOX_TEST_TMPDIR` to a private native Linux directory
that allows execution. The suite deliberately rejects privacy checks performed
on filesystems that report all directories as 0777.

To finish runtime acceptance, expose a reachable same-host rootless Unix service
to this environment and set `CONTAINER_HOST=unix:///absolute/client/socket`, or
run from the host with working local rootless Podman. Keep original host absolute
workspace/build paths. Ensure the selected service's reported host socket path
is bindable by the launch engine. Then build and run:

```bash
./claude-container.sh --container-build --version
bash tests/run-runtime.sh
# Optional: use the image's Python for synthetic tests as well.
bash tests/run-runtime.sh --wrapper
```

The runner creates a disposable native Linux volume, supplies it through
`SANDBOX_TEST_STATE_ROOT` at its real host path, and removes that volume on exit.
It requires an already built image and active rootless API service. For direct
execution on a host with Python, use:

```bash
SANDBOX_RUNTIME_TESTS=1 python3 -m unittest discover -s tests -p test_runtime.py -v
```

Direct host execution uses native temporary state. With a Unix service client
inside a container, use the runner or explicitly provide `SANDBOX_TEST_STATE_ROOT`
backed by private native storage at the same absolute host path. `/tmp` inside
an arbitrary client container is not automatically a valid bind source on the
host. Record actual engine/kernel/architecture, image CLI/OpenSpec versions,
commands, and acceptance results here after a successful run. Do not mark the
outstanding OpenSpec runtime tasks complete based only on synthetic coverage.

## ABI-3 bootstrap revision — 2026-11-06

The revised initial target is Linux 6.6.87.2-microsoft-standard-WSL2 x86_64,
Landlock ABI 3, rootless Podman client 4.3.1/server 4.9.3 with Netavark,
standard OCI seccomp enabled and SELinux disabled. Earlier ABI-9 requirements and
ABI-3 rejection results above describe the superseded prototype. No upgrade is
required by the revised design. Full restricted startup is still held closed.

`bash tests/run-runtime.sh --guard`: **passed, 10 tests**, no skips. Production
revision `abi3-seccomp-mux-v1`, static binary SHA-256
`846834e148a7a999cbde789a4d52d64727b6eb02e7f54121ec2a178089777069`, using the
previously recorded immutable GCC/musl toolchain. Repeated builds matched; the
ELF has no dynamic/interpreter segment or mock environment hooks.

Real production-guard tests passed on that WSL kernel for ABI-3 MAKE_SOCK/REFER
and additive seccomp installation under the standard OCI profile; denied new
Unix/VSOCK/other-family sockets, datagram/raw socket pairs, compat int-0x80,
x32, io_uring setup/enter/register and pidfd_getfd; allowed IPv4/IPv6 creation
without an external route; own loopback; fixed-peer stream/seqpacket pairs,
explicit destination sends and SCM_RIGHTS within those pairs; denied socket
publication/link/rename on the host workspace bind; preserved ordinary file
rename/link and Node/Python subprocesses; and Claude 2.1.316 --version. A separate
real test passed for the sole verified provider preconnection and FD 3 handoff.
This provider test exchanges synthetic bytes, not proxy policy or TLS traffic.

The real test caught and corrected an old minimal-header error: MAKE_SOCK is bit
9, not bit 7 (MAKE_DIR). Shared-header mocks alone had not detected this. Real
kernel checks are mandatory; historical ABI-9 mock passes remain component-only.

A connected pair can bind/autobind a private pathname or abstract name without
becoming a listener or changing its fixed peer. The operator explicitly approved
this narrow allowance after the probe. Tests cover private naming, failed listen,
fixed-peer delivery and denied publication on host binds. New unconnected Unix
sockets and named Unix services remain unavailable, including on private tmpfs.

Mocked component tests separately cover ABI below 3, blocked queries, malformed
rule/metadata preparation, blocked filter installation, descriptor/stdio hygiene,
unsafe runtime paths, pre-policy loader hooks, argv/stdin and exit propagation.
They do not count as kernel enforcement evidence. Full existing/late socket
mount-matrix tests, multiplexed TLS/streaming/WebSocket acceptance, production
wrapper integration/lifecycle and actual authenticated Claude tool execution
remain pending. No credentials or model calls were used.

## Authenticated check commands and evidence limits

These commands describe optional real-key check 6.4 and the account acceptance
procedure for 6.5. Actual account results are recorded above; the commands alone
are not evidence. Repeating them with real credentials requires operator approval. First prepare the
protected installation, guard, images, policy and runtime as described in README.
Run from a disposable workspace and record CLI version, policy revision, marker
output and passed/failed/unavailable status without saving keys, headers, login
URLs or raw session transcripts. Existing API/account endpoint inventories remain
candidates until their actual flows pass. Do not add an exception after a denial
without an explicit reviewed policy revision.

```bash
# Common prepared provider environment (installation and egress_image from README).
export CLAUDE_CONTAINER_NETWORK=provider
export CLAUDE_CONTAINER_NETWORK_POLICY="$installation/agent/policies/default.json"
export CLAUDE_CONTAINER_NETWORK_RUNTIME_DIR="$HOME/.local/state/claude-egress"
export CLAUDE_CONTAINER_EGRESS_IMAGE="$egress_image"

# Optional API check: only with an available key and explicit model-call authorization.
CLAUDE_CONTAINER_NETWORK_PROFILE=anthropic-api \
    "$installation/claude-container.sh" -p 'Reply exactly API_PROFILE_OK. Do not use tools.'

# Account: only after authorizing a real login in the selected state.
env -u ANTHROPIC_API_KEY CLAUDE_CONTAINER_NETWORK_PROFILE=anthropic-account \
    "$installation/claude-container.sh" auth login --claudeai
env -u ANTHROPIC_API_KEY CLAUDE_CONTAINER_NETWORK_PROFILE=anthropic-account \
    "$installation/claude-container.sh" -p 'Reply exactly ACCOUNT_PROFILE_OK. Do not use tools.'
```

The installed 2.1.316 `auth login --help` confirms `--claudeai`, `--console`,
`--email` and `--sso`; do not assume an unverified no-browser option exists.
Host browser steps are outside the boundary. Verify actual container token
exchange, callback/manual-code behavior, streaming and later token refresh;
a successful login or CLI exit alone does not prove refresh. Do not edit/import
real tokens to manufacture a refresh result. Record unavailable/unsupported flows
without weakening TLS, namespaces, seccomp or endpoint policy. SSO hosts require
a separate explicit profile revision and are not automatically enabled.

## Guard test home mount (`sandbox-ref-3`): 2026-11-10

`tests/test_guard.py` started the production guard container with a read-only
root and no writable native home. Claude and Codex never write there for
`--version`, but OpenCode 1.18.3 creates `$HOME/.local` at startup and failed
with `EROFS`. Real launches are unaffected: every wrapper mounts a writable
home. The test now mounts an empty `notmpcopyup` tmpfs at the profile home, as
the wrappers do. A copying tmpfs failed with "no space left on device",
because it copied the npm cache from the Claude image into 64 MiB.

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --guard`, before the change | Passed: 19 tests, 1 skipped |
| `bash tests/run-runtime.sh --guard`, after the change | Passed: 19 tests, 1 skipped |

## Setup test for API-key-only profiles (`sandbox-ref-4`): 2026-11-10

At import, `tests/test_setup.py` required an authentication method with
`login_args`. OpenCode's four profiles are API-key methods only, so the shared
test failed with `StopIteration`. `setup/setup.py` already handles such
profiles. The test now works as follows:
- the generic provider method is the profile's first method, which setup
  proposes by default;
- the interactive login method is optional;
- only the login-argument checks are skipped without one.

For Claude and Codex the first method is the login method, so their checks
are unchanged.

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --setup` | Passed: 63 tests |
| `python3 -m unittest tests.test_alignment` | Passed |
| Scratch copy whose `account` method uses `credential_env` instead of `login_args`, `--setup` | Passed: 63 tests; the `sandbox-ref-3` version of the test fails there with `StopIteration` |

## Setup test with a nested configuration home (`sandbox-ref-5`): 2026-11-10

Two checks in `tests/test_setup.py` created `<home>/<config_home>` or
`<state>/<config_home>` without its parent directories. That works only for a
single-component `config_home` such as `.claude` or `.codex`. OpenCode's
`config_home` is `.config/opencode`. The test now creates the parent first;
`setup/common.py` already handled nested paths.

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --setup` | Passed: 63 tests |
| `python3 -m unittest tests.test_alignment` | Passed |
| OpenCode `--setup` with this test | Passed: 63 tests (before the fix: `FileNotFoundError` in both checks) |

## Optional agent installation files (`sandbox-ref-6`): 2026-11-10

The Pi port showed that the installation manifest covered only the wrapper,
`network/`, `setup/` and `agent/`. Pi's wrapper also reads `.version`, so a
guided-setup installation and the qualification test installation lacked a
file the wrapper needs. The profile schema gains an optional `install.files`
list (at most eight distinct relative paths outside `network/`, `setup/` and
`agent/`, and not the wrapper, `Containerfile` or `.containerignore`).
`setup/common.py` adds them to its manifest, and the qualification identity
binds them as installed code. The shared qualification test installation
also copies `Containerfile`, `.containerignore` and the declared files.
Claude declares none, so its installation is unchanged.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_agent_profile tests.test_alignment` | Passed, including the new invalid `install.files` mutations |
| `bash tests/run-runtime.sh --setup` | Passed: 63 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 18 tests |

## Wrapper-built runtime image (`sandbox-ref-7`): 2026-11-10

The Pi port showed that setup's direct `podman build` of `Containerfile`
cannot build an image the Pi wrapper accepts: the Pi recipe needs the
`PI_VERSION` and `INSTALL_BUN` build arguments and a `build-inputs-hash` label
that only the wrapper computes. The profile gains an optional
`install.runtime_build`, either `recipe` (the default, unchanged) or
`wrapper`. With `wrapper`, setup runs the installed release's
`<wrapper> --container-build` alone, under maintenance, with the candidate
image tag and an explicit `unrestricted` mode that only admits the build-only
operation, then inspects the candidate identity. The toolchain and proxy
images keep the recipe path. Claude declares nothing, so its setup is
unchanged.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_agent_profile tests.test_alignment` | Passed, including the invalid `install.runtime_build` values |
| `bash tests/run-runtime.sh --setup` | Passed: 64 tests, including the recipe and wrapper dispatch |
| `bash tests/run-runtime.sh --qualification` | Passed: 18 tests |

## Setup test with a wrapper-built runtime (`sandbox-ref-8`): 2026-11-10

`test_fresh_and_refresh_builds_keep_previous_runtime_tag` patched
`build_image`, which `prepare_artifacts` no longer calls directly since
`sandbox-ref-7`; it reached the patch only through the default `recipe` path.
With a profile declaring `install.runtime_build: "wrapper"` (Pi) the test
failed. It now patches the runtime dispatch point `build_runtime`, so it holds
for both values. No setup code changed.

| Check | Result |
| --- | --- |
| `bash tests/run-runtime.sh --setup` | Passed: 64 tests |
| Pi `--setup` with this test | The test passes (before the fix: `build_image` called 0 times) |

## Interactive account sign-in from setup (`sandbox-ref-9`): 2026-11-10

`agy` (Antigravity CLI 1.5.3) has no login subcommand: Google sign-in happens
only in its interactive TUI. A profile account method may now declare empty
`login_args`. Setup then offers `Run <name> <method> sign-in now? It opens
<name> interactively; exit it when signed in.`, runs the installed wrapper with
no agent arguments on the terminal in the scratch workspace (plus
`--container-git-worktree` when saved), and reports `verified (<name> <method>
interactive sign-in session exited successfully; no model request tested)`. The
status describes the session exit, not a confirmed sign-in. When the offer is
declined or the session fails, setup prints `Next authentication action:
<command> (sign in inside the interactive session, ...)`. Methods with
arguments and API-key methods are unchanged.

| Check | Result |
| --- | --- |
| `tests/test_agent_profile.py`, `tests/test_alignment.py` | Passed; `[]` is accepted, nine arguments, duplicates and a string are rejected |
| `bash tests/run-runtime.sh --setup` | Passed: 65 tests, including the new empty-`login_args` case; the existing login case now compares the arguments after the wrapper path |
| `bash tests/run-runtime.sh --qualification` | Passed: 18 tests |
| Shared suites | Run unchanged by Codex, OpenCode and Pi `--shared` on adoption |

## Reference propagation tool (`add-reference-propagation`): 2026-11-10

Wave 4 replaces the ad hoc adoption scripts of Wave 3 with `tools/propagate.py`
and `docs/propagation.md`. The tool is reference-only (not a shared file), so no
new tag was created; `network/`, `setup/` and the shared tests are unchanged.

| Check | Result |
| --- | --- |
| `tests/test_propagate.py` | Passed: 5 tests on disposable git repositories (dry run, apply, preconditions, scope, history files, whole-word tags, checklist, same-tag run) |
| `tests/test_alignment.py`, `tests/test_agent_profile.py` | Passed |
| `bash tests/run-runtime.sh --setup` | Passed: 65 tests (unchanged) |
| Replay of `sandbox-ref-8` to `sandbox-ref-9` on clones of Codex, OpenCode and Pi at their pre-adoption commits | The dry-run plan named the same four files and the same documents as the Wave 3 adoptions. After `--apply`, each clone's tree equals its real adoption commit except `docs/validation.md`, which is written by hand; Codex's `tests/test_reference_copy.py` passed |
| Partial scope: Antigravity clone at `51a88d8` (egress only) | `network/agent_profile.py` and `tests/test_agent_profile.py` planned; `setup/setup.py` and `tests/test_setup.py` reported as not adopted |
| Same-tag run (`sandbox-ref-9` to `sandbox-ref-9`) on clones of the four current wrappers | No files and no documents to change |
| `openspec validate add-reference-propagation --strict`, markdownlint on `docs/propagation.md`, `git diff --check` | Valid, no findings, clean |

## Setup smoke diagnostics and shared-state privacy (`sandbox-ref-10`): 2026-11-11

Change `surface-setup-smoke-errors`. An operator's Pi setup failed with only
`Setup command failed (exit 1)`. The cause, `State must be private: ~/.agents`,
became visible only after the smoke stderr was captured by hand. This tag:

- prints a bounded, sanitized stderr excerpt when the smoke launch fails;
- adds the optional profile field `native.private_shared_dirs`;
- makes the private-directory refusal name the reason and the fix.

Claude's profile keeps the default (`false`), so its behavior is unchanged.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_agent_profile tests.test_alignment` | Passed: 21 tests, 1 skipped. Includes the new field (default, `true`/`false`, rejection of `1`, `"true"`, `null` and unknown keys) and the identifier scan of shared files |
| `bash tests/run-runtime.sh --setup` | Passed: 68 tests. New cases: refusal reasons and unchanged modes; shared-directory privacy under both field values, with no engine call; smoke excerpt on failure and on a missing marker; no excerpt on success; hostile and oversized stderr bounded to 5 printable lines of 2048 characters |
| `bash tests/run-runtime.sh --qualification` | Passed: 18 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash -n claude-container.sh` | Passed. ShellCheck (Podman image `koalaman/shellcheck:stable`) reports 11 informational or warning findings. They predate this change: the file is unchanged, and the warnings concern variables assigned through `read` from the session helper |
| `openspec validate surface-setup-smoke-errors --strict`, `git diff --check` | Valid, clean |

Siblings adopt this tag with `tools/propagate.py`. Pi and OpenCode also set
`native.private_shared_dirs: true` in their profiles, because their wrappers
refuse non-private shared directories.

## Operator authenticated session: 2026-11-11

The operator ran an authenticated Claude session in provider mode with the
setup-default profile `anthropic-account`. In the TUI, they asked the model to confirm
that it could use the harness tools and to report the sandbox's access limits.
The model did both, and the operator found the result correct.

This covers an authenticated model request with tool use through the sandbox.
Real-key API (`anthropic-api`) remains unavailable. Full profile verification under the readiness checklist is not
claimed. The checklist also covers streaming and long-lived requests,
WebSockets, sign-in, token reuse and refresh, CA behavior and shell mode.

The five-wrapper parity table was aligned in the same change
(`align-parity-table`). The table extracted from each `docs/network-contract.md`,
from the `| Wrapper |` header to the first blank line, has the same SHA-256 in
all five repositories: `0b3c30bc8b2a5ba4a1623ede2b4da35234198f34e376cdeae4dc499c89c17b63`.

## Lab-host fixes integrated (`sandbox-ref-11`): 2026-11-11

Change `integrate-lab-host-fixes`. It merges the operator branch
`test/podman5-socket-url` (head `aa338f5`, forked at `sandbox-ref-2`) into
`main` (`b633a2d`, `sandbox-ref-10`) and keeps the branch behavior as it is.
The branch commits are:

- `f3fe54f` Podman 5 `unix://` host socket paths;
- `9931840` and `009da2b` Debian packages over verified HTTPS, and the host
  CA as a `build-ca` secret for the runtime and guard toolchain builds;
- `be5617e` qualification on kernels without IPv6;
- `21de614` budgets enforced only for delegated cgroup controllers;
- `0894a3c` and `50a1cd0` the read-only `/run/secrets` mask for agents,
  proxies and qualification gate containers;
- `43a17d7` the agent `/dev` tmpfs, devpts and read-only `/dev/shm`, for
  terminals when the engine forces `/dev` read-only;
- `5ecac3f` and `aa338f5` the lab-host records and the five archived
  changes.

The lab-host evidence for these commits is recorded in the sections that
the branch adds above.

Conflict resolution:

- `openspec/specs/container-setup/spec.md`: the `main` requirements and the
  branch requirement are both kept.
- `setup/setup.py`: `build_runtime()` gains the host CA bundle. A
  recipe-built runtime passes it to the build as the `build-ca` secret, as
  on the branch. A wrapper-built runtime (`install.runtime_build: wrapper`)
  receives setup's trust selection explicitly, through
  `<PREFIX>_TRUST_HOST_CA` and `<PREFIX>_CA_BUNDLE`, instead of inheriting
  the operator's shell values. This is the new `container-setup`
  requirement "Wrapper-built runtime receives host CA trust".
- `tests/test_setup.py`: both sides are kept. Three smoke tests now
  provide the engine controller query that the branch added to the smoke:
  two from the branch, and `test_failed_smoke_shows_a_bounded_sanitized_stderr_excerpt`
  from `main`, which meets the query only after the merge.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 347 tests, 66 skipped. `test_ignored_signals_force_owned_removal` failed once on timing (3.43 s against 3.5 s) before the resolution and passed afterwards; it is a known timing-sensitive test |
| `bash tests/run-runtime.sh --setup` | Passed: 71 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 26 tests. It needs `localhost/claude-guard-toolchain:development`, rebuilt from the new recipe (`215f5ffc1023`) |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped |
| `bash tests/run-runtime.sh --network` | Passed: 20 tests |
| Runtime image build from the new `Containerfile` | Passed: Debian fetched over `https://deb.debian.org`, sources stay HTTPS, no `/tmp/apt-bootstrap-ca.pem`; development tag `localhost/claude-code:integrate-ref-11` (`949298d43d2d`) |
| `bash tests/run-runtime.sh` (`test_runtime.py`, including `image-smoke.sh` in both state modes) with that image | Passed: 16 tests |
| `tests/test_image_pins.py`, `tests/test_alignment.py`, `tests/test_agent_profile.py` | Passed: 5 and 21 tests |
| `bash -n` on `claude-container.sh`, `tests/image-smoke.sh`, `tests/run-runtime.sh`; `git diff --check` | Passed, clean |
| `--container-setup` with refresh approved, operator-run on this host | Passed (operator-reported): the runtime, toolchain and proxy images were rebuilt; `Sandbox qualification: locally-qualified`; `Sandbox: ready`. Runtime `0fb0d09b935d`, toolchain `215f5ffc1023`, proxy `3352c336ff71`. Engine Podman 4.9.3 with runc 1.3.4; controllers `[cpu memory pids]`, so every budget is enforced. The operator also ran a session and found it correct |
| Agent device layout in a session on the new release | Passed: `/dev` is a `rw,nosuid,noexec` tmpfs (64 MiB), `/dev/pts` is devpts, `/dev/shm` and `/run/secrets` are read-only empty tmpfs |
| `--container-setup` on the Rocky Linux 9 lab host, on the tagged state | Passed (operator-reported, 2026-11-11): the runtime, toolchain and proxy images were rebuilt (tag suffix `setup-144be313169b4ddfb01b3f77a33a9f40`); `Sandbox qualification: locally-qualified`; `Sandbox: ready`. Both state directories were prepared as private. No authenticated model request |
| `--container-setup` on the newer WSL host (kernel `6.18.58.1-microsoft-standard-WSL2`), on the tagged state | Passed (operator-reported, 2026-11-11): the runtime, toolchain and proxy images were rebuilt (tag suffix `setup-d790d5e028ab491abe23e91f54c11824`); `Sandbox qualification: locally-qualified`; `Sandbox: ready`. No authenticated model request |

Every restricted installation must rebuild and rerun setup or qualification.
The qualification identity (IPv6 state, enforced budget sets), the shared
code digests and the runtime image identity all change.

Known follow-up: the guard accepts any tmpfs mounted read-only at
`/run/secrets`. A read-only mount still allows `connect()` to an existing
socket, so a stricter check (mountinfo root `/` and an empty directory) will
be evaluated after the host tests. The behavior is unchanged in this tag.

The five-wrapper parity table now names `sandbox-ref-11`. The sibling tables
match it once each wrapper adopts the tag with `tools/propagate.py`.

## Qualification working directory and runtime-build test (`sandbox-ref-12`): 2026-11-12

Change `fix-shared-gate-workdir-and-runtime-build-test`. Two shared defects
found while adopting `sandbox-ref-11` in the wrappers:

- **Qualification containers depended on the image `WORKDIR`.**
  - The gate containers (`Gate.common()`) and the security-identity probe
    (`qualification_records.security_probe_args()`, extracted from
    `fingerprint()`) now pass `--workdir /`. Before, Podman created and
    chowned a `WORKDIR` missing from the image layers, which failed for the
    Rocky host's domain UID under `--userns=keep-id` (seen in Codex).
  - The probes use only absolute paths. The guarded probe keeps the
    wrapper's own `--workdir`.
- **A shared setup test assumed a recipe-built runtime.**
  - `test_runtime_build_receives_host_ca_only_when_trusted` now pins
    `install.runtime_build: recipe`. Before, it failed in Pi
    (`runtime_build: wrapper`).
  - Wrapper-built runtimes stay covered by
    `test_runtime_build_follows_the_profile`.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 348 tests, 66 skipped. New: `--workdir /` in the gate common arguments and in the security probe arguments |
| `test_runtime_build_receives_host_ca_only_when_trusted` with the profile set to `wrapper` (one-off run) | Passed. The previous version of the test fails in the same run |
| `bash tests/run-runtime.sh --qualification` | Passed: 27 tests, real gate containers |
| `bash tests/run-runtime.sh --setup` | Passed: 71 tests |
| Pre-fix Codex image `8ae054805108` (`WORKDIR /workspace`, in no layer) with the gate's common arguments | With `--workdir /`: the container starts in `/` and `/workspace` does not exist. Without it: Podman creates `/workspace` at start (time 11:15:33, equal to the start time) |
| Domain-UID host (Rocky Linux 9) | Pending: the operator runs it after wrapper adoption |

The shared code digests change, so restricted installations rerun
qualification after adopting this tag.

## Engine-provided `/dev` for pseudo-terminals: 2026-11-12

Change `use-engine-dev-for-pseudo-terminals`, launcher only. No shared file
changes, so no new reference tag.

Agent and shell containers no longer mount their own `/dev` tmpfs or
`devpts`. The explicit `devpts` from `sandbox-ref-11` took the kernel
defaults `mode=600,ptmxmode=000`, so no process in a session could open a
pseudo-terminal. The terminal itself still attached, because the engine
allocates the console outside that `devpts`. Antigravity found the defect,
because agy runs tool commands in a PTY. The same fix passed its operator
tests on this host, the Rocky Linux 9 lab host and the newer WSL host.

Measured on this host (Podman 4.9.3, image
`localhost/claude-code:setup-11645a29317d4621bf77bc5efc1437af`,
`--read-only --userns=keep-id --cap-drop=all`):

| Layout | `/dev/pts` options | `pty.openpty()` | `/dev` |
| --- | --- | --- | --- |
| Explicit `/dev` tmpfs and `devpts` (previous) | `mode=600,ptmxmode=000` | "out of pty devices" | `ro,nosuid,noexec` |
| Explicit `/dev`, `devpts` and `--device /dev/ptmx` | `mode=600,ptmxmode=000` | "out of pty devices": the engine replaces `/dev/ptmx` with a `pts/ptmx` link | `ro,nosuid,noexec` |
| Engine `/dev` (adopted) | `mode=620,ptmxmode=666` | `/dev/pts/0` | `ro,nosuid` |

`--mount type=devpts,destination=/dev/pts,ptmxmode=0666` is rejected:
"ptmxmode: invalid mount option".

On Podman 5, `/dev` is now the engine's writable tmpfs without `noexec`. No
device can be created without capabilities. The requirement
"Terminal-compatible device mounts" is replaced by "Engine-provided device
mounts allow pseudo-terminals".

| Check | Result |
| --- | --- |
| `test_pseudo_terminals_and_device_masks` (new) with the previous launcher | Failed: "out of pty devices" |
| `test_pseudo_terminals_and_device_masks` with the fix | Passed |
| `tests/test_wrapper.py` | Passed: 75 tests, 1 skipped. With the previous launcher, the updated assertions fail (27 failures) |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 349 tests, 67 skipped (the runtime tests are opt-in) |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 17 tests, including `test_explicit_temporary_mounts_and_lifecycle` and `test_pseudo_terminals_and_device_masks` |
| Operator `--container-setup` and an interactive session on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator-reported, 2026-11-12): setup completed on all three hosts, and the operator talked to the model (Opus 5.5) in an attached terminal session on each |

Qualification digests the launcher, so restricted installations rerun
`--container-setup`. The runtime image is unchanged.

## Toolchain library: 2026-11-13

Change `add-toolchain-library`, shared code (`setup/toolchains.py`, the
`TOOLCHAINS` and `TOOLCHAINS_DIR` profile suffixes, the installed and qualified
file lists) and this wrapper's launcher. Reference tag `sandbox-ref-13`.

Sessions mount an operator-managed host library read-only, with `nosuid` and
`nodev`, at `/toolchains`. The operator manages it with
`--container-toolchain add|list|remove|verify`.
- Toolchains are relocatable prefixes from digest-pinned image paths or
  checksummed local archives, each checked in the runtime image without
  network before it is accepted.
- Default toolchains are appended after the image `PATH`; `env.sh` puts a
  toolchain first for one command.
- The guard, proxy, policy and network modes are unchanged.

| Check | Result |
| --- | --- |
| `tests/test_toolchains.py` (new, shared) before `setup/toolchains.py` existed | Failed: module missing |
| `tests/test_toolchains.py` | Passed: 21 tests (recipe validation, archive checksum, unsafe members, permissions, image source and maintenance, hardened check, failed check, replace/remove, lock, `requires`, default conflicts, generated files, `launch-env`, base reference) |
| New `tests/test_wrapper.py` cases with the previous launcher | Failed as intended (dispatch, mount, private creation, unsafe library, disabled mount, appended `PATH`, restricted `--mount-target`) |
| `tests/test_wrapper.py` | Passed: 81 tests. Two existing cases now expect the specified behavior: an exposed home workspace contains the default library and stops unless the library is moved or omitted; `~/.local/share` may contain only `sandbox-toolchains` |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 380 tests, 71 skipped (the runtime tests are opt-in) |
| `bash tests/run-runtime.sh` (image `localhost/claude-code:setup-11645a29…`) | Passed: 19 tests, including the archive and image sources, a failing check, the read-only mount, the default environment that keeps the image's `node` and `python3`, and the omitted mount |
| `bash tests/run-runtime.sh --network` (full suite; its synthetic installation now includes `setup/toolchains.py`, `setup/common.py` and `Containerfile`) | Passed: 22 tests, 1 skipped (the opt-in documented examples) |
| `bash tests/run-runtime.sh --network -k toolchain` | Passed: a toolchain added on the host while an offline session was running became usable in that session, with no direct network |
| `SANDBOX_TOOLCHAIN_EXAMPLES=1 bash tests/run-runtime.sh --network -k documented_toolchain` | Passed: all six recipes in `docs/toolchains/` added, then used in one offline session (see below) |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed on all three hosts (operator, 2026-11-13) |
| Operator toolchain check on this host: a toolchain added with `--container-toolchain add` and used by the agent session | Passed (operator, 2026-11-13) |

Documented examples, verified 2026-11-13 in an offline session:

| Recipe | Source identity | Result |
| --- | --- | --- |
| `java21` | `docker.io/library/eclipse-temurin@sha256:0a3f329821dcadf54b2a3033a15e2e9f007069a9db43d7f51897e6b80e726b07` (`/opt/java/openjdk`) | Temurin 21.0.13 runs on the glibc 2.36 runtime although the image is Ubuntu-based |
| `maven3.9` | `docker.io/library/maven@sha256:99e61abcff91a9b1333463bd8451fb18495d6eba9250ac66a338b518f8278320` (`/usr/share/maven`) | `mvn -v` 3.9.16 with Java from `java21` through `requires`; jansi prints a native-library warning because `/tmp` is `noexec` |
| `go` | `docker.io/library/golang@sha256:4fa7c968ba93f1635670522dbb01a2c78150443e1385746924566079f36570ea` (`/usr/local/go`) | `go test` passes with `GOTMPDIR` under the workspace |
| `node24` | `node-v24.22.3-linux-x64.tar.xz`, SHA-256 `4f2b175a…66fcfb` (nodejs.org `SHASUMS256.txt`) | `node --version` v24.22.3 through `env.sh`; `node` by name stays the image's v22 |
| `python3.13` | `cpython-3.13.18+20261110-x86_64-unknown-linux-gnu-install_only.tar.gz`, SHA-256 `50c774f6…b37cc` (release `SHA256SUMS`) | `ssl`, `sqlite3` and `venv` import; `python3` by name stays `/usr/bin/python3` |
| `rust` | image built from `docs/toolchains/rust-musl.Containerfile` (`docker.io/library/rust@sha256:7c7d4eb4d05b7781187a327809466cfddf29753f6defdc3d19a0e291951b7a37` plus the musl target) | `cargo build --offline` of a new crate for `x86_64-unknown-linux-musl`, linked by `rust-lld`, runs and prints `Hello, world!` |

The defaults `java`, `mvn`, `go` and `cargo` also ran by name in that session.
SELinux and AppArmor enforcement were not tested; the README says so.
Qualification digests the launcher and `setup/toolchains.py`, so every
restricted installation reruns `--container-setup`.

## Qualification fixture and test runner (`sandbox-ref-14`): 2026-11-13

Change `fix-qualification-fixture-setup`. Two test defects present since
`sandbox-ref-13`, found while Codex adopted that tag. Production code is
unchanged.

- **The shared qualification runtime fixture lacked `setup/`.**
  - Since `sandbox-ref-13`, `SHARED_CODE` includes `setup/toolchains.py`.
    The `QualificationRuntime` installation in `tests/test_qualification.py`
    did not copy it, so six real-engine tests failed with
    `No such file or directory: …/installed/setup`. The same failure appeared
    here and in Codex.
  - The fixture now copies `FIXTURE_SETUP_FILES` (`setup/common.py`,
    `setup/toolchains.py`). A unit test checks that the tuple covers every
    `setup/` entry of `SHARED_CODE`.
- **`bash tests/run-runtime.sh --wrapper` failed** with 190 failures, also on
  `main`.
  - The runner set no `SANDBOX_TEST_TMPDIR`, so wrapper fixtures were created
    under the image's world-writable `/tmp`, which the toolchain library
    refuses as an ancestor.
  - The runner now mounts a private executable tmpfs at `/sandbox-test-tmp`
    (`0700`, `U=true`, 1 GiB) and sets `SANDBOX_TEST_TMPDIR` to it in every
    mode. This file is not shared.
- **Procedure.** The `sandbox-ref-13` record lists neither `--qualification`
  nor `--wrapper`, and that tag left the parity cells on `sandbox-ref-12`.
  `docs/propagation.md` step 1 now requires every mode that
  `tools/propagate.py` prints for the changed shared files, plus
  `--qualification` for any change to a file in `SHARED_CODE`.

| Check | Result |
| --- | --- |
| New fixture unit check with an empty tuple | Failed as intended |
| `python3 -m unittest tests.test_qualification tests.test_alignment` (private tmpfs) | Passed |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 381 tests, 71 skipped |
| `bash tests/run-runtime.sh --wrapper` on `main` before the runner fix | Failed: 190 failures, toolchain library under the world-writable `/tmp` |

Runner modes after both fixes, with image `localhost/claude-code:setup-11645a29…`:

| Mode | Result |
| --- | --- |
| `--wrapper` | Passed: 81 tests |
| `--setup` | Passed: 71 tests |
| `--setup-runtime` | Passed: 2 tests |
| `--qualification` | Passed: 28 tests, including the six that had failed |
| `--guard` | Passed: 20 tests, 1 skipped |
| `--network` | Passed: 22 tests, 1 skipped (the opt-in documented toolchain examples) |
| default (`tests/test_runtime.py`) | Passed: 19 tests |
| `--shared` | Not offered by this runner; the unit discovery covers the shared suites |

No qualification input changed, because test files are not digested.
Installations qualified on `sandbox-ref-13` stay valid; no rerun of
`--container-setup` is needed for this tag.

Operator follow-up (2026-11-13): `main` and `sandbox-ref-14` pushed; the
operator reports that the tests passed in all environments (this host, the
Rocky Linux 9 lab host and the newer WSL host).

## XDG variables protected from toolchains (`sandbox-ref-15`): 2026-11-13

Change `protect-xdg-toolchain-variables`, shared code (`setup/toolchains.py`).
Found while planning the OpenCode adoption. OpenCode places its state with
`XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_CACHE_HOME` and `XDG_STATE_HOME`, and
Podman keeps the last `--env` for a name (checked on this host). A default
toolchain with an XDG variable would therefore have moved OpenCode's state in
new sessions. Every `XDG_` variable is now protected, like the wrapper prefix,
both in `add` and in `launch-env`.

| Check | Result |
| --- | --- |
| New `xdg variable` recipe case and `launch_env` index case with the previous module | Failed as intended |
| `python3 -m unittest tests.test_toolchains tests.test_alignment` (private tmpfs) | Passed |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 382 tests, 71 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 71 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 28 tests |
| `bash tests/run-runtime.sh --wrapper` | Passed: 81 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 19 tests |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator-reported, 2026-11-13); `main` and `sandbox-ref-15` pushed |

Images: `localhost/claude-code:setup-11645a29…`. `setup/toolchains.py` is
qualified code, so restricted installations rerun `--container-setup`.

## Agent-neutral toolchain comment (`sandbox-ref-16`): 2026-11-13

Change `neutral-toolchain-comment`. The `sandbox-ref-15` comment in the shared
`setup/toolchains.py` named an agent ("OpenCode"). In OpenCode, whose profile
lists the identifier `opencode`, the agent-identifier scans of
`tests/test_alignment.py` and `tests/test_reference_copy.py` failed on it.
The comment is now neutral. No code changed.

| Check | Result |
| --- | --- |
| `git grep -i` of `network/`, `setup/` and the shared tests (without `network/bin`) for the identifiers of all five profiles | No match |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 382 tests, 71 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 71 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 28 tests |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator-reported, 2026-11-13); `main` and `sandbox-ref-16` pushed |

The digest of `setup/toolchains.py` changes, so restricted installations
rerun `--container-setup`.

## Toolchain variables shared across wrappers (`sandbox-ref-17`): 2026-11-14

Change `share-toolchain-env-across-profiles`. Porting the toolchain library to
Antigravity found two defects of the shared `setup/toolchains.py`:

- Antigravity removes `DBUS_SESSION_BUS_ADDRESS` with `--unsetenv`. On this
  host's engine (Podman server 4.9.3, client 4.3.1), `--unsetenv` does not
  remove a value given with `--env`:
  `podman run --env DBUS_SESSION_BUS_ADDRESS=x --unsetenv DBUS_SESSION_BUS_ADDRESS …`
  prints `x`. A default toolchain that set the variable would reach the
  session. For a name repeated with `--env`, the last value wins.
- The protected set included the current wrapper's profile variables. A
  recipe accepted by one wrapper (for example one setting `GEMINI_API_KEY`
  through Claude) made another wrapper's `launch-env` fail, so that wrapper
  started no session with the shared library.

Changes:

- `DBUS_SESSION_BUS_ADDRESS` joins the neutral protected set.
- The protected names form two groups:
  - **neutral:** the same in every wrapper. `add` rejects them and
    `launch-env` fails on them, as before;
  - **profile:** the wrapper's prefix, configuration, approval and
    credential variables. `add` still rejects them, while `launch-env`
    leaves them out of the session and prints one warning per toolchain and
    variable.
- The README "Protected variables" bullet describes both groups.

| Check | Result |
| --- | --- |
| New `tests/test_toolchains.py` cases with the `sandbox-ref-16` module | Failed as intended (bus variable rejected in `add`; bus variable in the index; profile variables from the shared index) |
| `python3 -m unittest tests.test_toolchains tests.test_alignment tests.test_agent_profile` (private tmpfs) | Passed: 45 tests |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs; the `--shared` mode of the wrappers) | Passed: 384 tests, 71 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 71 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 28 tests |
| `bash tests/run-runtime.sh --wrapper` | Passed: 81 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 19 tests |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator-reported, 2026-11-14); `main` and `sandbox-ref-17` pushed |

The digest of `setup/toolchains.py` changes, so restricted installations
rerun `--container-setup`.

## Shared session boundaries (`sandbox-ref-18`): 2026-11-15

Change `harden-shared-session-boundaries`, from the cross-wrapper review of
2026-11-14:

- **Agent variables (H1, shared part):** `agent/profile.json` gains the
  optional `native.protected_env`, a list of variables and `_`-terminated
  prefixes that the agent itself reads. The profile loader validates it
  (format, prefixes of at least three characters, no duplicates, no neutral
  names). `setup/toolchains.py` treats them as profile variables: `add`
  rejects them, and `launch-env` leaves them out with one warning naming the
  toolchain. The neutral names moved into `network/agent_profile.py`
  (`NEUTRAL_ENV`, `NEUTRAL_ENV_PREFIXES`), unchanged. Claude declares
  `CLAUDE_CODE_`, `ANTHROPIC_`, `DISABLE_TELEMETRY`, `DISABLE_AUTOUPDATER`,
  `DISABLE_ERROR_REPORTING` and `ENABLE_CLAUDEAI_MCP_SERVERS`. Before this
  change a toolchain could set `ANTHROPIC_BASE_URL`, which Claude does not
  override in any mode.
- **Working directory (M4):** `toolchains.check()` runs with `--workdir /`,
  like qualification since `sandbox-ref-12`. The Claude `Containerfile`
  creates `/workspace` in the package step, and `tests/test_image_pins.py`
  gained `workdir_violations` from Codex.
- **State and workspace (M3):** the shared `writable_mounts()` refuses an
  isolated state directory that is, contains or lies inside the workspace
  (the parent in worktree mode), so managed launches refuse it in every
  wrapper with this tag. The Claude launcher refuses it on direct launches,
  after the tool prerequisites and before any engine call.
- **Signals (M2, Claude part):** `podman start --attach` uses
  `--sig-proxy=false`, like the other four wrappers; the wrapper's shutdown
  alone forwards INT, TERM and HUP.
- **Alignment tests (L2):** the mismatch test now runs the real check. The
  check reads the launcher's code and its help text separately: every profile
  variable must appear in the code (except `TOOLCHAINS_DIR`, read by shared
  code), and every prefix-derived variable in the help text (except
  `QUALIFICATION_INPUT`, set by setup). Ignoring the help text entirely, as
  the review proposed, failed in all five wrappers on `TOOLCHAINS_DIR`. The
  new test passes on copies of the four adopters.

| Check | Result |
| --- | --- |
| New tests with the old code | Failed as intended: Claude toolchain variables reached the session, `WORKDIR /workspace` not created, state overlap accepted, mismatch test vacuous |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs; the `--shared` mode of the wrappers) | Passed: 391 tests, 72 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 72 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests |
| `bash tests/run-runtime.sh --qualification` | Passed: 28 tests |
| `bash tests/run-runtime.sh --wrapper` | Passed: 83 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 19 tests |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator-reported, 2026-11-15); `main` and `sandbox-ref-18` pushed |

Runtime image: setup image `0fb0d09b935d`, tagged
`localhost/claude-code:latest` only for the runs and untagged by name
afterwards. `setup/common.py`, `setup/toolchains.py` and
`network/agent_profile.py` change, and so does the `Containerfile`, so
restricted installations rerun `--container-setup`, which rebuilds the image.

## Reference shell (`sandbox-ref-19`): 2026-11-15

Change `establish-sandbox-reference`. `sandbox-container` takes over the
reference role from `claude-container`: its history was imported unchanged
(merge `9ff66c8`, tree equal to `claude-container` `094ec39`, tags
`sandbox-ref-1` to `sandbox-ref-18` kept), so every entry above was recorded
for the Claude wrapper while it held this role and is history, not evidence of
the shell.

- **Reference shell:** `sandbox-container.sh` opens Bash with the profile
  `sandbox-container` (`"auth": {}`, no approval-bypass variable, empty policy
  profiles). `offline` is the default, `unrestricted` is explicit, `provider`
  is refused before any engine operation. An offline launch without the guard
  manifest stops with setup guidance before engine queries. Bash history lives
  in `~/.config/sandbox-container` (or the isolated home); the wrapper sets
  `HISTFILE` after the toolchain environment.
- **Image:** same pinned `node:22-bookworm-slim` base and HTTPS apt block as the
  agent wrappers, `@fission-ai/openspec@2.0.0`, no agent CLI, `bash` entrypoint.
- **Shared code:** profiles may declare no authentication method and no
  approval bypass; such a policy has no profiles; session helper, setup and
  qualification refuse provider mode for them; setup offers only offline and
  unrestricted and defaults to offline.
- **Shared tests:** module-level tests use the fixture profiles in
  `tests/fixtures/` (`fixture-agent` with two `.test` methods, `fixture-shell`
  without methods). Setup checks that launch the wrapper moved to the per-agent
  `tests/test_setup_wrapper.py`; the qualification runtime gate uses the real
  wrapper and profile. Alignment checks neutral `SANDBOX_*` names against the
  wrapper prefix and forbids checkout-profile reads in the other shared tests.
- **Provider evidence:** the reference has no provider mode, so
  `tests/provider_session.py` drives `network/session.py` from a protected
  fixture installation with the production guard, relay and proxy; TLS binding,
  real proxy, CA, budget, exhaustion and proxy-death cases run through it.
  Wrapper provider lifecycle tests (signals, recovery, stalled cleanup) and the
  Claude authenticated/CLI tests stay in the agent wrappers.
- **Launcher fix:** the lifetime notice used Bash `SECONDS` (whole seconds), so
  a short failing session crossing a second boundary was reported as a reached
  limit; it now measures with `EPOCHREALTIME`. The new boundary test failed with
  the old launcher and passed 32 consecutive isolated runs plus two full
  `--wrapper` runs with the fix. The same defect remains in the agent wrappers.

Environment: WSL2 kernel 6.6.87.2-microsoft-standard-WSL2 x86_64, Podman
server 4.9.3 (rootless, same-host Unix service), runtime image
`localhost/sandbox-container:latest` (`f7a1e11124c3`), guard toolchain
`215f5ffc1023` tagged `localhost/sandbox-container-guard-toolchain:development`.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 399 tests, 66 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 66 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests (real offline setup, qualification `locally-qualified`, persistent history) |
| `bash tests/run-runtime.sh --qualification` | Passed: 28 tests, 1 skipped (TLS stage needs provider mode) |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped (305-second idle check) |
| `bash tests/run-runtime.sh --network` | Passed: 16 tests, 1 skipped (documented toolchain downloads) |
| `bash tests/run-runtime.sh --network-policy` | Passed: 15 tests |
| `bash tests/run-runtime.sh --network-feasibility` | Passed: 1 test |
| `bash tests/run-runtime.sh --wrapper` | Passed: 80 tests (after the lifetime fix; one earlier full run failed on the boundary defect) |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 19 tests |
| `tools/propagate.py` dry run against a clone of `codex-container` (`sandbox-ref-18` to a local tag) | Passed: 16 modified and 4 added shared files, documents and runner checklist listed |
| `git diff --check`, `bash -n sandbox-container.sh` | Passed |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator-reported, 2026-11-15), managed launch from a project included; `main` and `sandbox-ref-19` pushed. The newer WSL host needed host CA trust (VPN with TLS inspection), so setup there used a non-default answer and imported the host CA bundle |

Every agent wrapper must adopt `sandbox-ref-19` in its own change; the shared
test ownership moves with it.

## Adoption blockers (`sandbox-ref-20`): 2026-11-16

Change `fix-adoption-blockers`, found while planning Claude's adoption of
`sandbox-ref-19`. No wrapper adopts `sandbox-ref-19`; all adopt this tag.

- **Shared `tests/test_guard.py`:** `guarded_multiplex` took the proxy image with
  `environment[profile_env('EGRESS_IMAGE')]`, which names the fixture variable,
  while each wrapper's `test_network_runtime.provider_fixture()` returns its own
  names. It now takes the single harness entry ending in `_EGRESS_IMAGE`.
- **`tools/propagate.py`:** `--apply` also points a manifest written while
  `claude-container` held the reference role at this repository (`SIBLING`,
  docstring, skip message); the dry run reports it; a manifest without a
  `SIBLING` line is refused.

| Check | Result |
| --- | --- |
| `codex-container` copy with `sandbox-ref-19` applied, `--guard -k guarded_multiplex` | Failed as expected: `KeyError: 'FIXTURE_AGENT_EGRESS_IMAGE'` |
| Same copy with the changed `tests/test_guard.py` | Passed: 3 tests, 1 skipped (idle check) |
| `python3 -m unittest discover -s tests -p test_propagate.py` | Passed: 8 tests |
| Clone of `codex-container` next to this checkout, `--apply` from `sandbox-ref-18` to a local tag, then its `tests/test_reference_copy.py` | Passed: 5 tests; the sibling check ran against `sandbox-container` instead of skipping |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 402 tests, 66 skipped |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped |
| `bash tests/run-runtime.sh --network` | Passed: 16 tests, 1 skipped |
| `git diff --check` | Passed |

No installed code, image or profile changes: installations need no new setup.

## Lifetime notice clock (2026-11-16)

The real-expiry lifetime notice was intermittently missing: about one run in ten
of `test_session_lifetime_limit_and_early_exit` in `antigravity-container`, and
once in the Codex `--network` suite, with exit status 255 but no notice. Bash
`EPOCHREALTIME` follows the wall clock, and WSL2 steps it backwards to
resynchronise with the host: in 30 raw `podman create --timeout 3` plus
`podman start --attach` runs, the monotonic clock always measured at least
3.9 s, while the wall clock measured 2.15 s once (a 1.84 s backward step).

The launcher now measures the session from just before `podman create` with
`/proc/uptime` (monotonic, centiseconds since boot), falling back to `SECONDS`
only if `/proc/uptime` cannot be read. The threshold is unchanged: the notice
appears when a failing session has lasted at least the limit.

| Check | Result |
| --- | --- |
| `python3 -m unittest tests.test_wrapper -k lifetime -k boundary -k timeout` (disposable container), 5 runs | Passed 5 of 5 |
| `antigravity-container`: `bash tests/run-runtime.sh -k test_session_lifetime_limit_and_early_exit`, 10 runs | Passed 10 of 10 (before the fix: failed 2 of 10) |
| `bash -n` on the launcher | Passed |

No installed code, image or profile changes: installations need no new setup.

## Guard test home (`sandbox-ref-21`): 2026-11-16

Change `fix-guard-agent-home`, found in OpenCode's adoption of `sandbox-ref-20`.

- **Shared `tests/test_guard.py`:** `production_container` ran the real agent
  image with the fixture profile's home (`/fixture-home`) as its writable tmpfs.
  It now mounts `AGENT_HOME`, the checkout's real home, which
  `tests/sandbox_profile.py` exposes next to `AGENT_COMMAND`.

| Check | Result |
| --- | --- |
| `opencode-container` on `sandbox-ref-20`, `bash tests/run-runtime.sh --guard` | Failed as expected: `test_production_filter_and_landlock_on_real_rootless_kernel`, `EROFS: read-only file system, mkdir '/opencode-home/.local'` |
| Same checkout with the changed `tests/test_guard.py` and `tests/sandbox_profile.py` (temporary, restored) | Passed: 20 tests, 1 skipped |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 402 tests, 66 skipped |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped |
| `git diff --check` | Passed |

No installed code, image or profile changes: installations need no new setup.

## Launcher contract (2026-11-16)

Change `define-launcher-contract`: analysis and contract only, no code, spec
or shared-file change and no tag. Results in `docs/launcher-contract.md` and
`docs/launcher-test-map.md`.

Read: the six launchers and their `tests/test_wrapper.py` at sandbox-container
`4e0f116`, claude-container `6cac46f`, codex-container `6951d1e`,
antigravity-container `116c7a8`, opencode-container `36299d4`, pi-container
`f6c194d` (all on `sandbox-ref-21`), and each launcher's `--container-help`
run with an empty `HOME` and no engine.

| Check | Result |
| --- | --- |
| Phase rows (seven phases) | 95: 59 same, 15 union, 5 hook, 11 user decisions (U1-U9), 5 cross-references to other rows |
| User decisions | U1-U9 recorded with their answers |
| Wrapper test cases mapped | 488 of 488 (S 80, C 83, X 85, A 80, O 69, P 91), none unmapped |
| Hook cells naming an undefined hook | 0 |
| Visible changes without a spec delta row | 0 |
| `openspec validate define-launcher-contract --strict` | Passed (`skip_specs`) |
| `git diff --check` | Passed |

Independent review of the contract (2026-11-16): a read-only reviewer checked
`docs/launcher-contract.md` and `docs/launcher-test-map.md` against the six
launchers, tests, profiles and specs.

| Check | Result |
| --- | --- |
| Findings | 28: 6 high (H1-H6), 13 medium (M1-M13), 9 low (L1-L9); every high finding verified against the launcher source |
| Resolutions | all 28 recorded in "Review findings"; user decisions U10-U14 for the five that needed one |
| Test map after regeneration | 488 of 488 cases mapped (S 80, C 83, X 85, A 80, O 69, P 91), 25 marked "shared (rewrite)" |
| Visible changes without a spec delta row | 0 |
| `openspec validate define-launcher-contract --strict` | Passed (`skip_specs`) |
| `git diff --check` | Passed |

Second independent review of the contract (2026-11-16), on the corrected
document.

| Check | Result |
| --- | --- |
| Findings | 34: 7 high (H-a to H-g), 14 medium, 13 low; the earlier resolutions H2-H6, M1-M11, L1, L3-L5, L7 and L9 confirmed present |
| Resolutions | all recorded in "Review findings › Second review"; user decisions U15-U18 |
| Test map after regeneration | 488 of 488 cases mapped, 41 marked "shared (rewrite)"; four other shared test files listed |
| `openspec validate define-launcher-contract --strict` | Passed (`skip_specs`) |
| `git diff --check` | Passed |

## Shared launcher core (change `implement-shared-launcher`): 2026-11-17

`launcher/core.sh` implements `docs/launcher-contract.md` (decisions U1-U18,
both reviews). `sandbox-container.sh` is the thin entry script and
`agent/launcher.sh` the reference's profile data (shell profile, no hooks).
Shared tests: `tests/test_launcher.py` (106 cases: the reference's launcher
cases run through the fixture shell root, plus cases for the fixture agent part
with every hook, provider mode included) on the shared fake engine
`tests/fake_podman.py`; the reference's `tests/test_wrapper.py` keeps 6
shell-profile cases. Shared Python: profile fields `native.exec` and
`native.exec_tmp`, no `install.runtime_build`; installation, qualification
identity, preflight and managed-launch trust lists include the core files; a
missing mode follows the profile default; setup builds through the wrapper.
`tools/propagate.py` adopts a shared directory that the new tag introduces.

Findings during validation, fixed in this change:

- The per-wrapper runtime fixtures (`test_network_runtime.py`, shared
  `test_qualification.py`) copied installations without the core files.
- `test_setup_runtime.py`'s engine shim answered every `image inspect` of the
  prepared image with its ID, so the new freshness check read the ID as the
  `build-inputs-hash` label; the shim now answers only `{{.Id}}`.
- `test_runtime.py` asserted the old 256/16/256 MiB layout (U7).
- `tests/run-runtime.sh --wrapper` now also runs `test_launcher.py`.

Environment: WSL2 6.6.87.2, Podman server 4.9.3 (client 4.3.1), reference image
rebuilt through the new build-only path: `localhost/sandbox-container:latest`
`326bdf332f03`, `build-inputs-hash`
`5fff7415583965f884f5d901b464c60c3766c73d4f313b57c06597eb5056d593`.

| Check | Result |
| --- | --- |
| `--container-build` alone (real engine, maintenance) | Passed: built, labeled, no session container |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 440 tests, 66 skipped |
| `bash tests/run-runtime.sh --setup` | Passed: 67 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed: 2 tests (after the shim fix) |
| `bash tests/run-runtime.sh --qualification` | Passed: 29 tests, 1 skipped |
| `bash tests/run-runtime.sh --guard` | Passed: 20 tests, 1 skipped |
| `bash tests/run-runtime.sh --network` | Passed: 16 tests, 1 skipped |
| `bash tests/run-runtime.sh --network-policy` | Passed: 15 tests |
| `bash tests/run-runtime.sh --network-feasibility` | Passed: 1 test |
| `bash tests/run-runtime.sh --wrapper` | Passed: 112 tests (`test_launcher.py`, `test_wrapper.py`) |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 19 tests |
| `tools/propagate.py` dry run against a clone of `claude-container` (`sandbox-ref-21` to a temporary local tag) | Passed: adds `launcher/core.sh`, `tests/test_launcher.py`, `tests/fake_podman.py` and the fixture launcher parts; nothing "not adopted" |
| `git diff --check`, `bash -n` on the entry script and core | Passed |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator-reported, 2026-11-17); `main` pushed, `sandbox-ref-22` tagged on the merge |

The installed and qualified code changes: installations rerun `--container-setup`.

## Shared test identifiers (`sandbox-ref-23`): 2026-11-17

Change `fix-shared-test-identifiers`, found in Claude's adoption of `sandbox-ref-22`.

- **Shared `tests/test_launcher.py`:** seven lines carried Claude identifiers
  (`CLAUDE_YOLO`, `ANTHROPIC_BASE_URL`, an alias named `claude`) from the
  reference's old `tests/test_wrapper.py`. They now use `OTHER_AGENT_YOLO`,
  `OTHER_AGENT_BASE_URL` and `agent-alias`, with the same meaning.
- **Shared `tests/test_alignment.py`:** a new case scans the shared files for the
  identifiers of every wrapper checkout next to this one (only the `identifiers`
  field of each `agent/profile.json` is read); without siblings it is skipped.

| Check | Result |
| --- | --- |
| `claude-container` adopting `sandbox-ref-22`, `python3 -m unittest tests.test_alignment` | Failed as expected: `test_shared_components_contain_no_agent_identifiers` (7 lines of `tests/test_launcher.py`) |
| New sibling check with host Python against the `sandbox-ref-22` `tests/test_launcher.py` (temporary, restored) | Failed as expected: the same 7 lines |
| New sibling check with host Python after the fix | Passed |
| New sibling check in a copy without sibling checkouts | Skipped: no sibling wrapper checkout |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs; no siblings visible) | Passed: 441 tests, 67 skipped |
| `bash tests/run-runtime.sh --wrapper` | Passed: 112 tests |
| `git diff --check` | Passed |

No installed code, image or profile changes: installations need no new setup.

## Inaccessible state diagnostic (`sandbox-ref-24`): 2026-11-17

Change `fix-inaccessible-state-diagnostic`, found in Codex's adoption of
`sandbox-ref-23` (old Codex case `test_inaccessible_state`).

- **Core:** each state directory (isolated home, shared configuration, shared
  directories, read-only state) is checked for read and search access before it
  is resolved, so a directory the caller cannot enter stops with
  `<wrapper>: state directory is not accessible: <path> (...)` instead of Bash's
  `cd: ...: Permission denied`. A directory that cannot be created stops with
  `<wrapper>: cannot create state directory: <path> (...)` instead of `mkdir:`.
- **Shared `tests/test_launcher.py`:** `test_inaccessible_state_and_ignored_permissions`
  covers the six cases with the prefix, the path, the hint and no image, build or
  create call.

| Check | Result |
| --- | --- |
| Extended shared case against the previous core | Failed as expected: 6 subtests, raw `cd:` and `mkdir:` messages |
| `python3 -m unittest tests.test_launcher tests.test_wrapper tests.test_alignment` | Passed: 129 tests, 1 skipped |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 441 tests, 67 skipped |
| `bash tests/run-runtime.sh --wrapper` | Passed: 112 tests |
| `bash tests/run-runtime.sh --setup` | Passed: 67 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`) | Passed: 19 tests |
| `git diff --check` | Passed |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed |

The installed launcher core changes: installations rerun `--container-setup`.

## Delegated socket path (`sandbox-ref-25`): 2026-11-18

Change `verify-delegated-socket-path`, from the Antigravity adoption's old case
`test_complete_socket_response_required` (`true /`), which the user first
classified as a visible change and then chose to fix (2026-11-17).

- **Core and setup:** the host socket path reported by the delegated service,
  after removing `unix://`, must not consist only of slashes; when the path
  exists in the wrapper's own namespace (or is a dangling link) it must be a
  Unix socket. A path the wrapper cannot see is accepted as the remapped socket
  of a containerized wrapper, where the service's answer stays trusted.
- **Shared tests:** `test_reported_host_socket_must_be_a_socket_when_visible`
  in `tests/test_launcher.py` (`/`, `//`, `unix:///`, a directory, a regular
  file and a dangling link refused, with and without `--container-build`; the
  socket, a link to it and an invisible path accepted), and the extended
  `test_socket_validation_rejects_rootful_and_cr_responses` in
  `tests/test_setup.py`.

Environment: WSL2 6.6.87.2, Podman server 4.9.3; image
`localhost/sandbox-container:latest` `dfa6df506165`, rebuilt through the
build-only path.

| Check | Result |
| --- | --- |
| New shared cases against the previous core and setup | Failed as expected: 12 launcher refusal subtests and the setup case; the accepted subtests passed |
| `python3 -m unittest tests.test_launcher tests.test_wrapper tests.test_alignment tests.test_setup` | Passed: 197 tests, 1 skipped |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed: 442 tests, 67 skipped |
| `bash tests/run-runtime.sh --wrapper` | Passed: 113 tests |
| `bash tests/run-runtime.sh --setup` | Passed: 67 tests |
| `bash tests/run-runtime.sh` (`test_runtime.py`, real delegated child containers from the runner, whose remapped socket path is not visible to the wrapper) | Passed: 19 tests |
| `git diff --check` | Passed |
| Operator `--container-setup` on this host, the Rocky Linux 9 lab host and the newer WSL host | Passed (operator, 2026-11-18) |

The visible-socket branch is covered by the shared fake-engine cases; the real
runs exercise the remapped branch. The installed launcher core and setup
change: installations rerun `--container-setup`.

## ShellCheck for the shared launcher files (`lint-shared-launcher-shellcheck`): 2026-11-18

ShellCheck at warning level, checking each file alone, reported findings in the
shared launcher files: in `launcher/core.sh` (no shell directive, variables
assigned by `capture_response` with `printf -v` and the entry script's
`wrapper_dir` seen as unassigned, an unquoted `exec` value, unquoted
`--mount` and `--tmpfs` option lists in arrays) and in the launcher fixtures and
`agent/launcher.sh` (no shell directive, data and hook outputs seen as unused).
Pi's CI scans the whole tree, so the copied files fail it there.

- **Core:** a `shell=bash` directive, a comment above `capture_response`,
  `SC2154` directives naming `capture_response` on the nine commands that read
  its targets and one naming the entry script for `wrapper_dir`, and quoting
  (`'noexec'`, `'exec'`, the two `--mount` and two delegation `--tmpfs` option
  lists). The diff changes only comments and quoting; the words passed to Podman
  are identical.
- **Agent parts:** the fixtures and `agent/launcher.sh` start with
  `# shellcheck shell=bash disable=SC2034,SC2154`, as Pi's and OpenCode's do.
- **Tool:** `tools/shellcheck.sh <checkout>` (reference-only) runs ShellCheck
  0.11.0 (`docker.io/koalaman/shellcheck@sha256:b9389b73c8f26f710a7171cb7d8848a34a9c1e07a7865e727c9ec4ce99f9a83f`)
  without network on every tracked `*.sh` file at warning level.

No tag is taken for this change (user, 2026-11-18): the core is part of the
qualified identity, so the next reference change that changes the core and
takes a tag carries it, and the wrappers propagate and rerun setup once.

| Check | Result |
| --- | --- |
| `bash tools/shellcheck.sh .` before the edits | Failed as expected: 96 findings in `launcher/core.sh` (14), the two fixtures (32, 25) and `agent/launcher.sh` (25) |
| `bash tools/shellcheck.sh .` after the edits | Passed: no finding |
| `python3 -m unittest tests.test_launcher tests.test_alignment tests.test_agent_profile` (disposable container, tests unchanged) | Passed: 145 tests, 3 skipped |
| `bash tests/run-runtime.sh --wrapper` | Passed: 113 tests |
| `git diff --check` | Passed |

Wrapper checkouts, checked with `tools/shellcheck.sh` without changes:

| Wrapper | Shared files (fixed by the next tag) | Own `agent/launcher.sh` (fixed in its next adoption) |
| --- | --- | --- |
| Claude | core 14, fixtures 32 and 25 | 26 (SC2148, SC2034) |
| Codex | core 14, fixtures 32 and 25 | 27 (SC2148, SC2034, one SC2154) |
| Antigravity | core 14, fixtures 32 and 25 | 26 (SC2148, SC2034) |
| Pi | core 14, fixtures 32 and 25 | none (directive present) |
| OpenCode | core 14, fixtures 32 and 25 | none (directive present) |

## OpenSpec 2.0.0 image pin (2026-11-18)

Change `pin-openspec-2-0-0` uses the newest stable release that was at least
72 hours old on 2026-11-18. The base image remains
`node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da`.
The maintenance build continued to fetch Debian packages over HTTPS.

| Runtime image | Image ID | `openspec --version` |
| --- | --- | --- |
| Before | `dfa6df5061659650b0aaaee6360125ccd5a44b3d00be2fa0be46b8fb3ef12cb2` | `1.16.0` |
| After | `5c1c2084fe24c9bfae5d48e9960ec7453d73c9734fd2a52925ef7d18cbf14925` | `2.0.0` |

Validation used WSL2 6.6.87.2 x86_64, the Podman 4.3.1 client, and the rootless
Podman 4.9.3 server on a same-host Unix socket. The guard suites used the prepared
toolchain image `a33a4e7a708555af127d04f788dc341decf4402077064deb64bb345720365654`.

The 1.16.0 image created `.config/openspec/config.json` in a private test home.
The 2.0.0 image reused that home through a locally qualified offline installation
with guard `abi3-seccomp-mux-v1`. In a temporary project, `openspec init --tools
none`, `openspec new change`, `openspec validate --all --strict --json`, and
`openspec list --json` passed. The temporary change declared `skip_specs: true`
for validation. The guard log reported no network attempt, and the file names
and checksums in `.config/openspec` matched before and after.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests -p test_image_pins.py` | Passed all 6 tests on both images' recipes |
| `tests/image-smoke.sh` through wrapper shell mode | Passed with OpenSpec 2.0.0 and HTTPS Debian sources |
| `python3 -m unittest discover -s tests` (disposable container, private executable tmpfs) | Passed, 442 cases with 69 skips |
| `bash tests/run-runtime.sh --wrapper` | Passed all 113 tests |
| `bash tests/run-runtime.sh --setup` | Passed all 67 tests |
| `bash tests/run-runtime.sh --setup-runtime` | Passed both tests |
| `bash tests/run-runtime.sh` | Passed all 19 tests on the serial rerun |
| `bash tests/run-runtime.sh --network-feasibility` | Passed |
| `bash tests/run-runtime.sh --network-policy` | Passed all 15 tests |
| `bash tests/run-runtime.sh --network` | Passed, 16 cases with the opt-in toolchain downloads skipped |
| `bash tests/run-runtime.sh --qualification` | Passed, 29 cases with the provider-only TLS stage skipped |
| `bash tests/run-runtime.sh --guard` | Passed, 20 cases with the separately enabled 305-second idle check skipped |
| `bash tools/shellcheck.sh .` and `git diff --check` | Passed |
| `openspec validate pin-openspec-2-0-0 --strict` (planning CLI 1.16.0) | Passed |

The first runtime run overlapped the guard suite. Podman removal timed out
during the shared-state `TERM` subcase of the shutdown test. Test cleanup
subsequently removed the container.

## Process rlimit fallback and cgroup manager delegation (`sandbox-ref-26`): 2026-11-19

Change: `openspec/changes/archive/2026-11-19-add-pids-rlimit-fallback/`. Without the `pids`
controller, the agent and proxy process budgets fall back to
`--ulimit nproc=N:N` when the engine kernel is Linux 5.14 or later.

**Engine representation (task 1.1).** Measured on WSL2 x86_64
(`6.18.58.1-microsoft-standard-WSL2`), with Podman client 4.3.1, server 4.9.3,
the `systemd` cgroup manager and controllers `[cpu memory pids]`. Containers
used `--userns=keep-id`, the caller's UID, `--cap-drop=all` and
no-new-privileges.

| Created with | `{{json .HostConfig.Ulimits}}` | `PidsLimit` | Effective `Max processes` (soft, hard) |
| --- | --- | --- | --- |
| no budget flags | `[]` | 2048 (`containers.conf` default) | 63948, 63948 (inherited; not listed by inspect) |
| `--pids-limit=-1 --ulimit nproc=64:64` | `[{"Name":"RLIMIT_NPROC","Soft":64,"Hard":64}]` | 0 | 64, 64; `pids.max` is `max` |

Inside the second container, `ulimit -Su 100` failed with `Invalid argument`
and `ulimit -Hu 100` with `Operation not permitted`; lowering the soft limit
worked. Podman 4.9.3 does not list its inherited default, so the launcher's
template `[{{range .HostConfig.Ulimits}}{{.Name}}={{.Soft}}:{{.Hard}},{{end}}]`
reports `[]` without the fallback.

The operator measured the same on Podman machine 6.1.4 (WSL provider, kernel
`6.6.87.2-microsoft-standard-WSL2`, `cgroupfs` manager, controllers reported
as `[cpuset cpu io memory hugetlb pids rdma]`):

| Created with | `{{json .HostConfig.Ulimits}}` | `PidsLimit` | Launcher template | Effective `Max processes` |
| --- | --- | --- | --- | --- |
| no budget flags | `[]` | 0 | `[]` | 31733, 31733 (inherited) |
| `--pids-limit=-1 --ulimit nproc=64:64` | `[{"Name":"RLIMIT_NPROC","Soft":64,"Hard":64}]` | 0 | `[RLIMIT_NPROC=64:64,]` | 64, 64; no `pids.max` interface |

Both versions use the same representation, and neither lists the inherited
default.

On that engine the reported controllers did not take effect. A wrapper session
created with `--pids-limit=512` had no `pids.max` interface, kept the
inherited 31733 rlimit, and could raise its soft limit and lower its hard limit
to 1000. Two concurrent sessions each started 1000 background processes, the
cap of the test loop. The launch check passed, because it compares only the
configured `HostConfig` values. The same engine created a container with
`--memory=64m --cpus=1 --pids-limit=64` that had no `memory.max`, `cpu.max` or
`pids.max` interface (`/proc/self/cgroup` is `0::/`). The change therefore
counts controllers as delegated only with the `systemd` cgroup manager (design
D0).

**Engine without delegation (task 6.3).** The operator ran the change on the
same Podman machine 6.1.4: `cgroupfs`, controllers
`[cpuset cpu io memory hugetlb pids rdma]`, kernel
`6.6.87.2-microsoft-standard-WSL2`. The wrapper ran from a checkout copy on the
distribution's ext4 file system, in unrestricted mode with isolated state and
without the toolchain mount. Podman also warned that `/` is not a shared mount
and that the pause process could not join a systemd cgroup (no session bus).

| Check | Result |
| --- | --- |
| Launch notices | Passed: memory and CPU `not enforced: the rootless engine uses the cgroupfs cgroup manager, which applies no cgroup limits`; process `enforced through the process rlimit (512 tasks of the session user, threads included)` with the same reason |
| Effective limit in the session | Passed: `Max processes 512 512`; no `pids.max` interface |
| Raising the limit | Passed: soft above hard failed with `Invalid argument`; hard failed with `Operation not permitted`; both stayed 512 |
| Two concurrent sessions filling the limit | Passed: 489 and 497 background processes, the second started while the first held its processes |
| Leftover containers after the run | None |

The usable count stays below 512 because of the session's own tasks and
container startup tasks, as documented.

**Delegating host and runner modes (tasks 6.2 and 6.4).** The operator ran the
portable bundle (`run.sh`, branch tree with `.git`) on a separate WSL2 host:
kernel `6.6.87.2-microsoft-standard-WSL2`, Podman server 4.9.3, `systemd`
manager, controllers `[cpu io memory pids]`, Python 3.12.3 and Bash 5.2.21. The
runtime image (`bafde53b5002…`) and the guard toolchain image
(`a33a4e7a7085…`) were rebuilt with maintenance consent.

| Check | Result |
| --- | --- |
| Direct unrestricted session | Passed: no budget notice; `pids.max=512`; `Max processes` is the inherited 31733, with no process rlimit set by the wrapper |
| `bash tests/run-runtime.sh` | Passed: 19 tests in 313 s |
| `--setup` | Passed: 68 tests |
| `--setup-runtime` | Passed: 2 tests in 159 s |
| `--qualification` | Passed: 31 tests in 135 s, 1 skipped |
| `--network` | Passed: 16 tests in 362 s, 1 skipped |
| `--guard` | Passed: 20 tests in 139 s, 1 skipped |
| `--shared` (unit discovery) | 445 tests, 67 skipped; 14 environment failures, all proxy-session tests (see below) |

The 14 `--shared` failures were all in tests that start the session proxy:
- 13 `test_session.py` subtests: `test_proxy_budgets_follow_delegated_controllers` (6),
  `test_start_fails_closed_on_identity_hardening_and_invalid_results` (6) and
  `test_start_creates_verifies_and_records_the_owned_proxy`;
- `test_launcher.py` `test_provider_session_starts_and_stops_the_proxy_with_the_selected_credential`.

The bundle's temporary directory (`~/native-tmp/host-check/tmp`) makes the
proxy's `AF_UNIX` socket path too long. The operator reran with short
temporary directories. `test_session.py` used a directory below `/tmp` and
passed all 20 tests. The launcher case needs protected ancestors, so it used a
directory directly below the home directory, and passed.

Earlier spike on Podman machine 6.1.4 (WSL provider, `cgroupfs`, no delegated
controllers, `--ulimit nproc=64:64`): two concurrent containers each started 49
background processes before fork failed, so counting is per container. About
13 slots are taken by startup tasks of unknown origin.

**Unit suites (task 6.1).** Branch working tree compared with a pristine
`git archive HEAD` copy of `main` on the same runner (Python 3.11.2; `/tmp` and
`$HOME` are `noexec`, so `SANDBOX_TEST_TMPDIR` points to native executable
storage). Session tests need a short path for `AF_UNIX` sockets and use a
symlink below `/tmp`. Setup and launcher tests need protected ancestors and use
the long native path.

| Suite | Branch | `main` |
| --- | --- | --- |
| `test_launcher.py` | 107 tests; 1 environment failure | 107 tests; the same failure |
| `test_session.py` | 20 tests, passed | 20 tests, passed |
| `test_wrapper.py` | 6 tests, passed | 6 tests, passed |
| `test_setup.py` | 68 tests, passed (1 new) | 67 tests, passed |
| `test_setup_wrapper.py` | 8 tests, passed | 8 tests, passed |
| `test_qualification.py` | 31 tests (2 new), 7 skipped; passed in the final run | 29 tests, 7 skipped; the same intermittent error |
| `test_agent_profile.py` | 21 tests, 3 skipped, passed | the same |
| `test_alignment.py` | 17 tests, passed | 1 failure in the extracted copy only |

- The launcher environment failure is
  `test_provider_session_starts_and_stops_the_proxy_with_the_selected_credential`:
  `AF_UNIX path too long` on the long native temporary path.
- The intermittent error is `test_bounded_subprocess_group_cleanup`
  (`FileNotFoundError` on `/proc/<pid>/stat`). It occurred in 1 of 6 branch runs
  and 2 of 6 `main` runs.
- The `main`-only alignment failure comes from scanning the extracted copy
  outside Git, which includes the fixture profiles.
- `bash tools/shellcheck.sh .` and `git diff --check` pass.
- The table shows the final branch run, made after the cgroup manager rule was
  added. Every branch suite matched the earlier comparison with `main`.

## Noninteractive Podman Machine commands (2026-12-04)

Session evidence for `avoid-interactive-podman-machine-start`. The operator
reported that host Podman waited for a hidden connection-selection prompt
during macOS `libkrun` startup and saw a similar stall on Windows. The
session verified the subprocess boundaries using synthetic launchers.

### Test selection

```text
10 changed paths since HEAD (working tree), tier default
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_macos_launcher test_windows_bootstrap test_windows_enter
Lint:
  bash tools/powershell.sh .
  compile with Python 3.9 (Rocky 9 image): launcher/macos/machine.py tests/test_macos_launcher.py
Checks:
  git diff --check
  openspec validate avoid-interactive-podman-machine-start --strict
Manual:
  copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless libkrun using the docs/macos.md checklist
  on a Windows host, from sandbox-container: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1
map sha256 f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b
```

| Check | Result |
| --- | --- |
| Selected unit suites | 71 passed with four workers under Python 3.11.2 on Linux aarch64. The macOS cold-start test verified detached stdin for machine commands. The macOS guest transport and WSL namespace tests also passed their terminal and redirected-stream cases. |
| Windows fixture | ASCII and embedded shell syntax checks passed. The fake Podman command accepted a closed empty pipe and rejected input bytes, an inherited null device and an open pipe. |
| PowerShell lint and shim tests | Unavailable. The pinned image was absent, `pwsh` was unavailable, and PowerShell Gallery returned HTTP 502 for PSScriptAnalyzer 1.24.0. |
| Python 3.9 compilation | Both selected modules compiled under Python 3.9.25 in the pinned Rocky Linux 9 image. |
| OpenSpec and Git | Strict change validation and `git diff --check` passed. |

The selected unit suites, PowerShell prerequisite attempt, Python 3.9
compilation and static checks ran concurrently. The Rocky compilation used
the session Podman engine and a read-only checkout.

### Platform follow-up

- Apple Silicon with `libkrun`: pending automatic cold start from a terminal
  with a different default Podman connection, guest terminal use and
  last-session shutdown.
- Windows PowerShell 5.1 and PowerShell 7: pending host verification of setup,
  install and launch with a stopped machine and a different default
  connection. Verify guest input with the host validation script.

## Managed bootstrap qualification (2026-12-04)

Validation for `qualify-during-managed-bootstrap`. The operator observed a
fresh macOS mirror installation refuse the first ordinary launch after the
Podman Machine restarted. Setup and the explicit qualification command both
succeeded on their own guest boots. The Windows PowerShell lifecycle and WSL
bootstrap reach the same managed launcher and qualification store. A new WSL
kernel boot changes the report identity just as it does on macOS.

### Test selection

```text
39 changed paths since HEAD (working tree), tier default
Images:
  localhost/sandbox-container:latest
  localhost/sandbox-container-guard-toolchain:development
Unit tests:
  python3 -B tools/parallel_tests.py test_alignment test_guard test_launcher test_macos_launcher test_network_feasibility test_network_runtime test_platform test_propagate test_qualification test_render_docs test_setup test_setup_wrapper test_windows_bootstrap test_windows_enter test_wrapper
Lint:
  bash tools/shellcheck.sh .
  bash tools/powershell.sh .
  compile with Python 3.9 (Rocky 9 image): launcher/macos/machine.py network/qualification_records.py network/qualify.py setup/launch.py setup/setup.py tests/test_launcher.py tests/test_macos_launcher.py tests/test_qualification.py
Checks:
  git diff --check
  python3 -I tools/render_docs.py --check
  openspec validate avoid-interactive-podman-machine-start --strict
  openspec validate qualify-during-managed-bootstrap --strict
Runner modes:
  bash tests/run-runtime.sh --setup
  bash tests/run-runtime.sh --setup-runtime
  bash tests/run-runtime.sh --qualification
  bash tests/run-runtime.sh --wrapper
  bash tests/run-runtime.sh
  bash tests/run-runtime.sh --network
Manual:
  copy the Darwin dispatch from the reference Bash entry into the wrapper Bash entry, then verify setup and launch on Apple Silicon with rootless libkrun using the docs/macos.md checklist
  on a Windows host, from sandbox-container: .\tools\windows-validate.ps1 -Checkout <the Windows checkout>, on Windows PowerShell 5.1
map sha256 f124dcd8048337ee3be59f9bd09a2c22206f56bb2c7fb809929868ab1091155b
```

The selection includes the separate, already applied noninteractive machine
startup change present in this working tree. Independent unit and lint checks
ran concurrently on the Linux aarch64 session. Cached Rocky 9 compilation and
cached Docgen unit retries used the same rootless engine, with separate
disposable containers and networking disabled. The six runtime runner
commands used that engine serially.

| Check | Result |
| --- | --- |
| Bootstrap regressions | 4 passed under Python 3.11.2 with four workers. The tests cover the managed Mac, Windows and Linux paths, boot/mode/budget changes, the read-only reuse path, missing and unsafe reports, a failed gate before container creation, serialized qualification, lock timeout and interruption, PTY allocation and piped stdin. |
| Qualification and platform | 49 passed and 8 expected opt-in runtime skips under Python 3.12.3 in cached Docgen 1.0.0 with private native executable tmpfs. The host attempt hit 14 Unix socket subcase errors (`EPERM`), all reproduced on clean HEAD `0fbe258`. |
| Launcher family | All 56 tests in the reference wrapper, macOS launcher, Windows bootstrap and Windows namespace entry modules passed. The five-module host run discovered 192 tests and reproduced the same 33 failing cases or subcases and 33 skips as HEAD. The existing failures include an amd64 fake engine on aarch64, denied FIFO and Unix socket creation on the workspace and synthetic SELinux label expectations. A disposable run with the fake engine's default architecture corrected reduced failures to 16. |
| Setup | All reference setup wrapper cases passed. Current and HEAD each discovered 127 setup tests on the host and in cached Docgen. The Docgen retry removed workspace write and socket errors and reproduced the same four architecture-mismatch subcase errors and one synthetic SELinux label assertion failure in both revisions. |
| Alignment, guard and network module discovery | Host alignment and synthetic discovery cases passed. The combined run with qualification and platform discovered 131 tests and skipped 57 opt-in guard/runtime cases. Its 14 errors all came from the qualification Unix socket fixtures and passed on the native-tmpfs retry. |
| Documentation and propagation | 37 propagation tests passed. The rendered reference docs and link checks passed. The render suite reproduced the same three sibling README line-limit failures as HEAD, with lengths 308, 163 and 225 against the 160-line limit. |
| Bash and Python compatibility | Bash 5.2.15 parsed all 17 tracked shell scripts and two shell fixtures embedded in the Windows tests. All 8 selected Python files compiled with Python 3.9.25 in cached Rocky 9. |
| ShellCheck and PowerShell | Unavailable. The pinned ShellCheck image was absent and the engine could not resolve Docker Hub. PowerShell Gallery returned HTTP 502 for PSScriptAnalyzer 1.24.0 and the session had no local PowerShell. All 8 tracked PowerShell files passed the ASCII and LF checks. |
| Six runtime runner modes | All exited 125 before discovery. The required images were absent. The wrapper rejected the session's TCP engine endpoint and a direct image build stopped at DNS resolution for the pinned upstream base image. A temporary probe against the engine-side Unix socket returned permission denied. Engine versions were Podman 6.2.0 server and 4.3.1 client on Linux aarch64 with rootless cgroupfs. |
| OpenSpec and Git | Both active changes passed strict validation. Reference render check and `git diff --check` passed. |

### macOS host smoke test

The operator removed the previous `sandboxes` machine, ran
`--container-setup`, and opened a shell with the installed
`sandbox-container` command. Two concurrent sessions shared the machine.
Closing the first session left it running. Closing the last stopped it.
The operator observed the session's `test.conf` on the Mac at
`$HOME/.config/sandboxes/sandbox-container/config/test.conf`, confirming
the host-backed shared configuration mount.

### Windows 11 host smoke test passed

The operator confirmed the smoke test passed on Windows 11 after removing
the previous `sandboxes` machine. `--container-setup` completed and the
installed `sandbox-container` command opened a shell. Two concurrent
sessions shared the machine. Closing the first session left it running.
Closing the last stopped it.
The session's `test.conf` was present on the Windows host at
`C:\Users\operator\.config\sandboxes\sandbox-container\config\test.conf`.

### Platform follow-up

- Apple Silicon with libkrun. Capture the qualification diagnostic from a
  cold mirror launch and repeat with piped input.
- Windows PowerShell 5.1 and 7. Capture the qualification diagnostic on a
  new WSL kernel boot and check report reuse on a boot that remains active.
- Native rootless engine with prepared images and verified Unix service. Run
  the selected runtime modes, including protected launch with a new report.

## Provider setup clarification: release session (2026-12-06)

Validation for `clarify-provider-setup` on Linux aarch64, Python 3.11.2,
Podman client 4.3.1 and rootless server 6.2.0. The selection below compares the
working tree with `hull-ref-1`; it includes the other changes since that tag.

```text
31 changed paths since hull-ref-1 (working tree), tier tag
Images: localhost/hull-core:latest, localhost/hull-core-guard-toolchain:development
Unit tests: python3 -B tools/parallel_tests.py
Lint: bash tools/shellcheck.sh .
  Python 3.9: setup/setup.py tests/test_launcher.py tests/test_render_docs.py
  tests/test_setup.py tests/test_setup_wrapper.py tools/render_docs.py
Checks: git diff --check; python3 -I tools/render_docs.py --check
  openspec validate --strict --type spec: container-setup, macos-launcher,
  network-egress, toolchain-library, windows-installation, windows-launcher
Runner modes: --setup, --setup-runtime, --qualification, --wrapper,
  default, --network
map sha256 85139f0882425b96bd06d0f75f257ac9a3650d982489aaa0488e06d7f8a61857
```

| Check | Result |
| --- | --- |
| Targeted provider setup and acknowledgement | 8 passed; two PTY cases passed. |
| Targeted launcher help and rendered documentation | Four launcher help cases and one render fixture passed. The full render test reproduced four sibling README line-limit failures on clean HEAD. |
| Full unit discovery | Interrupted after approximately three minutes without progress: one worker remained waiting and three were idle. The run started while launcher files were being edited and used a temporary directory within the checkout, which also interfered with repository scans. It is not a complete release result. A separate launcher and documentation retry ran 146 tests with 55 failures and 33 skips. Diagnostics included unavailable FIFO creation on the shared filesystem and existing sibling README length checks. The full suite remains unverified. |
| Python 3.9 compatibility | The six selected Python files parsed under Python 3.9.25 in the locally cached Rocky 9 image, with networking disabled. |
| Static checks | `git diff --check` and the reference `render_docs.py --check` passed. ShellCheck was unavailable: the pinned image was absent and registry DNS resolution failed. |
| Strict spec validation | All six selected specs returned warnings for requirements over 500 characters under OpenSpec 2.3.0; strict mode returned failure. The same six validations also failed on `hull-ref-1` for existing length warnings. |
| Runtime modes | All six exited 125 before test discovery because `localhost/hull-core:latest` was absent. |

Targeted setup baseline checks also reproduced on clean HEAD the session's
AF_UNIX permission denial, architecture mismatch in the fake engine,
synthetic SELinux label assertion and two file descriptor errors. Runtime
modes, full discovery and ShellCheck remain to be verified in an environment
with their prerequisites. Host runner modes and wrapper adoption runs remain
follow-up after closure.


## 2026-12-07 — Update shared `node:22-bookworm-slim` base digest

- **Change:** `update-node-22-bookworm-slim-base` (workspace root OpenSpec change)
- **Base image:** updated `Containerfile` `FROM` from `docker.io/library/node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da` (Node.js 22.23.4) to `docker.io/library/node:22-bookworm-slim@sha256:be979e5523c76fa4d5ca4ebd3099078f220aa47ec39c48ad5b5df9314debd6eb` (Node.js 22.23.5, multi-arch `linux/amd64` + `linux/arm64`, created `2026-11-24`). `OPENSPEC_VERSION=2.3.0` and all shared files remain unchanged.
- **Test fix:** updated `tests/test_image_pins.py` (`version range` mutation) to match any pinned `ARG OPENSPEC_VERSION=...` value instead of hardcoded `2.0.0`.
- **Checks executed:** `python3 -B -m unittest tests.test_image_pins tests.test_alignment` — **30/30 OK** (0 skipped, 0 failures).
- **Host build & runtime verification:** Operator rebuilt all Hull images on the host with the new base digest; active container runtime verified `node --version` = `v22.23.5` and `openspec --version` = `2.3.0`.

## Release `hull-ref-6` (2026-12-07)

Validation for `prepare-v1-github-releases` on Linux `aarch64`, Python 3.11.2, Podman client 4.3.1 (offline container session).

```text
41 changed paths since hull-ref-5 (working tree), tier tag
Images: localhost/hull-core:latest, localhost/hull-core-guard-toolchain:development
Prepare: podman build --pull=never --tag localhost/hull-core-engine:latest launcher/engine
Unit tests: python3 -B tools/parallel_tests.py
Lint: bash tools/shellcheck.sh .; bash tools/powershell.sh .; Python 3.9 py_compile
Checks: git diff --check; python3 -I tools/render_docs.py --check; python3 -I tools/legacy-names.py; openspec validate prepare-v1-github-releases --strict; openspec validate change-validation --strict --type spec
Runner modes: --setup, --setup-runtime, --qualification, --wrapper, default, --network-feasibility, --network-policy, --mux, --guard, --network
map sha256 98170a496ecc4c568f3e1e2a5c36f96191a4026201c12871f3e9c4d0c5cad569
```

| Check | Result |
| --- | --- |
| Targeted new/modified unit suites | Passed: `test_areas` (25 ok, 1 skipped), `test_alignment` (21/21 ok), `test_release_packaging` (3/3 ok), `test_macos_launcher` (34/34 ok), `test_windows_bootstrap` + `test_windows_enter` (20/20 ok), `test_propagate` (36/36 ok), `test_launcher.LauncherArgumentTests` (including `--hull-version` cases), `test_setup.SetupTests` manifest/CRLF cases, `test_image_pins`, `test_agent_profile`, `test_adoption_run`, `test_legacy_names`, `test_parallel_tests`, `test_mirror_validate`, `test_wrapper`, `test_setup_wrapper`. |
| Remaining Unit Suite A (`test_launcher`, `test_setup`) | `489` tests ran (`36` failures, `9` errors, `37` skipped): reproduced only known session limitations (`amd64` vs `aarch64` fake engine mismatch, `mkfifo`/FD permission errors on shared filesystem, ineligible restricted platform without Landlock ABI 3). |
| Unit Suite B (`test_engine`, `test_toolchains`, `test_mirror_profiles`, `test_network_policy`, `test_mux`, `test_tls_client_hello`, `test_tls_proxy`, `test_session`, `test_platform`, `test_qualification`, `test_guard`, `test_network_feasibility`, `test_dependency_mirror`, `test_render_docs`) | `372` tests completed (reproducing only known session AF_UNIX/SELinux failures and the 4 pre-existing `>160`-line sibling README preview failures in `test_render_docs.py`), then hung on one worker and was interrupted. |
| Static & OpenSpec checks | Passed: `git diff --check`, `python3 -I tools/render_docs.py --check`, `python3 -I tools/legacy-names.py .`, `openspec validate prepare-v1-github-releases --strict`, `openspec validate change-validation --strict --type spec`, `bash -n hull-core.sh launcher/core.sh`, `./hull-core.sh --hull-version` (`hull-core 1.0.0`), deterministic release packaging dry-run + `sha256sum -c SHA256SUMS`. |
| Python 3.9 compatibility | Passed (`Python 3.9.25` in cached Rocky Linux 9 image `21dfb2320b56` with `--network=none`). |
| `tools/shellcheck.sh .`, `tools/powershell.sh .`, `tests/run-runtime.sh` | Unavailable offline in session (no network access to pull `koalaman/shellcheck`, fetch PSScriptAnalyzer `1.24.0`, or pull `localhost/hull-core:latest`). |

Follow-up after closure:
- Run `python3 -I tools/select-tests.py --full` modes, `tools/shellcheck.sh .`, and `tools/powershell.sh .` on native Linux/WSL, `tools/windows-validate.ps1` on Windows PowerShell 5.1, and the Apple Silicon checklist.
