#!/usr/bin/env python3
"""Tests for tools/parallel_tests.py against a synthetic tests directory."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / 'tools/parallel_tests.py'

# Outcomes of every kind; each test appends its worker's process ID to a log.
MODULES = {
    'test_alpha.py': '''
        import os, unittest
        LOG = os.environ['SYNTHETIC_LOG']

        def note(name):
            with open(LOG, 'a') as handle:
                handle.write(f'{name} {os.getpid()}\\n')

        class Plain(unittest.TestCase):
            def test_ok(self):
                note('ok')

            def test_subtests(self):
                for n in range(3):
                    with self.subTest(n=n):
                        self.assertNotEqual(n, 1)

            def test_skip(self):
                self.skipTest('not here')

            def test_error(self):
                raise RuntimeError('synthetic error')

            @unittest.expectedFailure
            def test_expected(self):
                self.fail('expected')

            @unittest.expectedFailure
            def test_unexpected(self):
                pass
        ''',
    'test_beta.py': '''
        import os, unittest
        LOG = os.environ['SYNTHETIC_LOG']

        class WithClassFixture(unittest.TestCase):
            @classmethod
            def setUpClass(cls):
                with open(LOG, 'a') as handle:
                    handle.write(f'setUpClass {os.getpid()}\\n')

            def test_one(self):
                with open(LOG, 'a') as handle:
                    handle.write(f'fixture {os.getpid()}\\n')

            test_two = test_three = test_one
        ''',
    'test_gamma.py': '''
        import atexit, os, shutil, tempfile, time, unittest
        LOG = os.environ['SYNTHETIC_LOG']
        # A private root created at import and removed at exit, like the fixture roots.
        PRIVATE = tempfile.mkdtemp(dir=os.environ['SANDBOX_TEST_TMPDIR'])
        atexit.register(shutil.rmtree, PRIVATE, True)

        class Roots(unittest.TestCase):
            def check(self):
                time.sleep(0.2)
                self.assertTrue(os.path.isdir(PRIVATE))
                with open(LOG, 'a') as handle:
                    handle.write(f'root {os.getpid()} {PRIVATE}\\n')

            test_a = test_b = test_c = test_d = test_e = test_f = check
        ''',
    'test_delta.py': '''
        import os, time, unittest
        LOG = os.environ['SYNTHETIC_LOG']

        def interval(name):
            began = time.monotonic()
            time.sleep(0.3)
            with open(LOG, 'a') as handle:
                handle.write(f'interval {name} {began} {time.monotonic()}\\n')

        class Alone(unittest.TestCase):
            run_alone = True

            def test_alone(self):
                interval('alone')

        class Busy(unittest.TestCase):
            def test_busy(self):
                interval('busy')

            test_busy_two = test_busy_three = test_busy_four = test_busy
        ''',
}


class ParallelRunnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='parallel-tests-', dir=os.environ.get('SANDBOX_TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.tests = self.base / 'tests'
        self.tests.mkdir()
        for name, text in MODULES.items():
            (self.tests / name).write_text(textwrap.dedent(text))
        self.log = self.base / 'log'
        self.env = os.environ | {'SYNTHETIC_LOG': str(self.log), 'SANDBOX_TEST_TMPDIR': str(self.base)}

    def run_tool(self, *args):
        return subprocess.run([sys.executable, '-B', str(RUNNER), '-s', str(self.tests), *args], cwd=self.base,
                              env=self.env, text=True, capture_output=True, timeout=120)

    def entries(self, kind):
        return [line.split()[1:] for line in self.log.read_text().splitlines() if line.startswith(kind + ' ')]

    def test_same_tests_and_verdict_as_unittest(self):
        serial = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover', '-s', str(self.tests)],
                                cwd=self.base, env=self.env, text=True, capture_output=True, timeout=120)
        self.log.unlink()
        result = self.run_tool('-j', '3')
        ran = re.search(r'^Ran (\d+) tests? in', serial.stderr, re.M).group(1)
        self.assertRegex(result.stdout, re.compile(rf'^Ran {ran} tests in [0-9.]+s with 3 workers$', re.M))
        # unittest: FAILED (failures=1, errors=1, skipped=1, expected failures=1, unexpected successes=1)
        verdict = re.search(r'^FAILED \((.*)\)$', serial.stderr, re.M).group(1)
        self.assertIn(f'\nFAILED ({verdict})\n', result.stdout)
        self.assertEqual(result.returncode, 1)
        self.assertNotEqual(serial.returncode, 0)

    def test_failures_report_subtests_tracebacks_and_durations(self):
        result = self.run_tool('-j', '2', 'test_alpha')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertRegex(result.stdout, r'FAIL: test_subtests \(test_alpha\.Plain[^)]*\) .*n=1')
        self.assertIn('AssertionError: 1 == 1', result.stdout)
        self.assertRegex(result.stdout, r'ERROR: test_error \(test_alpha\.Plain')
        self.assertIn('RuntimeError: synthetic error', result.stdout)
        self.assertIn('UNEXPECTED SUCCESS: test_unexpected', result.stdout)
        self.assertRegex(result.stdout, r"skip 'not here'  test_alpha\.Plain\.test_skip  \(\d+\.\d{3}s\)")
        durations = result.stdout.split('Slowest test durations\n', 1)[1].split('\n' + '-' * 70 + '\nRan', 1)[0]
        listed = [float(line.split('s  ', 1)[0]) for line in durations.splitlines()[1:]]
        self.assertEqual(len(listed), 6)
        self.assertEqual(listed, sorted(listed, reverse=True))

    def test_passing_selection_and_name_patterns(self):
        result = self.run_tool('-k', 'test_ok', '-k', 'Busy')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('Ran 5 tests in', result.stdout)
        self.assertTrue(result.stdout.endswith('\nOK\n'), result.stdout)
        result = self.run_tool('-k', 'absent')
        self.assertEqual(result.returncode, 5)
        self.assertIn('NO TESTS RAN', result.stdout)

    def test_class_fixtures_run_whole_in_one_worker(self):
        result = self.run_tool('-j', '4', 'test_beta')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        set_up, tests = self.entries('setUpClass'), self.entries('fixture')
        self.assertEqual(len(set_up), 1)
        self.assertEqual(len(tests), 3)
        self.assertEqual({pid for pid, in tests}, {set_up[0][0]})

    def test_workers_are_new_interpreters_with_private_import_fixtures(self):
        result = self.run_tool('-j', '3', 'test_gamma')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        roots = self.entries('root')
        self.assertEqual(len(roots), 6)
        by_pid = {}
        for pid, root in roots:
            by_pid.setdefault(pid, set()).add(root)
        self.assertGreater(len(by_pid), 1, roots)
        self.assertTrue(all(len(paths) == 1 for paths in by_pid.values()), roots)
        self.assertEqual(len({path for paths in by_pid.values() for path in paths}), len(by_pid))
        self.assertNotIn(str(os.getpid()), by_pid)
        # Each worker removed its own root when it exited.
        self.assertFalse(any(Path(root).exists() for _, root in roots))

    def test_run_alone_class_runs_after_the_others_without_overlap(self):
        result = self.run_tool('-j', '4', 'test_delta')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        intervals = {name: [] for name in ('alone', 'busy')}
        for name, began, ended in self.entries('interval'):
            intervals[name].append((float(began), float(ended)))
        self.assertEqual(len(intervals['busy']), 4)
        (alone_began, _), = intervals['alone']
        self.assertTrue(all(ended <= alone_began for _, ended in intervals['busy']), intervals)
        lines = result.stdout.split('\nSlowest test durations\n', 1)[0].splitlines()
        self.assertGreater(next(i for i, l in enumerate(lines) if 'Alone.test_alone' in l),
                           max(i for i, l in enumerate(lines) if '.Busy.' in l))

    def test_killed_worker_leaves_its_test_unfinished_and_fails(self):
        (self.tests / 'test_epsilon.py').write_text(textwrap.dedent('''
            import os, signal, unittest

            class Killer(unittest.TestCase):
                def test_killed(self):
                    os.kill(os.getpid(), signal.SIGKILL)

                def test_after(self):
                    pass
            '''))
        result = self.run_tool('-j', '1', 'test_epsilon')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('UNFINISHED  test_epsilon.Killer.test_killed  (worker exit status -9)', result.stdout)
        self.assertRegex(result.stdout, r'ok  test_epsilon\.Killer\.test_after')
        self.assertIn('FAILED (unfinished=1)', result.stdout)

    def test_environment_reaches_workers_and_skips_match(self):
        (self.tests / 'test_zeta.py').write_text(textwrap.dedent('''
            import os, unittest

            @unittest.skipUnless(os.environ.get('SYNTHETIC_OPT_IN') == '1', 'opt-in')
            class OptIn(unittest.TestCase):
                def test_value(self):
                    self.assertEqual(os.environ['SYNTHETIC_VALUE'], 'a b\\nc')
            '''))
        self.env['SYNTHETIC_VALUE'] = 'a b\nc'
        result = self.run_tool('test_zeta')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("skip 'opt-in'", result.stdout)
        self.assertIn('OK (skipped=1)', result.stdout)
        self.env['SYNTHETIC_OPT_IN'] = '1'
        result = self.run_tool('test_zeta')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(result.stdout.endswith('\nOK\n'), result.stdout)

    def test_import_failure_is_an_error(self):
        (self.tests / 'test_broken.py').write_text('import module_that_does_not_exist\n')
        result = self.run_tool('test_broken')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("ModuleNotFoundError: No module named 'module_that_does_not_exist'", result.stdout)
        self.assertIn('FAILED (errors=1)', result.stdout)


if __name__ == '__main__':
    unittest.main()
