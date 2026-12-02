#!/usr/bin/env python3
"""Run the unit test modules in parallel worker processes.

Usage (from the repository root):

    python3 -B tools/parallel_tests.py [-j N] [-s DIR] [-p PATTERN] [-k PATTERN]
                                       [--durations N] [NAME ...]

The selection follows `python3 -m unittest`: NAME is a module, class or test
name relative to the start directory (default: this checkout's tests), and
without names every module matching PATTERN (default test_*.py) is discovered.
-k selects test methods and classes by substring or fnmatch pattern.

Each worker is a new interpreter started with the runner's interpreter flags
(never a fork), so fixtures a test module creates when imported stay private to
the worker. A free worker takes the next unit: a single test, or a whole class
when the class or its module has class- or module-level fixtures. Classes with
`run_alone = True` run after every other test has finished, one at a time.

The report lists each result as it arrives, then failures and errors with
their tracebacks, tests left unfinished by a worker that stopped, the slowest
tests and the totals. The exit status is 0 when every test passed or skipped,
5 when no test ran, and 1 otherwise. Only the standard library is used; Python
3.9 or later.
"""
import argparse
import json
import os
from pathlib import Path
import selectors
import subprocess
import sys
import time
import unittest

DEFAULT_START = Path(__file__).resolve().parents[1] / 'tests'
FIXTURE_HOOKS = ('setUpClass', 'tearDownClass')
MODULE_HOOKS = ('setUpModule', 'tearDownModule')


def load(start, pattern, patterns, names):
    """The selection as `python3 -m unittest` loads it, flattened to tests."""
    start = str(Path(start).resolve())
    if start not in sys.path:
        sys.path.insert(0, start)
    loader = unittest.TestLoader()
    if patterns:
        loader.testNamePatterns = [p if '*' in p else f'*{p}*' for p in patterns]
    suite = loader.loadTestsFromNames(names) if names else loader.discover(start, pattern, top_level_dir=start)
    tests = []

    def flatten(item):
        if isinstance(item, unittest.TestSuite):
            for child in item:
                flatten(child)
        else:
            tests.append(item)
    flatten(suite)
    return tests


def has_fixtures(test):
    cls = type(test)
    for name in FIXTURE_HOOKS:
        own = getattr(cls, name)
        if getattr(own, '__func__', own) is not getattr(unittest.TestCase, name).__func__:
            return True
    module = sys.modules.get(cls.__module__)
    return any(hasattr(module, name) for name in MODULE_HOOKS)


def plan(tests):
    """Units of test IDs: parallel units (fixture groups first), then run-alone units."""
    groups, singles, alone, seen = {}, [], {}, set()
    for test in tests:
        test_id = test.id()
        if test_id in seen:
            raise SystemExit(f'parallel_tests: duplicate test ID {test_id}')
        seen.add(test_id)
        cls = type(test)
        key = (cls.__module__, cls.__qualname__)
        if getattr(cls, 'run_alone', False) is True:
            alone.setdefault(key, []).append(test_id)
        elif has_fixtures(test):
            groups.setdefault(key, []).append(test_id)
        else:
            singles.append([test_id])
    ordered = sorted(groups.values(), key=len, reverse=True) + singles
    return ordered, list(alone.values())


class Collector(unittest.TestResult):
    """Records outcomes, durations and formatted problems in plain data."""

    def __init__(self):
        super().__init__()
        self.records, self.problems, self.started = [], [], {}

    def startTest(self, test):
        super().startTest(test)
        self.started[test.id()] = time.monotonic()

    def stopTest(self, test):
        super().stopTest(test)
        began = self.started.pop(test.id(), None)
        for record in self.records:
            if record['id'] == test.id() and record['duration'] is None:
                record['duration'] = time.monotonic() - began if began is not None else 0.0
                break

    def record(self, test, outcome, detail=''):
        for record in self.records:
            if record['id'] == test.id():
                # A failed subtest marks its test; a later success keeps it failed.
                if outcome != 'ok' and record['outcome'] == 'ok':
                    record['outcome'] = outcome
                return
        self.records.append({'id': test.id(), 'outcome': outcome, 'detail': detail, 'duration': None})

    def problem(self, kind, test, err):
        self.problems.append({'kind': kind, 'id': str(test), 'trace': self._exc_info_to_string(err, test)})

    def addSuccess(self, test):
        super().addSuccess(test)
        self.record(test, 'ok')

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.problem('FAIL', test, err)
        self.record(test, 'FAIL')

    def addError(self, test, err):
        super().addError(test, err)
        self.problem('ERROR', test, err)
        if isinstance(test, unittest.TestCase):
            self.record(test, 'ERROR')

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None:
            failed = issubclass(err[0], test.failureException)
            self.problem('FAIL' if failed else 'ERROR', subtest, err)
            self.record(test, 'FAIL' if failed else 'ERROR')

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.record(test, 'skip', reason)

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self.record(test, 'expected failure')

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self.problems.append({'kind': 'UNEXPECTED SUCCESS', 'id': str(test), 'trace': ''})
        self.record(test, 'unexpected success')

    def summary(self):
        for record in self.records:
            if record['duration'] is None:
                record['duration'] = 0.0
        return {'records': self.records, 'problems': self.problems, 'run': self.testsRun,
                'failures': len(self.failures), 'errors': len(self.errors), 'skipped': len(self.skipped),
                'expected': len(self.expectedFailures), 'unexpected': len(self.unexpectedSuccesses)}


def worker(args):
    """Run the units sent on the command descriptor; answer on the result descriptor."""
    commands = os.fdopen(args.worker[0], 'r', encoding='utf-8')
    results = os.fdopen(args.worker[1], 'w', encoding='utf-8')
    for descriptor in args.worker:
        os.set_inheritable(descriptor, False)
    tests = {test.id(): test for test in load(args.start_dir, args.pattern, args.k, args.names)}
    for line in commands:
        result = Collector()
        unittest.TestSuite([tests[test_id] for test_id in json.loads(line)]).run(result)
        results.write(json.dumps(result.summary()) + '\n')
        results.flush()
    return 0


class Worker:
    """One spawned worker process and the unit it is running."""

    def __init__(self, argv):
        command_read, self.command = os.pipe()
        self.result, result_write = os.pipe()
        self.process = subprocess.Popen(
            [sys.executable, *subprocess._args_from_interpreter_flags(), os.path.abspath(__file__),
             '--worker', str(command_read), str(result_write), *argv],
            stdin=subprocess.DEVNULL, pass_fds=(command_read, result_write))
        os.close(command_read)
        os.close(result_write)
        self.unit, self.buffer = None, b''

    def send(self, unit):
        self.unit = unit
        os.write(self.command, (json.dumps(unit) + '\n').encode())

    def close(self):
        for descriptor in (self.command, self.result):
            try:
                os.close(descriptor)
            except OSError:
                pass
        try:
            self.process.wait(timeout=30)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()


class Report:
    def __init__(self):
        self.records, self.problems, self.unfinished = [], [], []
        self.totals = dict.fromkeys(('run', 'failures', 'errors', 'skipped', 'expected', 'unexpected'), 0)

    def add(self, summary):
        for key in self.totals:
            self.totals[key] += summary[key]
        self.problems.extend(summary['problems'])
        for record in summary['records']:
            self.records.append(record)
            detail = f" {record['detail']!r}" if record['detail'] else ''
            print(f"{record['outcome']}{detail}  {record['id']}  ({record['duration']:.3f}s)", flush=True)

    def lost(self, unit, status):
        self.unfinished.append((unit, status))
        for test_id in unit:
            print(f'UNFINISHED  {test_id}  (worker exit status {status})', flush=True)


def run_units(units, jobs, argv, report):
    """Run units on up to `jobs` workers; a worker that stops is replaced."""
    pending, workers = list(units), []
    selector = selectors.DefaultSelector()

    def start():
        process = Worker(argv)
        selector.register(process.result, selectors.EVENT_READ, process)
        workers.append(process)
        return process

    def assign(process):
        if pending:
            process.send(pending.pop(0))
        else:
            process.unit = None

    try:
        for _ in range(min(jobs, len(pending))):
            assign(start())
        while any(process.unit is not None for process in workers):
            for key, _ in selector.select():
                process = key.data
                chunk = os.read(process.result, 1 << 16)
                if not chunk:
                    selector.unregister(process.result)
                    workers.remove(process)
                    process.close()
                    if process.unit is not None:
                        report.lost(process.unit, process.process.returncode)
                    if pending:
                        assign(start())
                    continue
                process.buffer += chunk
                while b'\n' in process.buffer:
                    line, process.buffer = process.buffer.split(b'\n', 1)
                    report.add(json.loads(line))
                    assign(process)
    finally:
        for process in workers:
            selector.unregister(process.result)
            process.close()
        selector.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('-j', '--jobs', type=int, default=min(4, os.cpu_count() or 1),
                        help='worker processes (default: CPU count, at most 4)')
    parser.add_argument('-s', '--start-dir', default=str(DEFAULT_START), help='directory of the test modules')
    parser.add_argument('-p', '--pattern', default='test_*.py', help='module pattern for discovery')
    parser.add_argument('-k', action='append', default=[], help='select tests matching this pattern')
    parser.add_argument('--durations', type=int, default=10, help='slowest tests to list (default: 10)')
    parser.add_argument('--worker', nargs=2, type=int, help=argparse.SUPPRESS)
    parser.add_argument('names', nargs='*', help='modules, classes or tests to run')
    args = parser.parse_args(argv)
    if args.worker:
        return worker(args)
    if args.jobs < 1:
        parser.error('-j must be at least 1')
    started = time.monotonic()
    tests = load(args.start_dir, args.pattern, args.k, args.names)
    units, alone = plan(tests)
    forwarded = ['-s', args.start_dir, '-p', args.pattern, *[f'-k{p}' for p in args.k], '--', *args.names]
    report = Report()
    run_units(units, args.jobs, forwarded, report)
    for unit in alone:
        run_units([unit], 1, forwarded, report)
    wall = time.monotonic() - started

    for item in report.problems:
        print('=' * 70)
        print(f"{item['kind']}: {item['id']}")
        print('-' * 70)
        print(item['trace'].rstrip('\n'))
    for unit, status in report.unfinished:
        print('=' * 70)
        print(f'UNFINISHED (worker exit status {status}):')
        print('\n'.join(unit))
    if args.durations and report.records:
        print('\nSlowest test durations')
        print('-' * 70)
        for record in sorted(report.records, key=lambda r: r['duration'], reverse=True)[:args.durations]:
            print(f"{record['duration']:.3f}s  {record['id']}")
    totals = report.totals
    unfinished = sum(len(unit) for unit, _ in report.unfinished)
    print('-' * 70)
    print(f"Ran {totals['run']} test{'s' if totals['run'] != 1 else ''} in {wall:.3f}s "
          f"with {args.jobs} worker{'s' if args.jobs != 1 else ''}")
    details = [f'{name}={totals[key]}' for name, key in (
        ('failures', 'failures'), ('errors', 'errors'), ('skipped', 'skipped'),
        ('expected failures', 'expected'), ('unexpected successes', 'unexpected')) if totals[key]]
    if unfinished:
        details.append(f'unfinished={unfinished}')
    failed = totals['failures'] or totals['errors'] or totals['unexpected'] or unfinished
    if totals['run'] == 0 and not failed:
        print('\nNO TESTS RAN')
        return 5
    print(('\nFAILED' if failed else '\nOK') + (f" ({', '.join(details)})" if details else ''))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
