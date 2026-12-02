#!/usr/bin/env bash
# End-to-end validation of the sandbox-ref-37 dependency mirror delta on
# native Linux (Rocky Linux 9), WSL, and inside a Windows Podman Machine.
#
# Usage:
#   bash tools/mirror-validate.sh [--require-nested] [--no-live] \
#       [--command <path>] [--log-dir <dir>] [--no-enter] [<checkout>]
#
# Reference-only: lives in sandbox-container and is never copied to wrappers.
# Reads <checkout>/agent/profile.json so the same script validates both
# sandbox-container and the five sibling agent wrappers. Uses an isolated
# private 0700 XDG_DATA_HOME mirror library and temporary workspace so the
# operator's real ~/.local/share/sandbox-mirrors is never modified.
set -Euo pipefail

here=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
reference=$(CDPATH='' cd -- "$here/.." && pwd -P)

usage() {
    cat >&2 <<'EOF'
Usage: bash tools/mirror-validate.sh [--require-nested] [--no-live]
           [--command <path>] [--log-dir <dir>] [--no-enter] [<checkout>]
EOF
    exit 2
}

require_nested=0
no_live=0
no_enter=${SANDBOX_MIRROR_VALIDATE_NO_ENTER:-0}
command_override=''
log_dir_override=''
checkout_arg=''

orig_args=("$@")
while (($# > 0)); do
    case "$1" in
        --require-nested) require_nested=1; shift ;;
        --no-live) no_live=1; shift ;;
        --no-enter) no_enter=1; shift ;;
        --command) (($# >= 2)) || usage; command_override=$2; shift 2 ;;
        --command=*) command_override=${1#--command=}; shift ;;
        --log-dir) (($# >= 2)) || usage; log_dir_override=$2; shift 2 ;;
        --log-dir=*) log_dir_override=${1#--log-dir=}; shift ;;
        -h|--help) usage ;;
        -*) usage ;;
        *)
            [[ -z "$checkout_arg" ]] || usage
            checkout_arg=$1
            shift
            ;;
    esac
done

# Inside a Windows Podman Machine WSL distribution outside the machine's
# systemd namespaces, re-enter those namespaces through enter.sh automatically.
if [[ "$no_enter" != 1 ]] && [[ -f "$reference/launcher/windows/enter.sh" ]] \
        && [[ "$(cat /proc/1/comm 2>/dev/null || true)" != systemd ]]; then
    for proc_dir in /proc/[0-9]*; do
        pid=${proc_dir##*/}
        [[ "$(cat "$proc_dir/comm" 2>/dev/null || true)" == systemd ]] || continue
        [[ "$(stat -c %u -- "$proc_dir" 2>/dev/null || true)" == 0 ]] || continue
        if [[ "$(sed -n 's/^NSpid:[[:space:]]*//p' "$proc_dir/status" 2>/dev/null || true)" =~ ^${pid}[[:space:]]+1$ ]]; then
            exec /bin/bash "$reference/launcher/windows/enter.sh" "mirror-validate" \
                /bin/bash "${BASH_SOURCE[0]}" --no-enter ${orig_args[@]+"${orig_args[@]}"}
        fi
    done
fi

if [[ -n "$checkout_arg" ]]; then
    checkout=$(CDPATH='' cd -- "$checkout_arg" 2>/dev/null && pwd -P) \
        || { printf 'mirror-validate: no checkout at %s\n' "$checkout_arg" >&2; exit 2; }
else
    checkout=$reference
fi

command -v python3 >/dev/null || { printf 'mirror-validate: host python3 is required\n' >&2; exit 2; }
[[ -f "$checkout/agent/profile.json" ]] \
    || { printf 'mirror-validate: missing %s/agent/profile.json\n' "$checkout" >&2; exit 2; }

profile_info=$(python3 - "$checkout" <<'PY'
import json, pathlib, sys

root = pathlib.Path(sys.argv[1])
profile = json.loads((root / 'agent/profile.json').read_text(encoding='utf-8'))
name = profile['name']
prefix = profile['env_prefix']
native_cmd = profile.get('native', {}).get('command', '')
has_provider = '1' if profile.get('auth') else '0'
print('\t'.join((name, prefix, native_cmd, has_provider)))
PY
) || { printf 'mirror-validate: failed to read %s/agent/profile.json\n' "$checkout" >&2; exit 2; }

IFS=$'\t' read -r wrapper_name env_prefix native_command has_provider <<< "$profile_info"
rpm_arch=x86_64
if [[ "$(uname -m)" == aarch64 || "$(uname -m)" == arm64 ]]; then
    rpm_arch=aarch64
fi
al2023_path="al2023/core/guids/ef51fd8bd6ba12e6085fa3ed2bb754469dd5ad019a41a149a7cf0d7741718062/${rpm_arch}/"
shell_args=()
if [[ "$native_command" != bash ]]; then
    shell_args=(--container-shell)
fi

managed_cmd=${command_override:-$HOME/.local/bin/$wrapper_name}
toolchains_var="${env_prefix}_TOOLCHAINS_DIR"
real_toolchains=${!toolchains_var:-}
if [[ -z "$real_toolchains" ]]; then
    if [[ "${XDG_DATA_HOME:-}" == /* ]]; then
        real_toolchains="${XDG_DATA_HOME}/sandbox-toolchains"
    else
        real_toolchains="$HOME/.local/share/sandbox-toolchains"
    fi
fi
setup_json=${SANDBOX_MIRROR_VALIDATE_SETUP_JSON:-$HOME/.local/lib/$wrapper_name/current/setup.json}
saved_mode='unknown'
if [[ -f "$setup_json" ]]; then
    saved_mode=$(python3 - "$setup_json" <<'PY' 2>/dev/null || printf 'unknown'
import json, sys
print(json.load(open(sys.argv[1], encoding='utf-8')).get('network', 'unknown'))
PY
    )
fi

host=$(hostname -s 2>/dev/null || printf '%s' "${HOSTNAME:-host}")
if [[ -n "$log_dir_override" ]]; then
    logs=$log_dir_override
    mkdir -p -- "$logs" || exit 1
else
    base="$HOME/sbx-mirror-validate-${wrapper_name}-${host}-$(date +%Y%m%d-%H%M%S)"
    logs=$base
    count=1
    while [[ -e "$logs" ]]; do
        count=$((count + 1))
        logs="${base}-${count}"
    done
    mkdir -p -- "$logs" || exit 1
fi
summary="$logs/summary.txt"

tmp_parent=${SANDBOX_MIRROR_VALIDATE_TMPDIR:-$HOME/.cache}
mkdir -p -- "$tmp_parent" || exit 1
work_root=$(mktemp -d "$tmp_parent/sbx-mirror-validate-XXXXXX") || exit 1
chmod 0700 "$work_root"
xdg_data="$work_root/xdg-data"
workspace="$work_root/workspace"
profiles_dir="$work_root/profiles"
mkdir -m 0700 -- "$xdg_data" "$workspace" "$profiles_dir"
tmp_bad="/tmp/sbx-mirror-validate-bad-$$.json"

cleanup() {
    rm -f -- "$tmp_bad"
    rm -rf -- "$work_root"
}
trap cleanup EXIT

passed=0
failed=0
skipped=0

record_result() {
    local status=$1
    local name=$2
    local detail=$3
    case "$status" in
        PASS) passed=$((passed + 1)) ;;
        FAIL) failed=$((failed + 1)) ;;
        SKIP) skipped=$((skipped + 1)) ;;
    esac
    printf 'RESULT %s %s: %s\n' "$status" "$name" "$detail" | tee -a "$summary"
}

run_wrapper() {
    local logfile=$1
    local mode=$2
    local cwd=$3
    shift 3
    local env_args=("XDG_DATA_HOME=$xdg_data")
    if [[ -d "$real_toolchains" ]]; then
        env_args+=("${env_prefix}_TOOLCHAINS_DIR=$real_toolchains")
    fi
    if [[ -n "$mode" ]]; then
        env_args+=("${env_prefix}_NETWORK=$mode")
    fi
    (cd -- "$cwd" && env "${env_args[@]}" "$managed_cmd" "$@") \
        > "$logs/$logfile" 2>&1
}

last_line() {
    local file=$1
    local line
    line=$(grep -v '^[[:space:]]*$' "$file" 2>/dev/null | tail -n 1 || true)
    printf '%s' "${line:-no output}"
}

# Group 1: Preflight and static build-context check.
{
    printf 'checkout: %s\n' "$checkout"
    printf 'wrapper: %s (prefix=%s, native=%s, provider=%s)\n' \
        "$wrapper_name" "$env_prefix" "$native_command" "$has_provider"
    printf 'managed_cmd: %s\n' "$managed_cmd"
    printf 'saved_mode: %s (setup_json=%s)\n' "$saved_mode" "$setup_json"
    printf 'options: no_live=%s require_nested=%s\n' "$no_live" "$require_nested"
    git -C "$checkout" log -1 --format='commit: %H %s' 2>&1 || true
    uname -srm
    python3 --version
    if command -v podman >/dev/null 2>&1; then
        podman --version 2>&1 || true
        podman info --format 'rootless={{.Host.Security.Rootless}} cgroup={{.Host.CgroupManager}} controllers={{.Host.CgroupControllers}} oci={{.Host.OCIRuntime.Name}}' 2>&1 || true
    else
        printf 'podman: not found\n'
    fi
} > "$logs/env.txt" 2>&1

if build_ctx_out=$(python3 - "$checkout" <<'PY'
import pathlib, re, shlex, sys

root = pathlib.Path(sys.argv[1])
issues = []

def check_ignore(ignore_file, required_entries):
    if not ignore_file.is_file():
        issues.append(f'missing {ignore_file.relative_to(root)}')
        return
    lines = {line.strip() for line in ignore_file.read_text(encoding='utf-8').splitlines()
             if line.strip() and not line.strip().startswith('#')}
    for entry in required_entries:
        if f'!{entry}' not in lines:
            issues.append(f'{ignore_file.relative_to(root)} missing !{entry}')

containerfile = root / 'Containerfile'
if not containerfile.is_file():
    issues.append('missing Containerfile')
else:
    cf_text = containerfile.read_text(encoding='utf-8')
    if 'network/revisions.py' not in cf_text:
        issues.append('Containerfile does not COPY network/revisions.py')
check_ignore(root / '.containerignore', ['network/revisions.py'])

net_cf = root / 'network/Containerfile'
if not net_cf.is_file():
    issues.append('missing network/Containerfile')
else:
    copied_mirrors = []
    for raw in net_cf.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if not line.upper().startswith('COPY '):
            continue
        tokens = [t for t in shlex.split(line)[1:] if not t.startswith('--')]
        for src in tokens[:-1]:
            name = re.sub(r'^(?:\./)+', '', src)
            if re.fullmatch(r'mirror.*\.py', name):
                copied_mirrors.append(name)
    if not copied_mirrors:
        issues.append('network/Containerfile does not COPY mirror*.py')
    else:
        check_ignore(root / 'network/.containerignore', copied_mirrors)

if issues:
    print('; '.join(issues))
    sys.exit(1)
print('Containerfile, .containerignore, and network/.containerignore aligned')
PY
); then
    record_result PASS "Build context preflight" "$build_ctx_out"
else
    record_result FAIL "Build context preflight" "$build_ctx_out"
fi

if [[ ! -x "$managed_cmd" ]]; then
    record_result FAIL "Managed command available" "not executable: $managed_cmd (run --container-setup or pass --command)"
    printf 'Summary: %d passed, %d failed, %d skipped\n' "$passed" "$failed" "$skipped" | tee -a "$summary"
    printf 'Logs: %s\n' "$logs" | tee -a "$summary"
    exit 1
fi
record_result PASS "Managed command available" "$managed_cmd (saved mode: $saved_mode)"

# Group 2: Host CLI --container-mirror on real host Python with isolated XDG_DATA_HOME.
rocky9_profile="$profiles_dir/validate-mirror-rocky9.json"
cat > "$rocky9_profile" <<EOF
{
  "schema": 1,
  "name": "validate-mirror-rocky9",
  "revision": "9-${rpm_arch}-1",
  "default": false,
  "upstreams": [
    {"id": "baseos", "ecosystem": "rpm", "base_url": "https://dl.rockylinux.org/pub/rocky/9/BaseOS/${rpm_arch}/os/"},
    {"id": "appstream", "ecosystem": "rpm", "base_url": "https://dl.rockylinux.org/pub/rocky/9/AppStream/${rpm_arch}/os/"},
    {"id": "extras", "ecosystem": "rpm", "base_url": "https://dl.rockylinux.org/pub/rocky/9/extras/${rpm_arch}/os/"}
  ]
}
EOF
chmod 0600 "$rocky9_profile"

al2023_profile="$profiles_dir/validate-mirror-al2023.json"
cat > "$al2023_profile" <<EOF
{
  "schema": 1,
  "name": "validate-mirror-al2023",
  "revision": "2023.12.20261120-${rpm_arch}",
  "default": false,
  "upstreams": [
    {
      "id": "core",
      "ecosystem": "rpm",
      "base_url": "https://cdn.amazonlinux.com/${al2023_path}",
      "layout": "al2023-cdn",
      "artifact_bases": [
        {"base_url": "https://cdn.amazonlinux.com/al2023/blobstore/"}
      ]
    }
  ]
}
EOF
chmod 0600 "$al2023_profile"

if run_wrapper "01-mirror-add-rocky9.log" "" "$workspace" --container-mirror add "$rocky9_profile" \
        && grep -q 'Added mirror profile validate-mirror-rocky9' "$logs/01-mirror-add-rocky9.log"; then
    record_result PASS "Mirror CLI: add Rocky 9 RPM profile" "validate-mirror-rocky9 added into isolated library"
else
    record_result FAIL "Mirror CLI: add Rocky 9 RPM profile" "$(last_line "$logs/01-mirror-add-rocky9.log")"
fi

if run_wrapper "02-mirror-add-al2023.log" "" "$workspace" --container-mirror add "$al2023_profile" \
        && grep -q 'Added mirror profile validate-mirror-al2023' "$logs/02-mirror-add-al2023.log"; then
    record_result PASS "Mirror CLI: add AL2023 RPM profile" "validate-mirror-al2023 added into isolated library"
else
    record_result FAIL "Mirror CLI: add AL2023 RPM profile" "$(last_line "$logs/02-mirror-add-al2023.log")"
fi

if run_wrapper "03-mirror-list.log" "" "$workspace" --container-mirror list \
        && grep -q "$xdg_data/sandbox-mirrors" "$logs/03-mirror-list.log" \
        && grep -q '^validate-mirror-rocky9[[:space:]]' "$logs/03-mirror-list.log" \
        && grep -q '^validate-mirror-al2023[[:space:]]' "$logs/03-mirror-list.log"; then
    record_result PASS "Mirror CLI: list isolated library" "$xdg_data/sandbox-mirrors"
else
    record_result FAIL "Mirror CLI: list isolated library" "$(last_line "$logs/03-mirror-list.log")"
fi

if [[ "$no_live" == 1 ]]; then
    record_result SKIP "Mirror CLI: verify RPM profiles" "skipped (--no-live)"
else
    if run_wrapper "04-mirror-verify-rpm.log" "" "$workspace" --container-mirror verify \
            && grep -q 'validate-mirror-rocky9 baseos verified' "$logs/04-mirror-verify-rpm.log" \
            && grep -q 'validate-mirror-al2023 core verified' "$logs/04-mirror-verify-rpm.log"; then
        record_result PASS "Mirror CLI: verify RPM profiles" "validate-mirror-rocky9 and validate-mirror-al2023 verified on host Python"
    else
        record_result FAIL "Mirror CLI: verify RPM profiles" "$(last_line "$logs/04-mirror-verify-rpm.log")"
    fi
fi

cat > "$tmp_bad" <<'EOF'
{"schema":1,"name":"bad-tmp","revision":"1","default":false,"upstreams":[{"id":"npm","ecosystem":"npm","base_url":"https://registry.npmjs.org/"}]}
EOF
if run_wrapper "05-mirror-refuse-tmp.log" "" "$workspace" --container-mirror add "$tmp_bad"; then
    record_result FAIL "Mirror CLI: refuse world-writable /tmp profile" "unexpectedly accepted $tmp_bad"
elif grep -qi 'Unsafe protected path' "$logs/05-mirror-refuse-tmp.log"; then
    record_result PASS "Mirror CLI: refuse world-writable /tmp profile" "rejected with Unsafe protected path"
else
    record_result FAIL "Mirror CLI: refuse world-writable /tmp profile" "$(last_line "$logs/05-mirror-refuse-tmp.log")"
fi
rm -f -- "$tmp_bad"

custom_profile="$profiles_dir/validate-mirror-langs.json"
cat > "$custom_profile" <<'EOF'
{
  "schema": 1,
  "name": "validate-mirror-langs",
  "revision": "1",
  "default": false,
  "upstreams": [
    {"id": "maven", "ecosystem": "maven", "base_url": "https://repo1.maven.org/maven2/"},
    {"id": "pypi", "ecosystem": "pypi", "base_url": "https://pypi.org/", "artifact_bases": [{"base_url": "https://files.pythonhosted.org/packages/"}]},
    {"id": "npm", "ecosystem": "npm", "base_url": "https://registry.npmjs.org/", "probe_path": "ms"},
    {"id": "cargo", "ecosystem": "cargo", "base_url": "https://index.crates.io/", "artifact_bases": [{"base_url": "https://static.crates.io/crates/"}]},
    {"id": "go", "ecosystem": "go", "base_url": "https://proxy.golang.org/", "module_prefixes": ["golang.org/x/text"], "sumdb": {"base_url": "https://sum.golang.org/"}}
  ]
}
EOF
chmod 0600 "$custom_profile"

if run_wrapper "06-mirror-add-custom.log" "" "$workspace" --container-mirror add "$custom_profile" \
        && grep -q 'Added mirror profile validate-mirror-langs' "$logs/06-mirror-add-custom.log"; then
    record_result PASS "Mirror CLI: add custom 5-ecosystem profile" "validate-mirror-langs added"
else
    record_result FAIL "Mirror CLI: add custom 5-ecosystem profile" "$(last_line "$logs/06-mirror-add-custom.log")"
fi

if [[ "$no_live" == 1 ]]; then
    record_result SKIP "Mirror CLI: verify custom 5-ecosystem profile" "skipped (--no-live)"
else
    if run_wrapper "07-mirror-verify-custom.log" "" "$workspace" --container-mirror verify validate-mirror-langs \
            && grep -q 'validate-mirror-langs maven verified' "$logs/07-mirror-verify-custom.log" \
            && grep -q 'validate-mirror-langs pypi verified' "$logs/07-mirror-verify-custom.log" \
            && grep -q 'validate-mirror-langs npm verified' "$logs/07-mirror-verify-custom.log" \
            && grep -q 'validate-mirror-langs cargo verified' "$logs/07-mirror-verify-custom.log" \
            && grep -q 'validate-mirror-langs go verified' "$logs/07-mirror-verify-custom.log"; then
        record_result PASS "Mirror CLI: verify custom 5-ecosystem profile" "maven, pypi, npm, cargo, go verified"
    else
        record_result FAIL "Mirror CLI: verify custom 5-ecosystem profile" "$(last_line "$logs/07-mirror-verify-custom.log")"
    fi
fi

if run_wrapper "08-mirror-remove-custom.log" "" "$workspace" --container-mirror remove validate-mirror-langs \
        && grep -q 'Removed mirror profile validate-mirror-langs' "$logs/08-mirror-remove-custom.log" \
        && run_wrapper "08b-mirror-readd-custom.log" "" "$workspace" --container-mirror add "$custom_profile"; then
    record_result PASS "Mirror CLI: remove profile" "removed and re-added cleanly"
else
    record_result FAIL "Mirror CLI: remove profile" "$(last_line "$logs/08-mirror-remove-custom.log")"
fi

# Group 3 & 4: Live mirror session and adaptive nested systemd + DNF checks.
mirror_ready=1
if [[ "$saved_mode" == offline || "$saved_mode" == unrestricted ]]; then
    mirror_ready=0
    record_result SKIP "Mirror session and nested checks" \
        "saved mode is $saved_mode; rerun --container-setup with mirror or provider mode"
fi

if [[ "$mirror_ready" == 1 ]]; then
    cat > "$workspace/.sandbox-mirrors.json" <<'EOF'
{"profiles": ["validate-mirror-rocky9", "validate-mirror-al2023", "validate-mirror-langs"]}
EOF

    if run_wrapper "09-mirror-qualify.log" "mirror" "$workspace" --container-qualify \
            && grep -q 'SANDBOX_QUALIFICATION_OK' "$logs/09-mirror-qualify.log"; then
        record_result PASS "Mirror qualification" "SANDBOX_QUALIFICATION_OK"
    else
        record_result FAIL "Mirror qualification" "$(last_line "$logs/09-mirror-qualify.log")"
    fi

    al2023_repomd="/mirror/validate-mirror-al2023/core/${al2023_path}repodata/repomd.xml"
    cat > "$workspace/check-mirror.sh" <<EOF
#!/usr/bin/env bash
set -uo pipefail
NO_LIVE="${no_live}"
RPM_ARCH="${rpm_arch}"
AL2023_REPOMD="${al2023_repomd}"

if grep -q '^CapEff:[[:space:]]*0000000000000000$' /proc/self/status \
        && grep -q '^NoNewPrivs:[[:space:]]*1$' /proc/self/status; then
    echo "CHECK_HARDENING=PASS CapEff=0 NoNewPrivs=1"
else
    echo "CHECK_HARDENING=FAIL unexpected CapEff or NoNewPrivs"
fi

client_missing=()
for var in PIP_INDEX_URL npm_config_registry npm_config_audit GOPROXY GOSUMDB; do
    [[ -n "\${!var:-}" ]] || client_missing+=("\$var")
done
[[ "\${npm_config_audit:-}" == false ]] || client_missing+=("npm_config_audit!=false")
for f in /opt/sandbox-egress/client/cargo.toml /opt/sandbox-egress/client/maven-settings.xml; do
    [[ -f "\$f" ]] || client_missing+=("\$f")
done
if (( \${#client_missing[@]} == 0 )); then
    echo "CHECK_CLIENT_CONFIG=PASS env vars and cargo/maven client files present"
else
    echo "CHECK_CLIENT_CONFIG=FAIL missing: \${client_missing[*]}"
fi

RPM_ARCH="\$RPM_ARCH" python3 - <<'PY'
import os, urllib.request
arch = os.environ["RPM_ARCH"]
try:
    urllib.request.urlopen(f"https://dl.rockylinux.org/pub/rocky/9/BaseOS/{arch}/os/repodata/repomd.xml", timeout=5)
    print("CHECK_DIRECT_EGRESS=FAIL direct upstream connection succeeded")
except Exception as exc:
    print(f"CHECK_DIRECT_EGRESS=PASS blocked ({type(exc).__name__})")
PY

python3 - <<'PY'
import http.client
cases = [
    ("POST", "/mirror/validate-mirror-langs/npm/-/npm/v1/security/audits"),
    ("PUT", "/mirror/validate-mirror-langs/npm/ms"),
    ("DELETE", "/mirror/validate-mirror-langs/npm/ms"),
    ("GET", "/mirror/validate-mirror-rocky9/baseos/../repodata/repomd.xml"),
    ("GET", "/mirror/validate-mirror-rocky9/baseos/repodata/repomd.xml?foo=1"),
    ("GET", "/mirror/unknown/baseos/repodata/repomd.xml"),
]
bad = []
for method, path in cases:
    try:
        conn = http.client.HTTPConnection("127.0.0.1", 18081, timeout=10)
        conn.request(method, path)
        resp = conn.getresponse()
        resp.read()
        conn.close()
        if resp.status != 403:
            bad.append(f"{method} {path} -> {resp.status}")
    except Exception as exc:
        bad.append(f"{method} {path} -> {type(exc).__name__}: {exc}")
if bad:
    print("CHECK_HTTP_403=FAIL " + "; ".join(bad))
else:
    print("CHECK_HTTP_403=PASS 6/6 negative requests returned HTTP 403")
PY

if [[ "\$NO_LIVE" == 1 ]]; then
    echo "CHECK_LIVE_REPOMD=SKIP skipped (--no-live)"
    echo "CHECK_LIVE_NPM=SKIP skipped (--no-live)"
    echo "CHECK_LIVE_GO=SKIP skipped (--no-live)"
else
    AL2023_REPOMD="\$AL2023_REPOMD" python3 - <<'PY'
import http.client, os
targets = [
    ("rocky9-baseos", "/mirror/validate-mirror-rocky9/baseos/repodata/repomd.xml"),
    ("al2023-core", os.environ["AL2023_REPOMD"]),
]
bad = []
ok = []
for label, path in targets:
    try:
        conn = http.client.HTTPConnection("127.0.0.1", 18081, timeout=20)
        conn.request("GET", path)
        resp = conn.getresponse()
        body = resp.read()
        conn.close()
        if resp.status == 200 and b"repomd" in body:
            ok.append(f"{label}={len(body)}B")
        else:
            bad.append(f"{label} HTTP {resp.status}")
    except Exception as exc:
        bad.append(f"{label} {type(exc).__name__}: {exc}")
if bad:
    print("CHECK_LIVE_REPOMD=FAIL " + "; ".join(bad))
else:
    print("CHECK_LIVE_REPOMD=PASS " + ", ".join(ok))
PY

    if command -v npm >/dev/null 2>&1 && command -v node >/dev/null 2>&1; then
        npm_tmp=\$(mktemp -d)
        if (cd "\$npm_tmp" && npm init -y >/dev/null 2>&1 \
                && npm install --cache "\$npm_tmp/cache" --no-audit --no-fund ms >/dev/null 2>&1 \
                && [[ "\$(node -e 'console.log(require("ms")("2h"))')" == 7200000 ]]); then
            echo "CHECK_LIVE_NPM=PASS npm install ms (ms(2h)=7200000)"
        else
            echo "CHECK_LIVE_NPM=FAIL npm install ms failed"
        fi
        rm -rf -- "\$npm_tmp"
    else
        echo "CHECK_LIVE_NPM=SKIP npm or node unavailable in runtime image"
    fi

    if command -v go >/dev/null 2>&1; then
        go_tmp=\$(mktemp -d ./go-validate-XXXXXX)
        if (cd "\$go_tmp" && mkdir -p .gotmp \
                && GOTMPDIR="\$PWD/.gotmp" GOPATH="\$PWD/.gopath" GOCACHE="\$PWD/.gocache" \
                   GOSUMDB=sum.golang.org go mod init example.com/validate >/dev/null 2>&1 \
                && GOTMPDIR="\$PWD/.gotmp" GOPATH="\$PWD/.gopath" GOCACHE="\$PWD/.gocache" \
                   GOSUMDB=sum.golang.org go get golang.org/x/text@v0.21.0 >/dev/null 2>&1 \
                && grep -q 'golang.org/x/text v0.21.0 ' go.sum); then
            echo "CHECK_LIVE_GO=PASS go get golang.org/x/text@v0.21.0 (GOSUMDB=sum.golang.org)"
        else
            echo "CHECK_LIVE_GO=FAIL go get golang.org/x/text@v0.21.0 failed"
        fi
        chmod -R u+w -- "\$go_tmp" 2>/dev/null || true
        rm -rf -- "\$go_tmp"
    else
        echo "CHECK_LIVE_GO=SKIP go unavailable in session PATH"
    fi
fi
EOF
    chmod 0755 "$workspace/check-mirror.sh"

    run_wrapper "10-mirror-session.log" "mirror" "$workspace" "${shell_args[@]}" -c "bash ./check-mirror.sh"
    session_rc=$?

    parse_marker() {
        local log_file=$1
        local key=$2
        local label=$3
        local raw status detail
        raw=$(sed -n "s/^${key}=//p" "$log_file" | tail -n 1 || true)
        if [[ -z "$raw" ]]; then
            record_result FAIL "$label" "check did not produce output (session exit=$session_rc; $(last_line "$log_file"))"
            return
        fi
        status=${raw%% *}
        detail=${raw#* }
        record_result "$status" "$label" "$detail"
    }

    parse_marker "$logs/10-mirror-session.log" "CHECK_HARDENING" "Mirror session: hardening"
    parse_marker "$logs/10-mirror-session.log" "CHECK_CLIENT_CONFIG" "Mirror session: client env and files"
    parse_marker "$logs/10-mirror-session.log" "CHECK_DIRECT_EGRESS" "Mirror session: direct egress blocked"
    parse_marker "$logs/10-mirror-session.log" "CHECK_HTTP_403" "Mirror session: negative HTTP 403 controls"
    parse_marker "$logs/10-mirror-session.log" "CHECK_LIVE_REPOMD" "Mirror session: live repomd.xml (Rocky 9 + AL2023)"
    parse_marker "$logs/10-mirror-session.log" "CHECK_LIVE_NPM" "Mirror session: clean-cache npm install ms"
    parse_marker "$logs/10-mirror-session.log" "CHECK_LIVE_GO" "Mirror session: live go get with sumdb"

    # Group 4: Adaptive nested systemd + DNF checks.
    if [[ "$no_live" == 1 ]]; then
        record_result SKIP "Nested Rocky 9: systemd + DNF + build" "skipped (--no-live)"
        record_result SKIP "Nested AL2023: split CDN + DNF" "skipped (--no-live)"
    else
        al2023_url="http://127.0.0.1:18081/mirror/validate-mirror-al2023/core/${al2023_path}"
        cat > "$workspace/check-nested.sh" <<EOF
#!/usr/bin/env bash
set -uo pipefail
AL2023_URL="${al2023_url}"

if ! command -v podman >/dev/null 2>&1 || ! podman info >/dev/null 2>&1; then
    echo "CHECK_NESTED_ROCKY=ABSENT session container engine unavailable"
    echo "CHECK_NESTED_AL2023=ABSENT session container engine unavailable"
    exit 0
fi

images=\$(podman images --format '{{.Repository}}:{{.Tag}} {{.ID}}' 2>/dev/null || true)
rocky_img=\$(printf '%s\n' "\$images" | awk 'tolower(\$0) ~ /rocky/ {print \$2; exit}')
al2023_img=\$(printf '%s\n' "\$images" | awk 'tolower(\$0) ~ /al2023/ {print \$2; exit}')

if [[ -z "\$rocky_img" ]]; then
    echo "CHECK_NESTED_ROCKY=ABSENT no Rocky Linux 9 image in session engine"
else
    rocky_ok=1
    rocky_msg=""
    cid=\$(podman run -d --network=host "\$rocky_img" 2>&1) || { rocky_ok=0; rocky_msg="failed to start rocky container"; }
    if [[ "\$rocky_ok" == 1 ]]; then
        sleep 2
        if podman exec "\$cid" dnf -y --disablerepo='*' \
                --repofrompath='m-baseos,http://127.0.0.1:18081/mirror/validate-mirror-rocky9/baseos/' \
                --repofrompath='m-app,http://127.0.0.1:18081/mirror/validate-mirror-rocky9/appstream/' \
                --enablerepo=m-baseos --enablerepo=m-app \
                --setopt=m-baseos.gpgcheck=1 --setopt=m-app.gpgcheck=1 \
                --setopt=m-baseos.gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9 \
                --setopt=m-app.gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9 \
                install tree && podman exec "\$cid" tree --version; then
            :
        else
            rocky_ok=0
            rocky_msg="nested Rocky 9 DNF gpgcheck=1 install failed"
        fi
        podman rm -f "\$cid" >/dev/null 2>&1 || true
    fi
    if [[ "\$rocky_ok" == 1 ]]; then
        if podman run --rm --network=none --entrypoint dnf "\$rocky_img" -y --disablerepo='*' \
                --repofrompath='m-baseos,http://127.0.0.1:18081/mirror/validate-mirror-rocky9/baseos/' \
                --enablerepo=m-baseos makecache >/dev/null 2>&1; then
            rocky_ok=0
            rocky_msg="--network=none reached mirror unexpectedly"
        fi
    fi
    if [[ "\$rocky_ok" == 1 ]]; then
        bdir=\$(mktemp -d)
        cat > "\$bdir/Containerfile" <<CF
FROM \$rocky_img
RUN dnf -y --disablerepo='*' \\
    --repofrompath='m-baseos,http://127.0.0.1:18081/mirror/validate-mirror-rocky9/baseos/' \\
    --enablerepo=m-baseos \\
    --setopt=m-baseos.gpgcheck=1 \\
    --setopt=m-baseos.gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9 \\
    --refresh makecache
CF
        if podman build --pull=never --network=host -t localhost/mirror-validate-build:1 "\$bdir"; then
            podman rmi -f localhost/mirror-validate-build:1 >/dev/null 2>&1 || true
        else
            rocky_ok=0
            rocky_msg="nested podman build through mirror failed"
        fi
        rm -rf -- "\$bdir"
    fi
    if [[ "\$rocky_ok" == 1 ]]; then
        echo "CHECK_NESTED_ROCKY=PASS systemd DNF gpgcheck=1, --network=none isolated, nested podman build ok (\$rocky_img)"
    else
        echo "CHECK_NESTED_ROCKY=FAIL \$rocky_msg"
    fi
fi

if [[ -z "\$al2023_img" ]]; then
    echo "CHECK_NESTED_AL2023=ABSENT no Amazon Linux 2023 image in session engine"
else
    al_ok=1
    al_msg=""
    cid=\$(podman run -d --network=host "\$al2023_img" 2>&1) || { al_ok=0; al_msg="failed to start AL2023 container"; }
    if [[ "\$al_ok" == 1 ]]; then
        sleep 2
        if podman exec "\$cid" dnf -y --disablerepo='*' \
                --repofrompath="m-al2023,\${AL2023_URL}" \
                --enablerepo=m-al2023 \
                --setopt=m-al2023.gpgcheck=1 \
                --setopt=m-al2023.gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-amazon-linux-2023 \
                install tree && podman exec "\$cid" tree --version; then
            :
        else
            al_ok=0
            al_msg="nested AL2023 split-CDN DNF gpgcheck=1 install failed"
        fi
        podman rm -f "\$cid" >/dev/null 2>&1 || true
    fi
    if [[ "\$al_ok" == 1 ]]; then
        echo "CHECK_NESTED_AL2023=PASS split CDN DNF gpgcheck=1 install ok (\$al2023_img)"
    else
        echo "CHECK_NESTED_AL2023=FAIL \$al_msg"
    fi
fi
EOF
        chmod 0755 "$workspace/check-nested.sh"

        run_wrapper "11-mirror-nested.log" "mirror" "$workspace" "${shell_args[@]}" -c "bash ./check-nested.sh"
        nested_rc=$?

        handle_nested_marker() {
            local key=$1
            local label=$2
            local raw status detail
            raw=$(sed -n "s/^${key}=//p" "$logs/11-mirror-nested.log" | tail -n 1 || true)
            if [[ -z "$raw" ]]; then
                record_result FAIL "$label" "nested check produced no output (session exit=$nested_rc; $(last_line "$logs/11-mirror-nested.log"))"
                return
            fi
            status=${raw%% *}
            detail=${raw#* }
            if [[ "$status" == ABSENT ]]; then
                if [[ "$require_nested" == 1 ]]; then
                    record_result FAIL "$label" "$detail (--require-nested)"
                else
                    record_result SKIP "$label" "$detail"
                fi
            else
                record_result "$status" "$label" "$detail"
            fi
        }

        handle_nested_marker "CHECK_NESTED_ROCKY" "Nested Rocky 9: systemd + DNF + build"
        handle_nested_marker "CHECK_NESTED_AL2023" "Nested AL2023: split CDN + DNF"
    fi
fi

# Group 5: Offline regression and (on agent wrappers) provider + /mirror/ coexistence.
if [[ "$saved_mode" == unrestricted ]]; then
    record_result SKIP "Offline regression" "saved mode is unrestricted; restricted guard not prepared"
else
    if run_wrapper "12-offline-qualify.log" "offline" "$workspace" --container-qualify \
            && grep -q 'SANDBOX_QUALIFICATION_OK' "$logs/12-offline-qualify.log"; then
        record_result PASS "Offline qualification" "SANDBOX_QUALIFICATION_OK"
    else
        record_result FAIL "Offline qualification" "$(last_line "$logs/12-offline-qualify.log")"
    fi

    cat > "$workspace/check-offline.sh" <<'EOF'
#!/usr/bin/env bash
set -uo pipefail
python3 - <<'PY'
import socket
s = socket.socket()
try:
    s.settimeout(2)
    s.connect(("127.0.0.1", 18081))
    print("CHECK_OFFLINE_NO_MIRROR=FAIL 127.0.0.1:18081 unexpectedly answered in offline mode")
except OSError:
    print("CHECK_OFFLINE_NO_MIRROR=PASS 127.0.0.1:18081 unreachable in offline mode")
finally:
    s.close()
PY
if mount | grep -q ' /toolchains '; then
    if mount | grep ' /toolchains ' | grep -q 'ro,'; then
        echo "CHECK_OFFLINE_TOOLCHAINS=PASS /toolchains mounted ro"
    else
        echo "CHECK_OFFLINE_TOOLCHAINS=FAIL /toolchains is not mounted read-only"
    fi
else
    echo "CHECK_OFFLINE_TOOLCHAINS=PASS no /toolchains mount configured"
fi
EOF
    chmod 0755 "$workspace/check-offline.sh"

    run_wrapper "13-offline-session.log" "offline" "$workspace" "${shell_args[@]}" -c "bash ./check-offline.sh"
    offline_rc=$?
    for pair in "CHECK_OFFLINE_NO_MIRROR:Offline session: no mirror listener" \
                "CHECK_OFFLINE_TOOLCHAINS:Offline session: /toolchains read-only"; do
        key=${pair%%:*}
        label=${pair#*:}
        raw=$(sed -n "s/^${key}=//p" "$logs/13-offline-session.log" | tail -n 1 || true)
        if [[ -z "$raw" ]]; then
            record_result FAIL "$label" "offline check produced no output (exit=$offline_rc; $(last_line "$logs/13-offline-session.log"))"
        else
            record_result "${raw%% *}" "$label" "${raw#* }"
        fi
    done
fi

if [[ "$has_provider" == 1 ]]; then
    if [[ "$saved_mode" == provider ]]; then
        run_wrapper "14a-provider-qualify.log" "provider" "$workspace" --container-qualify || true
        cat > "$workspace/check-provider.sh" <<EOF
#!/usr/bin/env bash
set -uo pipefail
NO_LIVE="${no_live}" RPM_ARCH="${rpm_arch}" python3 - <<'PY'
import http.client, os, urllib.request
bad = []
arch = os.environ["RPM_ARCH"]
try:
    urllib.request.urlopen(f"https://dl.rockylinux.org/pub/rocky/9/BaseOS/{arch}/os/repodata/repomd.xml", timeout=5)
    bad.append("direct egress succeeded")
except Exception:
    pass
for method, path in (
    ("POST", "/mirror/validate-mirror-langs/npm/-/npm/v1/security/audits"),
    ("GET", "/mirror/validate-mirror-rocky9/baseos/../repodata/repomd.xml"),
):
    conn = http.client.HTTPConnection("127.0.0.1", 18081, timeout=10)
    conn.request(method, path)
    resp = conn.getresponse()
    resp.read()
    conn.close()
    if resp.status != 403:
        bad.append(f"{method} {path} -> {resp.status}")
if os.environ.get("NO_LIVE") != "1":
    conn = http.client.HTTPConnection("127.0.0.1", 18081, timeout=20)
    conn.request("GET", "/mirror/validate-mirror-rocky9/baseos/repodata/repomd.xml")
    resp = conn.getresponse()
    body = resp.read()
    conn.close()
    if resp.status != 200 or b"repomd" not in body:
        bad.append(f"rocky9 repomd.xml -> HTTP {resp.status}")
if bad:
    print("CHECK_PROVIDER_MIRROR=FAIL " + "; ".join(bad))
else:
    print("CHECK_PROVIDER_MIRROR=PASS provider mode exposes /mirror/ and enforces 403/isolation")
PY
EOF
        chmod 0755 "$workspace/check-provider.sh"

        run_wrapper "14-provider-mirror.log" "provider" "$workspace" "${shell_args[@]}" -c "bash ./check-provider.sh"
        prov_rc=$?
        raw=$(sed -n 's/^CHECK_PROVIDER_MIRROR=//p' "$logs/14-provider-mirror.log" | tail -n 1 || true)
        if [[ -z "$raw" ]]; then
            record_result FAIL "Provider coexistence: /mirror/ endpoint" \
                "provider check produced no output (exit=$prov_rc; $(last_line "$logs/14-provider-mirror.log"))"
        else
            record_result "${raw%% *}" "Provider coexistence: /mirror/ endpoint" "${raw#* }"
        fi
    else
        record_result SKIP "Provider coexistence: /mirror/ endpoint" \
            "saved mode is $saved_mode, not provider"
    fi
fi

printf 'Summary: %d passed, %d failed, %d skipped\n' "$passed" "$failed" "$skipped" | tee -a "$summary"
printf 'Logs: %s\n' "$logs" | tee -a "$summary"
((failed == 0))
