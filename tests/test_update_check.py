"""Exercise the reference update checker with local Git workspaces."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sandbox_profile import test_setting  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools/update-check.py'
CORE = 'hull-core'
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
        'sources': [{'kind': 'fixture'}],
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
            'sources': {'fixture': {'hosts': ['fixture.test']}},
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
