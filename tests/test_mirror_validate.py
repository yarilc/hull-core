"""Credential-free checks for tools/mirror-validate.sh and tools/mirror-validate.ps1.

Reference-only, like tests/test_adoption_run.py. Stubs need executable storage:
SANDBOX_TEST_TMPDIR overrides the temporary directory when /tmp is noexec.
"""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SH_TOOL = ROOT / 'tools/mirror-validate.sh'
PS_TOOL = ROOT / 'tools/mirror-validate.ps1'

WRAPPER_STUB = r'''#!/usr/bin/env bash
set -euo pipefail
prefix="${STUB_PREFIX}"
net_var="${prefix}_NETWORK"
tc_var="${prefix}_TOOLCHAINS_DIR"
mode="${!net_var:-}"
tc_dir="${!tc_var:-}"
printf 'mode=%s xdg=%s tc=%s args=%s\n' "$mode" "${XDG_DATA_HOME:-}" "$tc_dir" "$*" >> "$STUB_LOG"

if [[ "${1:-}" == --container-mirror ]]; then
    sub="${2:-}"
    arg="${3:-}"
    case "$sub" in
        add)
            if [[ "$arg" == /* && "$(dirname -- "$arg")" == /tmp ]]; then
                echo "Unsafe protected path: /tmp" >&2
                exit 1
            fi
            if [[ -f "$arg" ]]; then
                name=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["name"])' "$arg")
            else
                name=$arg
            fi
            mkdir -p "$XDG_DATA_HOME/sandbox-mirrors"
            printf '%s\n' "$name" > "$XDG_DATA_HOME/sandbox-mirrors/${name}.txt"
            echo "Added mirror profile ${name} to $XDG_DATA_HOME/sandbox-mirrors"
            exit 0
            ;;
        list)
            echo "Mirror library: $XDG_DATA_HOME/sandbox-mirrors"
            for f in "$XDG_DATA_HOME/sandbox-mirrors"/*.txt; do
                [[ -f "$f" ]] || continue
                name=$(basename "$f" .txt)
                printf '%s\t1\tdefault=no\tinstalled\n' "$name"
            done
            exit 0
            ;;
        verify)
            if [[ -z "$arg" ]]; then
                echo "al2023 core verified"
                echo "rocky9 baseos verified"
                echo "rocky9 appstream verified"
                echo "rocky9 extras verified"
            else
                for u in maven pypi npm cargo go; do
                    echo "${arg} ${u} verified"
                done
            fi
            exit 0
            ;;
        remove)
            rm -f -- "$XDG_DATA_HOME/sandbox-mirrors/${arg}.txt"
            echo "Removed mirror profile ${arg}"
            exit 0
            ;;
    esac
fi

if [[ "${1:-}" == --container-qualify ]]; then
    echo "SANDBOX_QUALIFICATION_STATUS=locally-qualified"
    echo "SANDBOX_QUALIFICATION_OK"
    exit 0
fi

# Session command: inspect which helper script is invoked.
cmd="$*"
if [[ "$cmd" == *check-mirror.sh* ]]; then
    echo "CHECK_HARDENING=PASS CapEff=0 NoNewPrivs=1"
    echo "CHECK_CLIENT_CONFIG=PASS env vars and cargo/maven client files present"
    echo "CHECK_DIRECT_EGRESS=PASS blocked (URLError)"
    echo "CHECK_HTTP_403=PASS 6/6 negative requests returned HTTP 403"
    if grep -q 'NO_LIVE="1"' ./check-mirror.sh; then
        echo "CHECK_LIVE_REPOMD=SKIP skipped (--no-live)"
        echo "CHECK_LIVE_NPM=SKIP skipped (--no-live)"
        echo "CHECK_LIVE_GO=SKIP skipped (--no-live)"
    else
        echo "CHECK_LIVE_REPOMD=PASS rocky9-baseos=4438B, al2023-core=3691B"
        echo "CHECK_LIVE_NPM=PASS npm install ms (ms(2h)=7200000)"
        if [[ "${STUB_GO_PRESENT:-0}" == 1 ]]; then
            echo "CHECK_LIVE_GO=PASS go get golang.org/x/text@v0.21.0 (GOSUMDB=sum.golang.org)"
        else
            echo "CHECK_LIVE_GO=SKIP go unavailable in session PATH"
        fi
    fi
    exit 0
fi
if [[ "$cmd" == *check-nested.sh* ]]; then
    if [[ "${STUB_NESTED_PRESENT:-0}" == 1 ]]; then
        echo "CHECK_NESTED_ROCKY=PASS systemd DNF gpgcheck=1, --network=none isolated, nested podman build ok (fake)"
        echo "CHECK_NESTED_AL2023=PASS split CDN DNF gpgcheck=1 install ok (fake)"
    else
        echo "CHECK_NESTED_ROCKY=ABSENT no Rocky Linux 9 image in session engine"
        echo "CHECK_NESTED_AL2023=ABSENT no Amazon Linux 2023 image in session engine"
    fi
    exit 0
fi
if [[ "$cmd" == *check-offline.sh* ]]; then
    echo "CHECK_OFFLINE_NO_MIRROR=PASS 127.0.0.1:18081 unreachable in offline mode"
    echo "CHECK_OFFLINE_TOOLCHAINS=PASS /toolchains mounted ro"
    exit 0
fi
if [[ "$cmd" == *check-provider.sh* ]]; then
    echo "CHECK_PROVIDER_MIRROR=PASS provider mode exposes /mirror/ and enforces 403/isolation"
    exit 0
fi
echo "unexpected stub invocation: $*" >&2
exit 1
'''


class MirrorValidateShellTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='mirror-validate-', dir=os.environ.get('SANDBOX_TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.home = self.base / 'home'
        self.home.mkdir(mode=0o700)
        self.logs = self.base / 'logs'
        self.stub_log = self.base / 'stub.log'

    def make_checkout(self, *, name='shell-container', prefix='SHELL_CONTAINER',
                      native_cmd='bash', auth=None, include_revisions=True):
        checkout = self.base / name
        (checkout / 'agent').mkdir(parents=True)
        (checkout / 'network').mkdir()
        (checkout / 'setup/mirror-catalog').mkdir(parents=True)
        profile = {
            'name': name,
            'display_name': 'Fixture',
            'env_prefix': prefix,
            'native': {'command': native_cmd},
            'auth': auth or {},
        }
        (checkout / 'agent/profile.json').write_text(json.dumps(profile), encoding='utf-8')
        copy_line = 'COPY network/relay.py network/mux.py network/revisions.py /opt/sandbox-egress/\n' \
            if include_revisions else 'COPY network/relay.py network/mux.py /opt/sandbox-egress/\n'
        (checkout / 'Containerfile').write_text('FROM scratch\n' + copy_line, encoding='utf-8')
        ignore = '**\n!network/relay.py\n!network/mux.py\n' + ('!network/revisions.py\n' if include_revisions else '')
        (checkout / '.containerignore').write_text(ignore, encoding='utf-8')
        (checkout / 'network/Containerfile').write_text(
            'FROM scratch\nCOPY mirror.py mirror_policy.py /opt/\n', encoding='utf-8')
        (checkout / 'network/.containerignore').write_text(
            '**\n!mirror.py\n!mirror_policy.py\n', encoding='utf-8')
        (checkout / 'setup/mirror-catalog/rocky9.json').write_text(
            json.dumps({'upstreams': [{'id': 'baseos', 'base_url': 'https://dl.rockylinux.org/pub/rocky/9/BaseOS/x86_64/os/'}]}),
            encoding='utf-8')
        (checkout / 'setup/mirror-catalog/al2023.json').write_text(
            json.dumps({'upstreams': [{'id': 'core', 'base_url': 'https://cdn.amazonlinux.com/al2023/core/guids/0123/x86_64/'}]}),
            encoding='utf-8')
        return checkout

    def make_stub(self, name='shell-container'):
        stub = self.base / (name + '-cmd')
        stub.write_text(WRAPPER_STUB, encoding='utf-8')
        stub.chmod(0o755)
        return stub

    def make_setup_json(self, mode):
        path = self.base / 'setup.json'
        path.write_text(json.dumps({'network': mode}), encoding='utf-8')
        return path

    def run_tool(self, checkout, stub, setup_json, prefix, extra_args=(), nested_present=False, go_present=False):
        env = dict(os.environ)
        env.update({
            'HOME': str(self.home),
            'SANDBOX_MIRROR_VALIDATE_NO_ENTER': '1',
            'SANDBOX_MIRROR_VALIDATE_TMPDIR': str(self.base),
            'SANDBOX_MIRROR_VALIDATE_SETUP_JSON': str(setup_json),
            'STUB_LOG': str(self.stub_log),
            'STUB_PREFIX': prefix,
            'STUB_NESTED_PRESENT': '1' if nested_present else '0',
            'STUB_GO_PRESENT': '1' if go_present else '0',
        })
        return subprocess.run(
            ['bash', str(SH_TOOL), '--no-enter', '--command', str(stub), '--log-dir', str(self.logs),
             *extra_args, str(checkout)],
            env=env, capture_output=True, text=True, timeout=60,
        )

    def test_reference_shell_passes_with_isolated_library_and_adaptive_nested_skip(self):
        checkout = self.make_checkout()
        stub = self.make_stub()
        setup_json = self.make_setup_json('mirror')
        real_library = self.home / '.local/share/sandbox-mirrors'
        real_toolchains = self.home / '.local/share/sandbox-toolchains'
        real_toolchains.mkdir(parents=True, mode=0o700)
        result = self.run_tool(checkout, stub, setup_json, 'SHELL_CONTAINER')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(real_library.exists(), 'real operator mirror library must stay untouched')
        self.assertIn('RESULT PASS Build context preflight:', result.stdout)
        self.assertIn('RESULT PASS Mirror CLI: verify catalog profiles:', result.stdout)
        self.assertIn('RESULT PASS Mirror session: clean-cache npm install ms:', result.stdout)
        self.assertIn('RESULT SKIP Mirror session: live go get with sumdb: go unavailable in session PATH', result.stdout)
        self.assertIn('RESULT SKIP Nested Rocky 9: systemd + DNF + build:', result.stdout)
        self.assertIn('RESULT PASS Offline session: no mirror listener:', result.stdout)
        self.assertNotIn('Provider coexistence:', result.stdout)
        calls = self.stub_log.read_text(encoding='utf-8')
        self.assertNotIn('--container-shell', calls)
        self.assertTrue((self.logs / 'summary.txt').is_file())
        for line in calls.splitlines():
            self.assertIn(f'xdg={self.base}/sbx-mirror-validate-', line)
            self.assertIn(f'tc={real_toolchains}', line)

    def test_agent_wrapper_uses_container_shell_and_checks_provider_coexistence(self):
        checkout = self.make_checkout(
            name='agent-container', prefix='AGENT_CONTAINER', native_cmd='agent-cli',
            auth={'api': {'credential_env': 'AGENT_KEY'}},
        )
        stub = self.make_stub('agent-container')
        setup_json = self.make_setup_json('provider')
        result = self.run_tool(checkout, stub, setup_json, 'AGENT_CONTAINER', nested_present=True, go_present=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('RESULT PASS Mirror session: live go get with sumdb: go get golang.org/x/text@v0.21.0 (GOSUMDB=sum.golang.org)', result.stdout)
        self.assertIn('RESULT PASS Nested Rocky 9: systemd + DNF + build:', result.stdout)
        self.assertIn('RESULT PASS Nested AL2023: split CDN + DNF:', result.stdout)
        self.assertIn('RESULT PASS Provider coexistence: /mirror/ endpoint:', result.stdout)
        calls = self.stub_log.read_text(encoding='utf-8')
        self.assertIn('mode=mirror ', calls)
        self.assertIn('mode=offline ', calls)
        self.assertIn('mode=provider ', calls)
        session_lines = [line for line in calls.splitlines() if ' -c ' in line]
        self.assertTrue(session_lines)
        for line in session_lines:
            self.assertIn('--container-shell -c ', line)

    def test_build_context_failure_and_require_nested_failure_continue_remaining_checks(self):
        checkout = self.make_checkout(include_revisions=False)
        stub = self.make_stub()
        setup_json = self.make_setup_json('mirror')
        result = self.run_tool(checkout, stub, setup_json, 'SHELL_CONTAINER', extra_args=('--require-nested',))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('RESULT FAIL Build context preflight:', result.stdout)
        self.assertIn('network/revisions.py', result.stdout)
        self.assertIn('RESULT FAIL Nested Rocky 9: systemd + DNF + build:', result.stdout)
        self.assertIn('RESULT FAIL Nested AL2023: split CDN + DNF:', result.stdout)
        # Remaining checks still executed despite earlier failures.
        self.assertIn('RESULT PASS Mirror CLI: add rocky9:', result.stdout)
        self.assertIn('RESULT PASS Offline session: no mirror listener:', result.stdout)

    def test_no_live_skips_network_fetches_and_runs_local_checks(self):
        checkout = self.make_checkout()
        stub = self.make_stub()
        setup_json = self.make_setup_json('mirror')
        result = self.run_tool(checkout, stub, setup_json, 'SHELL_CONTAINER', extra_args=('--no-live',))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('RESULT SKIP Mirror CLI: verify catalog profiles: skipped (--no-live)', result.stdout)
        self.assertIn('RESULT SKIP Mirror CLI: verify custom 5-ecosystem profile: skipped (--no-live)', result.stdout)
        self.assertIn('RESULT SKIP Mirror session: live repomd.xml (Rocky 9 + AL2023): skipped (--no-live)', result.stdout)
        self.assertIn('RESULT SKIP Mirror session: live go get with sumdb: skipped (--no-live)', result.stdout)
        self.assertIn('RESULT SKIP Nested Rocky 9: systemd + DNF + build: skipped (--no-live)', result.stdout)
        self.assertIn('RESULT PASS Mirror session: negative HTTP 403 controls:', result.stdout)
        self.assertIn('RESULT PASS Offline session: no mirror listener:', result.stdout)

    def test_offline_saved_mode_skips_mirror_session_and_runs_cli_and_offline(self):
        checkout = self.make_checkout()
        stub = self.make_stub()
        setup_json = self.make_setup_json('offline')
        result = self.run_tool(checkout, stub, setup_json, 'SHELL_CONTAINER')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('RESULT SKIP Mirror session and nested checks: saved mode is offline', result.stdout)
        self.assertIn('RESULT PASS Mirror CLI: add rocky9:', result.stdout)
        self.assertIn('RESULT PASS Offline qualification:', result.stdout)

    def test_real_sandbox_container_checkout_passes_build_context_preflight(self):
        stub = self.make_stub('sandbox-container')
        setup_json = self.make_setup_json('mirror')
        result = self.run_tool(ROOT, stub, setup_json, 'SANDBOX_CONTAINER', extra_args=('--no-live',))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('RESULT PASS Build context preflight:', result.stdout)


class MirrorValidatePowerShellStaticTests(unittest.TestCase):
    def test_powershell_validator_is_ascii_lf_and_follows_windows_conventions(self):
        raw = PS_TOOL.read_bytes()
        self.assertNotIn(b'\r', raw, 'tools/mirror-validate.ps1 must use LF line endings')
        text = raw.decode('ascii')
        self.assertIn('Set-StrictMode -Version 3', text)
        for token in ('[switch]$RequireNested', '[switch]$NoLive', 'agent', 'profile.json',
                      "Properties['auth']", '--container-shell', 'network/revisions.py',
                      'validate-mirror-langs', '"https://pypi.org/"', '"probe_path": "ms"',
                      '"sumdb": {"base_url": "https://sum.golang.org/"}', 'CHECK_LIVE_GO',
                      'UTF8Encoding($false)', 'RESULT '):
            self.assertIn(token, text)
        self.assertNotIn('.authentication', text)
        self.assertNotIn('https://pypi.org/simple/', text)
        self.assertNotIn('Write-Host', text)
        sh_text = SH_TOOL.read_text(encoding='utf-8')
        self.assertIn('"https://pypi.org/"', sh_text)
        self.assertIn('"probe_path": "ms"', sh_text)
        self.assertIn('"sumdb": {"base_url": "https://sum.golang.org/"}', sh_text)
        self.assertIn('CHECK_LIVE_GO', sh_text)
        self.assertNotIn('https://pypi.org/simple/', sh_text)


if __name__ == '__main__':
    unittest.main()
