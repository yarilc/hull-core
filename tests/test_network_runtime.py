"""Opt-in network acceptance with synthetic state.

Offline and mirror sessions run through this checkout's wrapper. The reference
profile has no provider mode, so provider sessions run through the fixture
agent's own launcher (fixture-agent.sh) from a protected fixture installation,
after a real provider qualification gate of that installation. Their image
derives from this checkout's runtime image and adds a synthetic fixture agent
program, because the gate runs the profile's agent command. These cases cover
the provider lifecycle every wrapper shares (cover-provider-lifecycle-in-reference).
"""
import json
import os
from pathlib import Path
import platform
import re
import secrets
import shutil
import select
import signal
import subprocess
import sys
import tempfile
import unittest
import uuid
import time
import hashlib


sys.path.insert(0, str(Path(__file__).resolve().parent))
from sandbox_profile import (AGENT_FIXTURE, PROFILE as FIXTURE, REAL_PROFILE, REAL_ROOT as ROOT,  # noqa: E402
                             env as fixture_env, fixture_root, real_env)
from revisions import TLS_ENFORCEMENT  # noqa: E402
from guard_terminal_probe import terminal_skip_reason  # noqa: E402
sys.path.insert(0, str(ROOT / 'setup'))
import engine  # noqa: E402
import qualification_records as records  # noqa: E402
IMAGE = os.environ.get(real_env('IMAGE'), REAL_PROFILE.image('agent', 'latest'))
EGRESS_LABEL = FIXTURE.label('egress')
SESSION_LABEL = FIXTURE.label('session')
# The guard pair each installation takes from the class's guard build.
GUARD_FILES = tuple('network/bin/' + name for name in (records.GUARD, records.GUARD + '.sha256'))
DEFAULT_ENGINE_SAMPLES = {
    'x86_64': 'docker.io/library/alpine@sha256:4982316723c1242097cdb63f1362899011d8f95168da8a619a774453b7d9e1c1',
    'aarch64': 'docker.io/library/alpine@sha256:b5ac4df5e99669dffdfe70f57cf3002dc86c84de66424814811c8c035428ed4a',
    'arm64': 'docker.io/library/alpine@sha256:b5ac4df5e99669dffdfe70f57cf3002dc86c84de66424814811c8c035428ed4a',
}
# The fixture agent program of the provider session image: its version for the
# gate, and otherwise Bash with the fixture agent part's own options dropped.
FIXTURE_PROGRAM = """#!/bin/sh
case "${1:-}" in
    --version) echo 'fixture 1.0.0 (synthetic test agent)'; exit 0 ;;
esac
while [ "$#" -gt 0 ]; do
    case "$1" in
        --fixture-mode) shift; [ "$#" -gt 0 ] && shift ;;
        --fixture-bypass) shift ;;
        *) break ;;
    esac
done
exec /bin/bash "$@"
"""


def installation_files():
    """Relative path -> source of this checkout's test installation (design D6).

    Every path of the qualified shared code except the guard pair, so a file that
    joins the gate's identity is never missing; the wrapper with its recipe and
    agent part; setup/common.py, which the toolchain and mirror modules import;
    the engine's build inputs from their one list; the whole network/ package.
    """
    names = [path for path in records.SHARED_CODE if path not in GUARD_FILES]
    names += [REAL_PROFILE.wrapper, 'agent/launcher.sh', 'setup/common.py', 'Containerfile', '.containerignore',
              *engine.INPUTS, *REAL_PROFILE.install_files]
    names += ['network/' + source.name for source in (ROOT / 'network').glob('*.py')]
    return {name: ROOT / name for name in dict.fromkeys(names)}


def install(root, files):
    """Copy ``files`` below ``root`` with private directories."""
    for relative, source in files.items():
        for parent in reversed(Path(relative).parents[:-1]):
            (root / parent).mkdir(mode=0o700, exist_ok=True)
        shutil.copyfile(source, root / relative)


class NetworkRuntimeInstallation(unittest.TestCase):
    """The test installations hold every qualified file; no real engine needed."""

    def missing(self, root):
        return [path for path in records.SHARED_CODE if path not in GUARD_FILES and not (root / path).is_file()]

    def test_checkout_installation_holds_every_qualified_file(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('HULL_TEST_TMPDIR')) as directory:
            install(Path(directory), installation_files())
            self.assertEqual(self.missing(Path(directory)), [])
        self.assertIn('launcher/macos/guest.py', records.SHARED_CODE)

    def test_fixture_installation_holds_every_qualified_file(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('HULL_TEST_TMPDIR')) as directory:
            root = fixture_root(AGENT_FIXTURE, parent=directory)
            self.assertEqual(self.missing(root), [])


@unittest.skipUnless(os.environ.get('HULL_RUNTIME_TESTS') == '1', 'requires real rootless engine')
class NetworkRuntime(unittest.TestCase):
    _shared_fixtures = False
    _provider_cache = None
    _provider_install = None
    _fixture_image = None

    @classmethod
    def setUpClass(cls):
        cls._shared_fixtures = True
        cls._provider_cache = None
        cls._provider_install = None
        cls._fixture_image = None
        cls.guard_output = tempfile.TemporaryDirectory(prefix='network-guard-', dir=os.environ.get('HULL_TEST_STATE_ROOT'))
        cls.addClassCleanup(cls.guard_output.cleanup)
        result = subprocess.run(['bash', str(ROOT / 'network/build-guard.sh'), cls.guard_output.name],
            env=os.environ | {real_env('MAINTENANCE'): '1'}, capture_output=True, text=True, timeout=60)
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)

    def remove_toolchain_on_cleanup(self, name, values):
        """Store layers belong to the engine's subordinate IDs: only the toolchain command removes them."""
        self.addCleanup(subprocess.run, [sys.executable, '-I', str(self.install / 'setup/toolchains.py'), 'remove', name],
                        cwd=self.project, env=self.env | values, capture_output=True, timeout=300)

    def engine_profile(self):
        """The engine seccomp profile derived once from the engine host's default, or None without an engine image."""
        cached = Path(self.guard_output.name) / 'engine-seccomp.json'
        if cached.exists():
            return cached
        engine_image = os.environ.get(real_env('ENGINE_IMAGE'), REAL_PROFILE.image('engine', 'latest'))
        if subprocess.run(['podman', 'image', 'exists', engine_image], capture_output=True).returncode:
            return None
        default = subprocess.run(['podman', 'info', '--format', '{{.Host.Security.SECCOMPProfilePath}}'],
                                 capture_output=True, text=True, check=True).stdout.strip()
        content = subprocess.run(['podman', 'run', '--rm', '--network=none', '--volume', default + ':/default.json:ro',
                                  '--entrypoint', 'cat', IMAGE, '/default.json'], capture_output=True, check=True).stdout
        source = Path(self.guard_output.name) / 'default-seccomp.json'
        source.write_bytes(content)
        sys.path.insert(0, str(ROOT / 'setup'))
        import engine as engine_module
        engine_module.write_seccomp(source, cached)
        return cached

    def podman(self, *args):
        result = subprocess.run(['podman', *args], capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout.strip()

    def setUp(self):
        self.base = Path(tempfile.mkdtemp(prefix='network-runtime-', dir=os.environ.get('HULL_TEST_STATE_ROOT')))
        self.addCleanup(shutil.rmtree, self.base)
        self.install = Path(self.guard_output.name) / 'installed' if self._shared_fixtures else self.base / 'installed'
        self.install.mkdir(mode=0o700, exist_ok=True)
        install(self.install, installation_files())
        self.wrapper = self.install / REAL_PROFILE.wrapper
        self.wrapper.chmod(0o700)
        binary_dir = self.install / 'network/bin'
        binary_dir.mkdir(mode=0o700, exist_ok=True)
        for name in ('hull-egress-guard', 'hull-egress-guard.sha256'):
            (binary_dir / name).unlink(missing_ok=True)
            shutil.copyfile(Path(self.guard_output.name) / name, binary_dir / name)
        (binary_dir / 'hull-egress-guard').chmod(0o500)
        # With the engine image prepared, the installation gets the engine's seccomp
        # profile as setup would write it (qualification then covers the engine).
        engine_profile = self.engine_profile()
        if engine_profile:
            shutil.copyfile(engine_profile, self.install / 'launcher/engine/seccomp.json')
        # A workspace name of its own: runs on one engine never share a name prefix.
        self.project = self.base / f'project-{secrets.token_hex(3)}'
        self.project.mkdir()
        self.runtime = self.base / 'runtime'
        self.runtime.mkdir(mode=0o700)
        (self.base / 'home').mkdir(mode=0o700)
        # Sessions start without their container engine unless a case needs it
        # (always-start-session-engine, design D8).
        self.env = {'PATH': os.environ['PATH'], 'HOME': str(self.base / 'home'),
                    'CONTAINER_HOST': os.environ['CONTAINER_HOST'],
                    real_env('NETWORK'): 'offline',
                    real_env('STATE_DIR'): str(self.base / 'state'),
                    real_env('IMAGE'): IMAGE,
                    real_env('ENGINE'): '0'}
        self._qualified = set()
        self.provider_install = type(self)._provider_install if self._shared_fixtures else None

    @staticmethod
    def provider(environment):
        return environment.get(fixture_env('NETWORK')) == 'provider'

    def provider_values(self, environment):
        """The fixture launcher's environment for a provider case (design D3).

        A variable of this checkout's wrapper becomes the fixture's, so a case that
        loops over modes keeps one environment; other keys pass unchanged.
        """
        values = {'PATH': self.env['PATH'], 'HOME': self.env['HOME'], 'CONTAINER_HOST': self.env['CONTAINER_HOST'],
                  fixture_env('IMAGE'): self.fixture_image(), fixture_env('STATE_DIR'): str(self.base / 'fixture-state'),
                  fixture_env('NETWORK_RUNTIME_DIR'): str(self.runtime),
                  fixture_env('ENGINE'): self.env[real_env('ENGINE')]}
        real = REAL_PROFILE.env_prefix + '_'
        for key, value in environment.items():
            values[fixture_env(key[len(real):]) if key.startswith(real) else key] = value
        return values

    def ensure_qualification(self, environment):
        # Prepare real reports on the same protected installation. Never copy or
        # fabricate receipts; both state modes are covered by each actual gate.
        if self.provider(environment):
            values, root, profile = self.provider_values(environment), self.provider_installation(), FIXTURE
        else:
            values, root, profile = self.env | environment, self.install, REAL_PROFILE
        prefix = profile.env_prefix + '_'
        local = {prefix + 'STATE_DIR', prefix + 'NETWORK_RUNTIME_DIR'}
        inputs = {key: value for key, value in values.items() if key.startswith(prefix) and key not in local}
        for key in (prefix + 'NETWORK_POLICY', prefix + 'CA_BUNDLE'):
            path = values.get(key)
            if path and Path(path).is_file():
                inputs[key + '_sha256'] = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        token = json.dumps([str(root), inputs], sort_keys=True)
        if token in self._qualified:
            return
        # The gate runs without the case's podman shims and their controls.
        clean = {key: value for key, value in values.items() if not key.startswith('NETWORK_')}
        clean['PATH'] = self.env['PATH']
        check = subprocess.run(['python3', '-I', str(root / 'network/qualify.py'), 'check'],
            cwd=self.project, env=clean, capture_output=True, text=True, timeout=360)
        if check.returncode:
            started = time.monotonic()
            result = subprocess.run([str(root / profile.wrapper), '--hull-qualify'], cwd=self.project,
                env=clean, capture_output=True, text=True, timeout=600)
            self.assert_success(result)
            print(f'qualification gate: {profile.name} {time.monotonic() - started:.1f} s', flush=True)
        self._qualified.add(token)

    def session_command(self, environment):
        """This checkout's wrapper for offline and mirror cases; the fixture launcher for provider cases."""
        if self.provider(environment):
            launcher = self.provider_installation() / FIXTURE.wrapper
            return [str(launcher), '--hull-shell'], self.provider_values(environment)
        return [str(self.wrapper), '--hull-shell'], self.env | environment

    def shell(self, script, qualify=True, **environment):
        command, values = self.session_command(environment)
        if qualify:
            self.ensure_qualification(environment)
        return subprocess.run(command, cwd=self.project, env=values, input='set -Eeuo pipefail\n' + script,
                              text=True, capture_output=True, timeout=45)

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def sessions(self):
        """Session directories left in the runtime directory; retained traffic logs stay in netlog/."""
        return (path for path in self.runtime.iterdir() if path.name != 'netlog')

    def owned_proxies(self):
        # Other operators/tests can legitimately have the same role label.
        # Attribute resources to this disposable runtime, never to the role alone.
        owned = []
        for ident in self.podman('ps', '--all', '--no-trunc', '--filter',
                                 'label=' + EGRESS_LABEL, '--format', '{{.ID}}').splitlines():
            result = subprocess.run(['podman', 'inspect', '--format', '{{json .Mounts}}', ident],
                                    capture_output=True, text=True, timeout=10)
            if result.returncode and ('no such' in result.stderr or 'not known' in result.stderr):
                continue  # A concurrent foreign session may have exited.
            self.assertEqual(result.returncode, 0, result.stderr)
            if any(Path(mount['Source']).is_relative_to(self.runtime)
                   for mount in json.loads(result.stdout) if mount.get('Source')):
                owned.append(ident)
        return owned

    def test_leftover_delegation_opt_in_and_other_values(self):
        # Host Podman delegation was removed: the exact old opt-in stops every
        # restricted launch, and other values or the old socket override change nothing.
        for state in ('', self.env[real_env('STATE_DIR')]):
            for arguments in ((), ('--hull-shell',), ('-c', 'true')):
                result = subprocess.run([str(self.wrapper), *arguments], cwd=self.project,
                    env=self.env | {real_env('STATE_DIR'): state, real_env('PODMAN'): '1', 'HULL_AMBER_YOLO': '1'},
                    input='', capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, 1)
                self.assertIn(real_env('PODMAN') + '=1: host Podman delegation was removed', result.stderr)
        for state in ('', self.env[real_env('STATE_DIR')]):
            result = self.shell('test ! -S /run/podman/podman.sock; test -z "${CONTAINER_HOST+x}"\n',
                **{real_env('STATE_DIR'): state, real_env('PODMAN'): 'true',
                   real_env('PODMAN') + '_SOCKET': '/absent/disabled.sock'})
            self.assert_success(result)

    def test_offline_session_engine_has_no_external_path(self):
        # session-container-engine: Engine shares the session network boundary / Offline nested container.
        engine_image = os.environ.get('HULL_CORE_ENGINE_IMAGE', 'localhost/hull-core-engine:latest')
        sample = os.environ.get('HULL_TEST_ENGINE_SAMPLE',
                                DEFAULT_ENGINE_SAMPLES.get(platform.machine(), DEFAULT_ENGINE_SAMPLES['x86_64']))
        for image in (engine_image, sample):
            if subprocess.run(['podman', 'image', 'exists', image], capture_output=True).returncode:
                self.skipTest('prepare ' + image + ' in the engine first')
        sample_id = self.podman('image', 'inspect', '--format', '{{.Id}}', sample).removeprefix('sha256:')
        # Bind sources must exist at the same path for the engine service. The case
        # opts in to the default engine.
        values = {'TMPDIR': str(self.base), real_env('ENGINE_IMAGE'): engine_image, real_env('ENGINE'): ''}
        recipe = self.base / 'sample.json'
        recipe.write_text(json.dumps({'schema': 2, 'name': 'sample', 'version': '1', 'default': False,
                                      'images': [{'local': 'sha256:' + sample_id, 'name': 'localhost/hull-test-sample:1'}],
                                      'check': ['podman', 'run', '--rm', '--network=none', 'localhost/hull-test-sample:1',
                                                'true']}))
        added = subprocess.run([sys.executable, '-I', str(self.install / 'setup/toolchains.py'), 'add', str(recipe)],
                               cwd=self.project, env=self.env | values, capture_output=True, text=True, timeout=300)
        self.assertEqual(added.returncode, 0, added.stdout + added.stderr)
        self.remove_toolchain_on_cleanup('sample', values)
        result = self.shell(r"""
test "$(podman info --format '{{.Host.Security.Rootless}}')" = true
# The namespace has only loopback; /sys/class/net may be the host's (design D1).
test "$(tail -n +3 /proc/net/dev | cut -d: -f1 | tr -d ' ' | sort | tr '\n' ' ')" = 'lo '
podman network create engine-test-net >/dev/null
for network in host none default engine-test-net; do
  flags=(--network="$network"); [ "$network" != default ] || flags=()
  out=$(podman run --rm "${flags[@]}" localhost/hull-test-sample:1 sh -c \
    'wget -q -T 3 -O /dev/null http://1.1.1.1/ && echo REACHED; nslookup -timeout=2 example.com >/dev/null 2>&1 && echo RESOLVED; echo RAN' 2>&1)
  case $out in *REACHED*|*RESOLVED*) echo "EXTERNAL_PATH $network: $out"; exit 1 ;; esac
  case $out in *RAN*) ;; *) echo "NOT_RUN $network: $out"; exit 1 ;; esac
done
! podman pull --quiet docker.io/library/busybox:latest >/dev/null 2>&1
echo OFFLINE_ENGINE_OK
""", **values)
        self.assert_success(result)
        self.assertIn('OFFLINE_ENGINE_OK', result.stdout)
        self.assertIn('mode=offline', result.stderr)

    def test_image_recipe_check_runs_without_network(self):
        # toolchain-library: Verified against the runtime image / Image check without network.
        engine_image = os.environ.get('HULL_CORE_ENGINE_IMAGE', 'localhost/hull-core-engine:latest')
        sample = os.environ.get('HULL_TEST_ENGINE_SAMPLE',
                                DEFAULT_ENGINE_SAMPLES.get(platform.machine(), DEFAULT_ENGINE_SAMPLES['x86_64']))
        for image in (engine_image, sample):
            if subprocess.run(['podman', 'image', 'exists', image], capture_output=True).returncode:
                self.skipTest('prepare ' + image + ' in the engine first')
        sample_id = self.podman('image', 'inspect', '--format', '{{.Id}}', sample).removeprefix('sha256:')
        values = {real_env('ENGINE_IMAGE'): engine_image}
        for name, check, accepted in (
                ('offline-ok', ['true'], True),
                ('needs-network', ['wget', '-q', '-T', '3', '-O', '/dev/null', 'http://1.1.1.1/'], False)):
            with self.subTest(name=name):
                reference = 'localhost/hull-test-' + name + ':1'
                recipe = self.base / (name + '.json')
                recipe.write_text(json.dumps({'schema': 2, 'name': name, 'version': '1', 'default': False,
                                              'images': [{'local': 'sha256:' + sample_id, 'name': reference}],
                                              'check': ['podman', 'run', '--rm', reference, *check]}))
                added = subprocess.run([sys.executable, '-I', str(self.install / 'setup/toolchains.py'), 'add',
                                        str(recipe)], cwd=self.project, env=self.env | values, capture_output=True,
                                       text=True, timeout=300)
                self.assertEqual(added.returncode == 0, accepted, added.stdout + added.stderr)
                if accepted:
                    self.remove_toolchain_on_cleanup(name, values)
                library = Path(self.env['HOME']) / '.local/share/hull-toolchains'
                self.assertEqual((library / name / 'toolchain.json').exists(), accepted)
                if not accepted:
                    self.assertIn('toolchain check failed', added.stderr)

    def test_offline_defaults_and_leftover_delegation_refusal(self):
        result = self.shell("python3 - <<'PY'\nimport os,socket\nassert sorted(l.split(':',1)[0].strip() for l in open('/proc/net/dev').read().splitlines()[2:]) == ['lo']\nassert 'HTTP_PROXY' not in os.environ\ntry: socket.create_connection(('1.1.1.1',443),1)\nexcept OSError: pass\nelse: raise AssertionError('direct route')\nPY\n")
        self.assert_success(result)
        self.assertIn('mode=offline', result.stderr)
        self.assertFalse(list(self.sessions()))
        result = self.shell('true\n', qualify=False, **{real_env('PODMAN'): '1'})
        self.assertEqual(result.returncode, 1)
        self.assertIn(real_env('PODMAN') + '=1: host Podman delegation was removed', result.stderr)

    def test_restricted_hardening_identity_and_proxy_readiness(self):
        _, provider = self.provider_fixture()
        check = """from pathlib import Path
import os,socket
status=dict(line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines())
for key in ('CapInh','CapPrm','CapEff','CapBnd','CapAmb'): assert int(status[key],16)==0, key
assert int(status['NoNewPrivs'])==1
assert int(status['Seccomp'])==2
assert os.getuid()==int(os.environ['EXPECTED_UID'])
Path('owned-hardening-file').write_text('ok')
assert Path('owned-hardening-file').stat().st_uid==os.getuid()
left,right=socket.socketpair(); left.sendall(b'ok'); assert right.recv(2)==b'ok'
left.close(); right.close()
"""
        cases = [('offline', state) for state in ('', self.env[real_env('STATE_DIR')])] + [('provider', '')]
        for mode, state in cases:
                with self.subTest(mode=mode, isolated=bool(state)):
                    environment = (provider if mode == 'provider' else {}) | {real_env('STATE_DIR'): state}
                    script = ('EXPECTED_UID=' + str(os.getuid()) + " python3 - <<'PY'\n" + check
                              + "PY\nprintf 'network-ready\\n'; read -r marker; exit 0")
                    proc = self.start_session(script, environment)
                    self.assertEqual((self.project / 'owned-hardening-file').stat().st_uid, os.getuid())
                    if mode == 'provider':
                        session = next(self.sessions())
                        self.assertTrue((session / 'transport/proxy.sock').is_socket())
                        self.assertIn('tls=' + TLS_ENFORCEMENT, (session / 'transport/ready').read_text())
                        proxy_id = self.podman('ps', '--no-trunc', '--filter',
                            f'label={EGRESS_LABEL}={session.name}', '--format', '{{.ID}}')
                        self.assertEqual(len(proxy_id), 64)
                        status = self.podman('exec', proxy_id, 'cat', '/proc/1/status')
                        fields = dict(line.split(':', 1) for line in status.splitlines())
                        for key in ('CapInh', 'CapPrm', 'CapEff', 'CapBnd', 'CapAmb'):
                            self.assertEqual(int(fields[key], 16), 0, key)
                        self.assertEqual(int(fields['NoNewPrivs']), 1)
                        self.assertEqual(int(fields['Seccomp']), 2)
                    stdout, stderr = proc.communicate('done\n', timeout=25)
                    self.assertEqual(proc.returncode, 0, stdout + stderr)
                    self.assertFalse(list(self.sessions()))

    def fixture_image(self):
        """The provider session image: this checkout's runtime image plus the fixture agent program (design D2)."""
        if self._shared_fixtures and type(self)._fixture_image:
            return type(self)._fixture_image
        context = Path(tempfile.mkdtemp(prefix='fixture-image-', dir=self.base))
        (context / 'fixture').write_text(FIXTURE_PROGRAM)
        image_id = self.podman('image', 'inspect', '--format', '{{.Id}}', IMAGE)
        (context / 'Containerfile').write_text(f'FROM {image_id}\nCOPY --chmod=0755 fixture /usr/local/bin/fixture\n')
        tag = FIXTURE.image('agent', 'test-' + uuid.uuid4().hex)
        cleanup = type(self).addClassCleanup if self._shared_fixtures else self.addCleanup
        cleanup(subprocess.run, ['podman', 'rmi', '--force', tag], capture_output=True, timeout=60)
        self.podman('build', '--pull=never', '--tag', tag, str(context))
        if self._shared_fixtures:
            type(self)._fixture_image = tag
        return tag

    def provider_installation(self):
        """A protected fixture-profile installation with the built guard, once per class (design D4)."""
        if self.provider_install is None:
            parent = self.guard_output.name if self._shared_fixtures else str(self.base)
            install = fixture_root(AGENT_FIXTURE, parent=parent)
            binary_dir = install / 'network/bin'
            binary_dir.mkdir(mode=0o700, exist_ok=True)
            for name in ('hull-egress-guard', 'hull-egress-guard.sha256'):
                shutil.copyfile(Path(self.guard_output.name) / name, binary_dir / name)
            # Copies from a permission-emulating checkout may carry group/other
            # write bits; a protected installation must not.
            for path in (install, *install.rglob('*')):
                path.chmod(path.stat().st_mode & 0o755)
            (binary_dir / 'hull-egress-guard').chmod(0o500)
            self.provider_install = install
            if self._shared_fixtures:
                type(self)._provider_install = install
        return self.provider_install

    def provider_fixture(self):
        install = self.provider_installation()
        hosts = sorted({host for item in FIXTURE.auth.values() for host in item['hosts']} | {'other.provider.test'})
        if self._shared_fixtures and type(self)._provider_cache:
            context, fixture_id, value = type(self)._provider_cache
        else:
            context = (Path(self.guard_output.name) if self._shared_fixtures else self.base) / 'fixture'
            context.mkdir(mode=0o700)
            # Build production proxy from the checked-out source and pin the result
            # by immutable image ID for this disposable operator policy invocation.
            proxy_tag = 'localhost/hull-egress-test-' + uuid.uuid4().hex
            cleanup = type(self).addClassCleanup if self._shared_fixtures else self.addCleanup
            cleanup(self.podman, 'rmi', '--force', proxy_tag)
            self.podman('build', '--pull=never', '--tag', proxy_tag, '--file',
                        str(ROOT / 'network/Containerfile'), str(ROOT / 'network'))
            proxy_id = self.podman('image', 'inspect', '--format', '{{.Id}}', proxy_tag)
            names = ','.join('DNS:' + host for host in ('localhost.localdomain', 'alternate.test', 'docs.acl.test',
                                                         *hosts))
            self.podman('run', '--rm', '--network=none', '--userns=keep-id',
                        '--user', f'{os.getuid()}:{os.getgid()}', '--volume', f'{context}:/fixture:rw',
                        '--entrypoint', 'openssl', IMAGE, 'req', '-x509', '-newkey', 'rsa:2048',
                        '-nodes', '-days', '1', '-subj', '/CN=localhost.localdomain', '-addext',
                        'subjectAltName=' + names, '-keyout', '/fixture/key.pem', '-out', '/fixture/cert.pem')
            shutil.copyfile(ROOT / 'tests/network_tls_fixture.py', context / 'upstream.py')
            (context / 'Containerfile').write_text(f'FROM {proxy_id}\nCOPY cert.pem key.pem upstream.py /test/\nENTRYPOINT ["python3", "/test/upstream.py"]\n')
            # Synthetic key is world-readable inside only this disposable test image.
            (context / 'key.pem').chmod(0o644)
            fixture_tag = 'localhost/hull-tls-test-' + uuid.uuid4().hex
            cleanup(self.podman, 'rmi', '--force', fixture_tag)
            self.podman('build', '--pull=never', '--tag', fixture_tag, str(context))
            fixture_id = self.podman('image', 'inspect', '--format', '{{.Id}}', fixture_tag)
            value = json.loads((install / 'agent/policies/default.json').read_text())
            value['profiles']['controlled-test'] = {'authentication': 'custom', 'disable_optional_traffic': True,
                'destinations': [{'host': 'localhost.localdomain', 'port': 8443, 'addresses': ['127.0.0.1', '::1']}]}
            for method, item in FIXTURE.auth.items():
                profile = json.loads(json.dumps(value['profiles'][item['policy_profile']]))
                for destination in profile['destinations']:
                    destination['addresses'] = ['127.0.0.1']
                value['profiles']['controlled-' + method] = profile
            print('controlled TLS evidence: proxy=' + proxy_id + ' fixture=' + fixture_id
                  + ' enforcement=' + TLS_ENFORCEMENT, flush=True)
            if self._shared_fixtures:
                type(self)._provider_cache = (context, fixture_id, value)
        policy_file = install / 'test-policy.json'
        policy_file.write_text(json.dumps(value))
        policy_file.chmod(0o600)
        self.policy_file = policy_file
        shutil.copyfile(context / 'cert.pem', self.project / 'cert.pem')
        return context, {fixture_env('NETWORK'): 'provider', fixture_env('NETWORK_POLICY'): str(policy_file),
                         fixture_env('NETWORK_PROFILE'): 'controlled-test', fixture_env('EGRESS_IMAGE'): fixture_id}

    def test_tls_destination_binding_controlled_profiles(self):
        _, environment = self.provider_fixture()
        shutil.copyfile(ROOT / 'tests/tls_binding_fixture.py', self.project / 'binding.py')
        cases = [('controlled-test', 'localhost.localdomain')]
        cases += [('controlled-' + method, ','.join(item['hosts'])) for method, item in sorted(FIXTURE.auth.items())]
        for profile, hosts in cases:
            result = self.shell('python3 binding.py ' + hosts + '\n', **(environment | {
                fixture_env('NETWORK_PROFILE'): profile}))
            self.assert_success(result)
            self.assertIn('tls-destination-binding-ok', result.stdout)
        # A host outside the method inventory is a policy denial, even though the
        # fixture resolver and certificate would still serve it.
        result = self.shell("""python3 - <<'PY'
import socket
for host in ('other.provider.test',):
    connection = socket.create_connection(('127.0.0.1', 18080), 5)
    connection.sendall(('CONNECT ' + host + ':443 HTTP/1.1\\r\\n\\r\\n').encode())
    response = connection.recv(64)
    assert not response.startswith(b'HTTP/1.1 200'), response
    connection.close()
print('removed-account-hosts-denied')
PY
""", **(environment | {fixture_env('NETWORK_PROFILE'): 'controlled-account'}))
        self.assert_success(result)
        self.assertIn('removed-account-hosts-denied', result.stdout)
        self.assertIn('policy-denied', result.stderr)
        self.assertIn('other.provider.test', result.stderr)

    def test_provider_uses_real_proxy_and_cleans_resources(self):
        context, environment = self.provider_fixture()
        # An unrelated container with the same role label must survive cleanup.
        foreign = self.podman('create', '--network=none', '--label',
            EGRESS_LABEL + '=unrelated-fixture', '--volume',
            f'{self.base}:/unrelated:ro', '--entrypoint', '/bin/true', IMAGE)
        self.addCleanup(self.podman, 'rm', '--force', '--ignore', foreign)
        result = self.shell("""test "$HTTP_PROXY" = http://127.0.0.1:18080
test "$http_proxy" = "$HTTP_PROXY"
test "$NO_PROXY" = localhost,127.0.0.1,::1
test -z "${ALL_PROXY+x}"
test -z "${SSL_CERT_FILE+x}${REQUESTS_CA_BUNDLE+x}${CURL_CA_BUNDLE+x}${NODE_EXTRA_CA_CERTS+x}"
test ! -e /config/policy.json
test ! -e /logs/denials.jsonl
test "$(curl --fail --silent --show-error --max-time 10 --cacert cert.pem https://localhost.localdomain:8443/)" = controlled-production-proxy-ok
test "$(curl --fail --silent --show-error --max-time 10 --cacert cert.pem https://localhost.localdomain:8443/stream)" = abc
if curl --silent --show-error --max-time 3 https://localhost.localdomain:8443/; then exit 43; fi
if curl --silent --show-error --max-time 3 https://unapproved.test/; then exit 41; fi
if curl --location --fail --silent --show-error --max-time 3 --cacert cert.pem https://localhost.localdomain:8443/redirect; then exit 44; fi
if curl --fail --silent --show-error --max-time 3 https://localhost.localdomain.evil.test:8443/; then exit 45; fi
if curl --fail --silent --show-error --max-time 3 https://localhost.localdomain:8444/; then exit 46; fi
if curl --noproxy '' --fail --silent --show-error --max-time 3 https://127.0.0.1:8443/; then exit 47; fi
if curl --fail --silent --show-error --max-time 3 http://127.0.0.1:18080/admin; then exit 48; fi
if env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy curl --max-time 3 https://1.1.1.1/; then exit 42; fi
python3 - <<'PY'
import socket,ssl
connection=socket.create_connection(('127.0.0.1',18080),3)
connection.sendall(b'CONNECT localhost.localdomain:8443 HTTP/1.1\\r\\n\\r\\n')
response=b''
while not response.endswith(b'\\r\\n\\r\\n'): response+=connection.recv(1)
assert b'200' in response
context=ssl.create_default_context(cafile='cert.pem')
with context.wrap_socket(connection,server_hostname='localhost.localdomain') as secure:
    secure.sendall(b'GET /websocket HTTP/1.1\\r\\nHost: localhost.localdomain\\r\\nUpgrade: websocket\\r\\nConnection: Upgrade\\r\\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\\r\\nSec-WebSocket-Version: 13\\r\\n\\r\\n')
    response=b''
    while not response.endswith(b'\\r\\n\\r\\n'): response+=secure.recv(1)
    assert b'101' in response
    assert secure.recv(4)==b'\\x81\\x02ok'
PY
""", **environment)
        self.assert_success(result)
        self.assertIn('profile=controlled-test', result.stderr)
        self.assertFalse(list(self.sessions()), 'session transport/configuration leaked')
        self.assertIn('policy-denied', result.stderr)
        self.assertNotIn('fixture-secret-token', result.stderr)
        # The launcher's host CA trust: the bundle below the fixture agent's home.
        ca_result = self.shell(f"""test "$SSL_CERT_FILE" = {FIXTURE.home}/ca/bundle.pem
test "$REQUESTS_CA_BUNDLE" = "$SSL_CERT_FILE"
test "$CURL_CA_BUNDLE" = "$SSL_CERT_FILE"
test "$NODE_EXTRA_CA_CERTS" = "$SSL_CERT_FILE"
test ! -w "$SSL_CERT_FILE"
test "$(curl --fail --silent --show-error --max-time 10 https://localhost.localdomain:8443/)" = controlled-production-proxy-ok
""", **environment, **{fixture_env('TRUST_HOST_CA'): '1', fixture_env('CA_BUNDLE'): str(context / 'cert.pem')})
        self.assert_success(ca_result)
        self.assertFalse(list(self.sessions()))
        self.assertEqual(self.owned_proxies(), [])
        self.podman('container', 'exists', foreign)

    def start_session(self, command, environment):
        arguments, values = self.session_command(environment)
        self.ensure_qualification(environment)
        proc = subprocess.Popen(arguments, cwd=self.project,
                                env=values, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        def finish():
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.communicate(timeout=25)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.communicate()
        self.addCleanup(finish)
        proc.stdin.write(command + '\n')
        proc.stdin.flush()
        ready, _, _ = select.select([proc.stdout], [], [], 20)
        self.assertTrue(ready, 'session readiness timed out')
        self.assertEqual(proc.stdout.readline().strip(), 'network-ready')
        return proc

    def test_toolchain_added_during_offline_session_without_network(self):
        # The library is a read-only directory bind: a toolchain the operator adds
        # on the host appears in a running session, which keeps its restrictions.
        import io
        import tarfile
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode='w:gz') as archive:
            for directory in ('live-1', 'live-1/bin'):
                info = tarfile.TarInfo(directory)
                info.type, info.mode = tarfile.DIRTYPE, 0o755
                archive.addfile(info)
            data = b'#!/bin/sh\necho live-tool\n'
            info = tarfile.TarInfo('live-1/bin/live')
            info.size, info.mode = len(data), 0o755
            archive.addfile(info, io.BytesIO(data))
        source = self.base / 'live.tar.gz'
        source.write_bytes(buffer.getvalue())
        recipe = self.base / 'live.json'
        recipe.write_text(json.dumps({'schema': 1, 'name': 'live', 'version': '1', 'default': True, 'check': ['live'],
                                      'source': {'archive': str(source), 'strip_components': 1,
                                                 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()}}))
        command = """echo network-ready
for attempt in $(seq 1 300); do test -f /toolchains/live/env.sh && break; sleep 0.2; done
. /toolchains/live/env.sh && live
if python3 -c 'import socket; socket.create_connection(("1.1.1.1", 443), timeout=3)' 2>/dev/null; then echo direct-network; fi
exit 0"""
        proc = self.start_session(command, {})
        added = subprocess.run([str(self.wrapper), '--hull-toolchain', 'add', str(recipe)], cwd=self.project,
                               env=self.env, capture_output=True, text=True, timeout=300)
        self.assert_success(added)
        output, errors = proc.communicate(timeout=60)
        self.assertEqual(proc.returncode, 0, output + errors)
        self.assertIn('live-tool', output)
        self.assertNotIn('direct-network', output)

    def engine_budgets(self):
        """Delegated controllers and process mechanism of the engine, by the launcher's rule."""
        sys.path.insert(0, str(ROOT / 'network'))
        import agent_budgets
        sys.path.pop(0)
        delegated = agent_budgets.delegated(self.podman('info', '--format', '{{.Host.CgroupControllers}}'),
                                            self.podman('info', '--format', '{{.Host.CgroupManager}}'))
        return delegated, agent_budgets.process_mechanism(delegated, self.podman('info', '--format', '{{.Host.Kernel}}'))

    def test_agent_budgets_are_effective_and_lifetime_is_enforced(self):
        # Each budget is checked as the engine enforces it: a cgroup limit only for a
        # delegated controller, the process rlimit as fallback (agent_budgets).
        delegated, mechanism = self.engine_budgets()
        check = """from pathlib import Path
import sys
memory, nano, pids = map(int, sys.argv[1:4])
delegated, mechanism = sys.argv[4].split(','), sys.argv[5]
root = Path('/sys/fs/cgroup')
assert Path('/proc/self/cgroup').read_text() == '0::/\\n'
def limit(name):
    path = root / name
    return path.read_text().split() if path.exists() else ['max']
if 'memory' in delegated:
    assert int(limit('memory.max')[0]) == memory
else:
    assert limit('memory.max') == ['max'], limit('memory.max')
quota, *period = limit('cpu.max')
if 'cpu' in delegated:
    assert int(quota) * 10**9 == nano * int(period[0])
else:
    assert quota == 'max', quota
if mechanism == 'cgroup':
    assert int(limit('pids.max')[0]) == pids
else:
    assert limit('pids.max') == ['max'], limit('pids.max')
if mechanism == 'rlimit':
    line = next(l for l in Path('/proc/self/limits').read_text().splitlines() if l.startswith('Max processes'))
    assert line.split()[2:4] == [str(pids), str(pids)], line
print('AGENT_BUDGETS_OK')
"""
        # Each mode and each budget set once (design D5 of cover-provider-lifecycle-in-reference).
        _, provider = self.provider_fixture()
        cases = (('offline', {}, (6 << 30, 4 * 10**9, 1024)),
                 ('provider', provider | {fixture_env('MEMORY_LIMIT'): '2g', fixture_env('CPU_LIMIT'): '0.5',
                                          fixture_env('PIDS_LIMIT'): '384'}, (2 << 30, 500000000, 384)))
        for mode, environment, expected in cases:
            with self.subTest(mode=mode):
                script = ("python3 - " + ' '.join(map(str, [*expected, ','.join(delegated) or 'none', mechanism]))
                          + " <<'PY'\n" + check + 'PY\n')
                result = self.shell(script, **environment)
                self.assert_success(result)
                self.assertIn('AGENT_BUDGETS_OK', result.stdout)
        # The lifetime limit of a provider session also removes its proxy and session files.
        result = self.shell('sleep 60\n', **(provider | {fixture_env('RUN_TIMEOUT'): '4'}))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(f'session lifetime limit reached (4 s); exit status {result.returncode}', result.stderr)
        self.assertEqual(self.owned_proxies(), [])
        self.assertFalse(list(self.sessions()))

    def test_proxy_starts_beside_containers_holding_more_than_its_budget(self):
        # set-process-limits-inside-containers: on the rlimit fallback the proxy's process
        # budget is its own. A limit applied at creation would count every container of the
        # user, and the proxy could not start or pass its effective check.
        if self.engine_budgets()[1] != 'rlimit':
            self.skipTest('the engine does not use the process rlimit fallback')
        _, environment = self.provider_fixture()
        crowd = 'hull-test-crowd-' + uuid.uuid4().hex[:12]
        self.addCleanup(subprocess.run, ['podman', 'rm', '--force', '--time', '0', '--ignore', crowd],
                        capture_output=True, timeout=60)
        self.podman('run', '--detach', '--rm', '--name', crowd, '--userns=keep-id', '--user',
                    f'{os.getuid()}:{os.getgid()}', '--network=none', '--entrypoint', '/bin/sh', IMAGE, '-c',
                    'i=0; while [ $i -lt 150 ]; do sleep 600 & i=$((i + 1)); done; wait')
        deadline = time.monotonic() + 60
        # The header line, the shell and its 150 sleeping children.
        while len(self.podman('top', crowd, 'pid').splitlines()) < 152:
            self.assertLess(time.monotonic(), deadline, 'the crowd container did not start its processes')
            time.sleep(0.5)
        result = self.shell('test "$HTTP_PROXY" = http://127.0.0.1:18080\necho PROXY_BESIDE_CROWD_OK\n',
                            **environment)
        self.assert_success(result)
        self.assertIn('PROXY_BESIDE_CROWD_OK', result.stdout)
        self.assertIn('proxy process budget enforced through the process rlimit (128 tasks', result.stderr)
        self.assertFalse(list(self.sessions()))

    def test_proxy_death_fails_closed_and_preserves_status(self):
        _, environment = self.provider_fixture()
        command = 'printf "network-ready\\n"; read -r marker; if curl --fail --silent --max-time 3 --cacert cert.pem https://localhost.localdomain:8443/; then exit 42; fi; exit 37'
        proc = self.start_session(command, environment)
        session = next(self.sessions()).name
        proxy_id = self.podman('ps', '--no-trunc', '--filter', f'label={EGRESS_LABEL}={session}', '--format', '{{.ID}}')
        self.assertEqual(len(proxy_id), 64)
        self.podman('rm', '--force', '--time', '0', proxy_id)
        stdout, stderr = proc.communicate('proceed\n', timeout=25)
        self.assertEqual(proc.returncode, 37, stdout + stderr)
        self.assertFalse(list(self.sessions()))

    # Provider lifecycle cases every wrapper shares, run once here with the fixture
    # profile (cover-provider-lifecycle-in-reference, design D5).

    def test_concurrent_policies_and_signal_cleanup_are_owned(self):
        _, environment = self.provider_fixture()
        value = json.loads(self.policy_file.read_text())
        value['profiles']['controlled-denied'] = {'authentication': 'custom', 'disable_optional_traffic': True,
            'destinations': [{'host': 'other.test', 'port': 443}]}
        self.policy_file.write_text(json.dumps(value))
        first = self.start_session('printf "network-ready\\n"; trap "" TERM; read -r marker; sleep 300', environment)
        second = self.start_session('printf "network-ready\\n"; read -r marker; if curl --fail --silent --max-time 3 https://localhost.localdomain:8443/; then exit 42; fi; exit 0',
                                    environment | {fixture_env('NETWORK_PROFILE'): 'controlled-denied',
                                                   fixture_env('STATE_DIR'): ''})
        self.assertEqual(len(list(self.sessions())), 2)
        started = time.monotonic()
        first.send_signal(signal.SIGTERM)
        stdout, stderr = first.communicate(timeout=23)
        self.assertEqual(first.returncode, 143, stdout + stderr)
        self.assertLess(time.monotonic() - started, 22)
        self.assertIsNone(second.poll(), 'another session was removed')
        self.assertEqual(len(list(self.sessions())), 1)
        stdout, stderr = second.communicate('proceed\n', timeout=25)
        self.assertEqual(second.returncode, 0, stdout + stderr)
        self.assertIn('policy-denied', stderr)
        self.assertFalse(list(self.sessions()))

    def test_interrupted_and_failed_creation_recovers_both_roles(self):
        # Both roles interrupted after their create; a failure before the proxy's
        # create and after the session's. The synthetic launcher and session tests
        # cover the other combinations.
        _, environment = self.provider_fixture()
        self.ensure_qualification(environment)
        shim_dir = self.base / 'bin'
        shim_dir.mkdir()
        shim = shim_dir / 'podman'
        shim.write_text("""#!/usr/bin/env python3
import os,pathlib,subprocess,sys,time
args=sys.argv[1:]
real=os.environ['NETWORK_REAL_PODMAN']
selected=args and args[0]=='create' and any(a.startswith(os.environ['NETWORK_ROLE']+'=') for a in args)
if not selected: os.execv(real,[real,*args])
if os.environ['NETWORK_PHASE']=='before': sys.exit(17)
result=subprocess.run([real,*args],capture_output=True,text=True)
sys.stdout.write(result.stdout); sys.stdout.flush()
sys.stderr.write(result.stderr); sys.stderr.flush()
if result.returncode: sys.exit(result.returncode)
pathlib.Path(os.environ['NETWORK_MARKER']).write_text('created')
if os.environ['NETWORK_PHASE']=='after': sys.exit(17)
time.sleep(300)
""")
        shim.chmod(0o700)
        marker = self.base / 'creation-marker'
        for role, phase in ((EGRESS_LABEL, 'before'), (SESSION_LABEL, 'after'),
                            (EGRESS_LABEL, 'interrupt'), (SESSION_LABEL, 'interrupt')):
            with self.subTest(role=role, phase=phase):
                marker.unlink(missing_ok=True)
                command, values = self.session_command(environment | {
                    'PATH': str(shim_dir) + ':' + os.environ['PATH'], 'NETWORK_REAL_PODMAN': shutil.which('podman'),
                    'NETWORK_ROLE': role, 'NETWORK_PHASE': phase, 'NETWORK_MARKER': str(marker)})
                proc = subprocess.Popen(command, cwd=self.project, env=values, stdin=subprocess.DEVNULL,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                if phase == 'interrupt':
                    deadline = time.monotonic() + 15
                    while not marker.exists() and proc.poll() is None and time.monotonic() < deadline:
                        time.sleep(0.02)
                    self.assertTrue(marker.exists(), 'create interception not reached')
                    proc.terminate()
                stdout, stderr = proc.communicate(timeout=25)
                self.assertEqual(proc.returncode, 143 if phase == 'interrupt' else 17, stdout + stderr)
                self.assertFalse(list(self.sessions()))
        self.assertEqual(self.owned_proxies(), [])

    def test_bootstrap_failure_after_proxy_setup_cleans_owned_resources(self):
        _, environment = self.provider_fixture()
        shim_dir = self.base / 'bin'
        shim_dir.mkdir()
        shim = shim_dir / 'podman'
        shim.write_text("#!/usr/bin/env python3\nimport os,sys\nargs=sys.argv[1:]\n"
                        "if args and args[0]=='create' and any(a.startswith(os.environ['NETWORK_ROLE']+'=') for a in args):\n"
                        " args[1:1]=['--volume',os.environ['NETWORK_INJECTED_BIND']+':/tmp/untrusted-nested:rw']\n"
                        "os.execv(os.environ['NETWORK_REAL_PODMAN'],[os.environ['NETWORK_REAL_PODMAN'],*args])\n")
        shim.chmod(0o700)
        result = self.shell('touch agent-started\n', **environment,
            PATH=str(shim_dir) + ':' + os.environ['PATH'], NETWORK_REAL_PODMAN=shutil.which('podman'),
            NETWORK_ROLE=SESSION_LABEL, NETWORK_INJECTED_BIND=str(self.project))
        self.assertEqual(result.returncode, 78, result.stdout + result.stderr)
        self.assertIn('nested private IPC mount validation', result.stderr)
        self.assertFalse((self.project / 'agent-started').exists())
        self.assertFalse(list(self.sessions()))

    def test_stalled_proxy_cleanup_keeps_exit_status_and_deadline(self):
        _, environment = self.provider_fixture()
        shim_dir = self.base / 'bin'
        shim_dir.mkdir()
        shim = shim_dir / 'podman'
        shim.write_text("""#!/usr/bin/env python3
import os,signal,subprocess,sys,time
args=sys.argv[1:]
real=os.environ['NETWORK_REAL_PODMAN']
if args and args[0]=='rm':
    label=os.environ['NETWORK_ROLE']
    owner=subprocess.run([real,'inspect','--format','{{index .Config.Labels "'+label+'"}}',args[-1]],capture_output=True,text=True)
    if owner.returncode==0 and owner.stdout.strip():
        signal.signal(signal.SIGTERM,signal.SIG_IGN)
        time.sleep(300)
os.execv(real,[real,*args])
""")
        shim.chmod(0o700)
        values = environment | {'PATH': str(shim_dir) + ':' + os.environ['PATH'],
                                'NETWORK_REAL_PODMAN': shutil.which('podman'), 'NETWORK_ROLE': EGRESS_LABEL}
        proc = self.start_session('printf "network-ready\\n"; read -r marker; exit 37', values)
        session = next(self.sessions()).name
        proxy_id = self.podman('ps', '--no-trunc', '--filter', f'label={EGRESS_LABEL}={session}', '--format', '{{.ID}}')
        self.addCleanup(self.podman, 'rm', '--force', '--time', '0', '--ignore', proxy_id)
        started = time.monotonic()
        stdout, stderr = proc.communicate('proceed\n', timeout=23)
        self.assertEqual(proc.returncode, 37, stdout + stderr)
        self.assertLess(time.monotonic() - started, 22)
        self.assertIn('failed or timed out', stderr)
        self.assertIn(proxy_id, stderr)

    def test_proxy_budgets_at_maximum_streams_and_slow_inspection(self):
        _, environment = self.provider_fixture()
        shutil.copyfile(ROOT / 'tests/proxy_budget_fixture.py', self.project / 'budget.py')
        proc = self.start_session('python3 budget.py', environment)
        session = next(self.sessions()).name
        proxy_id = self.podman('ps', '--no-trunc', '--filter',
            f'label={EGRESS_LABEL}={session}', '--format', '{{.ID}}')

        def sample(phase):
            data = json.loads(self.podman('exec', proxy_id, 'python3', '-c',
                "from pathlib import Path; import json; p=Path('/sys/fs/cgroup'); "
                "print(json.dumps({n:int((p/n).read_text()) for n in "
                "('memory.current','memory.peak','pids.current','pids.max','memory.max')}))"))
            self.assertEqual(data['pids.max'], 128)
            self.assertEqual(data['memory.max'], 268435456)
            self.assertLessEqual(data['memory.peak'], 268435456)
            self.assertLessEqual(data['pids.current'], 128)
            print('proxy budget evidence: ' + phase + ' ' + json.dumps(data, sort_keys=True), flush=True)

        sample('64-slow-inspections')
        proc.stdin.write('continue\n'); proc.stdin.flush()
        ready, _, _ = select.select([proc.stdout], [], [], 15)
        self.assertTrue(ready, 'matching TLS phase timed out')
        self.assertEqual(proc.stdout.readline().strip(), 'matching-ready')
        sample('64-verified-TLS-connections')
        stdout, stderr = proc.communicate('continue\n', timeout=25)
        self.assertEqual(proc.returncode, 0, stdout + stderr)
        self.assertIn('proxy-budget-64-streams-ok', stdout)
        self.assertFalse(list(self.sessions()))

    def test_proxy_resource_exhaustion_is_bounded_and_fails_closed(self):
        _, environment = self.provider_fixture()
        processes = """import errno,subprocess
children=[]
try:
 for _ in range(160):
  try: children.append(subprocess.Popen(['sleep','5']))
  except OSError as error:
   assert error.errno==errno.EAGAIN, error
   print('pids-budget-enforced',flush=True)
   break
 else: raise AssertionError('process budget not enforced')
finally:
 for child in children: child.kill()
 for child in children: child.wait()
"""
        memory = "blocks=[]\nwhile True: blocks.append(bytearray(8*1024*1024))\n"
        for kind, script in (('pids', processes), ('memory', memory)):
            with self.subTest(resource=kind):
                proc = self.start_session('printf "network-ready\\n"; read -r marker; '
                    'if curl --fail --silent --max-time 3 --cacert cert.pem https://localhost.localdomain:8443/; '
                    'then exit 42; fi; exit 37', environment)
                session = next(self.sessions()).name
                proxy_id = self.podman('ps', '--no-trunc', '--filter',
                    f'label={EGRESS_LABEL}={session}', '--format', '{{.ID}}')
                result = subprocess.run(['podman', 'exec', proxy_id, 'python3', '-c', script],
                    capture_output=True, text=True, timeout=15)
                if kind == 'pids':
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertIn('pids-budget-enforced', result.stdout)
                    events = self.podman('exec', proxy_id, 'cat', '/sys/fs/cgroup/pids.events')
                    self.assertGreater(int(events.split()[1]), 0)
                else:
                    self.assertEqual(result.returncode, 137, result.stdout + result.stderr)
                    running = self.podman('inspect', '--format', '{{.State.Running}}', proxy_id)
                    if running == 'true':
                        events = dict(line.split() for line in self.podman('exec', proxy_id,
                            'cat', '/sys/fs/cgroup/memory.events').splitlines())
                        self.assertGreater(int(events['oom_kill']), 0)
                    else:
                        self.assertEqual(self.podman('inspect', '--format', '{{.State.OOMKilled}}', proxy_id), 'true')
                print('proxy exhaustion evidence: ' + kind + ' enforced within actual session cgroup', flush=True)
                self.podman('rm', '--force', '--time', '0', '--ignore', proxy_id)
                stdout, stderr = proc.communicate('continue\n', timeout=25)
                self.assertEqual(proc.returncode, 37, stdout + stderr)
                self.assertFalse(list(self.sessions()))

    def test_readiness_binds_policy_guard_and_protocol(self):
        _, environment = self.provider_fixture()
        shim_dir = self.base / 'bin'
        shim_dir.mkdir()
        shim = shim_dir / 'podman'
        shim.write_text('''#!/usr/bin/env python3
import os,pathlib,re,subprocess,sys,time
args=sys.argv[1:]; real=os.environ['NETWORK_REAL_PODMAN']
if args and args[0]=='start':
 result=subprocess.run([real,*args],capture_output=True,text=True)
 if result.returncode==0:
  deadline=time.monotonic()+10
  while time.monotonic()<deadline:
   paths=list(pathlib.Path(os.environ['NETWORK_RUNTIME']).glob('session.*/transport/ready'))
   if paths:
    ready=paths[0].read_text(); case=os.environ['NETWORK_READY_CASE']
    if case=='tls': ready=re.sub(r' tls=\\S+', '', ready)
    elif case=='guard': ready=ready.replace(' guard=', ' guard=wrong')
    elif case=='protocol': ready=ready.replace(' mux=2', ' mux=1')
    else: ready='wrong-policy '+ready
    paths[0].write_text(ready); break
   time.sleep(.02)
 sys.stdout.write(result.stdout); sys.stderr.write(result.stderr); sys.exit(result.returncode)
os.execv(real,[real,*args])
''')
        shim.chmod(0o700)
        for case in ('tls', 'guard', 'protocol', 'policy'):
            with self.subTest(identity=case):
                result = self.shell('touch agent-started\n', **environment,
                    PATH=str(shim_dir)+':'+os.environ['PATH'], NETWORK_REAL_PODMAN=shutil.which('podman'),
                    NETWORK_RUNTIME=str(self.runtime), NETWORK_READY_CASE=case)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('identity mismatch', result.stderr)
                self.assertFalse((self.project / 'agent-started').exists())
                self.assertFalse(list(self.sessions()))

    def test_mirror_connect_frontend_admits_only_its_allowlist_and_records_tunnels(self):
        # add-acl-tunnel-grants: mirror sessions run the CONNECT frontend. The fixture
        # image passes the controlled peer as the session allowlist, like the
        # qualification fixture (design D5); no project store of the host is read.
        context, provider = self.provider_fixture()
        environment = {real_env('NETWORK'): 'mirror', real_env('NETWORK_RUNTIME_DIR'): str(self.runtime),
                       real_env('EGRESS_IMAGE'): provider[fixture_env('EGRESS_IMAGE')],
                       real_env('TRUST_HOST_CA'): '1', real_env('CA_BUNDLE'): str(context / 'cert.pem')}
        result = self.shell('''test "$HTTPS_PROXY" = http://127.0.0.1:18080
test "$https_proxy" = "$HTTPS_PROXY"
test "$NO_PROXY" = localhost,127.0.0.1,::1
python3 - <<'PY'
import http.client
import socket
connection = http.client.HTTPConnection('127.0.0.1', 18081, timeout=5)
connection.request('GET', '/mirror/unknown/repo/repodata/repomd.xml')
assert connection.getresponse().status == 403
connection.close()
# Without tunnel grants, an authority outside the session allowlist is denied.
with socket.create_connection(('127.0.0.1', 18080), timeout=5) as raw:
    raw.sendall(b'CONNECT tunnel-denied.test:443 HTTP/1.1\\r\\n\\r\\n')
    response = raw.recv(64)
    assert not response.startswith(b'HTTP/1.1 200'), response
print('mirror-connect-denied-ok')
PY
test "$(curl --fail --silent --show-error --max-time 10 https://localhost.localdomain:8443/)" = controlled-production-proxy-ok
if curl --noproxy '*' --silent --show-error --max-time 3 https://localhost.localdomain:8443/; then exit 47; fi
if curl --noproxy '' --silent --show-error --max-time 3 https://127.0.0.1:8443/; then exit 48; fi
echo mirror-tunnel-ok
''', **environment)
        self.assert_success(result)
        self.assertIn('network mode=mirror', result.stderr)
        self.assertIn('mirror-connect-denied-ok', result.stdout)
        self.assertIn('mirror-tunnel-ok', result.stdout)
        self.assertFalse(list(self.sessions()))
        shown = subprocess.run([str(self.wrapper), '--hull-netlog', '--json'], cwd=self.project,
                               env=self.env | environment, capture_output=True, text=True, timeout=30)
        self.assert_success(shown)
        records = [json.loads(line) for line in shown.stdout.splitlines()]
        connect = [(item['host'], item['port'], item['outcome']) for item in records if item['kind'] == 'connect']
        self.assertIn(('tunnel-denied.test', 443, 'denied'), connect)
        self.assertIn(('localhost.localdomain', 8443, 'allowed'), connect)
        self.assertIn(('localhost.localdomain', 8443, 'closed'), connect)
        self.assertEqual([item['reason'] for item in records if item.get('host') == 'tunnel-denied.test'],
                         ['policy-denied'])
        summary = subprocess.run([str(self.wrapper), '--hull-netlog', '--denied'], cwd=self.project,
                                 env=self.env | environment, capture_output=True, text=True, timeout=30)
        self.assert_success(summary)
        self.assertIn('retained log ', summary.stderr)
        self.assertRegex(summary.stdout, r'(?m)^connect tunnel-denied\.test:443 count=1 .* reasons=policy-denied\n'
                                         r'  ' + re.escape(REAL_PROFILE.name) + r' --hull-acl add --tunnel tunnel-denied\.test$')
        # The summary only prints the command: the project still holds no tunnel grant.
        listed = subprocess.run([str(self.wrapper), '--hull-acl', 'list'], cwd=self.project,
                                env=self.env | environment, capture_output=True, text=True, timeout=30)
        self.assert_success(listed)
        self.assertNotIn('tunnel', listed.stdout)

    def test_project_acl_reads_are_confined_and_recorded(self):
        context, provider = self.provider_fixture()
        environment = {real_env('NETWORK'): 'mirror', real_env('NETWORK_RUNTIME_DIR'): str(self.runtime),
                       real_env('EGRESS_IMAGE'): provider[fixture_env('EGRESS_IMAGE')],
                       real_env('TRUST_HOST_CA'): '1', real_env('CA_BUNDLE'): str(context / 'cert.pem')}
        added = subprocess.run([str(self.wrapper), '--hull-acl', 'add', 'https://docs.acl.test/guide/'],
                               cwd=self.project, env=self.env | environment, capture_output=True, text=True, timeout=30)
        self.assert_success(added)
        result = self.shell('''test "$(hull-fetch https://docs.acl.test/guide/page.txt)" = acl-approved-read-ok
test "$(hull-fetch https://docs.acl.test/guide/moved)" = acl-approved-read-ok
gateway=http://127.0.0.1:18081/acl/docs.acl.test
status=$(curl --silent --output /dev/null --write-out '%{http_code}' --noproxy '*' -X POST "$gateway/guide/page.txt")
test "$status" = 403 || test "$status" = 405
test "$(curl --silent --output /dev/null --write-out '%{http_code}' --noproxy '*' "$gateway/other/")" = 403
if hull-fetch https://docs.acl.test/other/ 2>/dev/null; then exit 1; else test $? = 3; fi
if curl --silent --max-time 5 https://docs.acl.test/guide/page.txt; then exit 1; fi
echo acl-runtime-ok
''', **environment)
        self.assert_success(result)
        self.assertIn('acl-runtime-ok', result.stdout)
        self.assertIn('project ACLs (1):', result.stderr)
        self.assertFalse(list(self.sessions()))
        shown = subprocess.run([str(self.wrapper), '--hull-netlog', '--json'], cwd=self.project,
                               env=self.env | environment, capture_output=True, text=True, timeout=30)
        self.assert_success(shown)
        records = [json.loads(line) for line in shown.stdout.splitlines()]
        allowed = [(item['path'], item['status']) for item in records if item['kind'] == 'acl'
                   and item['outcome'] == 'allowed']
        self.assertEqual(allowed, [('/guide/page.txt', 200), ('/guide/moved', 200)])
        denied = [item for item in records if item['outcome'] == 'denied']
        self.assertEqual([(item['kind'], item['host'], item['port']) for item in denied if item['kind'] == 'acl'],
                         [('acl', 'docs.acl.test', 443)] * 2)
        # The direct HTTPS read went through the CONNECT frontend, which read ACLs never extend.
        self.assertEqual([(item['host'], item['port'], item['reason']) for item in denied if item['kind'] == 'connect'],
                         [('docs.acl.test', 443, 'policy-denied')])
        self.assertNotIn('path', denied[0])
        self.assertNotIn('/other/', shown.stdout)
        readable = subprocess.run([str(self.wrapper), '--hull-netlog'], cwd=self.project,
                                  env=self.env | environment, capture_output=True, text=True, timeout=30)
        self.assert_success(readable)
        self.assertIn(' acl allowed GET docs.acl.test:443/guide/page.txt 200 ', readable.stdout)

    @unittest.skipUnless(os.environ.get('HULL_TEST_MIRROR_RPM_RUNTIME') == '1',
                         'needs registered RPM targets and the session engine loopback')
    def test_mirror_repository_refresh_in_nested_systemd_and_builds(self):
        result = subprocess.run([sys.executable, '-I', str(ROOT / 'tests/mirror_rpm_runtime.py')],
                                text=True, capture_output=True, timeout=250)
        self.assert_success(result)
        self.assertEqual(result.stdout.count('DNF nested systemd refresh passed'), 2)
        self.assertEqual(result.stdout.count('DNF build refresh and network isolation passed'), 2)

    def test_guarded_arguments_stdin_status_and_tty_both_state_modes(self):
        import pty
        probe = ("python3 -c 'import errno,json,socket,sys\n"
                 "try: socket.socket(socket.AF_UNIX)\n"
                 "except OSError as error: assert error.errno==errno.EPERM\n"
                 "else: raise AssertionError(\"guard missing\")\n"
                 "tty=sys.stdin.isatty()\n"
                 "print(json.dumps({\"argv\":sys.argv[1:],\"stdin\":\"\" if tty else sys.stdin.read(),\"tty\":tty}))' \"$@\"; exit 37")
        for state in ('', self.env[real_env('STATE_DIR')]):
            environment = self.env | {real_env('STATE_DIR'): state}
            self.ensure_qualification({real_env('STATE_DIR'): state})
            arguments = ['space value', '', '--help']
            try:
                result = subprocess.run([str(self.wrapper), '-c', probe, 'bash', *arguments], cwd=self.project,
                    env=environment, input='synthetic stdin\n', capture_output=True, text=True, timeout=30)
            except subprocess.TimeoutExpired as error:
                self.fail(f'guarded pipe timed out; isolated={bool(state)} stdout={error.stdout!r} stderr={error.stderr!r}')
            self.assertEqual(result.returncode, 37, result.stdout + result.stderr)
            self.assertEqual(json.loads(result.stdout), {'argv':arguments, 'stdin':'synthetic stdin\n', 'tty':False})
            with self.subTest(terminal=True, isolated=bool(state)):
                # Through the runner's older client, a Podman 5.8 server with crun 1.27 cannot
                # attach a terminal to a read-only /dev (guard_terminal_probe). The piped case
                # above still runs.
                reason = terminal_skip_reason(IMAGE)
                if reason:
                    self.skipTest(reason)
                master, slave = pty.openpty()
                try:
                    proc = subprocess.Popen([str(self.wrapper), '-c', probe, 'bash', '--tty-probe'], cwd=self.project,
                        env=environment, stdin=slave, stdout=slave, stderr=subprocess.PIPE)
                    os.close(slave); slave = -1
                    _, error = proc.communicate(timeout=30)
                    self.assertEqual(proc.returncode, 37, error.decode())
                    output = b''
                    while True:
                        try:
                            data = os.read(master, 65536)
                        except OSError:
                            break
                        if not data: break
                        output += data
                    records = [json.loads(line) for line in output.decode().splitlines() if line.startswith('{"argv"')]
                    self.assertEqual(records, [{'argv':['--tty-probe'], 'stdin':'', 'tty':True}])
                finally:
                    if slave >= 0: os.close(slave)
                    os.close(master)

    def test_windows_workspace_ordinary_files_and_restricted_modes(self):
        parent = ROOT / '.test-state'
        parent.mkdir(exist_ok=True)
        project = Path(tempfile.mkdtemp(prefix='guarded-workspace-', dir=parent))
        self.addCleanup(shutil.rmtree, project)
        self.project = project
        for state in ('', self.env[real_env('STATE_DIR')]):
            script = "mkdir -p first second; printf persisted >first/file; mv first/file second/file; test \"$(cat second/file)\" = persisted\n"
            script += "python3 - <<'CHECK'\nimport socket,errno\ntry: socket.socket(socket.AF_UNIX)\nexcept OSError as error: assert error.errno == errno.EPERM\nelse: raise AssertionError('Unix socket allowed')\nCHECK\n"
            result = self.shell(script, **{real_env('STATE_DIR'): state})
            self.assert_success(result)
            self.assertEqual((project / 'second/file').read_text(), 'persisted')

    def test_unsafe_policy_and_missing_proxy_image_fail_before_agent(self):
        _, environment = self.provider_fixture()
        self.policy_file.chmod(0o666)
        result = self.shell('touch agent-started\n', qualify=False, **environment)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('policy preflight failed', result.stderr)
        self.assertFalse((self.project / 'agent-started').exists())
        self.policy_file.chmod(0o600)
        result = self.shell('touch agent-started\n', qualify=False, **(environment | {
            fixture_env('EGRESS_IMAGE'): 'sha256:' + '0' * 64}))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('proxy image is absent', result.stderr)
        self.assertFalse((self.project / 'agent-started').exists())
        self.assertFalse(list(self.sessions()))
        self.assertEqual(self.owned_proxies(), [])

    def test_tampered_bootstrap_fails_before_application(self):
        guard = self.install / 'network/bin/hull-egress-guard'
        guard.chmod(0o700)
        with guard.open('ab') as output:
            output.write(b'tampered')
        result = self.shell('touch agent-started\n', qualify=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('bootstrap digest mismatch', result.stderr)
        self.assertFalse((self.project / 'agent-started').exists())
        self.assertFalse(list(self.sessions()))

    def test_guarded_storage_classes_landlock_and_readonly_agents(self):
        # Verify reduced tmpfs caps, guest-backed /hull-home, /hull-scratch execution vs
        # /hull-cache noexec, Landlock/seccomp Unix socket denial on guest mounts,
        # isolated .cache/.npm overlays, and HULL_CORE_AGENTS_DIR=1 read-only mount.
        agents = Path(self.env['HOME']) / '.agents'
        agents.mkdir(mode=0o700, exist_ok=True)
        (agents / 'skill.md').write_text('guarded-skill')
        probe = r'''python3 - <<'CHECK'
import errno, json, os, pathlib, shutil, socket, subprocess
assert os.environ.get('HULL_CACHE_DIR') == '/hull-cache'
assert os.environ.get('HULL_SCRATCH_DIR') == '/hull-scratch'
for path, size in (('/tmp', 128 << 20), ('/run', 32 << 20), ('/var/tmp', 64 << 20)):
    m = json.loads(subprocess.check_output([
        'findmnt', '--json', '--bytes', '--output', 'TARGET,FSTYPE,OPTIONS,SIZE', '--target', path
    ]))['filesystems'][0]
    assert m['target'] == path and m['fstype'] == 'tmpfs' and int(m['size']) == size, m
for path in ('/hull-cache', '/hull-scratch'):
    m = json.loads(subprocess.check_output([
        'findmnt', '--json', '--output', 'TARGET,FSTYPE,OPTIONS', '--target', path
    ]))['filesystems'][0]
    assert m['fstype'] != 'tmpfs', m
    if path == '/hull-cache':
        assert 'noexec' in m['options'].split(','), m
    try:
        sock = socket.socket(socket.AF_UNIX)
        try:
            sock.bind(path + '/guard-denied.sock')
        finally:
            sock.close()
    except OSError as error:
        assert error.errno in (errno.EPERM, errno.EACCES), error
    else:
        raise AssertionError('Unix socket allowed on ' + path)
cache_bin = pathlib.Path('/hull-cache/denied-bin')
shutil.copy('/bin/true', cache_bin)
cache_bin.chmod(0o755)
try:
    subprocess.run([str(cache_bin)], check=True)
except PermissionError as error:
    assert error.errno == errno.EACCES
else:
    raise AssertionError('execution allowed from /hull-cache')
cache_bin.unlink()
scratch_bin = pathlib.Path('/hull-scratch/run-bin')
shutil.copy('/bin/true', scratch_bin)
scratch_bin.chmod(0o755)
scratch_opts = json.loads(subprocess.check_output([
    'findmnt', '--json', '--output', 'OPTIONS', '--target', '/hull-scratch']))['filesystems'][0]['options']
if 'noexec' not in scratch_opts.split(','):
    subprocess.run([str(scratch_bin)], check=True)
assert pathlib.Path('/hull-home/.agents/skill.md').read_text() == 'guarded-skill'
try:
    pathlib.Path('/hull-home/.agents/escape').write_text('x')
except OSError as error:
    assert error.errno in (errno.EROFS, errno.EACCES, errno.EPERM), error
else:
    raise AssertionError('.agents is writable')
print('GUARDED_STORAGE_OK')
CHECK
'''
        for isolated_state in ('', self.env[real_env('STATE_DIR')]):
            with self.subTest(isolated=bool(isolated_state)):
                extra = {real_env('STATE_DIR'): isolated_state, real_env('AGENTS_DIR'): '1'}
                script = probe
                if not isolated_state:
                    script += 'test "$(findmnt -n -o FSTYPE -T /hull-home)" != tmpfs\n'
                else:
                    script += 'printf iso > "$HOME/.cache/overlay-marker"\nprintf npm > "$HOME/.npm/overlay-marker"\n'
                result = self.shell(script, **extra)
                self.assert_success(result)
                self.assertIn('GUARDED_STORAGE_OK', result.stdout)
                if isolated_state:
                    self.assertFalse((Path(isolated_state) / '.cache/overlay-marker').exists())
                    self.assertFalse((Path(isolated_state) / '.npm/overlay-marker').exists())
