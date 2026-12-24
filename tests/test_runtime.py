"""Opt-in checks against a real rootless engine; synthetic state only."""
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common_runtime_cases import CommonRuntimeTests  # noqa: F401  (shared runtime cases)
from engine_runtime_cases import SessionEngineTests  # noqa: F401  (shared session engine cases)

ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT / 'hull-core.sh'
IMAGE = os.environ.get('HULL_CORE_IMAGE', 'localhost/hull-core:latest')
ENABLED = os.environ.get('HULL_RUNTIME_TESTS') == '1'


@unittest.skipUnless(ENABLED, 'set HULL_RUNTIME_TESTS=1 to use a real rootless engine')
class RuntimeTests(unittest.TestCase):
    def setUp(self):
        workspace_root = ROOT / '.test-state'
        workspace_root.mkdir(exist_ok=True)
        self.base = Path(tempfile.mkdtemp(prefix='runtime-', dir=workspace_root))
        self.addCleanup(shutil.rmtree, self.base)
        # A workspace name of its own: runs on one engine never share a name prefix.
        self.project = self.base / f'project with spaces {secrets.token_hex(3)}'
        self.project.mkdir()
        # With a Unix launch service this directory must exist at the identical
        # host path. The disposable runner supplies a native Linux volume.
        self.native = Path(tempfile.mkdtemp(prefix='hull-runtime-',
                           dir=os.environ.get('HULL_TEST_STATE_ROOT')))
        self.addCleanup(shutil.rmtree, self.native)
        self.state = self.native / 'state'
        self.host_home = self.native / 'synthetic-host-home'
        self.host_home.mkdir(mode=0o700)
        self.env = {'PATH': os.environ['PATH'], 'HOME': str(self.host_home), 'TMPDIR': str(self.native),
                    'HULL_CORE_NETWORK': 'unrestricted',
                    'HULL_CORE_MAINTENANCE': '1',
                    'HULL_CORE_IMAGE': IMAGE,
                    'HULL_CORE_ENGINE': '0',
                    'HULL_CORE_STATE_DIR': str(self.state)}
        if os.environ.get('CONTAINER_HOST'):
            self.env['CONTAINER_HOST'] = os.environ['CONTAINER_HOST']

    def shell(self, script, *options, caller_umask=-1, **env):
        return subprocess.run([str(WRAPPER), '--hull-shell', *options], cwd=self.project,
                              env=self.env | env, input='set -Eeuo pipefail\n' + script,
                              text=True, capture_output=True, timeout=90, umask=caller_umask)

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def build_fixture(self, context, recipe):
        image = 'localhost/hull-test-' + uuid.uuid4().hex + ':latest'
        (context / 'Containerfile').write_text(f'FROM {IMAGE}\n' + recipe)
        # Register before building so partially successful builds are cleaned up.
        self.addCleanup(subprocess.run, ['podman', 'image', 'rm', '--force', '--ignore', image],
                        env=self.env, check=True, capture_output=True, text=True, timeout=60)
        result = subprocess.run(['podman', 'build', '--pull=never', '--tag', image,
                                 '--file', str(context / 'Containerfile'), str(context)],
                                env=self.env, text=True, capture_output=True, timeout=120)
        self.assert_success(result)
        return image

    def test_build_context_excludes_sensitive_and_unrelated_files(self):
        context = self.base / 'synthetic-build-context'
        context.mkdir()
        shutil.copyfile(ROOT / '.containerignore', context / '.containerignore')
        for relative in ('.git/config', '.config/hull-core/bash_history', '.test-state/token',
                         'custom-private-home/.config/hull-core/token', '.env',
                         '__pycache__/module.pyc', '.agents/skills/private.md',
                         'nested/unrelated.txt', 'README.md', 'network/policies/secret.json',
                         'network/proxy.py'):
            path = context / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('synthetic excluded sentinel')
        (context / 'network/relay.py').write_text('explicit runtime input')
        (context / 'network/mux.py').write_text('explicit transport input')
        self.build_fixture(context, '''COPY . /hull-build-context/
RUN test -f /hull-build-context/Containerfile \\
    && test -f /hull-build-context/.containerignore \\
    && test -f /hull-build-context/network/relay.py \\
    && test -z "$(find /hull-build-context -mindepth 1 ! -path /hull-build-context/Containerfile ! -path /hull-build-context/.containerignore ! -path /hull-build-context/network ! -path /hull-build-context/network/relay.py ! -path /hull-build-context/network/mux.py -print -quit)"
''')

    def test_image_smoke_both_state_modes(self):
        script = (ROOT / 'tests/image-smoke.sh').read_text()
        for isolated in ('', str(self.state)):
            result = self.shell(script, HULL_CORE_STATE_DIR=isolated)
            self.assert_success(result)
            self.assertIn('Image smoke checks passed.', result.stdout)

    def test_bash_arguments_and_status_without_tty(self):
        for isolated in ('', str(self.state)):
            with self.subTest(isolated=isolated):
                result = subprocess.run([str(WRAPPER), '-c', 'printf "[%s][%s]" "$1" "$2"; exit 7', 'bash',
                                         'with space', ''], cwd=self.project,
                                        env=self.env | {'HULL_CORE_STATE_DIR': isolated},
                                        stdin=subprocess.DEVNULL, text=True,
                                        capture_output=True, timeout=60)
                self.assertEqual(result.returncode, 7, result.stderr)
                self.assertEqual(result.stdout, '[with space][]')


if __name__ == '__main__':
    unittest.main()
