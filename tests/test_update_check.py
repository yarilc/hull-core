"""Exercise the reference update checker with local Git workspaces and synthetic answers."""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sandbox_profile import test_setting  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools/update-check.py'
CORE = 'hull-core'
# Test helpers that hold pins of the inventory. The selector runs the test modules that name a
# helper, so naming each one here runs the coverage guard when it changes.
PINNED_HELPERS = ('tests/systemd-sample.x86_64.Containerfile', 'tests/systemd-sample.aarch64.Containerfile',
                  'tests/mirror_rpm_runtime.py')
PRODUCTS = [CORE, *(f'hull-fixture-{n}' for n in range(1, 7))]
KIT = 'fixture-toolchain'
DIGEST = 'sha256:' + 'a' * 64
OLDER = 'sha256:' + 'b' * 64
AMD64 = 'sha256:' + 'c' * 64
ARM64 = 'sha256:' + 'd' * 64
COMMIT = 'f' * 40
VERSION_PATTERN = r'^ARG TOOL_VERSION=(?P<pin>[^\s]+)$'
IMAGE_PATTERN = r'^FROM example:24@(?P<pin>sha256:[0-9a-f]{64})$'


def location(repo, path, form, pattern, owner=True):
    return dict(repo=repo, path=path, form=form, owner=owner, pattern=pattern)


def item(input_id, group, locations, support=None):
    return {
        'id': input_id,
        'name': input_id,
        'group': group,
        'table': 'Fixture inputs',
        'sources': [{'kind': 'npm', 'package': '@fixture/tool'}],
        'line': 'stable',
        'notes': ['https://fixture.test/releases'],
        'support': {'end': None, 'reason': 'No published support period'} if support is None else support,
        'locations': locations,
    }


class FixtureWorkspace(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='update-check-', dir=test_setting('TEST_TMPDIR'))
        self.addCleanup(tmp.cleanup)
        self.workspace = Path(tmp.name)
        self.inventory_path = self.workspace / 'update-inputs.json'
        self.inventory = {
            'schema': 1,
            'repositories': {'products': PRODUCTS, 'kits': [KIT]},
            'sources': {'npm': {'hosts': ['registry.npmjs.org']}},
            'scan': {
                'patterns': [
                    {'name': 'image', 'regex': r'(?<=@)sha256:[0-9a-f]{64}'},
                    {'name': 'version', 'regex': r'(?<=^ARG TOOL_VERSION=)[^\s]+'},
                    {'name': 'action', 'regex': r'(?<=example/checkout@)[0-9a-f]{40}'},
                ],
                'skip': [{'glob': 'docs/validation.md', 'reason': 'Historical pins'}],
            },
            'inputs': [],
        }
        for repo in [*PRODUCTS, KIT]:
            (self.workspace / repo).mkdir()
            self.git(repo, 'init', '-q')

    def git(self, repo, *args):
        subprocess.run(['git', *args], cwd=self.workspace / repo, check=True, capture_output=True)

    def write(self, repo, path, contents, *, tracked=True):
        file = self.workspace / repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(contents, encoding='utf-8')
        if tracked:
            self.git(repo, 'add', '--', path)
        return file

    def save_inventory(self):
        self.inventory_path.write_text(json.dumps(self.inventory), encoding='utf-8')

    def run_inventory(self, *scope, env=None, inventory=None):
        self.save_inventory()
        return subprocess.run(
            [sys.executable, '-I', str(TOOL), 'inventory',
             '--workspace', str(self.workspace), '--inventory', str(inventory or self.inventory_path), *scope],
            env=env, capture_output=True, text=True, timeout=30,
        )


class InventoryTests(FixtureWorkspace):
    def setUp(self):
        super().setUp()
        locations = []
        for repo in PRODUCTS:
            self.write(repo, 'Containerfile', f'FROM example:24@{DIGEST}\n')
            locations.append(location(repo, 'Containerfile', 'index', IMAGE_PATTERN, repo == CORE))
        for arch, digest in [('amd64', AMD64), ('arm64', ARM64)]:
            self.write(CORE, f'tests/{arch}.py', f'IMAGE = "example@{digest}"\n')
            locations.append(location(CORE, f'tests/{arch}.py', arch, r'@(?P<pin>sha256:[0-9a-f]{64})'))
        self.inventory['inputs'].append(item(
            'runtime', 'products', locations,
            {'end': '2028-04-30', 'page': 'https://fixture.test/lifecycle', 'read': '2026-12-22'},
        ))
        self.write(PRODUCTS[1], 'tool.env', 'ARG TOOL_VERSION=1.2.3\n')
        self.inventory['inputs'].append(item(
            'agent', 'products', [location(PRODUCTS[1], 'tool.env', 'version', VERSION_PATTERN)],
        ))
        workflow = '.github/workflows/ci.yml'
        pattern = r'example/checkout@(?P<pin>[0-9a-f]{40})'
        for repo, path in [(CORE, f'toolchain-kit/{workflow}'), (KIT, workflow)]:
            self.write(repo, path, f'    uses: example/checkout@{COMMIT} # v1.2.3\n')
        self.inventory['inputs'].append(item('checkout', 'kits', [
            location(CORE, f'toolchain-kit/{workflow}', 'commit', pattern),
            location(KIT, workflow, 'commit', pattern, owner=False),
        ]))

    def assert_status(self, result, code):
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, code, output)
        return output

    def test_workspace_prints_owners_and_copies_for_every_form(self):
        output = self.assert_status(self.run_inventory(), 0)
        for text in ('products', 'kits', 'runtime', 'agent', 'checkout', DIGEST, AMD64, ARM64, COMMIT,
                     '1.2.3', 'amd64', 'arm64', f'{CORE}/toolchain-kit/.github/workflows/ci.yml',
                     f'{KIT}/.github/workflows/ci.yml', *(f'{name}/Containerfile' for name in PRODUCTS)):
            self.assertIn(text, output)

    def test_products_scope_accepts_absent_kit_checkout(self):
        shutil.rmtree(self.workspace / KIT)
        output = self.assert_status(self.run_inventory('--group', 'products'), 0)
        self.assertIn('runtime', output)
        self.assertNotIn(f'{KIT}/', output)

    def test_repo_group_and_input_filters_combine(self):
        output = self.assert_status(self.run_inventory('--repo', PRODUCTS[1]), 0)
        self.assertIn('runtime', output)
        self.assertIn('agent', output)
        self.assertNotIn('checkout', output)
        output = self.assert_status(self.run_inventory('--input', 'agent'), 0)
        self.assertIn('1.2.3', output)
        self.assertNotIn(DIGEST, output)
        output = self.assert_status(self.run_inventory(
            '--group', 'kits', '--group', 'products', '--repo', CORE, '--repo', PRODUCTS[1],
            '--input', 'agent',
        ), 0)
        self.assertIn('1.2.3', output)
        self.assertNotIn(DIGEST, output)
        self.assertNotIn('checkout', output)

    def test_unknown_scope_values_fail_before_reading_checkouts(self):
        shutil.rmtree(self.workspace / CORE)
        for arg in ('--group', '--repo', '--input'):
            with self.subTest(arg=arg):
                output = self.assert_status(self.run_inventory(arg, 'unknown-fixture'), 2)
                self.assertIn('unknown-fixture', output)

    def test_support_requires_a_page_and_read_date_or_a_reason(self):
        for invalid in ({}, {'end': None}, {'end': '2028-04-30', 'read': '2026-12-22'}):
            with self.subTest(support=invalid):
                self.inventory['inputs'][0]['support'] = invalid
                output = self.assert_status(self.run_inventory(), 2)
                self.assertIn('support', output)

    def test_uncovered_tracked_digest_names_file_and_line(self):
        self.write(CORE, 'tests/new.py', f'# sample\nIMAGE = "example@{OLDER}"\n')
        output = self.assert_status(self.run_inventory(), 1)
        self.assertIn(f'{CORE}/tests/new.py:2', output)
        self.assertIn(OLDER, output)

    def test_historical_and_untracked_pins_are_skipped(self):
        self.write(CORE, 'docs/validation.md', f'example@{OLDER}\n')
        self.write(CORE, 'tests/untracked.py', f'example@{OLDER}\n', tracked=False)
        output = self.assert_status(self.run_inventory(), 0)
        self.assertNotIn(OLDER, output)

    def test_stale_location_is_reported(self):
        moved = self.workspace / PRODUCTS[1] / 'tool.env'
        moved.write_text('ARG MOVED_VERSION=1.2.3\n', encoding='utf-8')
        output = self.assert_status(self.run_inventory(), 1)
        self.assertIn(f'{PRODUCTS[1]}/tool.env', output)

    def test_differing_wrapper_copy_keeps_coverage_status(self):
        self.write(PRODUCTS[1], 'Containerfile', f'FROM example:24@{OLDER}\n')
        output = self.assert_status(self.run_inventory(), 0)
        self.assertIn('Copies that differ', output)
        self.assertIn(f'{PRODUCTS[1]}/Containerfile', output)
        self.assertIn(OLDER, output)
        self.assertIn(DIGEST, output)

    def test_unreadable_inventory_is_named(self):
        missing = self.workspace / 'missing.json'
        self.assertIn(str(missing), self.assert_status(self.run_inventory(inventory=missing), 2))

    def test_missing_checkout_is_named(self):
        shutil.rmtree(self.workspace / KIT)
        self.assertIn(str(self.workspace / KIT), self.assert_status(self.run_inventory(), 2))

    def test_duplicate_matches_are_an_error(self):
        self.write(CORE, 'Containerfile', f'FROM example:24@{DIGEST}\nFROM example:24@{OLDER}\n')
        output = self.assert_status(self.run_inventory(), 2)
        self.assertIn(f'{CORE}/Containerfile', output)
        self.assertIn('matches', output)

    def test_missing_git_is_an_error(self):
        output = self.assert_status(self.run_inventory(env={**os.environ, 'PATH': str(self.workspace)}), 2)
        self.assertIn('Git', output)


def load_tool():
    spec = importlib.util.spec_from_file_location('hull_update_check', TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def digest(pair):
    return 'sha256:' + pair * 32


NOW = '2026-12-22T12:00Z'
ANSWERS = ROOT / 'tests/fixtures/update-check/answers.json'
GITHUB_TOKEN = 'fixture-github-token-value'
HOSTS = {
    'npm': ['registry.npmjs.org'],
    'github-releases': ['api.github.com'],
    'github-tag': ['api.github.com', 'raw.githubusercontent.com'],
    'vendor-manifest': ['updates.fixture-vendor.test', 'downloads.fixture-vendor.test'],
    'http-download': ['downloads.fixture-vendor.test'],
    'docker-hub': ['hub.docker.com'],
    'quay': ['quay.io'],
    'oci': ['registry.fixture.test', '*.fixture-cdn.test'],
    'nodejs-dist': ['nodejs.org'],
    'go-dl': ['go.dev', 'dl.google.com'],
    'rust-channel': ['static.rust-lang.org'],
    'adoptium': ['api.adoptium.net'],
    'powershell-gallery': ['www.powershellgallery.com'],
    'al2023-mirror': ['cdn.amazonlinux.com'],
    'ubuntu-snapshot': ['snapshot.ubuntu.com'],
    'pypi': ['pypi.org'],
    'osv': ['api.osv.dev'],
}
UNDATED = {'end': None, 'reason': 'Fixture line without a published end'}
# id: group, table, sources, owner pins by form, extra entry fields
CHECK_INPUTS = {
    'agent': ('products', 'Agent CLIs', [{'kind': 'npm', 'package': '@fixture/agent', 'channel': 'stable'},
                                         {'kind': 'osv'}], {'version': '1.2.0'}, {}),
    'old': ('products', 'Agent CLIs', [{'kind': 'npm', 'package': '@fixture/old'}], {'version': '2.0.0'}, {}),
    'burst': ('products', 'Agent CLIs', [{'kind': 'npm', 'package': '@fixture/burst'}], {'version': '5.0.0'}, {}),
    'cli': ('products', 'Agent CLIs', [
        {'kind': 'github-releases', 'repo': 'fixture-org/cli'},
        {'kind': 'vendor-manifest', 'url': 'https://updates.fixture-vendor.test/manifest.json'}],
        {'version': '3.0.0'}, {}),
    'paged': ('products', 'Agent CLIs', [{'kind': 'github-releases', 'repo': 'fixture-org/paged'}],
              {'version': '1.0.0'}, {}),
    'download': ('products', 'Agent CLIs', [{
        'kind': 'http-download',
        'pinned_url': 'https://downloads.fixture-vendor.test/cli/{pin}/cli.tar.gz',
        'latest_url': 'https://downloads.fixture-vendor.test/cli/latest/cli.tar.gz'}],
        {'version': '4.0.0-stable'}, {'final_suffix': '-stable'}),
    'image': ('products', 'Base and reference images', [
        {'kind': 'docker-hub', 'repository': 'library/fixture', 'follow': '1-slim'}],
        {'index': digest('a1')}, {}),
    'partial': ('products', 'Base and reference images', [
        {'kind': 'docker-hub', 'repository': 'library/fixture-partial', 'follow': '1'}],
        {'index': digest('f1'), 'arm64': digest('f3')}, {}),
    'engine': ('products', 'Base and reference images', [{
        'kind': 'quay', 'repository': 'fixture/engine', 'follow': 'v{version}-immutable',
        'line_query': '-immutable', 'line_tags': r'^v(?P<version>\d+\.\d+\.\d+)-immutable$'}],
        {'version': '1.0.0', 'index': digest('c1')}, {}),
    'analyzer': ('products', 'Base and reference images', [
        {'kind': 'powershell-gallery', 'package': 'FixtureAnalyzer'}], {'version': '1.2.0'}, {}),
    'action': ('products', 'GitHub Actions', [
        {'kind': 'github-releases', 'repo': 'fixture-org/action'},
        {'kind': 'github-tag', 'repo': 'fixture-org/action'}],
        {'version': '1.0.0', 'commit': 'f' * 40}, {}),
    'lang': ('kits', 'Kit components', [{
        'kind': 'docker-hub', 'repository': 'library/fixture-lang', 'follow': '2.5.1',
        'line_query': '2.5.', 'line_tags': r'^(?P<version>2\.5\.\d+)$'}],
        {'version': '2.5.1', 'index': digest('b1')}, {}),
    'base': ('kits', 'Kit components', [{
        'kind': 'oci', 'registry': 'registry.fixture.test', 'repository': 'fixture/base', 'follow': '1.0'}],
        {'index': digest('d1')}, {}),
    'node': ('kits', 'Kit components', [{'kind': 'nodejs-dist', 'versions': r'^24\.'}], {'version': '24.1.0'},
             {'support': {'end': '2027-04-21', 'page': 'https://fixture.test/node-schedule', 'read': '2026-12-22'}}),
    'go': ('kits', 'Kit components', [{'kind': 'go-dl', 'versions': r'^1\.27\.'}], {'version': '1.27.1'},
           {'support': {'end': '2026-12-01', 'page': 'https://fixture.test/go-policy', 'read': '2026-12-22'}}),
    'rust': ('kits', 'Kit components', [{'kind': 'rust-channel'}], {'version': '1.89.0'},
             {'support': {'end': '2028-01-01', 'page': 'https://fixture.test/rust', 'read': '2026-12-22'}}),
    'temurin': ('kits', 'Kit components', [{'kind': 'adoptium', 'feature': 21}], {'version': '21.0.5.1'},
                {'name': f'Temurin 21 (`{KIT}`)'}),
    'mirror': ('kits', 'Kit components', [{'kind': 'al2023-mirror'}], {'guid': 'e1' * 32}, {}),
    'snapshot': ('kits', 'Kit components', [{'kind': 'ubuntu-snapshot', 'suites': ['noble-security']}],
                 {'snapshot': '20261219T000000Z'}, {}),
    'standalone': ('kits', 'Kit components', [{
        'kind': 'github-releases', 'repo': 'fixture-org/standalone', 'tag': r'^(?P<version>\d{8})$',
        'per_page': 1}],
        {'version': '3.13.1+20261201'}, {'scheme': 'date', 'pin_id': r'\+(?P<id>\d{8})$'}),
}
# The root's exact dependency is a pin of the family; fixture-leaf's line is the range its dependent declares.
NPM_LOCK = {'name': 'fixture-bundle', 'lockfileVersion': 3, 'requires': True, 'packages': {
    '': {'name': 'fixture-bundle', 'dependencies': {'@fixture/bundle-dep': '1.0.0'}},
    'node_modules/@fixture/bundle-dep': {'version': '1.0.0', 'dependencies': {'fixture-leaf': '^2.1.0'}},
    'node_modules/fixture-leaf': {'version': '2.1.0'},
}}
LOCK = ('fixture-alpha==1.0.0 \\\n    --hash=sha256:' + '1' * 64 + '\n    # via fixture\n'
        'fixture-beta==2.0.0 \\\n    --hash=sha256:' + '2' * 64 + '\n'
        'fixture-gamma==3.0.0 \\\n    --hash=sha256:' + '3' * 64 + '\n')


class FakeTransport:
    """Serve the synthetic answers, and fail the case on any request it does not know."""

    def __init__(self, tool, answers, offline=False):
        self.tool, self.answers, self.offline, self.requests = tool, answers, offline, []

    def __call__(self, method, url, headers, body):
        self.requests.append((method, url, dict(headers), body))
        if self.offline:
            raise self.tool.SourceError('network unreachable')
        answer = self.answers.get(f'{method} {url}')
        if answer is None:
            raise AssertionError(f'unexpected request: {method} {url}')
        has_auth = any(key.lower() == 'authorization' for key in headers)
        if answer.get('forbid_auth') and has_auth:
            raise AssertionError(f'authorization sent to {url}')
        if answer.get('auth') and not has_auth:
            return self.tool.Response(401, {'www-authenticate': answer['auth']}, b'', url)
        if 'osv' in answer:
            queries = json.loads(body)['queries']
            data = json.dumps({'results': [
                {'vulns': [{'id': vuln} for vuln in answer['osv'].get(
                    f"{query['package']['ecosystem']} {query['package']['name']} {query['version']}", [])]}
                for query in queries]}).encode()
        elif 'json' in answer:
            data = json.dumps(answer['json']).encode()
        else:
            data = answer.get('text', '').encode()
        headers = {key.lower(): value for key, value in answer.get('headers', {}).items()}
        return self.tool.Response(answer['status'], headers, data if method != 'HEAD' else b'', url)


class CheckTests(FixtureWorkspace):
    def setUp(self):
        super().setUp()
        self.tool = load_tool()
        self.answers = json.loads(ANSWERS.read_text(encoding='utf-8'))
        self.answers['GET https://api.github.com/repos/fixture-org/paged/releases?per_page=100&page=1'] = {
            'status': 200, 'headers': {}, 'json': [
                {'tag_name': f'v1.0.{n}', 'published_at': f'2026-11-{n // 24 + 2:02d}T{n % 24:02d}:00:00Z',
                 'prerelease': False, 'draft': False} for n in range(100, 0, -1)]}
        self.inventory['sources'] = {kind: {'hosts': hosts} for kind, hosts in HOSTS.items()}
        self.inventory['scan']['patterns'] = [
            {'name': 'pin-line', 'regex': r'^PIN_\w+=(?P<pin>\S+)$'},
            {'name': 'image', 'regex': r'@(?P<pin>sha256:[0-9a-f]{64})'},
        ]
        for input_id, (group, table, sources, pins, extra) in CHECK_INPUTS.items():
            repo = CORE if group == 'products' else KIT
            name = input_id.upper()
            self.write(repo, f'pins/{input_id}.env',
                       ''.join(f'PIN_{name}_{form.upper()}={pin}\n' for form, pin in pins.items()))
            entry = item(input_id, group, [
                location(repo, f'pins/{input_id}.env', form, rf'^PIN_{name}_{form.upper()}=(?P<pin>\S+)$')
                for form in pins])
            entry.update(table=table, sources=sources, notes=[f'https://fixture.test/{input_id}/notes'], **extra)
            self.inventory['inputs'].append(entry)
        self.write(KIT, 'image/requirements.lock', LOCK)
        lock = item('lock', 'kits', [dict(repo=KIT, path='image/requirements.lock', form='lock',
                                          parser='requirements-lock', owner=True)])
        lock.update(table='Locked packages', sources=[{'kind': 'pypi'}, {'kind': 'osv'}])
        self.inventory['inputs'].append(lock)
        self.write(KIT, 'bundle/package-lock.json', json.dumps(NPM_LOCK, indent=2) + '\n')
        bundle = item('bundle', 'kits', [dict(repo=KIT, path='bundle/package-lock.json', form='lock',
                                              parser='npm-lock', owner=True)])
        bundle.update(table='Locked packages', sources=[{'kind': 'npm'}, {'kind': 'osv'}])
        self.inventory['inputs'].append(bundle)

    def snapshot(self):
        return {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in sorted(self.workspace.rglob('*')) if path.is_file()}

    def run_check(self, *args, answers=None, environ=None, offline=False):
        self.save_inventory()
        before = self.snapshot()
        transport = FakeTransport(self.tool, self.answers if answers is None else answers, offline)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = self.tool.main(['check', '--workspace', str(self.workspace), '--inventory',
                                   str(self.inventory_path), '--now', NOW, *args],
                                  transport=transport, environ=environ or {})
        self.assertEqual(before, self.snapshot(), 'the check changed a file of the workspace')
        return code, out.getvalue(), err.getvalue(), transport

    def run_json(self, *args, **kwargs):
        code, out, err, transport = self.run_check('--json', *args, **kwargs)
        data = json.loads(out)
        return code, {entry['id']: entry for entry in data['inputs']}, data, transport

    def releases(self, entry):
        return {release['id']: release for release in entry['releases']}

    def test_every_source_kind_answers(self):
        code, inputs, data, transport = self.run_json()
        self.assertEqual(code, 0, json.dumps(data, indent=1))
        expected = {
            'agent': 'review: candidate 1.2.3',
            'old': 'keep: nothing newer',
            'burst': 'review: candidate 5.0.3',
            'cli': 'review: candidate 3.1.0',
            'paged': 'review: candidate 1.0.100',
            'download': 'review: candidate newer build',
            'image': f'review: candidate {digest("a2")}',
            'partial': f'review: candidate {digest("f2")}',
            'engine': 'review: candidate 1.0.1',
            'analyzer': 'keep: no candidate yet',
            'action': 'review: candidate 1.1.0',
            'lang': 'review: candidate 2.5.2',
            'base': f'review: candidate {digest("d2")}',
            'node': 'review: candidate 24.2.0',
            'go': 'review: candidate 1.27.2',
            'rust': 'review: candidate 1.90.0',
            'temurin': 'review: candidate 21.0.6+7',
            'mirror': f'review: candidate {"e2" * 32}',
            'snapshot': 'review: candidate 20261221T000000Z',
            'standalone': 'review: candidate 20261210',
        }
        for input_id, decision in expected.items():
            with self.subTest(input=input_id):
                self.assertEqual(inputs[input_id]['status'], 'answered', inputs[input_id].get('reason'))
                self.assertEqual(inputs[input_id]['decision'], decision)
        kinds = {source['kind'] for entry in self.inventory['inputs'] for source in entry['sources']}
        self.assertEqual(kinds, set(HOSTS))
        for method, url, headers, _ in transport.requests:
            self.assertEqual(headers.get('User-Agent'), 'hull-update-check/1', url)

    def test_npm_lock_packages_follow_their_dependents_ranges(self):
        _, inputs, _, _ = self.run_json()
        packages = {package['id']: package for package in inputs['bundle']['packages']}
        self.assertEqual(sorted(packages), ['@fixture/bundle-dep', 'fixture-leaf'])
        self.assertEqual(packages['@fixture/bundle-dep']['decision'], 'keep: nothing newer')
        leaf = self.releases(packages['fixture-leaf'])
        self.assertEqual(leaf['3.0.0']['condition'],
                         'outside the release line (`^2.1.0` required by `@fixture/bundle-dep`)')
        self.assertEqual(leaf['2.2.0']['status'], 'candidate')
        self.assertEqual(packages['fixture-leaf']['decision'], 'review: candidate 2.2.0')

    def test_npm_ranges(self):
        cases = [('2.2.0', '^2.1.2', True), ('3.0.0', '^2.1.2', False), ('0.3.0', '^0.2.3', False),
                 ('0.0.4', '^0.0.3', False), ('1.2.9', '~1.2.3', True), ('1.3.0', '~1.2.3', False),
                 ('7.1.3', '7.1.2', False), ('2.0.0', '1.x', False), ('17.9.9', '>=18', False),
                 ('1.2.9', '>1.2', False), ('1.3.0', '<=1.2', False), ('2.3.9', '1.2.3 - 2.3', True),
                 ('3.0.0', '^1.0.0 || ^3.0.0', True), ('2.0.0', '>= 1.2.0 < 2.0.0', False),
                 ('5.0.0', '*', True), ('1.0.0', 'npm:other@^1', None), ('1.0.0-rc.1', '^1.0.0', None)]
        for version, spec, expected in cases:
            with self.subTest(version=version, spec=spec):
                self.assertIs(self.tool.npm_satisfies(version, spec), expected)

    def test_npm_versions_channel_and_prerelease(self):
        _, inputs, _, _ = self.run_json()
        releases = self.releases(inputs['agent'])
        self.assertEqual(list(releases), ['1.2.1', '1.2.2', '1.2.3', '1.3.0-rc.1', '1.3.0'])
        self.assertEqual(releases['1.2.1']['times'], [{'time': '2026-12-10T10:00Z', 'source': 'npm'}])
        self.assertEqual(releases['1.3.0-rc.1']['condition'], 'not general availability')
        self.assertIn('outside the stability channel', releases['1.3.0']['condition'])
        self.assertIn('1.2.3', releases['1.3.0']['condition'])
        self.assertEqual(releases['1.2.3']['status'], 'candidate')
        self.assertEqual(releases['1.2.1']['status'], 'superseded')

    def test_tag_holding_only_some_pinned_forms_is_a_release_and_a_signal(self):
        _, inputs, _, _ = self.run_json()
        release = self.releases(inputs['partial'])[digest('f2')]
        self.assertEqual(release['digests'], {'amd64': digest('f4'), 'arm64': digest('f3')})
        self.assertIn('Docker Hub tag 1 still holds the pinned arm64, but not the pinned index',
                      inputs['partial']['signals'])

    def test_image_tag_moved_lists_the_new_digest_with_push_time(self):
        _, inputs, _, _ = self.run_json()
        release = self.releases(inputs['image'])[digest('a2')]
        self.assertEqual(release['time'], '2026-12-19T08:00Z')
        self.assertEqual(release['times'][0]['source'], 'Docker Hub')
        self.assertEqual(release['digests']['arm64'], digest('a4'))
        # A Windows image of the same architecture is not the amd64 child.
        self.assertEqual(release['digests']['amd64'], digest('a3'))

    def test_later_time_counts_and_both_are_kept(self):
        _, inputs, _, _ = self.run_json()
        release = self.releases(inputs['cli'])['3.1.0']
        self.assertEqual(release['time'], '2026-12-20T20:00Z')
        self.assertEqual({item['source'] for item in release['times']}, {'GitHub', 'artifact Last-Modified'})
        self.assertIn('2026-12-20T19:00Z', [item['time'] for item in release['times']])
        base = self.releases(inputs['base'])[digest('d2')]
        self.assertEqual(base['time'], '2026-12-18T08:01Z')
        self.assertEqual(len(base['times']), 2)
        self.assertEqual(base['digests'], {'amd64': digest('d3'), 'arm64': digest('d4')})

    def test_young_release_is_pending_and_marked_after_the_candidate(self):
        _, inputs, data, _ = self.run_json()
        cli = inputs['cli']
        young = self.releases(cli)['3.1.1']
        self.assertEqual(young['status'], 'pending')
        self.assertEqual(young['pending_until'], '2026-12-23T14:00Z')
        self.assertIn({'id': '3.1.1', 'at': '2026-12-23T14:00Z'}, cli['pending'])
        self.assertTrue(any('after the candidate' in signal for signal in young['signals']))
        self.assertTrue(any('rollback' in signal for signal in cli['signals']))
        self.assertTrue(any('2026-12-23T14:00Z' in item and 'cli' in item for item in data['follow_up']))
        snapshot = self.releases(inputs['snapshot'])
        self.assertEqual(snapshot['20261221T000000Z']['status'], 'candidate')
        self.assertEqual(snapshot['20261222T000000Z']['status'], 'pending')
        self.assertNotIn('20261220T000000Z', snapshot)

    def test_withdrawn_releases_and_pins(self):
        _, inputs, data, _ = self.run_json()
        analyzer = self.releases(inputs['analyzer'])
        # The feed's other Version-prefixed fields, such as VersionDownloadCount, are not versions.
        self.assertEqual(sorted(analyzer), ['1.3.0', '1.3.0-preview1'])
        self.assertEqual(analyzer['1.3.0-preview1']['condition'], 'not general availability')
        self.assertIn('withdrawn', analyzer['1.3.0']['condition'])
        packages = {package['id']: package for package in inputs['lock']['packages']}
        alpha = self.releases(packages['fixture-alpha'])
        self.assertIn('withdrawn', alpha['1.1.0']['condition'])
        self.assertIn('yanked', alpha['1.1.0']['condition'])
        self.assertTrue(any(item['input'] == 'old' and 'deprecated' in item['text'] for item in data['emergencies']))

    def test_signals_burst_advisory_and_runs_using(self):
        _, inputs, data, _ = self.run_json()
        self.assertTrue(any('burst' in signal and '5.0.1' in signal for signal in inputs['burst']['signals']))
        # Pre-releases are no hotfixes of a candidate, so they form no burst.
        self.assertEqual([signal for signal in inputs['burst']['signals'] if 'burst' in signal],
                         ['burst: 3 releases from 2026-12-18T00:00Z to 2026-12-18T20:00Z (5.0.1 to 5.0.3), '
                          'at least 3 within 36 hours'])
        self.assertFalse(any('burst' in signal for signal in inputs['agent']['signals']))
        self.assertTrue(any(item['input'] == 'lock' and 'OSV-FIXTURE-1' in item['text']
                            for item in data['emergencies']))
        self.assertTrue(any('node24' in signal and 'node20' in signal for signal in inputs['action']['signals']))
        candidate = self.releases(inputs['action'])['1.1.0']
        self.assertIn('8' * 40, candidate['commit'])

    def test_lock_input_has_package_rows(self):
        code, out, _, _ = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn('`fixture-gamma`', out)
        self.assertIn('review: candidate 3.1.0', out)
        self.assertIn('`fixture-beta`', out)
        _, inputs, _, _ = self.run_json()
        packages = {package['id']: package for package in inputs['lock']['packages']}
        self.assertEqual(packages['fixture-beta']['decision'], 'keep: no candidate yet')
        self.assertEqual(packages['fixture-alpha']['decision'], 'keep: no candidate yet')

    def test_version_lines_of_image_tags(self):
        _, inputs, _, _ = self.run_json()
        self.assertEqual(list(self.releases(inputs['lang'])), ['2.5.2'])
        self.assertEqual(list(self.releases(inputs['engine'])), ['1.0.1'])
        self.assertEqual(self.releases(inputs['engine'])['1.0.1']['time'], '2026-12-20T03:00Z')

    def test_http_download_reports_a_newer_build(self):
        _, inputs, _, _ = self.run_json()
        release = self.releases(inputs['download'])['newer build']
        self.assertEqual(release['time'], '2026-12-18T00:00Z')
        self.assertTrue(any('vendor' in signal for signal in inputs['download']['signals']))

    def test_github_releases_are_paged_until_the_pin(self):
        _, inputs, _, transport = self.run_json()
        self.assertEqual(len(inputs['paged']['releases']), 100)
        pages = [url for _, url, _, _ in transport.requests if 'fixture-org/paged' in url]
        self.assertEqual(pages, [
            'https://api.github.com/repos/fixture-org/paged/releases?per_page=100&page=1',
            'https://api.github.com/repos/fixture-org/paged/releases?per_page=100&page=2',
        ])
        # A source can ask for smaller pages, for releases that carry hundreds of assets.
        pages = [url for _, url, _, _ in transport.requests if 'fixture-org/standalone' in url]
        self.assertEqual(pages, [
            'https://api.github.com/repos/fixture-org/standalone/releases?per_page=1&page=1',
            'https://api.github.com/repos/fixture-org/standalone/releases?per_page=1&page=2',
        ])

    def test_draft_follows_the_record_format(self):
        code, out, _, _ = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn('- **Check time:** 2026-12-22T12:00Z', out)
        self.assertIn('2026-12-21T00:00Z', out)
        header = ('| Input | Current pin | Releases after the pin (publication time, source) | '
                  'Excluded (condition, source read) | Decision | Pending (candidate at) |')
        for heading in ('### Agent CLIs', '### Base and reference images', '### GitHub Actions',
                        '### Kit components', '### Locked packages', '### Inventory gaps',
                        '### Copies that differ', '### Support windows past or within 180 days',
                        '### Emergencies to review', '### Notes to read', '### Follow-up'):
            self.assertIn(heading, out)
        self.assertEqual(out.count(header), 5)
        self.assertIn(digest('a2'), out)
        self.assertNotIn(digest('a1'), out)
        self.assertIn(digest('a1')[7:19], out)
        self.assertIn('1.0.1 to 1.0.99', out)
        self.assertIn(hashlib.sha256(self.inventory_path.read_bytes()).hexdigest(), out)
        for text in ('review: candidate', 'keep: nothing newer', 'keep: no candidate yet'):
            self.assertIn(text, out)
        self.assertNotIn('admit', out.lower())
        # The owner's repository follows the name, unless the name already gives it.
        self.assertIn(f'| burst (`{CORE}`) |', out)
        self.assertIn(f'| Temurin 21 (`{KIT}`) |', out)
        self.assertNotIn(f'(`{KIT}`) (`{KIT}`)', out)

    def test_support_windows_are_reported(self):
        _, _, data, _ = self.run_json()
        ending = {item['input']: item for item in data['support']['ending']}
        self.assertEqual(set(ending), {'node', 'go'})
        self.assertEqual(ending['node']['end'], '2027-04-21')
        self.assertEqual(ending['node']['page'], 'https://fixture.test/node-schedule')
        self.assertTrue(ending['go']['past'])
        undated = [item['input'] for item in data['support']['undated']]
        self.assertEqual(len(undated), len(set(undated)))
        self.assertIn('agent', undated)

    def test_now_sets_every_age(self):
        _, inputs, data, _ = self.run_json('--input', 'cli', '--now', '2026-12-24T00:00Z')
        self.assertEqual(data['check_time'], '2026-12-24T00:00Z')
        self.assertEqual(data['boundary'], '2026-12-22T12:00Z')
        self.assertEqual(inputs['cli']['decision'], 'review: candidate 3.1.1')

    def test_rate_limited_query_is_unavailable(self):
        answers = dict(self.answers)
        answers['GET https://api.github.com/repos/fixture-org/paged/releases?per_page=100&page=1'] = {
            'status': 403, 'headers': {'X-RateLimit-Remaining': '0'}, 'text': '{"message": "limit"}'}
        code, out, _, _ = self.run_check(answers=answers)
        self.assertEqual(code, 1)
        self.assertIn('unavailable: HTTP 403 from api.github.com (rate limit)', out)
        self.assertIn('review: candidate 1.2.3', out)
        self.assertIn('Recheck', out)

    def test_offline_session_makes_every_input_unavailable(self):
        code, inputs, _, _ = self.run_json(offline=True)
        self.assertEqual(code, 1)
        for entry in inputs.values():
            self.assertEqual(entry['status'], 'unavailable')
            self.assertTrue(entry['decision'].startswith('unavailable: '))
            self.assertEqual(entry['releases'], [])

    def test_token_goes_only_to_the_github_api(self):
        code, out, err, transport = self.run_check(environ={'GITHUB_TOKEN': GITHUB_TOKEN})
        self.assertEqual(code, 0)
        code, json_out, json_err, _ = self.run_check('--json', environ={'GITHUB_TOKEN': GITHUB_TOKEN})
        for text in (out, err, json_out, json_err):
            self.assertNotIn(GITHUB_TOKEN, text)
        sent = [urlsplit(url).hostname for _, url, headers, _ in transport.requests
                if GITHUB_TOKEN in json.dumps(headers)]
        self.assertTrue(sent)
        self.assertEqual(set(sent), {'api.github.com'})

    def test_redirects_are_checked_and_drop_the_token(self):
        answers = dict(self.answers)
        answers['GET https://updates.fixture-vendor.test/manifest.json'] = {
            'status': 302, 'headers': {'Location': 'https://elsewhere.test/manifest.json'}}
        page = 'GET https://api.github.com/repos/fixture-org/standalone/releases?per_page=1&page=1'
        answers['GET https://api.github.com/repositories/1/releases?per_page=1&page=1'] = answers[page]
        answers[page] = {'status': 301, 'headers': {
            'Location': 'https://api.github.com/repositories/1/releases?per_page=1&page=1'}}
        code, inputs, _, transport = self.run_json(answers=answers, environ={'GITHUB_TOKEN': GITHUB_TOKEN})
        self.assertEqual(code, 1)
        self.assertEqual(inputs['cli']['status'], 'unavailable')
        self.assertIn('elsewhere.test', inputs['cli']['reason'])
        self.assertEqual(inputs['standalone']['status'], 'answered')
        moved = [headers for _, url, headers, _ in transport.requests if '/repositories/1/' in url]
        self.assertEqual(len(moved), 1)
        self.assertNotIn(GITHUB_TOKEN, json.dumps(moved))
        self.assertFalse(any('elsewhere.test' in url for _, url, _, _ in transport.requests))

    def test_gap_found_by_a_check(self):
        self.write(KIT, 'recipes/extra.json', '{\n  "image": "example@' + digest('99') + '"\n}\n')
        code, inputs, data, _ = self.run_json()
        self.assertEqual(code, 1)
        self.assertTrue(any(f'{KIT}/recipes/extra.json:2' in gap for gap in data['gaps']))
        self.assertEqual(inputs['agent']['decision'], 'review: candidate 1.2.3')

    def test_copy_that_differs_is_listed(self):
        self.write(PRODUCTS[2], 'pins/agent.env', 'PIN_AGENT_VERSION=1.1.0\n')
        self.inventory['inputs'][0]['locations'].append(
            location(PRODUCTS[2], 'pins/agent.env', 'version', r'^PIN_AGENT_VERSION=(?P<pin>\S+)$', owner=False))
        code, inputs, _, _ = self.run_json()
        self.assertEqual(code, 0)
        self.assertEqual(inputs['agent']['copies'][0]['pin'], '1.1.0')
        self.assertEqual(inputs['agent']['copies'][0]['owner_pin'], '1.2.0')

    def test_scope_queries_only_the_selected_input(self):
        code, inputs, _, transport = self.run_json('--input', 'burst')
        self.assertEqual(code, 0)
        self.assertEqual(list(inputs), ['burst'])
        self.assertEqual({url for _, url, _, _ in transport.requests},
                         {'https://registry.npmjs.org/@fixture%2Fburst'})

    def test_page_size_is_checked_before_any_query(self):
        entry = next(entry for entry in self.inventory['inputs'] if entry['id'] == 'standalone')
        for value, kind in ((0, 'github-releases'), (101, 'github-releases'), ('10', 'github-releases'),
                            (10, 'npm')):
            with self.subTest(value=value, kind=kind):
                entry['sources'] = [dict(kind=kind, repo='fixture-org/standalone', package='fixture',
                                         per_page=value)]
                code, _, err, transport = self.run_check()
                self.assertEqual(code, 2)
                self.assertIn('per_page', err)
                self.assertEqual(transport.requests, [])

    def test_unknown_repository_exits_before_any_query(self):
        code, _, err, transport = self.run_check('--repo', 'hull-unknown')
        self.assertEqual(code, 2)
        self.assertIn('hull-unknown', err)
        self.assertEqual(transport.requests, [])



class WaitExemptionTests(FixtureWorkspace):
    """The bounded wait exemption declared by wait_exempt_below."""

    def setUp(self):
        super().setUp()
        self.tool = load_tool()
        self.inventory['sources'] = {'github-releases': {'hosts': HOSTS['github-releases']}}
        self.inventory['scan']['patterns'] = []
        committed = json.loads((ROOT / 'tools/update-inputs.json').read_text(encoding='utf-8'))
        bbrelay_entry = next(entry for entry in committed['inputs'] if entry['id'] == 'bbrelay')
        bbrelay_source = next(source for source in bbrelay_entry['sources']
                              if source['kind'] == 'github-releases')
        self.bbrelay_tag = bbrelay_source['tag']
        self.write(KIT, 'pins/bbrelay.env', 'PIN_BBRELAY_VERSION=0.1.0\n')
        entry = item('bbrelay', 'kits', [location(
            KIT, 'pins/bbrelay.env', 'version', r'^PIN_BBRELAY_VERSION=(?P<pin>\S+)$')])
        entry.update(
            table='Fixture inputs',
            line='GitHub releases `vX.Y.Z`',
            sources=[{'kind': 'github-releases', 'repo': 'fixture-org/bbrelay',
                      'tag': self.bbrelay_tag}],
            wait_exempt_below='1.0.0',
        )
        self.inventory['inputs'].append(entry)

    def run_check(self, releases):
        payload = [
            {'tag_name': 'v0.1.0', 'published_at': '2026-12-01T00:00:00Z',
             'prerelease': False, 'draft': False, 'html_url': 'https://github.com/fixture-org/bbrelay/releases/tag/v0.1.0'},
        ]
        for release in releases:
            version, published, prerelease = release[:3]
            draft = bool(release[3]) if len(release) > 3 else False
            payload.append({
                'tag_name': f'v{version}', 'published_at': published,
                'prerelease': prerelease, 'draft': draft,
                'html_url': f'https://github.com/fixture-org/bbrelay/releases/tag/v{version}',
            })
        answers = {
            'GET https://api.github.com/repos/fixture-org/bbrelay/releases?per_page=100&page=1':
                {'status': 200, 'headers': {}, 'json': payload},
        }
        self.save_inventory()
        transport = FakeTransport(self.tool, answers)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = self.tool.main(
                ['check', '--workspace', str(self.workspace), '--inventory', str(self.inventory_path),
                 '--now', NOW, '--json'], transport=transport, environ={})
        data = json.loads(out.getvalue()) if code == 0 else None
        return code, data, transport, out.getvalue() + err.getvalue()

    def releases(self, data):
        return {release['id']: release for release in data['inputs'][0]['releases']}

    def test_young_release_below_bound_is_candidate_with_signal(self):
        code, data, _, output = self.run_check([('0.2.0', '2026-12-22T09:00:00Z', False)])
        self.assertEqual(code, 0, output)
        entry = data['inputs'][0]
        release = self.releases(data)['0.2.0']
        self.assertEqual(release['status'], 'candidate')
        self.assertTrue(any('under 36 hours: the 36-hour condition does not apply below 1.0.0' == signal
                            for signal in release['signals']))
        self.assertEqual(entry['pending'], [])
        self.assertEqual(entry['decision'], 'review: candidate 0.2.0')
        self.assertFalse(any('At or after' in line for line in data['follow_up']))

    def test_release_at_bound_is_pending_with_time(self):
        code, data, _, output = self.run_check([('1.0.0', '2026-12-22T09:00:00Z', False)])
        self.assertEqual(code, 0, output)
        entry = data['inputs'][0]
        release = self.releases(data)['1.0.0']
        self.assertEqual(release['status'], 'pending')
        self.assertEqual(release['pending_until'], '2026-12-23T21:00Z')
        self.assertEqual(entry['pending'], [{'id': '1.0.0', 'at': '2026-12-23T21:00Z'}])
        self.assertTrue(any('2026-12-23T21:00Z' in line and 'bbrelay' in line for line in data['follow_up']))
        self.assertNotIn('under 36 hours: the 36-hour condition does not apply below 1.0.0', release['signals'])

    def test_prerelease_below_bound_is_excluded(self):
        code, data, _, output = self.run_check([('0.3.0-rc.1', '2026-12-22T09:00:00Z', False)])
        self.assertEqual(code, 0, output)
        release = self.releases(data)['0.3.0-rc.1']
        self.assertEqual(release['status'], 'excluded')
        self.assertEqual(release['condition'], 'not general availability')
        self.assertEqual(data['inputs'][0]['pending'], [])
        self.assertNotEqual(data['inputs'][0]['decision'], 'review: candidate 0.3.0-rc.1')

    def test_real_tag_pattern_young_ga_withdrawn_and_bound_releases(self):
        code, data, _, output = self.run_check([
            ('0.2.0', '2026-12-22T08:00:00Z', False),
            ('0.2.1', '2026-12-22T08:30:00Z', False, True),
            ('1.0.0', '2026-12-22T09:00:00Z', False),
        ])
        self.assertEqual(code, 0, output)
        releases = self.releases(data)
        self.assertEqual(releases['0.2.0']['status'], 'candidate')
        self.assertTrue(any('under 36 hours: the 36-hour condition does not apply below 1.0.0' == signal
                            for signal in releases['0.2.0']['signals']))
        self.assertEqual(releases['0.2.1']['status'], 'excluded')
        self.assertEqual(releases['0.2.1']['condition'], 'withdrawn (draft on GitHub)')
        self.assertEqual(releases['1.0.0']['status'], 'pending')
        self.assertEqual(releases['1.0.0']['pending_until'], '2026-12-23T21:00Z')

    def test_burst_of_three_young_exempt_releases_is_still_marked(self):
        code, data, _, output = self.run_check([
            ('0.2.0', '2026-12-22T08:00:00Z', False),
            ('0.2.1', '2026-12-22T09:00:00Z', False),
            ('0.2.2', '2026-12-22T10:00:00Z', False),
        ])
        self.assertEqual(code, 0, output)
        entry = data['inputs'][0]
        self.assertEqual(entry['decision'], 'review: candidate 0.2.2')
        self.assertEqual(entry['pending'], [])
        self.assertTrue(any(
            'burst: 3 releases from 2026-12-22T08:00Z to 2026-12-22T10:00Z (0.2.0 to 0.2.2), '
            'at least 3 within 36 hours' == signal for signal in entry['signals']), entry['signals'])
        self.assertTrue(all(any(
            'under 36 hours: the 36-hour condition does not apply below 1.0.0' == signal
            for signal in self.releases(data)[version]['signals'])
            for version in ('0.2.0', '0.2.1', '0.2.2')))

    def test_invalid_wait_exemptions_exit_before_any_query(self):
        original = copy.deepcopy(self.inventory)
        cases = (
            ('non-ascii-digit', 'value', '1.0.1\u0660'),
            ('leading-zero', 'value', '01.0.0'),
            ('prerelease', 'value', '0.2.0-rc.1'),
            ('build-metadata', 'value', '1.0.0+build'),
            ('scheme', 'scheme', None),
            ('no-version-location', 'location', None),
        )
        for label, case, value in cases:
            with self.subTest(case=label):
                self.inventory = copy.deepcopy(original)
                entry = self.inventory['inputs'][0]
                if case == 'value':
                    entry['wait_exempt_below'] = value
                elif case == 'scheme':
                    entry['scheme'] = 'date'
                else:
                    entry['locations'][0]['form'] = 'index'
                self.save_inventory()
                transport = FakeTransport(self.tool, {})
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = self.tool.main(
                        ['check', '--workspace', str(self.workspace), '--inventory', str(self.inventory_path),
                         '--now', NOW, '--json'], transport=transport, environ={})
                self.assertEqual(code, 2, out.getvalue() + err.getvalue())
                self.assertIn('bbrelay', err.getvalue())
                self.assertEqual(transport.requests, [])
                inventory = self.run_inventory()
                self.assertEqual(inventory.returncode, 2, inventory.stdout + inventory.stderr)
                self.assertIn('bbrelay', inventory.stdout + inventory.stderr)


class VersionTests(unittest.TestCase):
    def setUp(self):
        self.tool = load_tool()

    def test_semver_order_and_prereleases(self):
        key = self.tool.version_key
        self.assertLess(key('1.2.9'), key('1.2.10'))
        self.assertLess(key('1.3.0-rc.1'), key('1.3.0'))
        self.assertLess(key('v6.2.1'), key('6.2.2'))
        self.assertEqual(key('21.0.5.1+2'), key('21.0.5.1'))
        self.assertTrue(self.tool.is_prerelease('1.3.0-rc.1'))
        self.assertTrue(self.tool.is_prerelease('2.1.0rc1'))
        self.assertTrue(self.tool.is_prerelease('go1.28rc1'))
        self.assertFalse(self.tool.is_prerelease('1.0.post1'))
        self.assertLess(key('1.0'), key('1.0.post1'))
        self.assertFalse(self.tool.is_prerelease('2023.12.20261219.0'))

    def test_date_scheme(self):
        key = self.tool.version_key
        self.assertLess(key('20261201', 'date'), key('20261215', 'date'))
        self.assertIsNone(key('3.13.1', 'date'))

    def test_final_suffix(self):
        self.assertFalse(self.tool.is_prerelease('1.3.43-stable', final_suffix='-stable'))
        self.assertTrue(self.tool.is_prerelease('1.3.44-beta', final_suffix='-stable'))
        self.assertLess(self.tool.version_key('1.3.43-stable', final_suffix='-stable'),
                        self.tool.version_key('1.3.44-stable', final_suffix='-stable'))


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.tool = load_tool()

    def stub(self, read=None, error=None):
        calls = []

        class Answer:
            status = 200
            headers = {'Content-Type': 'application/json'}

            def read(self, size=-1):
                return read(size)

            def close(self):
                pass

        class Opener:
            def open(self, request, timeout=None):
                calls.append((request, timeout))
                if error is not None:
                    raise error
                return Answer()

        return Opener(), calls

    def test_timeout_and_redirects(self):
        opener, calls = self.stub(read=lambda size: b'{}')
        response = self.tool.UrllibTransport(opener)('GET', 'https://registry.npmjs.org/x', {'User-Agent': 'u'}, None)
        self.assertEqual(response.status, 200)
        self.assertEqual(calls[0][1], 30)
        self.assertIsNone(self.tool.NoRedirect().redirect_request(None, None, 302, 'Found', {}, 'https://x.test/'))

    def test_answer_over_the_limit_is_refused(self):
        opener, _ = self.stub(read=lambda size: b'0' * size)
        with self.assertRaisesRegex(self.tool.SourceError, '128 MiB'):
            self.tool.UrllibTransport(opener)('GET', 'https://registry.npmjs.org/x', {}, None)

    def test_timeout_is_a_source_error(self):
        opener, _ = self.stub(error=socket.timeout('timed out'))
        with self.assertRaisesRegex(self.tool.SourceError, 'timeout'):
            self.tool.UrllibTransport(opener)('GET', 'https://registry.npmjs.org/x', {}, None)


class InventoryGuardTests(unittest.TestCase):
    """Guard the real inventory, and the coverage of this checkout."""

    def setUp(self):
        self.tool = load_tool()
        self.data, _ = self.tool.load_inventory(ROOT / 'tools/update-inputs.json')

    def test_repository_lists_match_the_family(self):
        products = json.loads((ROOT / 'setup/family-paths.json').read_text(encoding='utf-8'))['products']
        spec = importlib.util.spec_from_file_location('hull_parity_for_update_check', ROOT / 'tools/parity.py')
        parity = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(parity)
        self.assertEqual(self.data['repositories']['products'], list(products))
        self.assertEqual(self.data['repositories']['kits'], list(parity.KITS))

    def test_every_pattern_reads_a_pin(self):
        for rule in self.data['scan']['patterns']:
            self.assertIn('pin', re.compile(rule['regex'], re.M).groupindex, rule['name'])
        for entry in self.data['inputs']:
            for loc in entry['locations']:
                if loc['form'] != 'lock':
                    self.assertIn('pin', re.compile(loc['pattern'], re.M).groupindex, entry['id'])

    def assert_wait_exemption_guard(self, data):
        exempt = {entry['id']: entry.get('wait_exempt_below')
                  for entry in data['inputs'] if 'wait_exempt_below' in entry}
        for input_id in sorted(exempt):
            if input_id != 'bbrelay':
                self.fail(f'wait_exempt_below is only allowed on bbrelay, not {input_id}')
        self.assertEqual(exempt.get('bbrelay'), '1.0.0',
                         'bbrelay must declare wait_exempt_below 1.0.0')

    def test_only_bbrelay_declares_a_wait_exemption(self):
        self.assert_wait_exemption_guard(self.data)
        fixture = copy.deepcopy(self.data)
        for entry in fixture['inputs']:
            if entry['id'] == 'openspec':
                entry['wait_exempt_below'] = '1.0.0'
        with self.assertRaisesRegex(AssertionError, 'openspec'):
            self.assert_wait_exemption_guard(fixture)

    def test_bbrelay_source_uses_the_prerelease_tag_pattern(self):
        entry = next(entry for entry in self.data['inputs'] if entry['id'] == 'bbrelay')
        sources = [source for source in entry['sources'] if source['kind'] == 'github-releases']
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]['tag'],
                         r'^v(?P<version>[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?)$')

    @unittest.skipUnless(shutil.which('git') and (ROOT / '.git').exists(), 'needs this checkout and git')
    def test_this_checkout_is_covered(self):
        tmp = tempfile.TemporaryDirectory(prefix='update-guard-', dir=test_setting('TEST_TMPDIR'))
        self.addCleanup(tmp.cleanup)
        (Path(tmp.name) / CORE).symlink_to(ROOT, target_is_directory=True)
        result = subprocess.run(
            [sys.executable, '-I', str(TOOL), 'inventory', '--repo', CORE, '--workspace', tmp.name],
            capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipUnless(shutil.which('git') and (ROOT / '.git').exists(), 'needs this checkout and git')
    def test_every_location_here_selects_the_guard(self):
        spec = importlib.util.spec_from_file_location('hull_areas_for_update_check', ROOT / 'tools/areas.py')
        areas = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(areas)
        amap = areas.load(ROOT / 'tools/test-areas.json')
        listed = subprocess.run(['git', '-C', str(ROOT), 'ls-files'], capture_output=True, text=True, check=True)
        files = [line for line in listed.stdout.splitlines() if line and not line.startswith('openspec/')]
        paths = sorted({loc['path'] for entry in self.data['inputs'] for loc in entry['locations']
                        if loc['repo'] == CORE})
        for helper in PINNED_HELPERS:
            self.assertIn(helper, paths, 'PINNED_HELPERS names a file that holds no pin')
        missing = [path for path in paths if 'test_update_check' not in areas.select(amap, ROOT, files, [path])['unit']]
        self.assertEqual(missing, [], 'add test_update_check to the area of each path in tools/test-areas.json, '
                                      'or list a test helper in PINNED_HELPERS')
