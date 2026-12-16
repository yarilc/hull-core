"""Credential-free checks for tools/release-run.sh, with stub podman, Python and checkout tools.

Reference-only, like tests/test_adoption_run.py, whose stub style it follows.
Each case uses a disposable checkout at an annotated hull-ref-2 tag, with stub
tools/select-tests.py, hull-core.sh, tests/run-runtime.sh and lint tool. The
stubs need executable storage: HULL_TEST_TMPDIR overrides the temporary
directory when /tmp is mounted noexec.
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_propagate as base  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RUNNER_TOOL = ROOT / 'tools/release-run.sh'
GUIDELINES = 'python3 -I tools/parity.py check block section'
CHECKLIST = '\n'.join('\t'.join(line) for line in (
    ('image', 'runtime', 'localhost/hull-core:latest'),
    ('image', 'toolchain', 'localhost/hull-core-guard-toolchain:development'),
    ('prepare', 'engine', 'podman build --pull=never --tag localhost/hull-core-engine:latest launcher/engine'),
    ('unit', 'unit', 'python3 -B tools/parallel_tests.py'),
    ('lint', 'shellcheck', 'bash tools/shellcheck.sh .'),
    ('check', 'diff', 'git diff --check'),
    ('workspace', 'guidelines', GUIDELINES),
    ('mode', 'setup-runtime', 'bash tests/run-runtime.sh --setup-runtime'),
    ('mode', 'runtime', 'bash tests/run-runtime.sh'),
    ('mode', 'mux', 'bash tests/run-runtime.sh --mux'),
    ('mode', 'network', 'bash tests/run-runtime.sh --network'),
    ('manual', 'macos', 'verify setup and launch on Apple Silicon'),
    ('manual', 'windows', 'run tools/windows-validate.ps1 on Windows PowerShell 5.1'),
)) + '\n'
# The checkout's selector: the full tier's checklist, whatever the arguments.
SELECTOR = f"""import os, sys
with open(os.environ['STUB_LOG'], 'a') as log:
    log.write('select-tests ' + ' '.join(sys.argv[1:]) + '\\n')
sys.stdout.write({CHECKLIST!r})
"""
# --hull-build; STUB_RUNTIME_FAIL=1 fails it.
ENTRY = r"""#!/usr/bin/env bash
printf 'hull-core.sh %s network=%s maintenance=%s\n' "$*" "${HULL_CORE_NETWORK:-}" "${HULL_CORE_MAINTENANCE:-}" >> "$STUB_LOG"
exit "${STUB_RUNTIME_FAIL:-0}"
"""
LINT = r"""#!/usr/bin/env bash
printf 'shellcheck %s\n' "$*" >> "$STUB_LOG"
"""
# The runner modes print unittest's form. STUB_FAIL names a failing mode.
RUNNER = r"""#!/usr/bin/env bash
printf 'runner %s\n' "$*" >> "$STUB_LOG"
mode=${1:-runtime}
mode=${mode#--}
echo "test_x (tests.m.C.test_x) ... ok"
echo "test_y (tests.m.C.test_y) ... skipped 'opt-in check'"
if [[ "$mode" == "${STUB_FAIL:-none}" ]]; then
    printf '\nFAILED (failures=1)\n'
    exit 1
fi
printf '\nOK (skipped=1)\n'
"""
# tools/parallel_tests.py's form, from the host Python or from the runtime
# image. STUB_UNPREPARED=1 adds a skip for an image not prepared.
UNIT_OUTPUT = r"""printf 'ok  test_a.T.test_a  (0.010s)\n'
printf "skip 'opt-in check'  test_a.T.test_skip  (0.001s)\n"
if [[ "${STUB_UNPREPARED:-0}" == 1 ]]; then
    printf "skip 'prepare docker.io/library/alpine in the engine first'  test_b.T.test_b  (0.001s)\n"
fi
printf -- '----------------------------------------------------------------------\n'
printf 'Ran 2 tests in 0.100s with 4 workers\n\nOK (skipped=1)\n'
"""
# Every call is appended to $STUB_LOG. STUB_GUARD_FAIL=1 fails the guard
# toolchain build.
PODMAN = r"""#!/usr/bin/env bash
printf 'podman %s\n' "$*" >> "$STUB_LOG"
case "$1 ${2:-}" in
    'image inspect') echo "sha256:id-${!#}" ;;
    'images '*) echo 'localhost/hull-core:latest' ;;
    'build '*)
        if [[ "$*" == *guard-build.Containerfile* && "${STUB_GUARD_FAIL:-0}" == 1 ]]; then
            echo 'Error: base image not known' >&2
            exit 125
        fi
        echo 'sha256:feed' ;;
    'run '*)
""" + UNIT_OUTPUT + r"""        ;;
    *) echo "podman stub: $*" ;;
esac
"""
# The host Python: -c answers the version check (STUB_OLD=1 for Python 3.9).
PYTHON = r"""#!/usr/bin/env bash
if [[ "$1" == -c ]]; then exit "${STUB_OLD:-0}"; fi
if [[ "$1" == --version ]]; then
    [[ "${STUB_OLD:-0}" == 1 ]] && echo 'Python 3.9.18' || echo 'Python 3.12.3'
    exit 0
fi
printf 'python %s tmpdir=%s\n' "$*" "$HULL_TEST_TMPDIR" >> "$STUB_LOG"
[[ -d "$HULL_TEST_TMPDIR" ]] && echo 'private storage present' >> "$STUB_LOG"
""" + UNIT_OUTPUT


class ReleaseRun(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='release-run-', dir=os.environ.get('HULL_TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        base_dir = Path(self.tmp.name)
        # No toolchain kit checkout sits beside the fixture checkout.
        self.checkout, self.home = base_dir / 'checkout', base_dir / 'home'
        self.stubs, self.log = base_dir / 'stubs', base_dir / 'stub.log'
        for path in (self.checkout, self.home, self.stubs):
            path.mkdir()
        base.git(self.checkout, 'init', '-q', '-b', 'main')
        base.git(self.checkout, 'config', 'user.email', 'test@example.invalid')
        base.git(self.checkout, 'config', 'user.name', 'Test')
        base.write(self.checkout, {
            'tools/select-tests.py': SELECTOR, 'tools/shellcheck.sh': LINT, 'hull-core.sh': ENTRY,
            'tests/run-runtime.sh': RUNNER, 'network/guard-build.Containerfile': 'FROM scratch\n',
            'launcher/engine/Containerfile': 'FROM scratch\n'})
        for name in ('hull-core.sh', 'tests/run-runtime.sh', 'tools/shellcheck.sh'):
            (self.checkout / name).chmod(0o755)
        self.commit('release')
        self.tag('hull-ref-2')
        for name, text in (('podman', PODMAN), ('python', PYTHON)):
            (self.stubs / name).write_text(text)
            (self.stubs / name).chmod(0o755)

    def commit(self, message):
        base.git(self.checkout, 'add', '-A')
        base.git(self.checkout, 'commit', '-q', '--allow-empty', '-m', message)

    def tag(self, name, annotated=True):
        base.git(self.checkout, 'tag', *(('-a', '-m', name) if annotated else ()), name)

    def head(self):
        return base.git(self.checkout, 'rev-parse', 'HEAD').strip()

    def run_tool(self, *args, tag='hull-ref-2', **env):
        status, head = base.git(self.checkout, 'status', '--porcelain'), self.head()
        values = dict(os.environ, HOME=str(self.home), PATH=f'{self.stubs}:{os.environ["PATH"]}',
                      STUB_LOG=str(self.log), HULL_RELEASE_CHECKOUT=str(self.checkout),
                      HULL_RELEASE_HOST_PYTHON=str(self.stubs / 'python'), HULL_RELEASE_MIN_FREE_KIB='0')
        values.update(env)
        result = subprocess.run(['bash', str(RUNNER_TOOL), *args, *((tag,) if tag else ())],
                                capture_output=True, text=True, env=values, timeout=120)
        # The runner never changes the checkout.
        self.assertEqual(base.git(self.checkout, 'status', '--porcelain'), status)
        self.assertEqual(self.head(), head)
        return result

    def runs(self):
        return sorted(path for path in self.home.glob('sbx-logs-*') if path.is_dir())

    def calls(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def summary(self, logs=None):
        return ((logs or self.runs()[-1]) / 'summary.txt').read_text()

    def test_tag_gate_refuses_before_anything_runs(self):
        def lightweight():
            self.tag('hull-ref-3', annotated=False)
            return 'hull-ref-3', 'not an annotated tag'

        def moved():
            self.commit('later')
            return 'hull-ref-2', 'run git switch --detach hull-ref-2'

        def untracked():
            (self.checkout / 'notes.txt').write_text('x\n')
            return 'hull-ref-2', '?? notes.txt'

        def malformed():
            self.tag('hull-ref-02')
            return 'hull-ref-02', 'not a release tag name'

        def missing():
            return 'hull-ref-9', 'not an annotated tag'

        for case in (lightweight, moved, untracked, malformed, missing):
            with self.subTest(case=case.__name__):
                tag, message = case()
                commit = base.git(self.checkout, 'rev-parse', tag + '^{commit}').strip() if case is moved else ''
                result = self.run_tool(tag=tag)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn(message, result.stderr)
                if case is moved:
                    self.assertIn(self.head(), result.stderr)
                    self.assertIn(commit, result.stderr)
                self.assertEqual(self.runs(), [])
                self.assertEqual(list(self.home.iterdir()), [])
                self.assertEqual(self.calls(), [])
                base.git(self.checkout, 'reset', '-q', '--hard', 'hull-ref-2')
                base.git(self.checkout, 'clean', '-qfd')
        result = self.run_tool(tag=None)
        self.assertEqual(result.returncode, 2)
        self.assertIn('Usage: bash tools/release-run.sh [--only <name>[,<name>...]] <tag>', result.stderr)
        self.assertIn('git switch --detach <tag>', result.stderr)

    def test_full_run(self):
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        (logs,) = self.runs()
        host = subprocess.run(['hostname', '-s'], capture_output=True, text=True).stdout.strip()
        self.assertTrue(logs.name.startswith(f'sbx-logs-hull-core-hull-ref-2-{host}-'), logs.name)
        self.assertTrue(Path(str(logs) + '.tar.gz').is_file())
        self.assertEqual((logs / 'checklist.txt').read_text(), CHECKLIST)
        for name in ('env.txt', 'images-before.txt', 'images-after.txt', 'build-runtime.log', 'build-toolchain.log',
                     'build-engine.log', 'unit.log', 'shellcheck.log', 'diff.log', 'setup-runtime.log', 'runtime.log',
                     'mux.log', 'network.log', 'tags-diff.txt'):
            self.assertTrue((logs / name).is_file(), name)
        self.assertFalse((logs / 'guidelines.log').exists())
        env = (logs / 'env.txt').read_text()
        self.assertIn('tag: hull-ref-2', env)
        self.assertIn(f'commit: {self.head()}', env)
        summary = self.summary(logs)
        # The builds, in order, with their IDs, before the first entry.
        expected = ['build runtime exit=0', 'image runtime: sha256:id-localhost/hull-core:latest',
                    'build toolchain exit=0', 'image toolchain: sha256:id-localhost/hull-core-guard-toolchain:development',
                    'build engine exit=0', 'image engine: sha256:id-localhost/hull-core-engine:latest',
                    'unit exit=0 OK (skipped=1) (host Python 3.12.3)']
        lines = summary.splitlines()
        self.assertEqual(lines[:len(expected)], expected)
        for line in ('  skipped: test_a.T.test_skip: opt-in check',
                     'shellcheck exit=0 no result line', 'diff exit=0 no result line',
                     f'workspace: guidelines: {GUIDELINES} (not run)',
                     'setup-runtime exit=0 OK (skipped=1)', 'setup-runtime tags: equal before and after',
                     '  skipped: test_y (tests.m.C.test_y): opt-in check',
                     'runtime exit=0 OK (skipped=1)', 'mux exit=0 OK (skipped=1)', 'network exit=0 OK (skipped=1)',
                     'manual: verify setup and launch on Apple Silicon (not run)',
                     'manual: run tools/windows-validate.ps1 on Windows PowerShell 5.1 (not run)',
                     'result: passed', f'archive: {logs}.tar.gz'):
            self.assertIn(line, lines)
        calls = self.calls()
        self.assertEqual(calls[0], 'select-tests --full --checklist')
        builds = [call for call in calls if call.startswith(('hull-core.sh', 'podman build'))]
        self.assertEqual(builds, [
            'hull-core.sh --hull-build network=unrestricted maintenance=1',
            'podman build --pull=never --tag localhost/hull-core-guard-toolchain:development '
            '--file network/guard-build.Containerfile network',
            'podman build --pull=never --tag localhost/hull-core-engine:latest launcher/engine'])
        entries = [call for call in calls if call.startswith(('python ', 'shellcheck ', 'runner '))]
        self.assertEqual([call.split(' tmpdir=')[0] for call in entries], [
            'python -B tools/parallel_tests.py', 'shellcheck .', 'runner --setup-runtime', 'runner ',
            'runner --mux', 'runner --network'])
        self.assertLess(calls.index(builds[-1]), calls.index(entries[0]))
        private = entries[0].split('tmpdir=')[1]
        self.assertTrue(private.startswith(str(self.home / '.sbx-test-')), private)
        self.assertIn('private storage present', calls)
        self.assertFalse(Path(private).exists())
        self.assertFalse([call for call in calls if call.startswith(('podman rmi', 'podman rm ', 'podman pull'))])

    def test_failed_guard_build_runs_no_entry(self):
        result = self.run_tool(STUB_GUARD_FAIL='1')
        self.assertEqual(result.returncode, 1)
        (logs,) = self.runs()
        self.assertTrue(Path(str(logs) + '.tar.gz').is_file())
        summary = self.summary(logs)
        self.assertIn('build toolchain exit=125, see build-toolchain.log\n', summary)
        self.assertIn('Error: base image not known', (logs / 'build-toolchain.log').read_text())
        self.assertIn('builds failed: no entry run\n', summary)
        self.assertIn('result: failed\n', summary)
        self.assertNotIn('image toolchain:', summary)
        self.assertFalse([call for call in self.calls() if call.startswith(('python ', 'runner ', 'shellcheck '))])

    def test_low_free_space_builds_nothing(self):
        result = self.run_tool(HULL_RELEASE_MIN_FREE_KIB=str(10 ** 15))
        self.assertEqual(result.returncode, 1)
        (logs,) = self.runs()
        self.assertTrue(Path(str(logs) + '.tar.gz').is_file())
        summary = self.summary(logs)
        self.assertIn('KiB free in', summary)
        self.assertIn('preflight failed: nothing built or run\n', summary)
        self.assertFalse([call for call in self.calls()
                          if call.startswith(('hull-core.sh', 'podman build', 'python ', 'runner '))])

    def test_old_host_python_runs_the_unit_tests_in_the_runtime_image(self):
        result = self.run_tool('--only', 'unit', STUB_OLD='1')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        summary = self.summary()
        self.assertIn('unit exit=0 OK (skipped=1) (runtime image localhost/hull-core:latest '
                      '(host Python 3.9.18 is older than 3.11))\n', summary)
        run = next(call for call in self.calls() if call.startswith('podman run '))
        self.assertIn('--network=none', run)
        self.assertIn(f'--volume {self.checkout}:{self.checkout} --workdir {self.checkout}', run)
        self.assertTrue(run.endswith('--env HULL_TEST_TMPDIR=/hull-test-tmp --entrypoint python3 '
                                     'localhost/hull-core:latest -B tools/parallel_tests.py'), run)
        self.assertFalse([call for call in self.calls() if call.startswith('python ')])

    def test_failing_mode_does_not_stop_the_later_ones(self):
        result = self.run_tool(STUB_FAIL='mux')
        self.assertEqual(result.returncode, 1)
        lines = self.summary().splitlines()
        self.assertIn('mux exit=1 FAILED (failures=1)', lines)
        self.assertGreater(lines.index('network exit=0 OK (skipped=1)'), lines.index('mux exit=1 FAILED (failures=1)'))
        self.assertIn('result: failed', lines)

    def test_skip_for_an_image_not_prepared_fails_the_run(self):
        result = self.run_tool(STUB_UNPREPARED='1')
        self.assertEqual(result.returncode, 1)
        summary = self.summary()
        self.assertIn('  NOT PREPARED: test_b.T.test_b: prepare docker.io/library/alpine in the engine first\n', summary)
        self.assertIn('unit exit=0 OK (skipped=1)', summary)
        self.assertIn('result: failed\n', summary)

    def test_second_run_writes_a_new_archive(self):
        self.assertEqual(self.run_tool().returncode, 0)
        (first,) = self.runs()
        archive = Path(str(first) + '.tar.gz')
        before = archive.read_bytes()
        self.assertEqual(self.run_tool().returncode, 0)
        runs = self.runs()
        self.assertEqual(len(runs), 2)
        self.assertTrue(all(Path(str(path) + '.tar.gz').is_file() for path in runs))
        self.assertEqual(archive.read_bytes(), before)

    def test_only_reruns_chosen_entries_after_the_builds(self):
        result = self.run_tool('--only', 'network')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        (logs,) = self.runs()
        self.assertEqual(sorted(path.name for path in logs.glob('*.log')),
                         ['build-engine.log', 'build-runtime.log', 'build-toolchain.log', 'network.log'])
        calls = self.calls()
        self.assertEqual([call for call in calls if call.startswith(('runner ', 'python ', 'shellcheck '))],
                         ['runner --network'])
        self.assertEqual(len([call for call in calls if call.startswith(('hull-core.sh', 'podman build'))]), 3)
        self.assertIn('only: network', (logs / 'env.txt').read_text())
        self.log.unlink()
        result = self.run_tool('--only', 'network,bogus')
        self.assertEqual(result.returncode, 2)
        self.assertIn('no checklist entry bogus', result.stderr)
        self.assertIn('unit shellcheck diff setup-runtime runtime mux network', result.stderr)
        self.assertEqual(len(self.runs()), 1)
        self.assertEqual(self.calls(), ['select-tests --full --checklist'])


if __name__ == '__main__':
    unittest.main()
