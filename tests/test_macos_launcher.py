"""Synthetic macOS transport and protected guest handoff tests on Linux."""
import importlib.util
import io
import json
import os
from pathlib import Path
import pty
import select
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from sandbox_profile import PROFILE, ROOT, test_setting


def load_module(name):
    spec = importlib.util.spec_from_file_location('sandbox_macos_' + name, ROOT / 'launcher/macos' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


entry = load_module('entry')
guest = load_module('guest')


def fixture_request(directory, **changes):
    return dict(wrapper=PROFILE.name, directory=str(directory), installation='', args=[], env={},
                paths=[], files={}) | changes


class MacOSLauncherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=test_setting('TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()

    def test_help_requires_no_podman_or_machine(self):
        with patch.object(entry, 'read_machine', side_effect=AssertionError), patch('sys.stdout', new=io.StringIO()) as out:
            self.assertEqual(entry.main(ROOT / PROFILE.wrapper, ['--container-help'], {}), 0)
            self.assertIn('rootless Apple Silicon Podman Machine', out.getvalue())

    def test_machine_selection_and_unverified_metadata(self):
        payload = {'Name': 'selected', 'State': 'running', 'Rootful': False, 'ConfigDir': {'Path': '/host/config'},
                   'SSHConfig': {'RemoteUsername': 'core', 'Port': 54321, 'IdentityPath': '/host/private'}}
        env = {'CONTAINER_HOST': 'ssh://unrelated', 'CONTAINER_CONNECTION': 'other', 'PATH': '/usr/bin'}
        with patch.object(entry.subprocess, 'run') as command, patch.object(entry, 'checked_host_path', side_effect=lambda p, **_: p):
            command.return_value = subprocess.CompletedProcess([], 0, stdout=json.dumps([payload]).encode())
            machine = entry.read_machine('selected', env)
            self.assertEqual(machine, ('core', 54321, Path('/host/private'), Path('/host/config')))
            self.assertEqual(command.call_args.args[0], ['podman', 'machine', 'inspect', 'selected'])
            self.assertEqual(command.call_args.kwargs['env'], {'PATH': '/usr/bin'})
            for update in ({'Name': 'other'}, {'State': 'stopped'}, {'Rootful': True}, {'Rootful': 'false'},
                           {'SSHConfig': {'RemoteUsername': 'root', 'Port': 1}}):
                command.return_value = subprocess.CompletedProcess([], 0, stdout=json.dumps([payload | update]).encode())
                with self.subTest(update=update), self.assertRaises(entry.SetupError):
                    entry.read_machine('selected', env)
            command.return_value = subprocess.CompletedProcess([], 125, stdout=b'')
            with self.assertRaises(entry.SetupError):
                entry.read_machine('selected', env)

    def test_guest_requires_native_aarch64_rootless_local_engine(self):
        runtime = self.base
        with patch.object(guest, 'native_path', return_value=runtime), patch.object(guest.os, 'uname') as uname, \
                patch.object(guest.subprocess, 'run') as query:
            uname.return_value.sysname = 'Linux'
            uname.return_value.machine = 'aarch64'
            query.return_value = subprocess.CompletedProcess([], 0, stdout=b'true linux arm64 false\n')
            guest.require_guest(runtime)
            for wrong in (b'true linux amd64 false\n', b'false linux arm64 false\n', b'true linux arm64 true\n'):
                query.return_value = subprocess.CompletedProcess([], 0, stdout=wrong)
                with self.assertRaises(guest.GuestError):
                    guest.require_guest(runtime)
            uname.return_value.machine = 'x86_64'
            with self.assertRaises(guest.GuestError):
                guest.require_guest(runtime)

    def test_environment_and_ssh_do_not_expose_transport_controls(self):
        token = PROFILE.credential_envs[0]
        settings = {token: 'synthetic secret', PROFILE.env('ENV_VARS'):
                    'VISIBLE SSH_AUTH_SOCK XDG_RUNTIME_DIR CONTAINER_HOST BASH_ENV', 'VISIBLE': "' x\n",
                    'SSH_AUTH_SOCK': '/mac/agent.sock', 'XDG_RUNTIME_DIR': '/mac/runtime',
                    'CONTAINER_HOST': 'tcp://other', 'BASH_ENV': 'unexpected',
                    PROFILE.env('MACOS_MACHINE'): 'selected'}
        result = entry.host_overrides(settings)
        self.assertEqual(set(result), {token, 'VISIBLE', PROFILE.env('ENV_VARS')})
        command = entry.ssh_command('selected', ('core', 2222, Path('/private/key'), self.base),
                                    self.base / 'known_hosts', True, False)
        self.assertIn('-tt', command)
        self.assertIn('ClearAllForwardings=yes', command)
        self.assertIn('StrictHostKeyChecking=yes', command)
        self.assertNotIn(settings[token], ' '.join(command))

    def test_shared_project_writability_and_casefolded_parent_protection(self):
        project = self.base / 'Projects' / 'Spazî e Unicode'
        project.mkdir(parents=True)
        with patch.object(guest, 'mount_at', return_value={'fstype': 'virtiofs', 'options': 'rw,nosuid',
                                                         'target': str(project.parent)}):
            self.assertEqual(guest.shared_project(str(project)), project)
            self.assertEqual(guest.workspace_scope(project, project.parent), project.parent)
            link = project.parent / 'alias'
            link.symlink_to(project, target_is_directory=True)
            with self.assertRaises(guest.GuestError):
                guest.shared_project(str(link))
        for mount in ({'fstype': 'virtiofs', 'options': 'ro,nosuid'}, {'fstype': 'ext4', 'options': 'rw'}):
            with patch.object(guest, 'mount_at', return_value=mount), self.assertRaises(guest.GuestError):
                guest.shared_project(str(project))
        with self.assertRaises(entry.SetupError):
            entry.protects_workspace(project.parent, [self.base / 'projects' / 'entry'])
        with self.assertRaises(guest.GuestError):
            guest.protect_mac_scope(project.parent, [str(self.base / 'projects' / 'entry')])
        request = self.base / ('session-' + 'e' * 32)
        with self.assertRaises(guest.GuestError):
            guest.verify_share_marker(project, request)
        (project / ('.sandbox-macos-share-' + 'e' * 32)).write_bytes(b'sandbox-macos-share\n')
        guest.verify_share_marker(project, request)

    def test_private_stage_refuses_traversal_and_consumes_request_once(self):
        staged = self.base / 'stage'
        with self.assertRaises(guest.GuestError):
            guest.copy_inputs(staged, {'../outside': 'YQ=='})
        self.assertFalse((self.base / 'outside').exists())
        (staged / 'lock').touch()
        (staged / 'closed').touch()
        with self.assertRaisesRegex(guest.GuestError, 'expired'):
            guest.run(staged)

    def test_guest_enters_protected_release_or_reports_missing_setup(self):
        installation = self.base / 'installed'
        staged = self.base / 'request'
        staged.mkdir()
        (staged / 'lock').touch()
        (staged / 'request').write_text(json.dumps(fixture_request(self.base)))
        with patch.object(guest, 'selected_root', return_value=installation), \
                patch.object(guest, 'trusted', side_effect=lambda path: Path(path).resolve(strict=True)), \
                patch.object(guest.os, 'execve') as execute:
            with self.assertRaisesRegex(guest.GuestError, 'No managed release'):
                guest.run(staged)
            execute.assert_not_called()
            release = installation / 'releases' / 'first'
            bootstrap = release / 'launcher/macos/guest.py'
            bootstrap.parent.mkdir(parents=True)
            bootstrap.touch()
            (installation / 'current').symlink_to(release)
            guest.run(staged)
            self.assertEqual(execute.call_args.args[1][-3:], [str(bootstrap), 'consume', str(staged)])

    def test_disconnect_signals_only_the_recorded_guest_owner(self):
        if not hasattr(os, 'pidfd_open'):
            self.skipTest('the runner lacks pidfd support')
        child = subprocess.Popen([sys.executable, '-IBc', 'import time; time.sleep(20)'])
        self.addCleanup(lambda: (child.kill(), child.wait()) if child.poll() is None else None)
        (self.base / 'owner').write_text(f'{child.pid} 0\n')
        guest.cancel_owner(self.base)
        self.assertIsNone(child.poll())
        (self.base / 'owner').write_text(f'{child.pid} {guest.proc_stamp(child.pid)}\n')
        guest.cancel_owner(self.base)
        self.assertEqual(child.wait(timeout=2), -signal.SIGHUP)

    def test_setup_staging_is_private_and_cleaned_on_closed_lease(self):
        runtime = self.base / 'runtime'
        runtime.mkdir(mode=0o700)
        directory = runtime / ('session-' + 'e' * 32)
        (self.base / ('.sandbox-macos-share-' + 'e' * 32)).write_bytes(b'sandbox-macos-share\n')
        value = fixture_request(self.base, args=['--container-setup'], files={'agent/profile.json': 'e30='})
        raw = json.dumps(value).encode() + b'\n'
        incoming, outgoing = io.BytesIO(raw), io.BytesIO()
        with patch.object(guest, 'require_guest'), patch.object(guest, 'shared_project', return_value=self.base), \
                patch.object(guest.sys, 'stdin') as stdin, patch.object(guest.sys, 'stdout') as stdout, \
                patch.object(guest, 'cancel_owner') as cancel:
            def confirm(staged):
                self.assertEqual((staged / 'source/agent/profile.json').read_bytes(), b'{}')
                self.assertEqual((staged / 'request').stat().st_mode & 0o777, 0o600)
            stdin.buffer, stdout.buffer = incoming, outgoing
            cancel.side_effect = confirm
            old_umask = os.umask(0o077)
            try:
                guest.prepare(directory)
            finally:
                os.umask(old_umask)
        self.assertEqual(outgoing.getvalue(), b'ready\n')
        self.assertFalse(directory.exists())

    def test_pty_is_untouched_by_control_channel_and_term_closes_lease(self):
        transport = self.base / 'transport.py'
        transport.write_text(
            "import os, pathlib, shlex, struct, fcntl, termios, sys, time\n"
            "path = pathlib.Path(sys.argv[1])\n"
            "if shlex.split(sys.argv[-1])[-2] == 'prepare':\n"
            "    assert not os.isatty(0)\n"
            "    sys.stdin.buffer.readline()\n"
            "    print('ready', flush=True)\n"
            "    assert not sys.stdin.buffer.read(1)\n"
            "    path.write_text('closed')\n"
            "else:\n"
            "    assert os.isatty(0) and os.isatty(1) and sys.argv[2] == 'tty'\n"
            "    size = fcntl.ioctl(0, termios.TIOCGWINSZ, b'\\x00' * 8)\n"
            "    assert struct.unpack('HHHH', size)[:2] == (42, 110)\n"
            "    print('pty-active', flush=True)\n"
            "    time.sleep(20)\n")
        status = self.base / 'status'
        script = (
            "import sys; "
            f"sys.path.insert(0, {str(ROOT / 'launcher/macos')!r}); import entry; "
            "raise SystemExit(entry.invoke(lambda tty: [sys.executable, sys.argv[1], sys.argv[2], "
            "'tty' if tty else 'pipe'], b'{}', 'a'*32, 'fixed bootstrap', True))")
        master, slave = pty.openpty()
        self.addCleanup(os.close, master)
        self.addCleanup(os.close, slave)
        import fcntl
        import struct
        import termios
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 42, 110, 0, 0))
        child = subprocess.Popen([sys.executable, '-IBc', script, str(transport), str(status)],
                                 stdin=slave, stdout=slave, stderr=subprocess.PIPE)
        with child:
            try:
                self.assertTrue(select.select([master], [], [], 5)[0])
                self.assertIn(b'pty-active', os.read(master, 2048))
                child.terminate()
                self.assertEqual(child.wait(timeout=10), 143)
                self.assertEqual(status.read_text(), 'closed')
            finally:
                if child.poll() is None:
                    child.kill()
    def test_pipe_runs_with_one_use_control_channel_and_forwards_status(self):
        # A local executable emulates the two SSH invocations. The pipe stays
        # open as a lease and the run side reads inherited stdin independently.
        transport = self.base / 'transport.py'
        transport.write_text(
            "import json, pathlib, shlex, sys\n"
            "mode, command = shlex.split(sys.argv[-1])[-2:]\n"
            "path = pathlib.Path(sys.argv[1])\n"
            "if mode == 'prepare':\n"
            "    request = json.loads(sys.stdin.buffer.readline())\n"
            "    assert request['args'] == ['foo bar', '', '\\u03b1', '$(literal)']\n"
            "    path.write_text('request')\n"
            "    print('ready', flush=True)\n"
            "    assert not sys.stdin.buffer.read(1)\n"
            "    path.write_text('closed')\n"
            "else:\n"
            "    assert path.read_text() == 'request'\n"
            "    assert sys.stdin.buffer.read() == b'raw\\x00stdin\\n'\n"
            "    print('output')\n"
            "    print('diagnostic', file=sys.stderr)\n"
            "    sys.exit(17)\n")
        status = self.base / 'status'
        script = (
            "import sys; "
            f"sys.path.insert(0, {str(ROOT / 'launcher/macos')!r}); import entry; "
            "raise SystemExit(entry.invoke(lambda tty: [sys.executable, sys.argv[1], sys.argv[2]], "
            "sys.argv[3].encode(), 'a'*32, 'fixed bootstrap', False))")
        args = fixture_request(self.base, args=['foo bar', '', 'α', '$(literal)'])
        report = subprocess.run([sys.executable, '-IBc', script, str(transport), str(status), json.dumps(args)],
                                input=b'raw\x00stdin\n', capture_output=True, timeout=20)
        self.assertEqual(report.returncode, 17, report.stderr)
        self.assertEqual((report.stdout, report.stderr), (b'output\n', b'diagnostic\n'))
        self.assertEqual(status.read_text(), 'closed')


if __name__ == '__main__':
    unittest.main()
