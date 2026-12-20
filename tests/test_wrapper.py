"""Reference-specific launcher checks: the real entry script with the shell profile.

The launcher behavior is tested once, for every wrapper, by the shared
tests/test_launcher.py against fixture agent parts. These cases cover what only
the reference's own profile shows: help, the offline default, Bash arguments,
shell mode, the Bash history location and symlink invocation.
"""
import json
import os
from pathlib import Path
import re
import sys
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT / 'hull-core.sh'
FAKE = (ROOT / 'tests/fake_podman.py').read_text()
sys.path.insert(0, str(ROOT / 'tests'))
from test_launcher import build_inputs_hash  # noqa: E402


class WrapperTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='core-', dir=os.environ.get('HULL_TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.bin = self.base / 'bin'
        self.bin.mkdir()
        podman = self.bin / 'podman'
        podman.write_text(FAKE)
        podman.chmod(0o755)
        self.project = self.base / 'parent with spaces' / 'my project'
        self.project.mkdir(parents=True)
        self.log = self.base / 'calls.jsonl'
        self.state = self.base / 'state'
        # The shared launcher tests cover the session container engine; these
        # shell checks start without it (always-start-session-engine, design D8).
        self.env = {'PATH': os.environ['PATH'], 'HULL_CORE_NETWORK': 'unrestricted',
                    'FAKE_LABEL_HASH': build_inputs_hash(ROOT),
                    'HULL_CORE_MAINTENANCE': '1', 'HULL_CORE_ENGINE': '0'}
        self.env['HOME'] = str(self.base / 'host-home')
        self.env.pop('HULL_CORE_CONFIG_DIR', None)
        self.env.update(PATH=str(self.bin) + ':' + self.env['PATH'],
                        FAKE_LOG=str(self.log),
                        HULL_CORE_STATE_DIR=str(self.state))
        fstype = subprocess.run(['findmnt', '-n', '-o', 'FSTYPE', '-T', str(self.base)],
                                text=True, capture_output=True).stdout.strip()
        if fstype in ('virtiofs', 'drvfs', '9p', 'vboxsf', 'fuse.osxfs'):
            native_tmp = tempfile.TemporaryDirectory(prefix='hull-core-native-')
            self.addCleanup(native_tmp.cleanup)
            native_base = Path(native_tmp.name)
            (native_base / 'cache').mkdir(mode=0o700)
            (native_base / 'state').mkdir(mode=0o700)
            self.env['XDG_CACHE_HOME'] = str(native_base / 'cache')
            self.env['XDG_STATE_HOME'] = str(native_base / 'state')
        self.library = self.base / 'host-home/.local/share/hull-toolchains'

    def run_wrapper(self, *args, cwd=None, caller_umask=-1, **env):
        return subprocess.run([str(getattr(self, 'wrapper', WRAPPER)), *args], cwd=cwd or self.project,
                              env=self.env | env, input='input payload',
                              text=True, capture_output=True, timeout=25, umask=caller_umask)

    def calls(self):
        return [json.loads(s) for s in self.log.read_text().splitlines()] if self.log.exists() else []

    def create(self):
        return next(c for c in self.calls() if c[0] == 'create')

    def test_help_without_podman_or_side_effects(self):
        help_bin = self.base / 'help-bin'
        help_bin.mkdir()
        (help_bin / 'cat').symlink_to('/bin/cat')
        result = subprocess.run(
            ['/bin/bash', str(WRAPPER), '--hull-help'],
            env=self.env | {'PATH': str(help_bin)},
            text=True, capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn('Host Podman delegation was removed: HULL_CORE_PODMAN=1 stops startup.', result.stdout)
        self.assertIn('HULL_CORE_AGENTS_DIR', result.stdout)
        self.assertIn('HULL_CACHE_DIR', result.stdout)
        self.assertIn('HULL_SCRATCH_DIR', result.stdout)
        self.assertIn('--hull-cache', result.stdout)
        self.assertIn('details: --hull-cache help', result.stdout)
        cache_help = subprocess.run(
            ['/bin/bash', str(WRAPPER), '--hull-cache', 'help'],
            env=self.env | {'PATH': str(help_bin)},
            text=True, capture_output=True)
        self.assertEqual(cache_help.returncode, 0, cache_help.stderr)
        self.assertIn('Usage: <wrapper> --hull-cache', cache_help.stdout)
        self.assertFalse(self.calls())
        self.assertFalse(self.state.exists())

    def test_missing_mode_defaults_to_offline_and_needs_an_installation(self):
        for mode in (None, ''):
            with self.subTest(mode=mode):
                env = self.env.copy()
                env.pop('HULL_CORE_NETWORK')
                if mode is not None:
                    env['HULL_CORE_NETWORK'] = mode
                result = subprocess.run(['/bin/bash', str(WRAPPER)], cwd=self.project,
                                        env=env, input='input payload', text=True,
                                        capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn('setup required: offline sessions need a protected installation; run bash ',
                              result.stderr)
                self.assertIn('--hull-setup', result.stderr)
                self.assertIn('HULL_CORE_NETWORK=unrestricted', result.stderr)
                self.assertEqual(result.stdout, '')
                self.assertFalse(self.calls())
                self.assertFalse(self.state.exists())
                self.assertFalse(Path(env['HOME']).exists())

    def test_argument_forwarding_and_defaults(self):
        result = self.run_wrapper('-p', 'hello world', '', '--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.create()[-5:], ['localhost/hull-core:latest', '-p', 'hello world', '', '--help'])
        self.assertNotIn('--tty', self.create())
        self.assertNotIn('--dangerously-skip-permissions', self.create())
        unsets = [a for i, a in enumerate(self.create()[1:]) if self.create()[i] == '--unsetenv']
        self.assertIn('CONTAINER_HOST', unsets)
        self.assertIn('CONTAINER_CONNECTION', unsets)
        self.assertIn('stdin:input payload', result.stdout)
        self.assertEqual(self.state.stat().st_mode & 0o777, 0o700)

    def test_shell_option_is_equivalent(self):
        creates = []
        for flags in ((), ('--hull-shell',)):
            self.log.unlink(missing_ok=True)
            result = self.run_wrapper(*flags, '-c', 'echo "$0"', '')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('stdin:input payload', result.stdout)
            create = self.create()
            # The cidfile, ownership label and per-session scratch paths carry the session token.
            normalized = [re.sub(r'/session\.[A-Za-z0-9]+', '/session.<token>', a)
                          for i, a in enumerate(create) if i == 0 or create[i - 1] not in ('--cidfile', '--label')]
            creates.append(normalized)
        self.assertEqual(creates[0], creates[1])
        self.assertEqual(creates[0][creates[0].index('--entrypoint'):creates[0].index('--entrypoint') + 2],
                         ['--entrypoint', '/bin/bash'])
        self.assertIn('CONTAINER_NAME=my-project-0', creates[0])
        self.assertEqual(creates[0][-4:], ['localhost/hull-core:latest',
                                           '-c', 'echo "$0"', ''])

    def volumes(self):
        create = self.create()
        return [create[i + 1] for i, a in enumerate(create) if a == '--volume']

    def environment(self):
        create = self.create()
        return [create[i + 1] for i, a in enumerate(create) if a == '--env']

    def test_shell_state_and_history_location(self):
        (Path(self.env['HOME']) / '.config/openspec').mkdir(mode=0o700, parents=True, exist_ok=True)
        for isolated in ('', str(self.state)):
            with self.subTest(isolated=isolated):
                self.log.unlink(missing_ok=True)
                result = self.run_wrapper(HULL_CORE_STATE_DIR=isolated)
                self.assertEqual(result.returncode, 0, result.stderr)
                environment = self.environment()
                self.assertIn('HOME=/hull-home', environment)
                self.assertIn('HULL_CORE_CONFIG_DIR=/hull-home/.config/hull-core', environment)
                self.assertIn('HULL_CACHE_DIR=/hull-cache', environment)
                self.assertIn('HULL_SCRATCH_DIR=/hull-scratch', environment)
                self.assertIn('HISTFILE=/hull-home/.config/hull-core/bash_history', environment)
                volumes = self.volumes()
                self.assertTrue(any(v.endswith(':/hull-cache:rw,nosuid,nodev,noexec') for v in volumes), volumes)
                self.assertTrue(any(v.endswith(':/hull-scratch:rw,nosuid,nodev') for v in volumes), volumes)
                if isolated:
                    self.assertIn(f'{self.state}:/hull-home:rw', volumes)
                    self.assertTrue(any(v.endswith(':/hull-home/.cache:rw,nosuid,nodev,noexec') for v in volumes), volumes)
                    self.assertTrue(any(v.endswith(':/hull-home/.npm:rw,nosuid,nodev,noexec') for v in volumes), volumes)
                else:
                    home = Path(self.env['HOME'])
                    self.assertIn(f'{home}/.config/hull-core:/hull-home/.config/hull-core:rw',
                                  volumes)
                    # The reference shares no host directory besides its configuration:
                    # host OpenSpec configuration stays out of the session.
                    self.assertFalse([volume for volume in volumes if '.config/openspec' in volume], volumes)

    def test_agents_dir_opt_in_mounts_read_only(self):
        agents = Path(self.env['HOME']) / '.agents'
        result = self.run_wrapper(HULL_CORE_AGENTS_DIR='1')
        self.assertEqual(result.returncode, 1)
        self.assertIn('HULL_CORE_AGENTS_DIR', result.stderr)
        self.assertFalse(self.calls())
        agents.mkdir(parents=True, mode=0o700)
        result = self.run_wrapper(HULL_CORE_AGENTS_DIR='1')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f'{agents.resolve()}:/hull-home/.agents:ro,nosuid,nodev', self.volumes())

    def test_symlink_invocation_and_native_permissions(self):
        alias = self.base / 'claude'
        alias.symlink_to(WRAPPER)
        result = subprocess.run([str(alias), '--hull-build', '--dangerously-skip-permissions'],
                                cwd=self.project, env=self.env, input='', text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        build = next(c for c in self.calls() if c[0] == 'build')
        self.assertEqual(build[-3:], ['--file', str(ROOT / 'Containerfile'), str(ROOT)])
        self.assertEqual(self.create()[-1], '--dangerously-skip-permissions')

