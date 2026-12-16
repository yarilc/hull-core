"""Checks for tools/parity.py, the family alignment tool, on a disposable workspace.

Reference-only, like tests/test_legacy_names.py. Each case builds a workspace
with the seven Hull checkouts of setup/family-paths.json, the ten toolchain kits
and the root files, then runs the tool on it with --workspace.
"""
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sandbox_profile import test_setting  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools/parity.py'
HULL = list(json.loads((ROOT / 'setup/family-paths.json').read_text())['products'])
NAMES = {'hull-core': 'Hull core', 'hull-amber': 'Claude', 'hull-cobalt': 'Antigravity', 'hull-jade': 'Codex',
         'hull-opal': 'Rovo Dev', 'hull-quartz': 'Pi', 'hull-slate': 'OpenCode'}
KITS = ['al2023-systemd-toolchain', 'docgen-toolchain', 'go-toolchain', 'jvm-toolchain', 'node-toolchain',
        'openspec-toolchain', 'powershell-toolchain', 'python-toolchain', 'rocky9-systemd-toolchain', 'rust-toolchain']
CONTRACT = 'docs/network-contract.md'
BLOCK = ('<!-- family-workspace:start -->\n'
         'The Hull repositories are sibling checkouts.\n'
         '\n'
         '- Shared rule.\n'
         '<!-- family-workspace:end -->')
SECTION_TITLE = 'Change workflow and validation environments'
# The fenced comment must not end the section early.
SECTION = ('Shared section text.\n'
           '\n'
           '```bash\n'
           '# a comment, not a heading\n'
           'run --check\n'
           '```\n'
           '\n'
           'More shared text.\n')
HEADER = ('| Wrapper | Contract adoption | Implementation | Real enforcement | Auth compatibility |\n'
          '| --- | --- | --- | --- | --- |\n')


def row(label, text='results'):
    return f'| {label} | Adopted `hull-ref-2` | {label} implementation | {label} {text} | compatible |\n'


def table(rows=None):
    labels = [NAMES['hull-core'] + ' (reference)'] + [NAMES[repo] for repo in HULL if repo != 'hull-core']
    return HEADER + ''.join(rows.get(label, row(label)) if rows else row(label) for label in labels)


def hull_agents(level='##'):
    return (f'# Repository Guidelines\n\n{level} Family workspace\n\n{BLOCK}\n\n{level} Other rules\n\nOwn text.\n\n'
            f'{level} {SECTION_TITLE}\n\n{SECTION}\n{level} Last section\n\nEnd.\n')


class Parity(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='hull-parity-', dir=test_setting('TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        self.workspace = Path(self.tmp.name)
        for repo in HULL:
            self.write(f'{repo}/agent/profile.json', json.dumps({'name': repo, 'display_name': NAMES[repo]}) + '\n')
            self.write(f'{repo}/AGENTS.md', hull_agents('#' if repo == 'hull-cobalt' else '##'))
            self.write(f'{repo}/CLAUDE.md', '@AGENTS.md\n')
            self.write(f'{repo}/{CONTRACT}', '# Network contract\n\nIntro.\n\n' + table() + '\nAfter the table.\n')
        for kit in KITS:
            self.write(f'{kit}/AGENTS.md', f'# Repository Guidelines\n\nA kit.\n\n## Family workspace\n\n{BLOCK}\n')
            self.write(f'{kit}/CLAUDE.md', '@AGENTS.md\n')
        self.write('AGENTS.md', f'# Workspace guidelines\n\nNot versioned.\n\n## Family workspace\n\n{BLOCK}\n')
        self.write('CLAUDE.md', '@AGENTS.md\n')

    def write(self, path, text):
        target = self.workspace / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def read(self, path):
        return (self.workspace / path).read_text()

    def edit(self, path, old, new, count=1):
        text = self.read(path)
        self.assertEqual(text.count(old), count, (path, old))
        self.write(path, text.replace(old, new))

    def snapshot(self):
        return {str(path.relative_to(self.workspace)): path.read_bytes()
                for path in sorted(self.workspace.rglob('*')) if path.is_file()}

    def run_tool(self, *args):
        return subprocess.run([sys.executable, '-I', str(TOOL), '--workspace', str(self.workspace), *args],
                              capture_output=True, text=True, timeout=60)

    def table_of(self, repo):
        lines = self.read(f'{repo}/{CONTRACT}').splitlines(keepends=True)
        start = lines.index(HEADER.splitlines(keepends=True)[0])
        end = start
        while end < len(lines) and lines[end].startswith('|'):
            end += 1
        return ''.join(lines[start:end])

    def test_aligned_workspace(self):
        result = self.run_tool('check')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for item in ('table', 'block', 'section', 'claude'):
            self.assertIn(f'{item}: aligned', result.stdout.splitlines())

    def test_block_and_section_differences_are_reported_and_synced(self):
        expected = {repo: self.read(f'{repo}/AGENTS.md') for repo in ('go-toolchain', 'hull-cobalt', 'hull-opal')}
        expected['root'] = self.read('AGENTS.md')
        self.edit('go-toolchain/AGENTS.md', '- Shared rule.', '- Shared rule, edited by hand.')
        self.edit('AGENTS.md', 'sibling checkouts.', 'sibling checkouts here.')
        self.edit('hull-cobalt/AGENTS.md', 'More shared text.', 'More text of cobalt.')
        self.edit('hull-opal/AGENTS.md', 'Shared section text.\n', 'Shared section text.\nAn opal line.\n')
        result = self.run_tool('check')
        self.assertEqual(result.returncode, 1, result.stderr)
        lines = result.stdout.splitlines()
        for line in ('block: go-toolchain/AGENTS.md differs from hull-core',
                     'block: AGENTS.md differs from hull-core',
                     'section: hull-cobalt/AGENTS.md differs from hull-core',
                     'section: hull-opal/AGENTS.md differs from hull-core',
                     'block: 2 copies differ', 'section: 2 copies differ', 'table: aligned'):
            self.assertIn(line, lines)
        result = self.run_tool('sync')
        self.assertEqual(result.returncode, 0, result.stderr)
        for line in ('wrote go-toolchain/AGENTS.md (block)', 'wrote AGENTS.md (block)',
                     'wrote hull-cobalt/AGENTS.md (section)', 'wrote hull-opal/AGENTS.md (section)', 'wrote 4 files'):
            self.assertIn(line, result.stdout.splitlines())
        for repo in ('go-toolchain', 'hull-cobalt', 'hull-opal'):
            self.assertEqual(self.read(f'{repo}/AGENTS.md'), expected[repo])
        self.assertEqual(self.read('AGENTS.md'), expected['root'])
        self.assertIn(f'\n# {SECTION_TITLE}\n', self.read('hull-cobalt/AGENTS.md'))
        self.assertEqual(self.run_tool('check').returncode, 0)

    def test_wrapper_row_is_copied_from_its_owner(self):
        old = row('Codex')
        new = row('Codex', 'results; hull-ref-3 adoption checks passed')
        self.edit(f'hull-jade/{CONTRACT}', old, new)
        result = self.run_tool('check', 'table')
        self.assertEqual(result.returncode, 1, result.stderr)
        lines = result.stdout.splitlines()
        for repo in HULL:
            line = f"table: {repo}/{CONTRACT}: row 'Codex' differs from hull-jade"
            if repo == 'hull-jade':
                self.assertNotIn(line, lines)
            else:
                self.assertIn(line, lines)
        self.assertIn('table: 6 copies differ', lines)
        before = self.snapshot()
        result = self.run_tool('sync')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('wrote 6 files', result.stdout.splitlines())
        jade = self.table_of('hull-jade')
        self.assertEqual(jade, table({'Codex': new}))
        after = self.snapshot()
        for repo in HULL:
            self.assertEqual(self.table_of(repo), jade)
            path = f'{repo}/{CONTRACT}'
            # Only the Codex row changed in the six other contracts.
            self.assertEqual(after[path], before[path].replace(old.encode(), new.encode()))
        self.assertEqual({path for path in after if after[path] != before[path]},
                         {f'{repo}/{CONTRACT}' for repo in HULL if repo != 'hull-jade'})

    def test_sync_from_one_repository(self):
        rows = {'Claude': row('Claude', 'release edit'), 'Codex': row('Codex', 'release edit')}
        for label, text in rows.items():
            self.edit(f'hull-core/{CONTRACT}', row(label), text)
        # Without --from, the owners' rows win over the reference's copy.
        result = self.run_tool('check', 'table')
        self.assertIn(f"table: hull-core/{CONTRACT}: row 'Claude' differs from hull-amber", result.stdout.splitlines())
        result = self.run_tool('sync', '--from', 'hull-core')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('wrote 6 files', result.stdout.splitlines())
        for repo in HULL:
            self.assertEqual(self.table_of(repo), table(rows))
        self.assertEqual(self.run_tool('check').returncode, 0)

    def test_from_needs_a_hull_repository_and_sync(self):
        for args in (('check', '--from', 'hull-core'), ('sync', '--from', 'go-toolchain'), ('check', 'tables')):
            with self.subTest(args=args):
                result = self.run_tool(*args)
                self.assertEqual(result.returncode, 2)

    def test_items_limit_the_check(self):
        self.edit(f'hull-jade/{CONTRACT}', row('Codex'), row('Codex', 'newer results'))
        result = self.run_tool('check', 'block', 'section')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn('table', result.stdout)
        self.assertIn('block: aligned', result.stdout.splitlines())

    def test_claude_file_is_reported_and_left(self):
        self.write('hull-amber/CLAUDE.md', '@AGENTS.md\nAlso read this.\n')
        self.write('CLAUDE.md', '')
        result = self.run_tool('check')
        self.assertEqual(result.returncode, 1, result.stderr)
        lines = result.stdout.splitlines()
        self.assertIn('claude: hull-amber/CLAUDE.md does not hold only @AGENTS.md', lines)
        self.assertIn('claude: CLAUDE.md does not hold only @AGENTS.md', lines)
        self.assertIn('claude: 2 copies differ', lines)
        before = self.snapshot()
        result = self.run_tool('sync')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('nothing to write', result.stdout.splitlines())
        self.assertEqual(self.snapshot(), before)

    def test_nothing_to_write(self):
        before = self.snapshot()
        result = self.run_tool('sync')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[-1], 'nothing to write')
        self.assertEqual(self.snapshot(), before)

    def test_unreadable_inputs_are_refused_before_any_write(self):
        contract = f'{CONTRACT}'
        cases = {
            'missing kit': ('rust-toolchain', lambda: self.remove('rust-toolchain')),
            'missing root AGENTS.md': ('AGENTS.md', lambda: (self.workspace / 'AGENTS.md').unlink()),
            'missing end marker': ('jvm-toolchain/AGENTS.md',
                                   lambda: self.edit('jvm-toolchain/AGENTS.md', '<!-- family-workspace:end -->', '')),
            'repeated block': ('hull-slate/AGENTS.md',
                               lambda: self.edit('hull-slate/AGENTS.md', BLOCK, BLOCK + '\n\n' + BLOCK)),
            'missing section': ('hull-quartz/AGENTS.md',
                                lambda: self.edit('hull-quartz/AGENTS.md', SECTION_TITLE, 'Change workflow')),
            'missing table': (f'hull-opal/{contract}',
                              lambda: self.edit(f'hull-opal/{contract}', HEADER, 'No table.\n')),
            'two tables': (f'hull-amber/{contract}',
                           lambda: self.edit(f'hull-amber/{contract}', 'After the table.\n',
                                             'After the table.\n\n' + table())),
            'wrong cell count': (f'hull-cobalt/{contract}',
                                 lambda: self.edit(f'hull-cobalt/{contract}', row('Pi'),
                                                   row('Pi').replace(' | compatible |', ' | compatible | extra |'))),
            'missing row': (f'hull-slate/{contract}', lambda: self.edit(f'hull-slate/{contract}', row('Pi'), '')),
            'row of no repository': (f'hull-jade/{contract}',
                                     lambda: self.edit(f'hull-jade/{contract}', row('Pi'), row('Pi') + row('Gemini'))),
        }
        for case, (path, mutate) in cases.items():
            with self.subTest(case=case):
                self.setUp()
                # A real difference elsewhere, which a sync would otherwise write.
                self.edit('go-toolchain/AGENTS.md', '- Shared rule.', '- Shared rule, edited.')
                mutate()
                before = self.snapshot()
                for command in ('check', 'sync'):
                    result = self.run_tool(command)
                    self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                    self.assertIn(path, result.stderr)
                    self.assertTrue(result.stderr.startswith('parity: '), result.stderr)
                self.assertEqual(self.snapshot(), before)

    def remove(self, repo):
        for path in sorted((self.workspace / repo).rglob('*'), reverse=True):
            path.rmdir() if path.is_dir() else path.unlink()
        (self.workspace / repo).rmdir()

    def test_kits_match_the_propagation_guide(self):
        spec = importlib.util.spec_from_file_location('parity_tool', TOOL)
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        guide = (ROOT / 'docs/propagation.md').read_text()
        paragraph = guide.split('\n## Toolchain kits\n', 1)[1].lstrip('\n').split('\n\n', 1)[0]
        self.assertEqual(sorted(tool.KITS), sorted(re.findall(r'`([a-z0-9-]+-toolchain)`', paragraph)))
        self.assertEqual(sorted(tool.KITS), KITS)


if __name__ == '__main__':
    unittest.main()
