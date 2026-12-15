#!/usr/bin/env bash
# End-to-end host smoke test for hull-core on Apple Silicon macOS.
#
# Run on a macOS host after `./hull-core.sh --hull-setup`:
#   bash tests/smoke-macos.sh [--command <path>] [--checkout <dir>] [--machine <name>] [--output <file>]
#
# Uses a single Podman Machine lease (launcher/macos/machine.py) so all cases
# share one running VM and release it cleanly on exit. Creates only disposable
# directories beside the checkout and removes temporary host and guest data
# afterwards without modifying operator configuration or existing skills.
# Compatible with macOS system Bash 3.2+.
set -euo pipefail

usage() {
    cat <<'EOF'
Usage: bash tests/smoke-macos.sh [options]

Options:
  --checkout <dir>   Path to the hull-core checkout (default: parent of tests/)
  --command <path>   Launcher command to invoke (default: <checkout>/hull-core.sh)
  --machine <name>   Podman Machine name (default: HULL_CORE_MACOS_MACHINE or hull)
  --output <file>    Path to save the smoke report (default: ${TMPDIR:-/tmp}/hull-core-smoke-macos.txt)
  -h, --help         Show this help text
EOF
}

script_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
checkout=$(CDPATH='' cd -- "$script_dir/.." && pwd -P)
command_path=''
machine=${HULL_CORE_MACOS_MACHINE:-hull}
tmp_base=${TMPDIR:-/tmp}
tmp_base=${tmp_base%/}
report_file="${tmp_base}/hull-core-smoke-macos.txt"

while [ "$#" -gt 0 ]; do
    case "$1" in
        --checkout)
            [ "$#" -ge 2 ] || { printf 'smoke-macos: --checkout requires a value\n' >&2; exit 2; }
            checkout=$(CDPATH='' cd -- "$2" && pwd -P)
            shift 2
            ;;
        --command)
            [ "$#" -ge 2 ] || { printf 'smoke-macos: --command requires a value\n' >&2; exit 2; }
            command_path=$2
            shift 2
            ;;
        --machine)
            [ "$#" -ge 2 ] || { printf 'smoke-macos: --machine requires a value\n' >&2; exit 2; }
            machine=$2
            shift 2
            ;;
        --output)
            [ "$#" -ge 2 ] || { printf 'smoke-macos: --output requires a value\n' >&2; exit 2; }
            report_file=$2
            shift 2
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            printf 'smoke-macos: unknown option: %s\n' "$1" >&2
            usage >&2
            exit 2
            ;;
    esac
done

if [ -z "$command_path" ]; then
    command_path="$checkout/hull-core.sh"
fi

if [ "$(uname -s)" != "Darwin" ] || [ "$(uname -m)" != "arm64" ]; then
    printf 'smoke-macos: run this smoke test natively on Apple Silicon macOS (Darwin arm64).\n' >&2
    exit 2
fi

for tool in python3 podman mktemp base64; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        printf 'smoke-macos: required host tool is missing: %s\n' "$tool" >&2
        exit 2
    fi
done

if [ ! -f "$checkout/VERSION" ] || [ ! -f "$checkout/launcher/macos/machine.py" ]; then
    printf 'smoke-macos: %s does not look like a hull-core checkout.\n' "$checkout" >&2
    exit 2
fi

if [ ! -e "$command_path" ] && ! command -v "$command_path" >/dev/null 2>&1; then
    printf 'smoke-macos: launcher command not found: %s\n' "$command_path" >&2
    exit 2
fi

expected_version="hull-core $(tr -d '\r\n' < "$checkout/VERSION")"
run_id="$$-$(python3 -c 'import uuid; print(uuid.uuid4().hex[:8])')"
host_home=$(CDPATH='' cd -- "$HOME" && pwd -P)
host_sandbox_root="$host_home/.config/hull"
agents_host_dir="$host_sandbox_root/shared/.agents"
installed_cmd="$host_home/.local/bin/hull-core"
checkout_parent=$(dirname -- "$checkout")

pass_count=0
fail_count=0
skip_count=0

ctrl_dir=''
work=''
iso_state_dir=''
agents_created_dir=0
agents_created_file=''
lease_pid=''
guest_cleanup_paths=()

: > "$report_file"

log_line() {
    printf '%s\n' "$1" | tee -a "$report_file"
}

first_line() {
    local file=$1 line=''
    if [ -s "$file" ]; then
        while IFS= read -r line || [ -n "$line" ]; do
            line=$(printf '%s' "$line" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')
            if [ -n "$line" ]; then
                printf '%s' "$line"
                return 0
            fi
        done < "$file"
    fi
    printf '(no output)'
}

last_line() {
    local file=$1 line='' last=''
    if [ -s "$file" ]; then
        while IFS= read -r line || [ -n "$line" ]; do
            line=$(printf '%s' "$line" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')
            if [ -n "$line" ]; then
                last=$line
            fi
        done < "$file"
    fi
    printf '%s' "$last"
}

record_result() {
    local outcome=$1 scenario=$2 detail=$3
    case "$outcome" in
        PASS) pass_count=$((pass_count + 1)) ;;
        FAIL) fail_count=$((fail_count + 1)) ;;
        SKIP) skip_count=$((skip_count + 1)) ;;
    esac
    log_line "RESULT $outcome $scenario: $detail"
}

b64_encode() {
    printf '%s' "$1" | base64 | tr -d '\r\n'
}

vm_ssh() {
    local script=$1 encoded
    encoded=$(b64_encode "$script")
    : > "$ctrl_dir/vm.out"
    : > "$ctrl_dir/vm.err"
    vm_rc=0
    env -u CONTAINER_HOST -u CONTAINER_CONNECTION -u DOCKER_HOST \
        podman machine ssh "$machine" \
        "bash -c 'bash <(printf %s $encoded | base64 -d)'" \
        </dev/null >"$ctrl_dir/vm.out" 2>"$ctrl_dir/vm.err" || vm_rc=$?
}

run_hull() {
    local cwd=$1
    shift
    local -a extra_env=()
    local extra_env_count=0
    while [ "$#" -gt 0 ]; do
        if [ "$1" = "--" ]; then
            shift
            break
        fi
        extra_env+=("$1")
        extra_env_count=$((extra_env_count + 1))
        shift
    done
    : > "$ctrl_dir/run.out"
    : > "$ctrl_dir/run.err"
    run_rc=0
    (
        cd "$cwd"
        local var
        while IFS= read -r var; do
            case "$var" in
                HULL_CORE_MACOS_MACHINE|HULL_CORE_MACOS_INSTALL_DIR) ;;
                HULL_CORE_*) unset "$var" ;;
            esac
        done < <(compgen -e)
        export HULL_CORE_MACOS_MACHINE="$machine"
        if [ "$extra_env_count" -gt 0 ]; then
            local pair key val
            for pair in "${extra_env[@]}"; do
                key=${pair%%=*}
                val=${pair#*=}
                export "$key=$val"
            done
        fi
        "$command_path" "$@" </dev/null
    ) >"$ctrl_dir/run.out" 2>"$ctrl_dir/run.err" || run_rc=$?
}

cleanup() {
    set +eu
    if [ -n "$lease_pid" ] && [ -n "$ctrl_dir" ] && kill -0 "$lease_pid" 2>/dev/null; then
        if [ "${#guest_cleanup_paths[@]}" -gt 0 ]; then
            local paths_script p
            # shellcheck disable=SC2016 # Variables expand inside the guest VM.
            paths_script='set -eu; cache_root="${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects"; '
            for p in "${guest_cleanup_paths[@]}"; do
                paths_script="$paths_script c=\$(readlink -f -- $(printf '%q' "$p") 2>/dev/null || printf '%s' $(printf '%q' "$p")); h=\$(printf '%s' \"\$c\" | sha256sum | awk '{print \$1}'); rm -rf -- \"\$cache_root/\$h\";"
            done
            vm_ssh "$paths_script" >/dev/null 2>&1 || true
        fi
    fi
    if [ -n "$agents_created_file" ] && [ -e "$agents_created_file" ]; then
        rm -f -- "$agents_created_file" 2>/dev/null || true
    fi
    if [ "$agents_created_dir" -eq 1 ] && [ -d "$agents_host_dir" ]; then
        rmdir -- "$agents_host_dir" 2>/dev/null || true
    fi
    if [ -n "$iso_state_dir" ] && [ -d "$iso_state_dir" ]; then
        rm -rf -- "$iso_state_dir" 2>/dev/null || true
    fi
    if [ -n "$lease_pid" ]; then
        if kill -0 "$lease_pid" 2>/dev/null; then
            kill -TERM "$lease_pid" 2>/dev/null || true
        fi
        wait "$lease_pid" 2>/dev/null || true
        lease_pid=''
    fi
    if [ -n "$work" ] && [ -d "$work" ]; then
        rm -rf -- "$work" 2>/dev/null || true
    fi
    if [ -n "$ctrl_dir" ] && [ -d "$ctrl_dir" ]; then
        rm -rf -- "$ctrl_dir" 2>/dev/null || true
    fi
}
trap cleanup EXIT INT TERM HUP

ctrl_dir=$(umask 077; mktemp -d "${tmp_base}/hull-core-smoke-ctrl.XXXXXX")
work=$(umask 077; mktemp -d "${checkout_parent}/hull-core-smoke-macos.XXXXXX")
project_a="$work/a/project"
project_b="$work/b/project"
project_spaces="$work/s/project with spaces"
wt_main="$work/wt/main"
wt_linked="$work/wt/linked"
share_probe="$work/share-xdg"
(umask 077; mkdir -p -- "$project_a" "$project_b" "$project_spaces" "$wt_main" "$share_probe")
guest_cleanup_paths=("$project_a" "$project_b" "$project_spaces" "$wt_main")

log_line "=== hull-core macOS smoke test ==="
log_line "Date: $(date -u '+%Y-%m-%dT%H:%M:%SZ')"
log_line "Host: $(uname -s) $(uname -m) (macOS $(sw_vers -productVersion 2>/dev/null || printf unknown))"
log_line "Podman: $(podman --version 2>/dev/null || printf unknown)"
log_line "Checkout: $checkout"
log_line "Command: $command_path"
log_line "Machine: $machine"
log_line "Report: $report_file"

# --- Phase 1: Offline checks (must not require or start the VM) ---

run_hull "$project_a" -- --hull-help
if [ "$run_rc" -eq 0 ] \
    && grep -q 'HULL_CORE_AGENTS_DIR' "$ctrl_dir/run.out" \
    && grep -q 'HULL_CACHE_DIR' "$ctrl_dir/run.out" \
    && grep -q 'HULL_SCRATCH_DIR' "$ctrl_dir/run.out"; then
    record_result PASS help-offline "status 0; mentions HULL_CORE_AGENTS_DIR, HULL_CACHE_DIR, HULL_SCRATCH_DIR"
else
    record_result FAIL help-offline "status $run_rc; out=$(first_line "$ctrl_dir/run.out"); err=$(first_line "$ctrl_dir/run.err")"
fi

run_hull "$project_a" -- --hull-version
got_version=$(tr -d '\r\n' < "$ctrl_dir/run.out")
if [ "$run_rc" -eq 0 ] && [ "$got_version" = "$expected_version" ]; then
    record_result PASS version-offline "status 0; version=$got_version"
else
    record_result FAIL version-offline "status $run_rc; got='$got_version' expected='$expected_version'; err=$(first_line "$ctrl_dir/run.err")"
fi

run_hull "$project_a" -- --hull-toolchain help
if [ "$run_rc" -eq 0 ] && grep -qi 'toolchain' "$ctrl_dir/run.out"; then
    record_result PASS toolchain-help-offline "status 0; $(first_line "$ctrl_dir/run.out")"
else
    record_result FAIL toolchain-help-offline "status $run_rc; err=$(first_line "$ctrl_dir/run.err")"
fi

run_hull "$project_a" -- --hull-cache help
if [ "$run_rc" -eq 0 ] && grep -q -- '--hull-cache' "$ctrl_dir/run.out" && grep -q -- '--older-than' "$ctrl_dir/run.out"; then
    record_result PASS cache-help-offline "status 0; $(first_line "$ctrl_dir/run.out")"
else
    record_result FAIL cache-help-offline "status $run_rc; err=$(first_line "$ctrl_dir/run.err")"
fi

if [ -x "$installed_cmd" ]; then
    inst_ver=$("$installed_cmd" --hull-version </dev/null 2>/dev/null | tr -d '\r\n' || true)
    if [ "$inst_ver" = "$expected_version" ]; then
        record_result PASS installed-command-version "$installed_cmd matches VERSION ($inst_ver)"
    else
        record_result FAIL installed-command-version "$installed_cmd returned '$inst_ver', expected '$expected_version' (rerun --hull-setup)"
    fi
else
    record_result SKIP installed-command-version "$installed_cmd is not installed"
fi

# --- Phase 2: Acquire shared Podman Machine lease ---

python3 -I - "$checkout" "$machine" "$ctrl_dir/lease.ready" 2>"$ctrl_dir/lease.err" <<'PY' &
import os
from pathlib import Path
import signal
import sys
import threading

checkout, machine_name, ready_path = sys.argv[1], sys.argv[2], Path(sys.argv[3])
sys.path.insert(0, str(Path(checkout) / 'launcher/macos'))
import machine as mac_machine

stop = threading.Event()
def handle_stop(signum, frame):
    stop.set()

signal.signal(signal.SIGTERM, handle_stop)
signal.signal(signal.SIGINT, handle_stop)
signal.signal(signal.SIGHUP, handle_stop)

with mac_machine.machine_session(machine_name, Path.home().resolve(), os.environ):
    ready_path.write_text('READY\n', encoding='utf-8')
    while not stop.is_set():
        stop.wait(1.0)
PY
lease_pid=$!

lease_ready=0
lease_wait=0
while [ "$lease_wait" -lt 600 ]; do
    if [ -f "$ctrl_dir/lease.ready" ]; then
        lease_ready=1
        break
    fi
    if ! kill -0 "$lease_pid" 2>/dev/null; then
        break
    fi
    sleep 0.2
    lease_wait=$((lease_wait + 1))
done

if [ "$lease_ready" -ne 1 ]; then
    record_result FAIL machine-lease "could not start or lease machine '$machine': $(first_line "$ctrl_dir/lease.err")"
    log_line "SUMMARY pass=$pass_count fail=$fail_count skip=$skip_count total=$((pass_count + fail_count + skip_count))"
    log_line "Report saved to: $report_file"
    exit 1
fi
record_result PASS machine-lease "active lease held on machine '$machine'"

# --- Phase 3: Inspect guest installation & setup.json ---

install_override=${HULL_CORE_MACOS_INSTALL_DIR:-}
vm_ssh "
python3 - <<'PY'
import json, pathlib, subprocess
install = pathlib.Path($(python3 -c 'import json, sys; print(json.dumps(sys.argv[1]))' "$install_override") or (pathlib.Path.home() / '.local/lib/hull-core'))
setup_path = install / 'current/setup.json'
if not setup_path.is_file():
    raise SystemExit('MISSING_SETUP:' + str(setup_path))
data = json.loads(setup_path.read_text())
def cmd_out(args):
    try:
        return subprocess.check_output(args, text=True, stderr=subprocess.STDOUT).strip()
    except Exception:
        return 'unknown'
print('NETWORK=' + str(data.get('network', '')))
print('STATE_DIR=' + str(data.get('state_dir', '')))
print('CONFIG_DIR=' + str(data.get('config_dir', '')))
print('WORKTREE=' + ('1' if data.get('worktree') else '0'))
print('GUEST_CMD=' + str(data.get('command', '')))
print('GUEST_KERNEL=' + cmd_out(['uname', '-srm']))
print('GUEST_PODMAN=' + cmd_out(['podman', '--version']))
print('GUEST_SELINUX=' + cmd_out(['getenforce']))
PY
"

if [ "$vm_rc" -ne 0 ]; then
    record_result FAIL setup-state "guest setup.json missing or unreadable; run ./hull-core.sh --hull-setup first ($(first_line "$ctrl_dir/vm.err") $(first_line "$ctrl_dir/vm.out"))"
    log_line "SUMMARY pass=$pass_count fail=$fail_count skip=$skip_count total=$((pass_count + fail_count + skip_count))"
    log_line "Report saved to: $report_file"
    exit 1
fi

saved_network=$(sed -n 's/^NETWORK=//p' "$ctrl_dir/vm.out" | head -n 1)
saved_state_dir=$(sed -n 's/^STATE_DIR=//p' "$ctrl_dir/vm.out" | head -n 1)
saved_config_dir=$(sed -n 's/^CONFIG_DIR=//p' "$ctrl_dir/vm.out" | head -n 1)
saved_worktree=$(sed -n 's/^WORKTREE=//p' "$ctrl_dir/vm.out" | head -n 1)
guest_cmd=$(sed -n 's/^GUEST_CMD=//p' "$ctrl_dir/vm.out" | head -n 1)
guest_kernel=$(sed -n 's/^GUEST_KERNEL=//p' "$ctrl_dir/vm.out" | head -n 1)
guest_podman=$(sed -n 's/^GUEST_PODMAN=//p' "$ctrl_dir/vm.out" | head -n 1)
guest_selinux=$(sed -n 's/^GUEST_SELINUX=//p' "$ctrl_dir/vm.out" | head -n 1)
log_line "Guest: $guest_kernel | $guest_podman | SELinux=$guest_selinux"
record_result PASS setup-state "network=$saved_network mode=$([ -n "$saved_state_dir" ] && printf isolated || printf shared) worktree=$saved_worktree cmd=$guest_cmd"

# --- Phase 4: Core launch & baseline security ---

run_hull "$project_a" -- -c 'printf ok'
if [ "$run_rc" -eq 0 ] && [ "$(cat "$ctrl_dir/run.out")" = "ok" ] && grep -q 'network mode=' "$ctrl_dir/run.err"; then
    record_result PASS ordinary-launch "status 0; $(first_line "$ctrl_dir/run.err")"
else
    record_result FAIL ordinary-launch "status $run_rc; out=$(first_line "$ctrl_dir/run.out"); err=$(first_line "$ctrl_dir/run.err") | last=$(last_line "$ctrl_dir/run.err")"
fi

run_hull "$project_a" -- -c 'exit 7'
if [ "$run_rc" -eq 7 ]; then
    record_result PASS exit-status "propagated status 7"
else
    record_result FAIL exit-status "got status $run_rc (expected 7); err=$(first_line "$ctrl_dir/run.err")"
fi

run_hull "$project_spaces" -- -c "pwd && printf '%s' '$run_id' > .smoke-space-probe"
if [ "$run_rc" -eq 0 ] \
    && [ "$(tr -d '\r\n' < "$ctrl_dir/run.out")" = "$project_spaces" ] \
    && [ -f "$project_spaces/.smoke-space-probe" ] \
    && [ "$(cat "$project_spaces/.smoke-space-probe")" = "$run_id" ]; then
    record_result PASS workspace-path-spaces "mounted '$project_spaces' rw with host round-trip"
else
    record_result FAIL workspace-path-spaces "status $run_rc; out=$(first_line "$ctrl_dir/run.out"); err=$(first_line "$ctrl_dir/run.err")"
fi

baseline_py=$(cat <<'PY'
import os, subprocess
assert os.getuid() != 0, 'running as root'
assert os.environ.get('HOME') == '/hull-home', os.environ.get('HOME')
assert os.environ.get('HULL_CORE_CONFIG_DIR') == '/hull-home/.config/hull-core', os.environ.get('HULL_CORE_CONFIG_DIR')
assert os.environ.get('HULL_CACHE_DIR') == '/hull-cache', os.environ.get('HULL_CACHE_DIR')
assert os.environ.get('HULL_SCRATCH_DIR') == '/hull-scratch', os.environ.get('HULL_SCRATCH_DIR')
assert 'TMPDIR' not in os.environ, os.environ.get('TMPDIR')
root_opts = subprocess.check_output(['findmnt', '-n', '-o', 'OPTIONS', '-T', '/'], text=True).strip().split(',')
assert 'ro' in root_opts, root_opts
print('BASELINE_OK')
PY
)
run_hull "$project_a" -- -c "python3 - <<'PY'
$baseline_py
PY"
if [ "$run_rc" -eq 0 ] && grep -q 'BASELINE_OK' "$ctrl_dir/run.out"; then
    record_result PASS container-baseline "non-root, / ro, HOME=/hull-home, HULL_CACHE_DIR=/hull-cache, HULL_SCRATCH_DIR=/hull-scratch"
else
    record_result FAIL container-baseline "status $run_rc; out=$(first_line "$ctrl_dir/run.out"); err=$(first_line "$ctrl_dir/run.err") | last=$(last_line "$ctrl_dir/run.err")"
fi

# --- Phase 5: Storage Class 4 (memory / tmpfs) ---

tmpfs_py=$(cat <<'PY'
import json, subprocess
expected = (('/tmp', 128 << 20), ('/var/tmp', 64 << 20), ('/run', 32 << 20))
for path, size in expected:
    m = json.loads(subprocess.check_output([
        'findmnt', '--json', '--bytes', '--output', 'TARGET,FSTYPE,OPTIONS,SIZE', '--target', path
    ], text=True))['filesystems'][0]
    assert m['target'] == path and m['fstype'] == 'tmpfs', m
    opts = set(m['options'].split(','))
    assert {'rw', 'nosuid', 'nodev', 'noexec'} <= opts, m
    assert int(m['size']) == size, m
sec = json.loads(subprocess.check_output([
    'findmnt', '--json', '--output', 'TARGET,FSTYPE', '--target', '/run/secrets'
], text=True))['filesystems'][0]
assert sec['target'] == '/run/secrets' and sec['fstype'] == 'tmpfs', sec
print('TMPFS_OK')
PY
)
run_hull "$project_a" -- -c "python3 - <<'PY'
$tmpfs_py
PY"
if [ "$run_rc" -eq 0 ] && grep -q 'TMPFS_OK' "$ctrl_dir/run.out"; then
    record_result PASS storage-memory-tmpfs "/tmp=128MiB, /var/tmp=64MiB, /run=32MiB (all tmpfs rw,nosuid,nodev,noexec), /run/secrets=tmpfs"
else
    record_result FAIL storage-memory-tmpfs "status $run_rc; out=$(first_line "$ctrl_dir/run.out"); err=$(first_line "$ctrl_dir/run.err") | last=$(last_line "$ctrl_dir/run.err")"
fi

# --- Phase 6: Storage Class 3 (scratch / guest native ephemeral) ---

if [ -z "$saved_state_dir" ]; then
    home_py=$(cat <<'PY'
import json, pathlib, subprocess
m = json.loads(subprocess.check_output([
    'findmnt', '--json', '--output', 'TARGET,FSTYPE,OPTIONS', '--target', '/hull-home'
], text=True))['filesystems'][0]
bad = {'', 'tmpfs', 'virtiofs', '9p', 'drvfs', 'v9fs', 'fuse.osxfs', 'vboxsf'}
assert m['target'] == '/hull-home' and m['fstype'] not in bad, m
opts = set(m['options'].split(','))
assert {'rw', 'nosuid', 'nodev', 'noexec'} <= opts, m
pathlib.Path('/hull-home/ephemeral-home-probe').write_text('ephemeral')
print('HOME_FSTYPE=' + m['fstype'])
PY
)
    run_hull "$project_a" -- -c "python3 - <<'PY'
$home_py
PY"
    home_fstype=$(sed -n 's/^HOME_FSTYPE=//p' "$ctrl_dir/run.out" | head -n 1)
    if [ "$run_rc" -eq 0 ] && [ -n "$home_fstype" ]; then
        run_hull "$project_a" -- -c 'test ! -e /hull-home/ephemeral-home-probe && echo EPHEMERAL_GONE'
        if [ "$run_rc" -eq 0 ] && grep -q 'EPHEMERAL_GONE' "$ctrl_dir/run.out"; then
            record_result PASS storage-scratch-ephemeral-home "/hull-home on native $home_fstype (noexec) and cleared between sessions"
        else
            record_result FAIL storage-scratch-ephemeral-home "ephemeral probe survived across sessions; status $run_rc; err=$(first_line "$ctrl_dir/run.err")"
        fi
    else
        record_result FAIL storage-scratch-ephemeral-home "status $run_rc; out=$(first_line "$ctrl_dir/run.out"); err=$(first_line "$ctrl_dir/run.err") | last=$(last_line "$ctrl_dir/run.err")"
    fi
else
    record_result SKIP storage-scratch-ephemeral-home "saved setup uses isolated state_dir=$saved_state_dir"
fi

scratch_py=$(cat <<'PY'
import json, pathlib, subprocess
m = json.loads(subprocess.check_output([
    'findmnt', '--json', '--output', 'TARGET,FSTYPE,OPTIONS', '--target', '/hull-scratch'
], text=True))['filesystems'][0]
bad = {'', 'tmpfs', 'virtiofs', '9p', 'drvfs', 'v9fs', 'fuse.osxfs', 'vboxsf'}
assert m['target'] == '/hull-scratch' and m['fstype'] not in bad, m
opts = set(m['options'].split(','))
assert {'rw', 'nosuid', 'nodev'} <= opts and 'noexec' not in opts, m
script = pathlib.Path('/hull-scratch/smoke-exec.sh')
script.write_text('#!/bin/sh\necho SCRATCH_EXEC_OK\n')
script.chmod(0o755)
out = subprocess.check_output([str(script)], text=True).strip()
assert out == 'SCRATCH_EXEC_OK', out
pathlib.Path('/hull-scratch/ephemeral-marker').write_text('gone-next-session')
print('SCRATCH_FSTYPE=' + m['fstype'])
PY
)
run_hull "$project_a" -- -c "python3 - <<'PY'
$scratch_py
PY"
scratch_fstype=$(sed -n 's/^SCRATCH_FSTYPE=//p' "$ctrl_dir/run.out" | head -n 1)
if [ "$run_rc" -eq 0 ] && [ -n "$scratch_fstype" ]; then
    run_hull "$project_a" -- -c 'test ! -e /hull-scratch/ephemeral-marker && echo SCRATCH_CLEAN'
    if [ "$run_rc" -eq 0 ] && grep -q 'SCRATCH_CLEAN' "$ctrl_dir/run.out"; then
        record_result PASS storage-scratch-exec-ephemeral "/hull-scratch on native $scratch_fstype, executable, cleared on exit"
    else
        record_result FAIL storage-scratch-exec-ephemeral "marker survived across sessions; status $run_rc; err=$(first_line "$ctrl_dir/run.err")"
    fi
else
    record_result FAIL storage-scratch-exec-ephemeral "status $run_rc; out=$(first_line "$ctrl_dir/run.out"); err=$(first_line "$ctrl_dir/run.err") | last=$(last_line "$ctrl_dir/run.err")"
fi

# shellcheck disable=SC2016 # Variables expand inside the guest VM.
vm_ssh 'shopt -s nullglob; d=("${XDG_STATE_HOME:-$HOME/.local/state}/hull/scratch"/session.*); printf "LEFTOVERS=%d\n" "${#d[@]}"'
leftovers=$(sed -n 's/^LEFTOVERS=//p' "$ctrl_dir/vm.out" | head -n 1)
if [ "$vm_rc" -eq 0 ] && [ "$leftovers" = "0" ]; then
    record_result PASS storage-scratch-host-reclaimed "0 leftover session.* directories in guest scratch root"
else
    record_result FAIL storage-scratch-host-reclaimed "leftovers=${leftovers:-unknown} (vm_rc=$vm_rc); err=$(first_line "$ctrl_dir/vm.err")"
fi

# --- Phase 7: Storage Class 2 (cache / guest native persistent per project) ---

cache_py=$(cat <<'PY'
import errno, json, pathlib, shutil, subprocess
m = json.loads(subprocess.check_output([
    'findmnt', '--json', '--output', 'TARGET,FSTYPE,OPTIONS', '--target', '/hull-cache'
], text=True))['filesystems'][0]
bad = {'', 'tmpfs', 'virtiofs', '9p', 'drvfs', 'v9fs', 'fuse.osxfs', 'vboxsf'}
assert m['target'] == '/hull-cache' and m['fstype'] not in bad, m
opts = set(m['options'].split(','))
assert {'rw', 'nosuid', 'nodev', 'noexec'} <= opts, m
probe = pathlib.Path('/hull-cache/smoke-noexec-bin')
shutil.copyfile('/bin/true', probe)
probe.chmod(0o755)
try:
    subprocess.run([str(probe)], check=True)
except PermissionError as err:
    assert err.errno == errno.EACCES, err
else:
    raise AssertionError('execution unexpectedly succeeded in /hull-cache')
finally:
    probe.unlink(missing_ok=True)
print('CACHE_FSTYPE=' + m['fstype'])
PY
)
run_hull "$project_a" -- -c "python3 - <<'PY'
$cache_py
PY"
cache_fstype=$(sed -n 's/^CACHE_FSTYPE=//p' "$ctrl_dir/run.out" | head -n 1)
if [ "$run_rc" -eq 0 ] && [ -n "$cache_fstype" ]; then
    record_result PASS storage-cache-native-noexec "/hull-cache on native $cache_fstype, noexec enforced (EACCES)"
else
    record_result FAIL storage-cache-native-noexec "status $run_rc; out=$(first_line "$ctrl_dir/run.out"); err=$(first_line "$ctrl_dir/run.err") | last=$(last_line "$ctrl_dir/run.err")"
fi

warm_token="warm-$run_id"
run_hull "$project_a" -- -c "printf '%s' '$warm_token' > /hull-cache/smoke-warm && echo WRITTEN"
if [ "$run_rc" -eq 0 ] && grep -q 'WRITTEN' "$ctrl_dir/run.out"; then
    run_hull "$project_a" -- -c 'cat /hull-cache/smoke-warm'
    if [ "$run_rc" -eq 0 ] && [ "$(cat "$ctrl_dir/run.out")" = "$warm_token" ]; then
        record_result PASS storage-cache-warm-reuse "same project reused /hull-cache token ($warm_token)"
    else
        record_result FAIL storage-cache-warm-reuse "session 2 got '$(first_line "$ctrl_dir/run.out")' expected '$warm_token' (status $run_rc)"
    fi
else
    record_result FAIL storage-cache-warm-reuse "session 1 write failed (status $run_rc): $(first_line "$ctrl_dir/run.err")"
fi

run_hull "$project_b" -- -c 'test ! -e /hull-cache/smoke-warm && echo ISOLATED'
if [ "$run_rc" -eq 0 ] && grep -q 'ISOLATED' "$ctrl_dir/run.out"; then
    record_result PASS storage-cache-project-isolation "different project does not see project-a cache token"
else
    record_result FAIL storage-cache-project-isolation "status $run_rc; out=$(first_line "$ctrl_dir/run.out"); err=$(first_line "$ctrl_dir/run.err")"
fi

wt_token="wt-$run_id"
run_hull "$wt_main" -- --hull-git-worktree -c 'git init -q && git -c user.name=smoke -c user.email=smoke@local commit --allow-empty -q -m init && git worktree add -q ../linked -b smoke-wt && echo WT_READY'
if [ "$run_rc" -eq 0 ] && grep -q 'WT_READY' "$ctrl_dir/run.out" && [ -d "$wt_linked" ]; then
    run_hull "$wt_main" -- -c "printf '%s' '$wt_token' > /hull-cache/smoke-wt"
    if [ "$run_rc" -eq 0 ]; then
        run_hull "$wt_linked" -- -c 'cat /hull-cache/smoke-wt'
        if [ "$run_rc" -eq 0 ] && [ "$(cat "$ctrl_dir/run.out")" = "$wt_token" ]; then
            record_result PASS storage-cache-worktree-canonical "linked Git worktree shares canonical /hull-cache with main repo"
        else
            record_result FAIL storage-cache-worktree-canonical "linked worktree got '$(first_line "$ctrl_dir/run.out")' expected '$wt_token' (status $run_rc; err=$(first_line "$ctrl_dir/run.err"))"
        fi
    else
        record_result FAIL storage-cache-worktree-canonical "main repo cache write failed (status $run_rc): $(first_line "$ctrl_dir/run.err")"
    fi
else
    record_result FAIL storage-cache-worktree-canonical "could not create temporary git worktree (status $run_rc): $(first_line "$ctrl_dir/run.err")"
fi

# --- Phase 8: Storage Class 1 (persistent host state), READONLY_STATE, isolated overlays ---

cfg_probe_name=".smoke-persist-$run_id"
run_hull "$project_a" -- -c "
fstype=\$(findmnt -n -o FSTYPE -T \"\$HULL_CORE_CONFIG_DIR\")
printf '%s' '$run_id' > \"\$HULL_CORE_CONFIG_DIR/$cfg_probe_name\"
printf 'CFG_FSTYPE=%s\n' \"\$fstype\"
"
cfg_fstype=$(sed -n 's/^CFG_FSTYPE=//p' "$ctrl_dir/run.out" | head -n 1)
cfg_host_ok=0
if [ "$run_rc" -eq 0 ]; then
    case "$cfg_fstype" in
        virtiofs|9p) cfg_host_ok=1 ;;
    esac
fi
if [ "$cfg_host_ok" -eq 1 ]; then
    if [ -n "$saved_config_dir" ] && [ -f "$saved_config_dir/$cfg_probe_name" ] \
        && [ "$(cat "$saved_config_dir/$cfg_probe_name")" = "$run_id" ]; then
        rm -f -- "$saved_config_dir/$cfg_probe_name"
        record_result PASS storage-persistent-host-config "config on host share ($cfg_fstype) verified on Mac at $saved_config_dir"
    elif [ -n "$saved_state_dir" ] && [ -f "$saved_state_dir/.config/hull-core/$cfg_probe_name" ]; then
        rm -f -- "$saved_state_dir/.config/hull-core/$cfg_probe_name"
        record_result PASS storage-persistent-host-config "isolated config on host share ($cfg_fstype) verified on Mac"
    else
        run_hull "$project_a" -- -c "rm -f -- \"\$HULL_CORE_CONFIG_DIR/$cfg_probe_name\"" || true
        record_result FAIL storage-persistent-host-config "config fstype=$cfg_fstype but host probe file not found at saved path ($saved_config_dir)"
    fi
else
    run_hull "$project_a" -- -c "rm -f -- \"\$HULL_CORE_CONFIG_DIR/$cfg_probe_name\"" || true
    record_result FAIL storage-persistent-host-config "status $run_rc; fstype=${cfg_fstype:-unknown}; err=$(first_line "$ctrl_dir/run.err")"
fi

ro_py=$(cat <<'PY'
import os, pathlib, subprocess
cfg = pathlib.Path(os.environ['HULL_CORE_CONFIG_DIR'])
opts = subprocess.check_output(['findmnt', '-n', '-o', 'OPTIONS', '-T', str(cfg)], text=True).strip().split(',')
assert 'ro' in opts, opts
try:
    (cfg / '.smoke-ro-denied').write_text('no')
except OSError:
    pass
else:
    raise AssertionError('write to read-only config unexpectedly succeeded')
assert not pathlib.Path('/hull-cache/smoke-warm').exists(), 'READONLY_STATE exposed persistent project cache'
pathlib.Path('/hull-cache/ro-ephemeral').write_text('ro-scratch')
print('READONLY_OK')
PY
)
run_hull "$project_a" "HULL_CORE_READONLY_STATE=1" -- -c "python3 - <<'PY'
$ro_py
PY"
if [ "$run_rc" -eq 0 ] && grep -q 'READONLY_OK' "$ctrl_dir/run.out"; then
    run_hull "$project_a" -- -c 'test ! -e /hull-cache/ro-ephemeral && echo RO_NO_LEAK'
    if [ "$run_rc" -eq 0 ] && grep -q 'RO_NO_LEAK' "$ctrl_dir/run.out"; then
        record_result PASS storage-readonly-state "config ro, /hull-cache diverted to per-session scratch without leaking"
    else
        record_result FAIL storage-readonly-state "READONLY_STATE cache write leaked into persistent cache"
    fi
else
    record_result FAIL storage-readonly-state "status $run_rc; out=$(first_line "$ctrl_dir/run.out"); err=$(first_line "$ctrl_dir/run.err") | last=$(last_line "$ctrl_dir/run.err")"
fi

if [ "$saved_network" = "mirror" ] || [ "$saved_network" = "provider" ]; then
    run_hull "$project_a" -- -c 'test ! -e /cache && test -z "${EGRESS_MIRROR_CACHE:-}" && echo AGENT_NO_MIRROR_CACHE'
    if [ "$run_rc" -eq 0 ] && grep -q 'AGENT_NO_MIRROR_CACHE' "$ctrl_dir/run.out"; then
        vm_ssh '
            m="${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror"
            if [ ! -d "$m" ] || [ -L "$m" ]; then
                printf "ERR=missing_or_symlink\n"
                exit 1
            fi
            fs=$(findmnt -n -o FSTYPE -T "$m" 2>/dev/null || true)
            mode=$(stat -c "%a" -- "$m" 2>/dev/null || true)
            uid=$(stat -c "%u" -- "$m" 2>/dev/null || true)
            self_uid=$(id -u)
            printf "FS=%s\nMODE=%s\nUID_OK=%s\n" "$fs" "$mode" "$([ "$uid" = "$self_uid" ] && printf yes || printf no)"
        '
        mc_fs=$(sed -n 's/^FS=//p' "$ctrl_dir/vm.out" | head -n 1)
        mc_mode=$(sed -n 's/^MODE=//p' "$ctrl_dir/vm.out" | head -n 1)
        mc_uid=$(sed -n 's/^UID_OK=//p' "$ctrl_dir/vm.out" | head -n 1)
        case "$mc_fs" in
            ''|tmpfs|virtiofs|9p|drvfs|v9fs|fuse.osxfs|vboxsf) mc_native=0 ;;
            *) mc_native=1 ;;
        esac
        if [ "$vm_rc" -eq 0 ] && [ "$mc_native" -eq 1 ] && [ "$mc_mode" = "700" ] && [ "$mc_uid" = "yes" ]; then
            record_result PASS trusted-mirror-cache-native-and-isolated "guest ~/.cache/hull/mirror is private 0700 on native $mc_fs and invisible inside agent container"
        else
            record_result FAIL trusted-mirror-cache-native-and-isolated "vm_rc=$vm_rc fs=$mc_fs mode=$mc_mode uid_ok=$mc_uid out=$(first_line "$ctrl_dir/vm.out")"
        fi
    else
        record_result FAIL trusted-mirror-cache-native-and-isolated "agent saw /cache or EGRESS_MIRROR_CACHE (status $run_rc; err=$(first_line "$ctrl_dir/run.err"))"
    fi

    vm_ssh 'm="${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror"; find "$m" -printf "%P:%T@:%s\n" 2>/dev/null | sort | sha256sum | awk '\''{print $1}'\'''
    mc_before=$(first_line "$ctrl_dir/vm.out")
    run_hull "$project_a" "HULL_CORE_READONLY_STATE=1" -- -c 'test ! -e /cache && echo RO_MIRROR_OK'
    ro_mc_rc=$run_rc
    ro_mc_out=$(first_line "$ctrl_dir/run.out")
    ro_mc_err=$(first_line "$ctrl_dir/run.err")
    vm_ssh 'm="${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror"; find "$m" -printf "%P:%T@:%s\n" 2>/dev/null | sort | sha256sum | awk '\''{print $1}'\'''
    mc_after=$(first_line "$ctrl_dir/vm.out")
    if [ "$ro_mc_rc" -eq 0 ] && [ "$ro_mc_out" = "RO_MIRROR_OK" ] && [ -n "$mc_before" ] && [ "$mc_before" = "$mc_after" ]; then
        record_result PASS trusted-mirror-cache-readonly-nonmutating "READONLY_STATE=1 launched cleanly without mutating guest ~/.cache/hull/mirror"
    else
        record_result FAIL trusted-mirror-cache-readonly-nonmutating "rc=$ro_mc_rc out=$ro_mc_out err=$ro_mc_err before=$mc_before after=$mc_after"
    fi
else
    record_result SKIP trusted-mirror-cache-native-and-isolated "saved network mode is $saved_network (requires mirror or provider)"
    record_result SKIP trusted-mirror-cache-readonly-nonmutating "saved network mode is $saved_network (requires mirror or provider)"
fi

iso_state_dir="$host_sandbox_root/hull-core/smoke-iso-$run_id"
iso_token="iso-$run_id"
iso_py=$(cat <<PY
import json, pathlib, subprocess
home_fs = subprocess.check_output(['findmnt', '-n', '-o', 'FSTYPE', '-T', '/hull-home'], text=True).strip()
assert home_fs in ('virtiofs', '9p'), home_fs
bad = {'', 'tmpfs', 'virtiofs', '9p', 'drvfs', 'v9fs', 'fuse.osxfs', 'vboxsf'}
for sub in ('.cache', '.npm'):
    p = '/hull-home/' + sub
    m = json.loads(subprocess.check_output([
        'findmnt', '--json', '--output', 'TARGET,FSTYPE,OPTIONS', '--target', p
    ], text=True))['filesystems'][0]
    assert m['target'] == p and m['fstype'] not in bad, m
    assert {'rw', 'nosuid', 'nodev', 'noexec'} <= set(m['options'].split(',')), m
    (pathlib.Path(p) / 'iso-probe').write_text('$iso_token')
assert not pathlib.Path('/hull-cache/smoke-warm').exists(), 'isolated mode saw shared-scope /hull-cache'
print('ISO_S1_OK')
PY
)
run_hull "$project_a" "HULL_CORE_CONFIG_DIR=" "HULL_CORE_STATE_DIR=$iso_state_dir" -- -c "python3 - <<'PY'
$iso_py
PY"
if [ "$run_rc" -eq 0 ] && grep -q 'ISO_S1_OK' "$ctrl_dir/run.out"; then
    if [ ! -e "$iso_state_dir/.cache/iso-probe" ] && [ ! -e "$iso_state_dir/.npm/iso-probe" ]; then
        run_hull "$project_a" "HULL_CORE_CONFIG_DIR=" "HULL_CORE_STATE_DIR=$iso_state_dir" -- \
            -c "test \"\$(cat ~/.cache/iso-probe)\" = '$iso_token' && test \"\$(cat ~/.npm/iso-probe)\" = '$iso_token' && echo ISO_S2_OK"
        if [ "$run_rc" -eq 0 ] && grep -q 'ISO_S2_OK' "$ctrl_dir/run.out"; then
            record_result PASS storage-isolated-overlays 'isolated ~/.cache & ~/.npm on native guest noexec cache (not on Mac host), warm across isolated sessions, isolated from shared /hull-cache'
        else
            record_result FAIL storage-isolated-overlays "isolated session 2 did not preserve guest overlays (status $run_rc; err=$(first_line "$ctrl_dir/run.err"))"
        fi
    else
        record_result FAIL storage-isolated-overlays "probe file leaked onto Mac host under $iso_state_dir"
    fi
else
    record_result FAIL storage-isolated-overlays "status $run_rc; out=$(first_line "$ctrl_dir/run.out"); err=$(first_line "$ctrl_dir/run.err") | last=$(last_line "$ctrl_dir/run.err")"
fi

# --- Phase 8.5: Guest storage hygiene (--hull-cache) ---

run_hull "$project_a" -- --hull-cache list --json
if [ "$run_rc" -eq 0 ]; then
    cache_list_ok=0
    python3 - "$ctrl_dir/run.out" "$project_a" <<'PY' >/dev/null 2>"$ctrl_dir/cache_list.err" || cache_list_ok=1
import json, pathlib, sys
data = json.loads(pathlib.Path(sys.argv[1]).read_text())
assert data['schema'] == 1, data
cur_key = data['current_project_key']
assert cur_key, data
entries = {e['key']: e for e in data['buckets']['projects']['entries']}
assert cur_key in entries, (cur_key, list(entries))
cur = entries[cur_key]
assert cur['current'] is True and cur['bytes'] > 0, cur
assert cur['path'] == str(pathlib.Path(sys.argv[2]).resolve()), cur
PY
    if [ "$cache_list_ok" -eq 0 ]; then
        record_result PASS cache-list-guest "--hull-cache list --json reported current project_a with .project breadcrumb and non-zero usage"
    else
        record_result FAIL cache-list-guest "invalid JSON report: $(first_line "$ctrl_dir/cache_list.err")"
    fi
else
    record_result FAIL cache-list-guest "status $run_rc; err=$(first_line "$ctrl_dir/run.err")"
fi

run_hull "$project_a" -- --hull-cache prune
bare_prune_rc=$run_rc
bare_prune_err=$(first_line "$ctrl_dir/run.err")
run_hull "$project_a" -- --hull-cache prune --project --dry-run --json
dry_rc=$run_rc
dry_out=$(cat "$ctrl_dir/run.out")
run_hull "$project_a" -- --hull-cache prune --project --json
prune_rc=$run_rc
prune_out=$(cat "$ctrl_dir/run.out")
run_hull "$project_a" -- --hull-cache list --json
after_rc=$run_rc
after_out=$(cat "$ctrl_dir/run.out")
vm_ssh '
p="${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects"
test -d "$p" && mode=$(stat -c "%a" -- "$p") || mode=missing
lbl=$(stat -c "%C" -- "$p" 2>/dev/null || printf unknown)
printf "ROOT_MODE=%s\nROOT_LABEL=%s\n" "$mode" "$lbl"
'
root_mode=$(sed -n 's/^ROOT_MODE=//p' "$ctrl_dir/vm.out" | head -n 1)
root_label=$(sed -n 's/^ROOT_LABEL=//p' "$ctrl_dir/vm.out" | head -n 1)
cache_prune_ok=0
python3 - "$bare_prune_rc" "$bare_prune_err" "$dry_rc" "$dry_out" "$prune_rc" "$prune_out" "$after_rc" "$after_out" "$root_mode" "$root_label" "$guest_selinux" <<'PY' >/dev/null 2>"$ctrl_dir/cache_prune.err" || cache_prune_ok=1
import json, sys
bare_rc, bare_err, dry_rc, dry_out, prune_rc, prune_out, after_rc, after_out, root_mode, root_label, selinux = sys.argv[1:]
assert int(bare_rc) != 0 and 'help' in bare_err, (bare_rc, bare_err)
assert int(dry_rc) == 0, dry_rc
dry = json.loads(dry_out)
assert dry['dry_run'] is True and dry['buckets']['projects']['removed_projects'] == 1, dry
assert int(prune_rc) == 0, prune_rc
pruned = json.loads(prune_out)
assert pruned['dry_run'] is False and pruned['buckets']['projects']['removed_projects'] == 1 and pruned['reclaimed_bytes'] > 0, pruned
assert int(after_rc) == 0, after_rc
after = json.loads(after_out)
cur_key = after['current_project_key']
assert all(e['key'] != cur_key for e in after['buckets']['projects']['entries']), after
assert root_mode == '700', root_mode
if selinux == 'Enforcing':
    assert 'container_file_t:s0' in root_label, root_label
PY
if [ "$cache_prune_ok" -eq 0 ]; then
    record_result PASS cache-prune-project-and-root-preserved "bare prune refused, --dry-run previewed, --project reclaimed cache while preserving 0700 hull/projects root (SELinux=$root_label)"
else
    record_result FAIL cache-prune-project-and-root-preserved "check failed: $(first_line "$ctrl_dir/cache_prune.err")"
fi

# --- Phase 9: Global skills opt-in (HULL_CORE_AGENTS_DIR=1) ---

run_hull "$project_a" -- -c 'findmnt -T /hull-home/.agents -n -o TARGET 2>/dev/null || true'
default_agents_target=$(tr -d '\r\n' < "$ctrl_dir/run.out")
run_hull "$project_a" "HULL_CORE_AGENTS_DIR=true" -- -c 'findmnt -T /hull-home/.agents -n -o TARGET 2>/dev/null || true'
nonexact_agents_target=$(tr -d '\r\n' < "$ctrl_dir/run.out")
if [ "$default_agents_target" != "/hull-home/.agents" ] && [ "$nonexact_agents_target" != "/hull-home/.agents" ]; then
    record_result PASS agents-dir-default-and-non-exact "/hull-home/.agents unmounted by default and with HULL_CORE_AGENTS_DIR=true"
else
    record_result FAIL agents-dir-default-and-non-exact "default='$default_agents_target' nonexact='$nonexact_agents_target'"
fi

agents_probe_token=""
if [ ! -e "$agents_host_dir" ]; then
    run_hull "$project_a" "HULL_CORE_AGENTS_DIR=1" -- -c 'printf nope'
    if [ "$run_rc" -ne 0 ] && [ ! -e "$agents_host_dir" ]; then
        record_result PASS agents-dir-missing-refused "status $run_rc; refused missing $agents_host_dir without auto-creating it"
    else
        record_result FAIL agents-dir-missing-refused "status $run_rc; exists=$([ -e "$agents_host_dir" ] && printf yes || printf no); err=$(first_line "$ctrl_dir/run.err")"
    fi
    (umask 077; mkdir -p -- "$agents_host_dir")
    agents_created_dir=1
    agents_created_file="$agents_host_dir/smoke-skill-$run_id.md"
    agents_probe_token="skill-$run_id"
    (umask 077; printf '%s\n' "$agents_probe_token" > "$agents_created_file")
else
    record_result SKIP agents-dir-missing-refused "$agents_host_dir already exists; preserved operator directory"
fi

agents_probe_basename=''
if [ -n "$agents_created_file" ]; then
    agents_probe_basename=$(basename -- "$agents_created_file")
fi
agents_ro_py=$(cat <<PY
import json, pathlib, subprocess
m = json.loads(subprocess.check_output([
    'findmnt', '--json', '--output', 'TARGET,OPTIONS', '--target', '/hull-home/.agents'
], text=True))['filesystems'][0]
assert m['target'] == '/hull-home/.agents', m
opts = set(m['options'].split(','))
assert {'ro', 'nosuid', 'nodev'} <= opts, m
probe_name = $(python3 -c 'import json, sys; print(json.dumps(sys.argv[1]))' "$agents_probe_basename")
probe_token = $(python3 -c 'import json, sys; print(json.dumps(sys.argv[1]))' "$agents_probe_token")
if probe_name and probe_token:
    assert (pathlib.Path('/hull-home/.agents') / probe_name).read_text().strip() == probe_token
try:
    pathlib.Path('/hull-home/.agents/.smoke-ro-fail').write_text('no')
except OSError:
    pass
else:
    raise AssertionError('write to read-only /hull-home/.agents unexpectedly succeeded')
print('AGENTS_RO_OK')
PY
)
run_hull "$project_a" "HULL_CORE_AGENTS_DIR=1" -- -c "python3 - <<'PY'
$agents_ro_py
PY"
if [ "$run_rc" -eq 0 ] && grep -q 'AGENTS_RO_OK' "$ctrl_dir/run.out"; then
    record_result PASS agents-dir-optin-readonly "/hull-home/.agents mounted ro,nosuid,nodev from $agents_host_dir and refuses writes"
else
    record_result FAIL agents-dir-optin-readonly "status $run_rc; out=$(first_line "$ctrl_dir/run.out"); err=$(first_line "$ctrl_dir/run.err") | last=$(last_line "$ctrl_dir/run.err")"
fi

# --- Phase 10: Security refusals ---

vm_ssh "
export XDG_RUNTIME_DIR=\"/run/user/\$(id -u)\"
tmp_xdg=\$(umask 077; mktemp -d)
trap 'rm -rf -- \"\$tmp_xdg\"' EXIT
cd $(printf '%q' "$project_a")
c_rc=0; XDG_CACHE_HOME=$(printf '%q' "$share_probe") $(printf '%q' "$guest_cmd") -c 'printf nope' </dev/null >\"\$tmp_xdg/c.out\" 2>\"\$tmp_xdg/c.err\" || c_rc=\$?
s_rc=0; XDG_STATE_HOME=$(printf '%q' "$share_probe") $(printf '%q' "$guest_cmd") -c 'printf nope' </dev/null >\"\$tmp_xdg/s.out\" 2>\"\$tmp_xdg/s.err\" || s_rc=\$?
c_err=\$(grep -m 1 'native Linux guest storage, not host share' \"\$tmp_xdg/c.err\" || tail -n 1 \"\$tmp_xdg/c.err\")
s_err=\$(grep -m 1 'native Linux guest storage, not host share' \"\$tmp_xdg/s.err\" || tail -n 1 \"\$tmp_xdg/s.err\")
printf 'CACHE_RC=%d\nCACHE_ERR=%s\nSTATE_RC=%d\nSTATE_ERR=%s\n' \"\$c_rc\" \"\$c_err\" \"\$s_rc\" \"\$s_err\"
"
xdg_c_rc=$(sed -n 's/^CACHE_RC=//p' "$ctrl_dir/vm.out" | head -n 1)
xdg_c_err=$(sed -n 's/^CACHE_ERR=//p' "$ctrl_dir/vm.out" | head -n 1)
xdg_s_rc=$(sed -n 's/^STATE_RC=//p' "$ctrl_dir/vm.out" | head -n 1)
xdg_s_err=$(sed -n 's/^STATE_ERR=//p' "$ctrl_dir/vm.out" | head -n 1)
if [ "$vm_rc" -eq 0 ] \
    && [ "${xdg_c_rc:-0}" -ne 0 ] && printf '%s' "$xdg_c_err" | grep -q 'native Linux guest storage, not host share' \
    && [ "${xdg_s_rc:-0}" -ne 0 ] && printf '%s' "$xdg_s_err" | grep -q 'native Linux guest storage, not host share'; then
    record_result PASS refusal-guest-host-share-xdg "refused virtiofs XDG_CACHE_HOME (rc=$xdg_c_rc) and XDG_STATE_HOME (rc=$xdg_s_rc)"
else
    record_result FAIL refusal-guest-host-share-xdg "vm_rc=$vm_rc cache_rc=${xdg_c_rc:-?} ($xdg_c_err) state_rc=${xdg_s_rc:-?} ($xdg_s_err)"
fi

run_hull "$project_a" "HULL_CORE_PODMAN=1" -- -c 'printf nope'
if [ "$run_rc" -ne 0 ] && grep -q 'host Podman delegation was removed' "$ctrl_dir/run.err"; then
    record_result PASS refusal-removed-podman-delegation "status $run_rc; $(first_line "$ctrl_dir/run.err")"
else
    record_result FAIL refusal-removed-podman-delegation "status $run_rc; err=$(first_line "$ctrl_dir/run.err")"
fi

run_hull "$host_sandbox_root" -- -c 'printf nope'
if [ "$run_rc" -ne 0 ]; then
    record_result PASS refusal-host-sandbox-workspace "status $run_rc; $(first_line "$ctrl_dir/run.err")"
else
    record_result FAIL refusal-host-sandbox-workspace "launch inside $host_sandbox_root unexpectedly succeeded"
fi

total_count=$((pass_count + fail_count + skip_count))
log_line "=== SUMMARY pass=$pass_count fail=$fail_count skip=$skip_count total=$total_count ==="
log_line "Report saved to: $report_file"

if [ "$fail_count" -ne 0 ]; then
    exit 1
fi
exit 0
