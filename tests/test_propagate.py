"""Credential-free checks for tools/propagate.py on disposable git repositories."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spec_alignment  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools/propagate.py'
SAMPLE_PROFILE = {'name': 'hull-core', 'display_name': 'Hull core', 'wrapper': 'hull-core.sh',
                  'env_prefix': 'HULL_CORE', 'label_namespace': 'io.hull-core',
                  'identifiers': ['hull-core']}

ALIGNMENT = """SHARED_DIRECTORIES = ('network', 'setup')
SHARED_TESTS = ('tests/test_alignment.py', 'tests/test_shared.py'{extra})
"""
# Same structure as a wrapper's tests/test_reference_copy.py.
MANIFEST_HEAD = '''"""Per-agent check that the shared components equal the Claude reference copy.

The shared files must stay byte-identical to ``hull-amber`` at the tag.
"""
import hashlib
import json
REFERENCE_TAG = '{tag}'
REFERENCE_COMMIT = '{commit}'
SIBLING = ROOT.parent / 'hull-amber'
CLOSED_DIRECTORIES = ('network', 'setup')
SKIPPED_PARTS = ('__pycache__', 'bin')
MANIFEST = {{
{entries}}}


def differences(root):
    return []


def skip():
    return 'no sibling hull-amber checkout'
'''
# Same structure as a wrapper's docs/network-contract.md: the reference line, a
# prose line naming the tag as history, and the parity table, whose target row
# is the profile's display_name (Pi). As in the real tables, real enforcement
# cells link release records at the tag's commit.
RECORD_LINK = 'https://github.com/yarilc/hull-core/blob/{commit}/docs/validation.md#release-{tag}-2026-11-01'
CONTRACT = """The shared components come from `hull-core` at tag
`{tag}` (commit `{commit}`).

The guard fix arrived in `{tag}`, as recorded below.

| Wrapper | Contract adoption | Implementation | Real enforcement | Auth compatibility |
| --- | --- | --- | --- | --- |
| Sandbox (reference) | Reference (`{tag}`, shared core) | Guard integrated | WSL: `{tag}` modes passed (2026-11-01, [record](""" + RECORD_LINK + """)) | Not applicable |
| Codex | Adopted `{tag}`: shared core | Guard integrated | WSL: all modes passed on `{tag}` (2026-11-02; reference [record](""" + RECORD_LINK + """)) | Pending |
| Pi | Adopted `{tag}`: shared core | Guard integrated | WSL: all modes passed on `{tag}` (2026-11-03) | Pending |

Commit `{commit}` is the copied state.
"""
# A runner like Claude's: [[ ... ]] conditions, no --shared mode.
CLAUDE_RUNNER = """if [[ "${1:-}" == --wrapper ]]; then
    pattern=w
elif [[ "${1:-}" == --setup ]]; then
    pattern=s
elif [[ "${1:-}" == --setup-runtime ]]; then
    pattern=sr
elif [[ "${1:-}" == --qualification ]]; then
    pattern=q
elif [[ "${1:-}" == --network ]]; then
    pattern=n
elif [[ "${1:-}" == --guard || "${1:-}" == --guard-idle ]]; then
    pattern=g
fi
for name in HULL_TEST_ENGINE_SAMPLE HULL_TEST_SYSTEMD_SAMPLE; do
    [[ -z "${!name:-}" ]] || sample_environment+=(--env "$name=${!name}")
done
"""
PROFILE_WITH_IMAGES = ('{"name": "hull-quartz", "display_name": "Pi", '
                       '"images": {"agent": "localhost/pi", "toolchain": "localhost/pi-guard-toolchain"}}\n')
ENGINE_TESTS = {'tests/test_runtime.py': 'class SessionEngineTests(unittest.TestCase):\n    pass\n',
                'tests/test_network_runtime.py': ('class NetworkRuntime:\n'
                                                  '    def test_offline_session_engine_has_no_external_path(self):\n'
                                                  '        pass\n')}
ENGINE_IMPORT_TESTS = dict(ENGINE_TESTS, **{'tests/test_runtime.py': (
    'from engine_runtime_cases import SessionEngineTests  # noqa: F401  (shared session engine cases)\n')})
COMMON_IMPORT_LINE = 'from common_runtime_cases import CommonRuntimeTests  # noqa: F401  (shared runtime cases)\n'
COMMON_TESTS = {'tests/test_runtime.py': 'class CommonRuntimeTests(unittest.TestCase):\n    pass\n'}
COMMON_IMPORT_TESTS = {'tests/test_runtime.py': COMMON_IMPORT_LINE}
RUNNER = """case "${1:-}" in
    --wrapper) pattern=test_wrapper.py ;;
    --shared) pattern='' ;;
    --setup) pattern=test_setup.py ;;
    --guard|--guard-idle) pattern=test_guard.py ;;
    --network) pattern=test_network_runtime.py ;;
esac
for name in HULL_TEST_ENGINE_SAMPLE HULL_TEST_SYSTEMD_SAMPLE; do
    [[ -z "${!name:-}" ]] || sample_environment+=(--env "$name=${!name}")
done
"""


def load_tool(areas_map=None):
    import importlib.util
    spec = importlib.util.spec_from_file_location('propagate_tool', TOOL)
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    tool.AREAS_MAP = areas_map
    return tool


REAL_MAP = json.loads((ROOT / 'tools/test-areas.json').read_text())
WINDOWS_STEP = REAL_MAP['manual']['windows']
# The fixture's invented network files: mapped, with no mode, so a case shows
# only what its own change selects. Real paths keep their real areas.
FIXTURE_AREA = {'name': 'fixture-network', 'paths': ['network/a.py', 'network/b.py', 'network/c.py', 'network/gone.py']}


def git(repo, *args):
    return subprocess.run(['git', '-C', str(repo), *args], check=True, capture_output=True, text=True).stdout


def write(root, files):
    for name, text in files.items():
        path = Path(root) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def spec_doc(capability, requirements):
    body = f'# {capability} Specification\n\n'
    for title, text in requirements:
        body += (f'### Requirement: {title}\n{text}\n\n'
                 f'#### Scenario: Check\n- **WHEN** the check runs\n'
                 f'- **THEN** {capability} follows it\n\n')
    return body


class Propagation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='propagate-')
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.reference = base / 'reference'
        self.target = base / 'target'
        for repo in (self.reference, self.target):
            repo.mkdir()
            git(repo, 'init', '-q', '-b', 'main')
            git(repo, 'config', 'user.email', 'test@example.invalid')
            git(repo, 'config', 'user.name', 'Test')
        old = {'network/a.py': 'a = 1\n', 'network/b.py': 'b = 1\n', 'network/gone.py': 'gone\n',
               'setup/diagnostics.py': 'diagnostics = 1\n', 'setup/common.py': 'common = 1\n',
               'agent/profile.json': json.dumps(SAMPLE_PROFILE) + '\n',
               'tests/test_alignment.py': ALIGNMENT.format(extra=''), 'tests/test_shared.py': 'shared = 1\n',
               'tests/test_reference_only.py': 'not shared\n'}
        self.old_files = old
        self.areas_map = base / 'test-areas.json'
        fixture_map = json.loads(json.dumps(REAL_MAP))
        fixture_map['areas'].append(FIXTURE_AREA)
        self.areas_map.write_text(json.dumps(fixture_map))
        self.commit_tag(old, 'hull-ref-1')
        new = dict(old, **{'network/a.py': 'a = 2\n', 'network/c.py': 'c = 1\n', 'setup/common.py': 'common = 2\n',
                           'tests/test_alignment.py': ALIGNMENT.format(extra=", 'tests/test_new.py'"),
                           'tests/test_new.py': 'new = 1\n', 'tests/test_reference_only.py': 'changed\n'})
        del new['network/gone.py']
        self.commit_tag(new, 'hull-ref-2')
        self.old_commit = git(self.reference, 'rev-parse', 'hull-ref-1^{commit}').strip()
        self.new_commit = git(self.reference, 'rev-parse', 'hull-ref-2^{commit}').strip()
        # Target adopts network/ and the shared tests, but only setup/diagnostics.py.
        adopted = {name: old[name] for name in ('network/a.py', 'network/b.py', 'network/gone.py',
                                                 'setup/diagnostics.py', 'tests/test_alignment.py', 'tests/test_shared.py')}
        self.adopted_files = adopted
        write(self.target, adopted)
        write(self.target, {
            'tests/test_reference_copy.py': self.manifest('hull-ref-1', self.old_commit, adopted),
            'tests/run-runtime.sh': RUNNER,
            'README.md': 'Copied from tag `hull-ref-1`; see hull-ref-10 and hull-ref-1x.\n',
            'agent/profile.json': json.dumps({
                'name': 'hull-quartz', 'display_name': 'Pi', 'wrapper': 'hull-quartz.sh',
                'env_prefix': 'HULL_QUARTZ', 'label_namespace': 'io.hull-quartz',
                'identifiers': ['hull-quartz']}) + '\n',
            'docs/network-contract.md': CONTRACT.format(tag='hull-ref-1', commit=self.old_commit),
            'docs/validation.md': 'Adoption of `hull-ref-1`.\n',
            'CHANGELOG.md': 'Shared files now come from `hull-ref-1`.\n',
            'openspec/changes/archive/x/design.md': 'Copy from `hull-ref-1`.\n'})
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-q', '-m', 'adopt ref-1')

    def commit_tag(self, files, tag):
        for path in list(self.reference.rglob('*')):
            if path.is_file() and '.git' not in path.parts:
                path.unlink()
        write(self.reference, files)
        git(self.reference, 'add', '-A')
        git(self.reference, 'commit', '-q', '-m', tag)
        git(self.reference, 'tag', '-a', tag, '-m', tag)

    @staticmethod
    def manifest(tag, commit, files):
        entries = ''.join(f"    '{name}': '{hashlib.sha256(text.encode()).hexdigest()}',\n"
                          for name, text in sorted(files.items()))
        return MANIFEST_HEAD.format(tag=tag, commit=commit, entries=entries)

    def spec_files(self, specs, with_module=True, with_classes=True):
        files = dict(self.old_files)
        files['agent/profile.json'] = json.dumps(SAMPLE_PROFILE) + '\n'
        if with_module:
            files['tests/spec_alignment.py'] = (ROOT / 'tests/spec_alignment.py').read_text()
        if with_classes:
            files['tools/spec-classes.json'] = (ROOT / 'tools/spec-classes.json').read_text()
        for capability, text in specs.items():
            files[f'openspec/specs/{capability}/spec.md'] = text
        return files

    def tag_manifest(self, tag, files):
        classes = spec_alignment.parse_classes(json.loads((ROOT / 'tools/spec-classes.json').read_text()))
        profile = json.loads(files['agent/profile.json'])
        prefix, suffix = 'openspec/specs/', '/spec.md'
        specs = {path[len(prefix):-len(suffix)]: text for path, text in files.items()
                 if path.startswith(prefix) and path.endswith(suffix)}
        commit = git(self.reference, 'rev-parse', tag + '^{commit}').strip()
        return spec_alignment.build_manifest(specs, profile, classes, tag, commit)

    def point_target_at(self, tag, files=None):
        commit = git(self.reference, 'rev-parse', tag + '^{commit}').strip()
        updates = {'tests/test_reference_copy.py': self.manifest(tag, commit, self.adopted_files)}
        updates.update(files or {})
        write(self.target, updates)
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-q', '-m', 'point target at ' + tag)

    def run_tool(self, *args, old='hull-ref-1', new='hull-ref-2'):
        return subprocess.run([sys.executable, '-I', str(TOOL), str(self.target), old, new,
                               '--reference', str(self.reference), '--areas', str(self.areas_map), *args],
                              capture_output=True, text=True)

    def snapshot(self):
        return {p.relative_to(self.target): p.read_bytes() for p in self.target.rglob('*')
                if p.is_file() and '.git' not in p.parts}

    def test_manifest_is_pointed_at_the_reference(self):
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('manifest: names reference instead of hull-amber', result.stdout)
        self.assertIn('hull-amber', (self.target / 'tests/test_reference_copy.py').read_text())
        result = self.run_tool('--apply')
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.target / 'tests/test_reference_copy.py').read_text()
        self.assertNotIn('hull-amber', text)
        self.assertNotIn('Claude', text)
        self.assertIn("SIBLING = ROOT.parent / 'reference'", text)
        self.assertIn('equal the reference reference copy.', text)
        self.assertIn('byte-identical to ``reference`` at the tag', text)
        self.assertIn("'no sibling reference checkout'", text)

    def test_manifest_already_naming_the_reference_is_kept(self):
        path = self.target / 'tests/test_reference_copy.py'
        path.write_text(path.read_text().replace('hull-amber', 'reference'))
        git(self.target, 'commit', '-q', '-am', 'name reference')
        before = path.read_text()
        result = self.run_tool('--apply')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('manifest: names', result.stdout)
        after = path.read_text()
        self.assertEqual(after.replace('hull-ref-2', 'hull-ref-1').replace(self.new_commit, self.old_commit)
                         .split('MANIFEST = {')[0], before.split('MANIFEST = {')[0])

    def test_manifest_without_sibling_is_refused(self):
        path = self.target / 'tests/test_reference_copy.py'
        path.write_text(path.read_text().replace("SIBLING = ROOT.parent / 'hull-amber'\n", ''))
        git(self.target, 'commit', '-q', '-am', 'drop sibling')
        before = self.snapshot()
        result = self.run_tool('--apply')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('SIBLING', result.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_new_shared_directory_is_adopted_with_the_tag(self):
        current = {p.relative_to(self.reference).as_posix(): p.read_text()
                   for p in self.reference.rglob('*') if p.is_file() and '.git' not in p.parts}
        newer = dict(current, **{'launcher/core.sh': 'core = 1\n', 'tests/test_alignment.py': ALIGNMENT.format(
            extra=", 'tests/test_new.py'").replace("('network', 'setup')", "('network', 'setup', 'launcher')")})
        self.commit_tag(newer, 'hull-ref-3')
        result = self.run_tool(new='hull-ref-3')
        self.assertEqual(result.returncode, 0, result.stderr)
        added = next(line for line in result.stdout.splitlines() if line.startswith('added:'))
        self.assertIn('launcher/core.sh', added)
        self.assertNotIn('launcher/core.sh', next(line for line in result.stdout.splitlines()
                                                  if line.startswith('not adopted:')))

    def test_dry_run_plans_without_writing(self):
        before = self.snapshot()
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('modified: network/a.py, tests/test_alignment.py\n', result.stdout)
        self.assertIn('added: network/c.py, tests/test_new.py\n', result.stdout)
        self.assertIn('removed: network/gone.py\n', result.stdout)
        self.assertIn('not adopted: setup/common.py\n', result.stdout)
        # The contract: the tag and the commit of the reference line, the Pi and
        # reference adoption cells, and the last commit. Seven history mentions
        # stay: five of the tag, and the commit of the two record links.
        self.assertIn('documents: README.md (1), docs/network-contract.md (5, 7 kept)\n', result.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(git(self.target, 'branch', '--show-current').strip(), 'main')

    def test_apply_copies_rewrites_and_keeps_history(self):
        result = self.run_tool('--apply')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(git(self.target, 'branch', '--show-current').strip(), 'adopt-hull-ref-2')
        for name in ('network/a.py', 'network/c.py', 'tests/test_new.py', 'tests/test_alignment.py'):
            expected = git(self.reference, 'show', f'hull-ref-2:{name}')
            self.assertEqual((self.target / name).read_text(), expected, name)
        self.assertFalse((self.target / 'network/gone.py').exists())
        self.assertFalse((self.target / 'setup/common.py').exists())
        manifest = (self.target / 'tests/test_reference_copy.py').read_text()
        self.assertIn("REFERENCE_TAG = 'hull-ref-2'", manifest)
        self.assertIn(f"REFERENCE_COMMIT = '{self.new_commit}'", manifest)
        self.assertNotIn('network/gone.py', manifest)
        for name in ('network/a.py', 'network/b.py', 'network/c.py', 'setup/diagnostics.py', 'tests/test_new.py'):
            digest = hashlib.sha256((self.target / name).read_bytes()).hexdigest()
            self.assertIn(f"    '{name}': '{digest}',\n", manifest)
        self.assertTrue(manifest.endswith("def skip():\n    return 'no sibling reference checkout'\n"))
        readme = (self.target / 'README.md').read_text()
        self.assertEqual(readme, 'Copied from tag `hull-ref-2`; see hull-ref-10 and hull-ref-1x.\n')
        self.assertEqual((self.target / 'docs/network-contract.md').read_text(), self.adopted_contract())
        for name in ('docs/validation.md', 'CHANGELOG.md', 'openspec/changes/archive/x/design.md'):
            self.assertIn('hull-ref-1`', (self.target / name).read_text(), name)
        # No version-control side effects beyond the branch.
        self.assertEqual(git(self.target, 'log', '--oneline').count('\n'), 1)
        self.assertTrue(git(self.target, 'status', '--porcelain').strip())

    def test_apply_prunes_empty_subdirectories_left_by_removed_files(self):
        old_with_dirs = dict(self.old_files, **{
            'network/catalog/a.json': '{"a": 1}\n',
            'network/catalog/nested/b.json': '{"b": 2}\n',
            'network/kept/only.json': '{"k": 1}\n',
        })
        self.commit_tag(old_with_dirs, 'hull-ref-10')
        new_without_dirs = dict(self.old_files)
        self.commit_tag(new_without_dirs, 'hull-ref-11')
        ref10_commit = git(self.reference, 'rev-parse', 'hull-ref-10^{commit}').strip()
        adopted = {name: old_with_dirs[name] for name in (
            'network/a.py', 'network/b.py', 'network/gone.py',
            'network/catalog/a.json', 'network/catalog/nested/b.json', 'network/kept/only.json',
            'setup/diagnostics.py', 'tests/test_alignment.py', 'tests/test_shared.py')}
        write(self.target, adopted)
        write(self.target, {
            'tests/test_reference_copy.py': self.manifest('hull-ref-10', ref10_commit, adopted),
            'docs/network-contract.md': CONTRACT.format(tag='hull-ref-10', commit=ref10_commit),
            'README.md': 'Copied from tag `hull-ref-10`.\n',
            'network/kept/local-note.txt': 'keep directory\n',
        })
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-q', '-m', 'adopt ref-10')
        result = self.run_tool('--apply', old='hull-ref-10', new='hull-ref-11')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.target / 'network/catalog').exists())
        self.assertFalse((self.target / 'network/kept/only.json').exists())
        self.assertTrue((self.target / 'network/kept/local-note.txt').is_file())
        self.assertTrue((self.target / 'network').is_dir())

    def adopted_contract(self):
        """The fixture contract after adopting hull-ref-2: only its current references moved.
        The old commit moves outside the parity table; the table's record links keep it."""
        text = (CONTRACT.format(tag='hull-ref-1', commit=self.old_commit)
                .replace('`hull-ref-1` (commit', '`hull-ref-2` (commit')
                .replace('| Reference (`hull-ref-1`,', '| Reference (`hull-ref-2`,')
                .replace('| Pi | Adopted `hull-ref-1`:', '| Pi | Adopted `hull-ref-2`:'))
        return ''.join(line if line.startswith('|') else line.replace(self.old_commit, self.new_commit)
                       for line in text.splitlines(keepends=True))

    def test_contract_keeps_parity_history_and_other_rows(self):
        result = self.run_tool('--apply')
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = (self.target / 'docs/network-contract.md').read_text().splitlines()
        self.assertIn('The guard fix arrived in `hull-ref-1`, as recorded below.', lines)
        rows = {line.split(' | ')[0][2:]: line.split(' | ') for line in lines if line.startswith('| ')}
        # Real enforcement cells name the tag each result ran at.
        for label in ('Sandbox (reference)', 'Codex', 'Pi'):
            self.assertIn('`hull-ref-1`', rows[label][3], label)
        # Another wrapper holding the same tag keeps its adoption.
        self.assertEqual(rows['Codex'][1], 'Adopted `hull-ref-1`: shared core')
        self.assertEqual(rows['Pi'][1], 'Adopted `hull-ref-2`: shared core')
        self.assertEqual(rows['Sandbox (reference)'][1], 'Reference (`hull-ref-2`, shared core)')

    def test_contract_keeps_commit_pinned_parity_history(self):
        result = self.run_tool('--apply')
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.target / 'docs/network-contract.md').read_text()
        rows = {line.split(' | ')[0][2:]: line for line in text.splitlines() if line.startswith('| ')}
        link = RECORD_LINK.format(commit=self.old_commit, tag='hull-ref-1')
        # The reference row is one of the two rows whose adoption cell moves; Codex is another wrapper.
        for label in ('Sandbox (reference)', 'Codex'):
            self.assertIn(link, rows[label], label)
        self.assertEqual(text.count(self.old_commit), 2)
        self.assertIn(f'`hull-ref-2` (commit `{self.new_commit}`)', text)
        self.assertIn(f'Commit `{self.new_commit}` is the copied state.', text)

    def test_contract_without_parity_table_moves_its_reference_line(self):
        contract = self.target / 'docs/network-contract.md'
        contract.write_text(CONTRACT.format(tag='hull-ref-1', commit=self.old_commit).split('| Wrapper')[0])
        (self.target / 'agent/profile.json').unlink()
        git(self.target, 'commit', '-qam', 'no parity table')
        result = self.run_tool('--apply')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('docs/network-contract.md (2, 1 kept)\n', result.stdout)
        text = contract.read_text()
        self.assertIn(f'`hull-ref-2` (commit `{self.new_commit}`)', text)
        self.assertIn('The guard fix arrived in `hull-ref-1`', text)

    def test_contract_that_names_no_target_row_is_refused(self):
        contract = self.target / 'docs/network-contract.md'
        profile = self.target / 'agent/profile.json'
        pi_row = next(line for line in contract.read_text().splitlines(keepends=True) if line.startswith('| Pi |'))
        cases = (
            ('cannot read agent/profile.json', lambda: profile.unlink()),
            ('has no display_name', lambda: profile.write_text('{"name": "hull-quartz"}\n')),
            ("has 0 parity rows for 'Pi'", lambda: contract.write_text(contract.read_text().replace('| Pi |', '| Py |'))),
            ("has 2 parity rows for 'Pi'", lambda: contract.write_text(contract.read_text().replace(pi_row, pi_row * 2))),
            ('a parity row needs the 5 cells', lambda: contract.write_text(
                contract.read_text().replace('| Codex | Adopted', '| Codex | x | Adopted'))))
        for message, edit in cases:
            with self.subTest(message=message):
                edit()
                git(self.target, 'add', '-A')
                git(self.target, 'commit', '-qm', 'break the parity row')
                before = self.snapshot()
                for args in ((), ('--apply',)):
                    result = self.run_tool(*args)
                    self.assertEqual(result.returncode, 1, result.stdout)
                    self.assertIn(message, result.stderr)
                    self.assertEqual(self.snapshot(), before)
                    self.assertEqual(git(self.target, 'branch', '--show-current').strip(), 'main')
                git(self.target, 'reset', '-q', '--hard', 'HEAD~1')

    def test_checklist_follows_the_changed_files_and_runner(self):
        result = self.run_tool()
        line = next(l for l in result.stdout.splitlines() if l.startswith('Run in the session: '))
        # The narrow perimeter: the real-profile unit modules, never --shared.
        self.assertEqual(line, 'Run in the session: HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile; python3 -I ../hull-core/tools/legacy-names.py .')
        self.assertIn('migration: tests/run-runtime.sh still offers --shared: remove it, the checklist no longer names it',
                      result.stdout)
        self.assertRegex(result.stdout, r'\nchecklist map: tools/test-areas.json sha256 [0-9a-f]{64}\n')
        self.assertIn('## Adoption of `hull-ref-2`:', result.stdout)
        self.assertIn('Adopt hull-ref-2', result.stdout)
        # The map selects the wrapper modes the runner offers: a setup module the launcher runs selects
        # --wrapper (--setup is fixture-only); proxy code selects --network, and no longer --guard.
        new = {'network/a.py': 'a = 2\n', 'network/b.py': 'b = 1\n', 'network/c.py': 'c = 1\n',
               'network/proxy.py': 'proxy\n', 'setup/diagnostics.py': 'diagnostics = 2\n',
               'setup/common.py': 'common = 2\n',
               'tests/test_alignment.py': ALIGNMENT.format(extra=", 'tests/test_new.py'"),
               'tests/test_shared.py': 'shared = 1\n', 'tests/test_new.py': 'new = 1\n',
               'tests/test_reference_only.py': 'changed\n'}
        self.commit_tag(new, 'hull-ref-3')
        result = self.run_tool(new='hull-ref-3')
        self.assertEqual(result.returncode, 0, result.stderr)
        line = next(l for l in result.stdout.splitlines() if l.startswith('Run in the session: '))
        self.assertEqual(line, 'Run in the session: HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile; '
                               'python3 -I ../hull-core/tools/legacy-names.py .; '
                               'bash tests/run-runtime.sh --wrapper; bash tests/run-runtime.sh --network')

    def test_runner_modes_in_if_conditions(self):
        # Claude's runner tests modes in [[ ... ]] conditions, two of them joined by ||.
        tool = load_tool(self.areas_map)
        runner = self.target / 'tests/run-runtime.sh'
        runner.write_text('if [[ "${1:-}" == --wrapper ]]; then\n    pattern=w\n'
                          'elif [[ "${1:-}" == --setup ]]; then\n    pattern=s\n'
                          'elif [[ "${1:-}" == --network || "${1:-}" == --network-extra ]]; then\n    pattern=n\nfi\n')
        self.assertEqual(tool.runner_modes(self.target), {'--wrapper', '--setup', '--network', '--network-extra'})
        self.assertEqual(tool.checklist(self.target, ['network/session.py']), [
            tool.Entry('unit', 'unit', 'python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile'),
            tool.LEGACY_CHECK,
            tool.Entry('mode', 'wrapper', 'bash tests/run-runtime.sh --wrapper'),
            tool.Entry('mode', 'network', 'bash tests/run-runtime.sh --network')])

    def test_checklist_runs_the_legacy_name_check_on_the_target(self):
        tool = load_tool(self.areas_map)
        entries = tool.checklist(self.target, ['README.md'])
        self.assertIn(tool.Entry('check', 'legacy', 'python3 -I ../hull-core/tools/legacy-names.py .'), entries)
        self.assertEqual(entries.index(tool.LEGACY_CHECK), [e.kind for e in entries].index('unit') + 1)

    def claude_like(self, files=None):
        """The fixture target with Claude's runner shape, a profile naming images, and extra test files."""
        write(self.target, dict({'tests/run-runtime.sh': CLAUDE_RUNNER, 'agent/profile.json': PROFILE_WITH_IMAGES},
                                **(files or {})))
        return load_tool(self.areas_map)

    def names(self, entries):
        return [entry.name for entry in entries if entry.kind in ('unit', 'mode')]

    def test_checklist_adds_the_targets_image_pin_test_once(self):
        tool = self.claude_like({'tests/test_image_pins.py': ''})
        entries = tool.checklist(self.target, ['network/guard-build.Containerfile', 'network/Containerfile'])
        self.assertEqual(next(entry.command for entry in entries if entry.kind == 'unit').split()[3:], [
            'tests.test_reference_copy', 'tests.test_alignment', 'tests.test_agent_profile', 'tests.test_image_pins'])

    def test_checklist_excludes_shared_modules(self):
        shared_files = {'tests/test_guard.py', 'tests/test_setup.py', 'tests/test_engine.py'}
        tool = self.claude_like({path: '' for path in shared_files})
        entries = tool.checklist(self.target, ['network/guard-build.Containerfile', 'launcher/engine/Containerfile'],
                                 shared_files=shared_files)
        self.assertEqual(next(entry.command for entry in entries if entry.kind == 'unit').split()[3:], [
            'tests.test_reference_copy', 'tests.test_alignment', 'tests.test_agent_profile'])

    def test_checklist_does_not_repeat_a_module_run_by_a_mode(self):
        tool = self.claude_like({'tests/test_wrapper.py': ''})
        entries = tool.checklist(self.target, ['launcher/core.sh'])
        self.assertIn('wrapper', self.names(entries))
        self.assertEqual(next(entry.command for entry in entries if entry.kind == 'unit').split()[3:], [
            'tests.test_reference_copy', 'tests.test_alignment', 'tests.test_agent_profile'])

    def test_checklist_omits_a_module_missing_from_the_target(self):
        tool = self.claude_like()
        entries = tool.checklist(self.target, ['network/Containerfile'])
        self.assertEqual(next(entry.command for entry in entries if entry.kind == 'unit').split()[3:], [
            'tests.test_reference_copy', 'tests.test_alignment', 'tests.test_agent_profile'])

    def test_launcher_core_selects_the_modes_that_run_the_installed_wrapper(self):
        tool = self.claude_like()
        entries = tool.checklist(self.target, ['launcher/core.sh'])
        self.assertEqual(self.names(entries), ['unit', 'setup-runtime', 'qualification', 'wrapper', 'runtime', 'network'])
        self.assertIn(tool.Entry('mode', 'runtime', 'bash tests/run-runtime.sh'), entries)
        self.assertNotIn('prepare', [entry.kind for entry in entries])

    def test_setup_module_run_by_the_launcher(self):
        tool = self.claude_like()
        self.assertEqual(self.names(tool.checklist(self.target, ['setup/toolchains.py'])),
                         ['unit', 'setup-runtime', 'wrapper'])

    def test_session_code_selects_network_and_qualification_not_the_guard(self):
        tool = self.claude_like()
        names = self.names(tool.checklist(self.target, ['network/session.py'], ('network/session.py',)))
        self.assertEqual(names, ['unit', 'qualification', 'wrapper', 'network'])

    def test_uncovered_file_selects_every_offered_mode(self):
        tool = self.claude_like()
        names = self.names(tool.checklist(self.target, ['network/new_helper.py']))
        self.assertEqual(names, ['unit', 'setup-runtime', 'qualification', 'wrapper', 'runtime', 'network'])
        self.assertEqual(tool.uncovered(['network/new_helper.py', 'network/a.py', 'network/agent_profile.py']),
                         ['network/new_helper.py', 'network/agent_profile.py'])

    def test_claude_adoption_of_sandbox_ref_36(self):
        # The shared files that hull-ref-35..hull-ref-36 changed in Claude's adopted scope.
        changed = ['launcher/core.sh', 'launcher/engine/.containerignore', 'launcher/engine/Containerfile',
                   'launcher/engine/cgroup.sh', 'launcher/engine/entrypoint.sh', 'launcher/engine/start.sh',
                   'network/qualification_records.py', 'network/qualify.py', 'setup/common.py', 'setup/engine.py',
                   'setup/toolchains.py', 'tests/fake_podman.py', 'tests/test_engine.py', 'tests/test_launcher.py',
                   'tests/test_qualification.py', 'tests/test_toolchains.py']
        tool = self.claude_like(dict(ENGINE_TESTS, **{'tests/test_image_pins.py': '',
                                                     'tests/test_setup_wrapper.py': ''}))
        entries = tool.checklist(self.target, changed, ('network/qualify.py', 'setup/engine.py'))
        runs = [entry for entry in entries if entry.kind in ('unit', 'mode')]
        self.assertEqual([entry.command for entry in runs], [
            'python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile '
            'tests.test_image_pins tests.test_setup_wrapper', 'bash tests/run-runtime.sh --setup-runtime',
            'bash tests/run-runtime.sh --qualification', 'bash tests/run-runtime.sh --wrapper',
            'bash tests/run-runtime.sh', 'bash tests/run-runtime.sh --network'])

    def test_engine_inputs_select_the_engine_cases(self):
        for name, fixture in (('class', ENGINE_TESTS), ('import', ENGINE_IMPORT_TESTS)):
            tool = self.claude_like(fixture)
            for changed in (['setup/engine.py'], ['launcher/engine/start.sh']):
                with self.subTest(fixture=name, changed=changed):
                    entries = tool.checklist(self.target, changed)
                    self.assertIn(tool.Entry('prepare', 'engine', 'podman build --pull=never --tag '
                                             'localhost/pi-engine:latest launcher/engine'), entries)
                    self.assertIn(tool.Entry('mode', 'runtime-engine',
                                             'bash tests/run-runtime.sh -k SessionEngineTests'), entries)
                    self.assertIn(tool.Entry('mode', 'network-engine', 'bash tests/run-runtime.sh --network '
                                             '-k test_offline_session_engine_has_no_external_path'), entries)
                    self.assertNotIn('runtime', self.names(entries))
                    self.assertNotIn('network', self.names(entries))

    def test_engine_inputs_without_the_cases_select_the_full_modes(self):
        tool = self.claude_like()
        entries = tool.checklist(self.target, ['launcher/engine/Containerfile'])
        self.assertIn('runtime', self.names(entries))
        self.assertIn('network', self.names(entries))
        self.assertFalse({'runtime-engine', 'network-engine'} & set(self.names(entries)))

    def test_full_mode_drops_its_selection(self):
        tool = self.claude_like(ENGINE_TESTS)
        entries = tool.checklist(self.target, ['launcher/core.sh', 'launcher/engine/start.sh'])
        # The launcher core names the default runtime mode and --network in full: both engine selections go.
        self.assertEqual(self.names(entries), ['unit', 'setup-runtime', 'qualification', 'wrapper', 'runtime', 'network'])
        self.assertEqual(len(entries), len(set(entries)))

    def test_qualified_file_selects_qualification(self):
        tool = self.claude_like()
        self.assertEqual(self.names(tool.checklist(self.target, ['network/a.py'])), ['unit'])
        self.assertIn('qualification', self.names(tool.checklist(self.target, ['network/a.py'], ('network/a.py',))))
        # SHARED_CODE is read from the tag; computed entries (the built guard, the profile) are not copied files.
        current = {path.relative_to(self.reference).as_posix(): path.read_text()
                   for path in self.reference.rglob('*') if path.is_file() and '.git' not in path.parts}
        self.commit_tag(dict(current, **{'network/qualification_records.py': (
            "GUARD = 'guard'\nSHARED_CODE = ('network/a.py', 'network/bin/' + GUARD, 'setup/engine.py')\n")}),
            'hull-ref-3')
        tool.REFERENCE = self.reference
        self.assertEqual(tool.qualified_code('hull-ref-3'), ('network/a.py', 'setup/engine.py'))
        self.assertEqual(tool.qualified_code('hull-ref-1'), ())

    def test_fixture_only_shared_test_modules_stay_in_the_reference(self):
        # Fixture-only modules and modes are the reference's; the target's setup runtime tests
        # import test_setup's helpers, so their own mode runs.
        tool = self.claude_like({'tests/test_setup_runtime.py': 'from test_setup import pty_run\n'})
        entries = tool.checklist(self.target, ['tests/test_engine.py', 'tests/test_toolchains.py', 'tests/test_setup.py'])
        self.assertEqual([entry for entry in entries if entry.kind in ('unit', 'mode')], [
            tool.Entry('unit', 'unit', 'python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile'),
            tool.Entry('mode', 'setup-runtime', 'bash tests/run-runtime.sh --setup-runtime')])
        entries = tool.checklist(self.target, ['tests/test_mux.py'])
        self.assertEqual(next(entry.command for entry in entries if entry.kind == 'unit'), 'python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile')

    def test_fixture_only_modes_stay_in_the_reference(self):
        # As in Codex's runner: --wrapper's branch comes right before --shared's.
        runner = ('case "${1:-}" in\n    --wrapper) pattern=\'test_[lw][ar][au]*.py\' ;;\n'
                  "    --shared) pattern='' ;;\n    --mux) pattern=test_mux.py ;;\n"
                  '    --guard) pattern=test_guard.py ;;\n    --network) pattern=n ;;\nesac\n'
                  'for name in HULL_TEST_ENGINE_SAMPLE HULL_TEST_SYSTEMD_SAMPLE; do :; done\n')
        tool = self.claude_like({'tests/run-runtime.sh': runner})
        self.assertEqual(self.names(tool.checklist(self.target, ['network/mux.py'])), ['unit', 'runtime', 'network'])
        self.assertEqual(tool.migration_notes(self.target), [
            'tests/run-runtime.sh still offers --shared: remove it, the checklist no longer names it',
            'tests/run-runtime.sh --wrapper still runs test_launcher.py (test_[lw][ar][au]*.py): '
            'run tests/test_wrapper.py only'])
        # A runner already narrowed has nothing left to migrate.
        (self.target / 'tests/run-runtime.sh').write_text(
            'if [[ "${1:-}" == --wrapper ]]; then\n    project_mode=ro\n    pattern=test_wrapper.py\nfi\n'
            'for name in HULL_TEST_ENGINE_SAMPLE HULL_TEST_SYSTEMD_SAMPLE; do :; done\n')
        self.assertEqual(tool.migration_notes(self.target), [])

    def test_engine_case_migration_notes(self):
        tool = load_tool(self.areas_map)
        import_line = 'from engine_runtime_cases import SessionEngineTests  # noqa: F401  (shared session engine cases)\n'
        migrated_runner = (
            'for name in HULL_TEST_ENGINE_SAMPLE HULL_TEST_SYSTEMD_SAMPLE; do\n'
            '    :\n'
            'done\n')
        marker = 'tests/'
        write(self.target, {
            'tests/test_runtime.py': COMMON_IMPORT_LINE + 'class SessionEngineTests(unittest.TestCase):\n    pass\n',
            'tests/run-runtime.sh': migrated_runner})
        notes = tool.migration_notes(self.target)
        runtime_notes = [note for note in notes if note.startswith(marker + 'test_runtime.py:')]
        self.assertEqual(len(runtime_notes), 1, notes)
        self.assertIn('from engine_runtime_cases import SessionEngineTests', runtime_notes[0])
        self.assertFalse([note for note in notes if note.startswith(marker + 'run-runtime.sh:')])
        write(self.target, {
            'tests/test_runtime.py': COMMON_IMPORT_LINE + '# no engine cases\n',
            'tests/run-runtime.sh': 'podman run --rm <image>\n'})
        notes = tool.migration_notes(self.target)
        self.assertEqual(len([note for note in notes if note.startswith(marker + 'test_runtime.py:')]), 1, notes)
        runner_notes = [note for note in notes if note.startswith(marker + 'run-runtime.sh:')]
        self.assertEqual(len(runner_notes), 1, notes)
        self.assertIn('HULL_TEST_ENGINE_SAMPLE', runner_notes[0])
        self.assertIn('HULL_TEST_SYSTEMD_SAMPLE', runner_notes[0])
        write(self.target, {
            'tests/test_runtime.py': import_line + COMMON_IMPORT_LINE,
            'tests/run-runtime.sh': migrated_runner})
        self.assertFalse([note for note in tool.migration_notes(self.target) if note.startswith(marker)])
        # One forwarded override is not enough: both names must reach the runner container.
        write(self.target, {
            'tests/run-runtime.sh': 'HULL_TEST_ENGINE_SAMPLE only\n'})
        notes = tool.migration_notes(self.target)
        self.assertEqual(len([note for note in notes if note.startswith(marker + 'run-runtime.sh:')]), 1, notes)

    def test_common_runtime_case_migration_notes(self):
        tool = load_tool(self.areas_map)
        engine_import = 'from engine_runtime_cases import SessionEngineTests\n'
        migrated_runner = (
            'for name in HULL_TEST_ENGINE_SAMPLE HULL_TEST_SYSTEMD_SAMPLE; do\n'
            '    :\n'
            'done\n')
        message = ('tests/test_runtime.py: import CommonRuntimeTests with from common_runtime_cases import '
                   'CommonRuntimeTests, remove the cases that the runtime case map marks as dropped, and '
                   'keep the image and agent cases (docs/propagation.md, "First adoption with the shared '
                   'runtime cases")')
        write(self.target, {
            'tests/test_runtime.py': engine_import + 'class RuntimeTests(unittest.TestCase):\n    pass\n',
            'tests/run-runtime.sh': migrated_runner})
        common_notes = [n for n in tool.migration_notes(self.target) if 'CommonRuntimeTests' in n]
        self.assertEqual(common_notes, [message])
        write(self.target, {
            'tests/test_runtime.py': engine_import + COMMON_IMPORT_LINE
            + 'class CommonRuntimeTests(unittest.TestCase):\n    pass\n',
            'tests/run-runtime.sh': migrated_runner})
        common_notes = [n for n in tool.migration_notes(self.target) if 'CommonRuntimeTests' in n]
        self.assertEqual(common_notes, [message])
        write(self.target, {
            'tests/test_runtime.py': engine_import + COMMON_IMPORT_LINE
            + 'class RuntimeTests(unittest.TestCase):\n    pass\n',
            'tests/run-runtime.sh': migrated_runner})
        self.assertEqual([n for n in tool.migration_notes(self.target) if 'CommonRuntimeTests' in n], [])

    def test_common_case_migration_agrees_with_the_alignment_check(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location('alignment_check', ROOT / 'tests/test_alignment.py')
        alignment = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(alignment)
        tool = load_tool(self.areas_map)
        engine_import = 'from engine_runtime_cases import SessionEngineTests\n'
        write(self.target, {'tests/run-runtime.sh': 'HULL_TEST_ENGINE_SAMPLE HULL_TEST_SYSTEMD_SAMPLE\n'})
        sources = {
            'import': ('from common_runtime_cases import CommonRuntimeTests  # noqa: F401\n', False),
            'import among names': ('from common_runtime_cases import engine_budgets, CommonRuntimeTests\n', False),
            'aliased import': ('from common_runtime_cases import CommonRuntimeTests as Cases\n', True),
            'other module': ('from runtime_cases import CommonRuntimeTests\n', True),
            'relative import': ('from .common_runtime_cases import CommonRuntimeTests\n', True),
            'import inside a function': ('def load():\n    from common_runtime_cases import CommonRuntimeTests\n', True),
            'own class': ('class CommonRuntimeTests:\n    pass\n', True),
            'import and own class': ('from common_runtime_cases import CommonRuntimeTests\n'
                                     'class CommonRuntimeTests:\n    pass\n', True),
            'nested own class': ('from common_runtime_cases import CommonRuntimeTests\n'
                                 'class Outer:\n    class CommonRuntimeTests:\n        pass\n', True),
            'no common cases': ('# none\n', True),
            'syntax error': ('class (\n', True),
        }
        for name, (source, expected) in sources.items():
            with self.subTest(source=name):
                write(self.target, {'tests/test_runtime.py': engine_import + source})
                planned = any('CommonRuntimeTests' in note for note in tool.migration_notes(self.target))
                self.assertEqual(planned, expected)
                self.assertEqual(bool(alignment.common_runtime_case_problems(self.target)), expected)

    def test_engine_case_migration_agrees_with_the_alignment_check(self):
        # The plan and the shared checkout check parse tests/test_runtime.py separately: the plan
        # names the migration exactly when the target's alignment check would fail.
        import importlib.util
        spec = importlib.util.spec_from_file_location('alignment_check', ROOT / 'tests/test_alignment.py')
        alignment = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(alignment)
        tool = load_tool(self.areas_map)
        write(self.target, {'tests/run-runtime.sh': 'HULL_TEST_ENGINE_SAMPLE HULL_TEST_SYSTEMD_SAMPLE\n'})
        sources = {
            'import': ('from engine_runtime_cases import SessionEngineTests  # noqa: F401\n', False),
            'import among names': ('from engine_runtime_cases import engine_budgets, SessionEngineTests\n', False),
            'aliased import': ('from engine_runtime_cases import SessionEngineTests as Engine\n', True),
            'other module': ('from runtime_cases import SessionEngineTests\n', True),
            'relative import': ('from .engine_runtime_cases import SessionEngineTests\n', True),
            'import inside a function': ('def load():\n    from engine_runtime_cases import SessionEngineTests\n', True),
            'own class': ('class SessionEngineTests:\n    pass\n', True),
            'import and own class': ('from engine_runtime_cases import SessionEngineTests\n'
                                     'class SessionEngineTests:\n    pass\n', True),
            'nested own class': ('from engine_runtime_cases import SessionEngineTests\n'
                                 'class Outer:\n    class SessionEngineTests:\n        pass\n', True),
            'no engine cases': ('# none\n', True),
            'syntax error': ('class (\n', True),
        }
        for name, (source, expected) in sources.items():
            with self.subTest(source=name):
                write(self.target, {'tests/test_runtime.py': COMMON_IMPORT_LINE + source})
                planned = any(note.startswith('tests/test_runtime.py:') for note in tool.migration_notes(self.target))
                self.assertEqual(planned, expected)
                self.assertEqual(bool(alignment.engine_runtime_case_problems(self.target)), expected)

    def test_shared_engine_cases_change_selects_the_full_default_mode(self):
        # Spec "Checklist commands for each changed component", scenario "Shared engine cases changed".
        tool = self.claude_like(ENGINE_IMPORT_TESTS)
        entries = tool.checklist(self.target, ['tests/engine_runtime_cases.py'])
        self.assertIn(tool.Entry('mode', 'runtime', 'bash tests/run-runtime.sh'), entries)
        self.assertIn(tool.Entry('prepare', 'engine', 'podman build --pull=never --tag '
                                 'localhost/pi-engine:latest launcher/engine'), entries)
        self.assertNotIn('runtime-engine', self.names(entries))

    def test_shared_common_runtime_cases_change_selects_the_full_default_mode(self):
        # Spec "Checklist commands for each changed component", scenario "Shared common runtime cases changed".
        tool = self.claude_like(COMMON_IMPORT_TESTS)
        entries = tool.checklist(self.target, ['tests/common_runtime_cases.py'])
        self.assertIn(tool.Entry('mode', 'runtime', 'bash tests/run-runtime.sh'), entries)
        self.assertNotIn('prepare', [entry.kind for entry in entries])
        self.assertNotIn('runtime-engine', self.names(entries))

    def test_storage_migration_notes_identify_each_leftover(self):
        tool = self.claude_like({})
        profile_path = self.target / tool.PROFILE_FILE
        profile = json.loads(profile_path.read_text())
        profile['native'] = {'shared_dirs': ['.agents']}
        profile_path.write_text(json.dumps(profile))
        part = self.target / 'agent/launcher.sh'
        part.parent.mkdir(exist_ok=True)
        allowed = ('# agent_mount_specs=("tmpfs:$home/.npm:256M")\n'
                   'agent_mount_specs=("ro:/src/.agents:/etc/other" "ro:/src:$home/.gitconfig-extra")\n'
                   'agent_mount_specs+=("ro:/src:$home/.npm")\n')
        part.write_text(allowed + 'agent_mount_specs+=(\n  "ro:/src:${home}/.agents"\n'
                        '  "tmpfs:$home/.npm:256M"\n)\n'
                        '[[ -z $config ]] || agent_mount_specs+=("ro:$config:$home/.gitconfig")\n')
        notes = tool.migration_notes(self.target)
        self.assertEqual(len(notes), 4, notes)
        for marker in ('native.shared_dirs', '/.agents mount', '/.gitconfig mount', '/.npm tmpfs'):
            self.assertTrue(any(marker in note for note in notes), marker)
        profile['native']['shared_dirs'] = []
        profile_path.write_text(json.dumps(profile))
        part.write_text(allowed)
        self.assertEqual(tool.migration_notes(self.target), [])

    def test_setup_guide_with_the_old_tag_removal_is_a_migration_step(self):
        # isolate-wrapper-setup-images: each wrapper owns docs/setup.md, so the adoption copies the updated steps.
        tool = load_tool(self.areas_map)
        note = (f'{tool.SETUP_GUIDE} still keeps only the tags that a setup.json names: replace its manual tag '
                f'removal with the reference\'s text, from "{tool.ISOLATED_IMAGES_NOTE}" through the untag warning '
                '(docs/propagation.md, "First adoption after isolate-wrapper-setup-images")')
        self.assertNotIn(note, tool.migration_notes(self.target))
        old_steps = ("```bash\npodman images --format '{{.Repository}}:{{.Tag}}' | grep ':setup-'\n"
                     "cat <installation>/releases/*/setup.json | grep '\"image\"'   # for every installation root\n"
                     'podman untag <tag> <tag>   # only for a tag that no setup.json names\n```\n')
        write(self.target, {'docs/setup.md': '# Setup\n\n' + old_steps})
        self.assertIn(note, tool.migration_notes(self.target))
        self.assertFalse([line for line in tool.migration_notes(self.target) if 'does not describe' in line])
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-qm', 'guide with the old tag removal')
        dry = self.run_tool()
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertIn('migration: ' + note + '\n', dry.stdout)
        # A guide still carrying the previous "Wrappers share images." note also triggers a migration step.
        shared_note = (f'{tool.SETUP_GUIDE} still says wrappers share setup image IDs: replace its shared-images note '
                       f'with the reference\'s text starting with "{tool.ISOLATED_IMAGES_NOTE}" '
                       '(docs/propagation.md, "First adoption after isolate-wrapper-setup-images")')
        write(self.target, {'docs/setup.md': '# Setup\n\nWrappers share images. Remove a `setup-*` tag only when '
                            'no setup.json names it or records its image ID.\n'})
        self.assertIn(shared_note, tool.migration_notes(self.target))
        # The reference's steps, copied by the adoption, leave nothing to migrate.
        reference = (ROOT / tool.SETUP_GUIDE).read_text()
        self.assertNotIn(tool.UNSAFE_TAG_RULE, reference)
        self.assertNotIn(tool.SHARED_IMAGES_NOTE, reference)
        self.assertIn(tool.ISOLATED_IMAGES_NOTE, reference)
        write(self.target, {'docs/setup.md': reference})
        self.assertFalse([line for line in tool.migration_notes(self.target) if line.startswith(tool.SETUP_GUIDE)])

    def test_short_setup_guide_without_the_isolated_images_note_is_a_migration_step(self):
        # A guide that links to the reference and has no removal steps gets a short note instead.
        tool = load_tool(self.areas_map)
        note = (f'{tool.SETUP_GUIDE} does not describe per-wrapper setup image IDs: add a short note that starts '
                f'with "{tool.ISOLATED_IMAGES_NOTE}" and links to the reference\'s manual tag removal '
                '(docs/propagation.md, "First adoption after isolate-wrapper-setup-images")')
        short = '# Setup\n\nSee the [reference guide](https://example.invalid/docs/setup.md) for shared detail.\n'
        write(self.target, {'docs/setup.md': short})
        notes = tool.migration_notes(self.target)
        self.assertIn(note, notes)
        self.assertFalse([line for line in notes if tool.UNSAFE_TAG_RULE in line or 'still keeps' in line])
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-qm', 'short guide')
        dry = self.run_tool()
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertIn('migration: ' + note + '\n', dry.stdout)
        # The note clears the line.
        write(self.target, {'docs/setup.md': short + '\nEach wrapper owns its setup image IDs. Remove a `setup-*` tag '
                            'only when no setup.json names it or records its image ID.\n'})
        self.assertNotIn(note, tool.migration_notes(self.target))

    def test_setup_guide_without_the_store_rebuild_is_a_migration_step(self):
        # use-native-overlay-in-session-engine and rebuild-local-images-after-machine-recreation: each wrapper
        # owns docs/setup.md, so the adoption copies the one-time image store rebuild with its local-image step.
        tool = load_tool(self.areas_map)
        note = (f'{tool.SETUP_GUIDE} lacks the one-time image store rebuild: copy the reference\'s text from '
                f'"{tool.STORE_REBUILD_START}" through "{tool.STORE_REBUILD_END}" after its shared-store paragraph '
                f'(docs/propagation.md, "{tool.NATIVE_OVERLAY_SECTION}")')
        # A wrapper without a setup guide has nothing to migrate.
        self.assertNotIn(note, tool.migration_notes(self.target))
        guide = '# Setup\n\nEach wrapper owns its setup image IDs.\n'
        write(self.target, {'docs/setup.md': guide})
        self.assertIn(note, tool.migration_notes(self.target))
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-qm', 'guide without the store rebuild')
        dry = self.run_tool()
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertIn('migration: ' + note + '\n', dry.stdout)
        # The store rebuild without the local-image step is still a migration step.
        reference = (ROOT / tool.SETUP_GUIDE).read_text()
        flat = ' '.join(reference.split())
        start = flat.index(tool.STORE_REBUILD_START)
        passage = flat[start:flat.index(tool.STORE_REBUILD_END, start) + len(tool.STORE_REBUILD_END)]
        for sentinel in tool.STORE_REBUILD_SENTINELS:
            self.assertIn(sentinel, passage)
        local_step = tool.STORE_REBUILD_SENTINELS[1]
        write(self.target, {'docs/setup.md': guide + '\n' + passage.replace(local_step, 'Rebuild') + '\n'})
        self.assertIn(note, tool.migration_notes(self.target))
        # The reference's passage, wrapped at any width, clears the line; so does the whole reference guide.
        wrapped = passage.replace(' ', '\n', 40)
        write(self.target, {'docs/setup.md': guide + '\n' + wrapped + '\n'})
        self.assertNotIn(note, tool.migration_notes(self.target))
        write(self.target, {'docs/setup.md': reference})
        self.assertFalse([line for line in tool.migration_notes(self.target) if line.startswith(tool.SETUP_GUIDE)])

    def test_fuse_device_wording_is_a_migration_step(self):
        # use-native-overlay-in-session-engine: the engine no longer gets the FUSE device, and the wrappers
        # own the current documents that described it.
        tool = load_tool(self.areas_map)

        def note(path):
            return (f'{path} still describes a FUSE device for the session engine: name the TUN device and no FUSE '
                    f'device, as the reference\'s network contract does (docs/propagation.md, '
                    f'"{tool.NATIVE_OVERLAY_SECTION}")')

        self.assertFalse([line for line in tool.migration_notes(self.target) if 'FUSE' in line])
        contract = (self.target / 'docs/network-contract.md').read_text()
        write(self.target, {'docs/network-contract.md': contract + '\n(the keep-id mapping, the FUSE and\nTUN devices)\n',
                            'SECURITY.md': 'Exceptions: `/dev/fuse`, `/dev/net/tun`.\n'})
        notes = tool.migration_notes(self.target)
        self.assertIn(note('docs/network-contract.md'), notes)
        self.assertIn(note('SECURITY.md'), notes)
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-qm', 'documents with the FUSE device')
        dry = self.run_tool()
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertIn('migration: ' + note('SECURITY.md') + '\n', dry.stdout)
        # The reference's wording and the host-share file system names leave nothing to migrate.
        write(self.target, {'docs/network-contract.md': contract + '\n(the keep-id mapping, the TUN device and no FUSE\n'
                                                                   '  device)\n',
                            'SECURITY.md': 'Exceptions: `/dev/net/tun`. Host shares such as `fuse.osxfs` are refused.\n'})
        self.assertFalse([line for line in tool.migration_notes(self.target) if 'FUSE' in line])
        self.assertIsNone(tool.FUSE_WORDING.search((ROOT / 'docs/network-contract.md').read_text()))

    def test_helper_selects_the_modules_that_name_it(self):
        tool = self.claude_like({'tests/test_launcher.py': "FAKE = (TESTS / 'fake_podman.py').read_text()\n",
                                 'tests/test_other.py': 'fake_podman_like = 1\n'})
        entries = tool.checklist(self.target, ['tests/fake_podman.py'])
        self.assertEqual(self.names(entries), ['unit', 'wrapper'])
        self.assertNotIn('test_other', entries[-2].command)

    def test_windows_files_add_a_manual_step(self):
        tool = self.claude_like()
        for changed in (['launcher/windows/core.ps1'], ['hull-core.ps1']):
            with self.subTest(changed=changed):
                manual = [entry for entry in tool.checklist(self.target, changed) if entry.kind == 'manual']
                self.assertEqual(len(manual), 1)
                self.assertIn('windows-validate.ps1', manual[0].command)

    def test_images_follow_the_selected_modes(self):
        tool = self.claude_like()
        images = [entry.command for entry in tool.checklist(self.target, ['network/a.py']) if entry.kind == 'image']
        self.assertEqual(images, ['localhost/pi:latest'])
        images = [entry.command for entry in tool.checklist(self.target, ['network/proxy.py']) if entry.kind == 'image']
        self.assertEqual(images, ['localhost/pi:latest', 'localhost/pi-guard-toolchain:development'])
        (self.target / 'agent/profile.json').write_text('{"name": "hull-quartz", "display_name": "Pi"}\n')
        self.assertFalse([entry for entry in tool.checklist(self.target, ['network/proxy.py']) if entry.kind == 'image'])
        with self.assertRaisesRegex(tool.PropagationError, 'names no images.agent'):
            tool.checklist(self.target, ['setup/engine.py'])

    def test_report_prints_commands_with_private_storage(self):
        write(self.target, {'tests/run-runtime.sh': CLAUDE_RUNNER})
        git(self.target, 'commit', '-qam', 'claude runner')
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        line = next(l for l in result.stdout.splitlines() if l.startswith('Run in the session: '))
        self.assertEqual(line, 'Run in the session: HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile; python3 -I ../hull-core/tools/legacy-names.py .')
        self.assertIn('Follow-up after closure:\n- on WSL or the macOS Podman Machine, from hull-core: '
                      f'bash tools/adoption-run.sh {self.target.resolve()} hull-ref-1 hull-ref-2\n', result.stdout)
        self.assertIn('| `HULL_TEST_TMPDIR=<private directory> python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile` | <fill in> |', result.stdout)

    def windows_tag(self):
        """Tag hull-ref-3, which adds the Windows shim in the new shared directory launcher/."""
        current = {p.relative_to(self.reference).as_posix(): p.read_text()
                   for p in self.reference.rglob('*') if p.is_file() and '.git' not in p.parts}
        newer = dict(current, **{'launcher/windows/core.ps1': 'shim\n', 'tests/test_alignment.py': ALIGNMENT.format(
            extra=", 'tests/test_new.py'").replace("('network', 'setup')", "('network', 'setup', 'launcher')")})
        self.commit_tag(newer, 'hull-ref-3')
        return load_tool(self.areas_map)

    def test_report_lists_the_follow_up_after_closure(self):
        tool = self.windows_tag()
        result = self.run_tool(new='hull-ref-3')
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        runner = ('on WSL or the macOS Podman Machine, from hull-core: bash tools/adoption-run.sh '
                  f'{self.target.resolve()} hull-ref-1 hull-ref-3')
        start = lines.index('Follow-up after closure:')
        self.assertEqual(lines[start + 1:start + 3], ['- ' + runner, '- ' + WINDOWS_STEP])
        template = lines[lines.index('Validation record template (docs/validation.md):'):]
        rows = [line for line in template if line.startswith('| `')]
        self.assertTrue(rows)
        self.assertFalse([row for row in rows if 'windows-validate' in row or 'adoption-run' in row])
        self.assertIn('- ' + runner + ': pending', template)
        self.assertIn('- ' + WINDOWS_STEP + ': pending', template)
        self.assertFalse([line for line in lines if line.startswith(('Manual:', 'On one host'))])

    def test_follow_up_block_is_plain_bullets(self):
        self.windows_tag()
        lines = self.run_tool(new='hull-ref-3').stdout.splitlines()
        start = lines.index('Follow-up after closure:')
        block = lines[start + 1:lines.index('', start)]
        self.assertEqual(len(block), 2)
        for line in block:
            self.assertTrue(line.startswith('- ') and not line.startswith('- ['), line)
        self.assertFalse([line for line in lines if '[ ]' in line])

    def test_checklist_keeps_manual_steps_for_the_runner(self):
        tool = self.windows_tag()
        self.assertEqual(self.run_tool('--apply', new='hull-ref-3').returncode, 0)
        result = self.run_tool('--checklist', new='hull-ref-3')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(['manual', 'windows', WINDOWS_STEP],
                      [line.split('\t') for line in result.stdout.splitlines()])

    def test_checklist_of_an_adopted_target(self):
        result = self.run_tool('--checklist')
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('adopts hull-ref-1', result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertEqual(self.run_tool('--apply').returncode, 0)
        (self.target / 'README.md').write_text('local edit\n')
        before = self.snapshot()
        result = self.run_tool('--checklist')
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = [line.split('\t') for line in result.stdout.splitlines()]
        self.assertTrue(lines)
        for fields in lines:
            self.assertEqual(len(fields), 3, fields)
            self.assertIn(fields[0], ('unit', 'check', 'mode', 'prepare', 'image', 'manual'))
        self.assertEqual(lines[0], ['unit', 'unit', 'python3 -m unittest tests.test_reference_copy tests.test_alignment tests.test_agent_profile'])
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(git(self.target, 'branch', '--show-current').strip(), 'adopt-hull-ref-2')
        self.assertEqual(self.run_tool('--checklist', '--apply').returncode, 2)

    def test_preconditions_refuse_without_writing(self):
        cases = []
        (self.target / 'README.md').write_text('local edit\n')
        cases.append(('uncommitted changes', {}))
        for message, kwargs in cases:
            before = self.snapshot()
            result = self.run_tool(**kwargs)
            self.assertEqual(result.returncode, 1)
            self.assertIn(message, result.stderr)
            self.assertEqual(self.snapshot(), before)
        git(self.target, 'checkout', '--', 'README.md')
        for kwargs, message in (({'old': 'hull-ref-2', 'new': 'hull-ref-2'}, 'adopts hull-ref-1'),
                                ({'new': 'hull-ref-9'}, 'tag hull-ref-9 does not exist')):
            result = self.run_tool(**kwargs)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(message, result.stderr)
        # A forked shared file is refused.
        (self.target / 'network/b.py').write_text('b = 99\n')
        git(self.target, 'commit', '-qam', 'fork')
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn('network/b.py differs from hull-ref-1', result.stderr)
        git(self.target, 'reset', '-q', '--hard', 'HEAD~1')
        # An existing adoption branch is refused.
        git(self.target, 'branch', 'adopt-hull-ref-2')
        result = self.run_tool('--apply')
        self.assertEqual(result.returncode, 1)
        self.assertIn('branch adopt-hull-ref-2 already exists', result.stderr)
        self.assertEqual(git(self.target, 'branch', '--show-current').strip(), 'main')
        git(self.target, 'branch', '-D', 'adopt-hull-ref-2')
        # A malformed manifest is refused.
        manifest = self.target / 'tests/test_reference_copy.py'
        manifest.write_text(manifest.read_text().replace("',\n}", "'\n}"))
        git(self.target, 'commit', '-qam', 'malformed')
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn('unreadable manifest line', result.stderr)

    def test_same_tag_reports_no_changes(self):
        result = self.run_tool(old='hull-ref-1', new='hull-ref-1')
        self.assertEqual(result.returncode, 0, result.stderr)
        for label in ('modified', 'added', 'removed', 'not adopted', 'documents', 'reference changes'):
            self.assertIn(label + ': none\n', result.stdout)
        self.assertNotIn('review: ', result.stdout)

    def test_review_lists_own_lines_naming_a_changed_directory(self):
        # The range adds network/c.py and removes network/gone.py: a target line naming
        # a network file may belong to a hand-written list of that directory.
        listing = "for name in ('network/a.py', 'network/b.py'):\n    pass\n"
        write(self.target, {'tests/test_own.py': 'import os\n' + listing, 'docs/validation.md': listing,
                            'CHANGELOG.md': listing, 'openspec/changes/archive/x/design.md': listing,
                            'tests/test_reference_copy.py': (self.target / 'tests/test_reference_copy.py').read_text()
                            + '# network/a.py\n', 'notes/gone.txt': 'see network/gone.py\n'})
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-qm', 'own lists')
        for args in ((), ('--apply',)):
            with self.subTest(args=args):
                result = self.run_tool(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual([line for line in result.stdout.splitlines() if line.startswith('review: ')],
                                 ['review: notes/gone.txt:1', 'review: tests/test_own.py:2'])

    def test_review_is_silent_without_additions_or_removals(self):
        write(self.target, {'tests/test_own.py': "NAMES = ('network/a.py', 'network/b.py')\n"})
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-qm', 'own list')
        self.commit_tag(dict(self.old_files, **{'network/a.py': 'a = 3\n'}), 'hull-ref-3')
        result = self.run_tool(new='hull-ref-3')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('modified: network/a.py\n', result.stdout)
        self.assertNotIn('review: ', result.stdout)

    def test_reference_changes_of_the_range(self):
        write(self.reference, {'openspec/changes/alpha/specs/cap-a/spec.md': 'alpha\n',
                               'openspec/changes/beta/specs/reference-propagation/spec.md': 'beta\n',
                               'openspec/changes/gamma/proposal.md': 'gamma\n',
                               # Workspace history in the range is not a reference change.
                               'openspec/workspace-history/changes/2026-11-20-delta/proposal.md': 'delta\n'})
        git(self.reference, 'add', '-A')
        git(self.reference, 'commit', '-qm', 'three changes and workspace history')
        (self.reference / 'openspec/changes/archive').mkdir()
        git(self.reference, 'mv', 'openspec/changes/beta', 'openspec/changes/archive/2026-11-25-beta')
        git(self.reference, 'commit', '-qm', 'archive beta')
        git(self.reference, 'tag', '-a', 'hull-ref-3', '-m', 'hull-ref-3')
        # Archived after the tag: the plan reads the location at HEAD.
        git(self.reference, 'mv', 'openspec/changes/alpha', 'openspec/changes/archive/2026-11-26-alpha')
        git(self.reference, 'commit', '-qm', 'archive alpha')
        write(self.target, {'openspec/specs/cap-a/spec.md': 'cap-a\n'})
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-qm', 'cap-a')
        result = self.run_tool(new='hull-ref-3')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('reference changes: 3\n'
                      '  alpha: archive/2026-11-26-alpha; at hull-ref-3: active; specs: cap-a\n'
                      '  beta: archive/2026-11-25-beta; at hull-ref-3: archived; '
                      'specs: reference-propagation [not in target]\n'
                      '  gamma: active; at hull-ref-3: active; specs: none\n', result.stdout)


    def test_first_adoption_with_the_check_accepts_no_manifest_and_writes_it(self):
        spec = spec_doc('session-container-engine', [('Existing engine rule', 'The engine rule.')])
        new_files = self.spec_files({'session-container-engine': spec}, with_module=True, with_classes=True)
        self.commit_tag(new_files, 'hull-spec-2')
        new_commit = git(self.reference, 'rev-parse', 'hull-spec-2^{commit}').strip()
        self.assertFalse((self.target / 'openspec/reference-requirements.json').exists())
        dry = self.run_tool(new='hull-spec-2')
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertIn('requirement manifest: openspec/reference-requirements.json -> hull-spec-2', dry.stdout)
        applied = self.run_tool('--apply', new='hull-spec-2')
        self.assertEqual(applied.returncode, 0, applied.stderr)
        manifest = json.loads((self.target / 'openspec/reference-requirements.json').read_text())
        self.assertEqual(manifest, self.tag_manifest('hull-spec-2', new_files))
        self.assertEqual(manifest['tag'], 'hull-spec-2')
        self.assertEqual(manifest['commit'], new_commit)
        self.assertIn('Existing engine rule', manifest['product']['session-container-engine'])

    def test_target_without_manifest_is_refused_when_old_tag_has_classes(self):
        spec = spec_doc('session-container-engine', [('Existing engine rule', 'The engine rule.')])
        old_files = self.spec_files({'session-container-engine': spec})
        self.commit_tag(old_files, 'hull-spec-old')
        new_files = dict(old_files, **{'network/a.py': 'a = 7\n'})
        self.commit_tag(new_files, 'hull-spec-new')
        self.point_target_at('hull-spec-old')
        before = self.snapshot()
        for args in ((), ('--apply',)):
            result = self.run_tool(*args, old='hull-spec-old', new='hull-spec-new')
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn('openspec/reference-requirements.json', result.stderr)
            self.assertIn('requires one', result.stderr)
            self.assertEqual(self.snapshot(), before)

    def test_hand_edited_manifest_is_refused_naming_capability_and_requirement(self):
        spec = spec_doc('session-container-engine', [('Existing engine rule', 'The engine rule.')])
        old_files = self.spec_files({'session-container-engine': spec})
        self.commit_tag(old_files, 'hull-spec-old')
        new_files = dict(old_files, **{'network/a.py': 'a = 8\n'})
        self.commit_tag(new_files, 'hull-spec-new')
        manifest = self.tag_manifest('hull-spec-old', old_files)
        title = next(iter(manifest['product']['session-container-engine']))
        manifest['product']['session-container-engine'][title] = '0' * 64
        self.point_target_at('hull-spec-old', {
            'openspec/reference-requirements.json': spec_alignment.manifest_text(manifest)})
        before = self.snapshot()
        for args in ((), ('--apply',)):
            result = self.run_tool(*args, old='hull-spec-old', new='hull-spec-new')
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn('session-container-engine', result.stderr)
            self.assertIn(title, result.stderr)
            self.assertIn('digest differs', result.stderr)
            self.assertEqual(self.snapshot(), before)

    def test_apply_failure_after_manifest_write_removes_a_created_manifest(self):
        spec = spec_doc('session-container-engine', [('Existing engine rule', 'The engine rule.')])
        new_files = self.spec_files({'session-container-engine': spec}, with_module=True, with_classes=True)
        self.commit_tag(new_files, 'hull-spec-2')
        tool = load_tool(self.areas_map)
        tool.REFERENCE = self.reference
        planned = tool.plan(self.target, 'hull-ref-1', 'hull-spec-2')
        self.assertIsNotNone(planned['requirements_manifest'])
        self.assertIn('README.md', planned['documents'])
        original = tool.write_atomic

        def fail_on_readme(path, data, mode):
            if Path(path).name == 'README.md':
                raise OSError('simulated failure after manifest')
            return original(path, data, mode)

        tool.write_atomic = fail_on_readme
        with self.assertRaisesRegex(tool.PropagationError, 'rolled back'):
            tool.apply(planned)
        self.assertFalse((self.target / 'openspec/reference-requirements.json').exists())
        self.assertEqual(git(self.target, 'branch', '--show-current').strip(), 'main')
        self.assertEqual(git(self.target, 'status', '--porcelain').strip(), '')

    def test_apply_failure_after_manifest_write_restores_the_previous_manifest(self):
        spec = spec_doc('session-container-engine', [('Existing engine rule', 'The engine rule.')])
        old_files = self.spec_files({'session-container-engine': spec})
        self.commit_tag(old_files, 'hull-spec-old')
        new_files = dict(old_files, **{'network/a.py': 'a = 9\n'})
        self.commit_tag(new_files, 'hull-spec-new')
        old_manifest = spec_alignment.manifest_text(self.tag_manifest('hull-spec-old', old_files))
        self.point_target_at('hull-spec-old', {
            'openspec/reference-requirements.json': old_manifest,
            'README.md': 'Copied from tag `hull-spec-old`.\n'})
        tool = load_tool(self.areas_map)
        tool.REFERENCE = self.reference
        planned = tool.plan(self.target, 'hull-spec-old', 'hull-spec-new')
        self.assertIn('README.md', planned['documents'])
        original = tool.write_atomic

        def fail_on_readme(path, data, mode):
            if Path(path).name == 'README.md':
                raise OSError('simulated failure after manifest')
            return original(path, data, mode)

        tool.write_atomic = fail_on_readme
        with self.assertRaisesRegex(tool.PropagationError, 'rolled back'):
            tool.apply(planned)
        self.assertEqual((self.target / 'openspec/reference-requirements.json').read_text(), old_manifest)
        self.assertEqual(git(self.target, 'branch', '--show-current').strip(), 'main')
        self.assertEqual(git(self.target, 'status', '--porcelain').strip(), '')

    def test_requirement_work_marks_a_requirement_added_in_the_range(self):
        old_spec = spec_doc('session-container-engine', [('Existing engine rule', 'The engine rule.')])
        new_spec = spec_doc('session-container-engine', [
            ('Existing engine rule', 'The engine rule.'),
            ('Nested containers have no default task limit', 'Nested containers have no default task limit.')])
        old_files = self.spec_files({'session-container-engine': old_spec},
                                    with_module=False, with_classes=False)
        new_files = self.spec_files({'session-container-engine': new_spec})
        self.commit_tag(old_files, 'hull-spec-old')
        self.commit_tag(new_files, 'hull-spec-new')
        self.point_target_at('hull-spec-old', {
            'openspec/specs/session-container-engine/spec.md': old_spec})
        result = self.run_tool(old='hull-spec-old', new='hull-spec-new')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('requirement work: 1\n'
                      '  session-container-engine: Nested containers have no default task limit: '
                      'missing (range)\n', result.stdout)

    def test_requirement_work_marks_a_departure_older_than_the_range_as_before(self):
        reference_spec = spec_doc('network-egress', [('Egress rule', 'The reference egress rule.')])
        old_files = self.spec_files({'network-egress': reference_spec},
                                    with_module=False, with_classes=False)
        new_files = self.spec_files({'network-egress': reference_spec})
        self.commit_tag(old_files, 'hull-spec-old')
        self.commit_tag(new_files, 'hull-spec-new')
        wrapper_spec = spec_doc('network-egress', [('Egress rule', 'The wrapper egress rule.')])
        self.point_target_at('hull-spec-old', {'openspec/specs/network-egress/spec.md': wrapper_spec})
        result = self.run_tool(old='hull-spec-old', new='hull-spec-new')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('requirement work: 1\n'
                      '  network-egress: Egress rule: different (before)\n', result.stdout)

    def test_requirement_work_marks_an_exception_made_stale_by_the_range_as_range(self):
        old_spec = spec_doc('network-egress', [('Variant rule', 'The old reference variant wording.')])
        new_spec = spec_doc('network-egress', [('Variant rule', 'The new reference variant wording.')])
        old_files = self.spec_files({'network-egress': old_spec}, with_module=False, with_classes=False)
        new_files = self.spec_files({'network-egress': new_spec})
        self.commit_tag(old_files, 'hull-spec-old')
        self.commit_tag(new_files, 'hull-spec-new')
        old_manifest = self.tag_manifest('hull-spec-old', old_files)
        reviewed = old_manifest['product']['network-egress']['Variant rule']
        wrapper_spec = spec_doc('network-egress', [('Variant rule', 'The wrapper variant wording.')])
        exceptions = {'schema': 1, 'exceptions': [{
            'capability': 'network-egress', 'requirement': 'Variant rule', 'kind': 'variant',
            'reference': reviewed, 'reason': 'The wrapper keeps its own wording.'}]}
        self.point_target_at('hull-spec-old', {
            'openspec/specs/network-egress/spec.md': wrapper_spec,
            'openspec/reference-exceptions.json': json.dumps(exceptions) + '\n'})
        result = self.run_tool(old='hull-spec-old', new='hull-spec-new')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('  network-egress: Variant rule: stale-exception (range)\n', result.stdout)
        self.assertIn('  network-egress: Variant rule: different (range)\n', result.stdout)

    def test_range_changes_mark_only_family_and_list_product_capability_missing(self):
        old_files = self.spec_files({}, with_module=False, with_classes=False)
        self.commit_tag(old_files, 'hull-spec-old')
        main_spec = spec_doc('wrapper-help', [('Help rule', 'Help is stable.')])
        delta_spec = spec_doc('wrapper-help', [('Delta help', 'A delta.')])
        new_files = self.spec_files({'wrapper-help': main_spec})
        new_files['openspec/changes/add-product/proposal.md'] = 'Add product wrapper help.\n'
        new_files['openspec/changes/add-product/specs/wrapper-help/spec.md'] = delta_spec
        new_files['openspec/changes/change-family/proposal.md'] = 'Family change.\n'
        new_files['openspec/changes/change-family/specs/reference-propagation/spec.md'] = '# Delta\n'
        self.commit_tag(new_files, 'hull-spec-new')
        (self.reference / 'openspec/changes/archive').mkdir(parents=True, exist_ok=True)
        git(self.reference, 'mv', 'openspec/changes/add-product',
            'openspec/changes/archive/2026-12-23-add-product')
        git(self.reference, 'mv', 'openspec/changes/change-family',
            'openspec/changes/archive/2026-12-23-change-family')
        git(self.reference, 'commit', '-qm', 'archive both after the tag')
        self.point_target_at('hull-spec-old')
        result = self.run_tool(old='hull-spec-old', new='hull-spec-new')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('reference changes: 2\n'
                      '  add-product: archive/2026-12-23-add-product; at hull-spec-new: active; '
                      'specs: wrapper-help\n'
                      '  change-family: archive/2026-12-23-change-family; at hull-spec-new: active; '
                      'specs: reference-propagation [not in target]\n', result.stdout)
        self.assertIn('  wrapper-help (capability): missing-capability (range)\n', result.stdout)
        self.assertNotIn('Delta help', result.stdout)
        self.assertNotIn('wrapper-help [not in target]', result.stdout)

    def test_help_files_render_on_dry_run_and_apply_and_the_move_is_a_migration_step(self):
        full_profile = (ROOT / 'tests/fixtures/agent/profile.json').read_text()
        contract = CONTRACT.replace('| Pi |', '| Fixture |').format(tag='hull-ref-1', commit=self.old_commit)
        write(self.target, {
            'agent/profile.json': full_profile,
            'docs/network-contract.md': contract,
            'agent/launcher.sh': 'agent_help() {\n    printf "  FIXTURE_AGENT_EXTRA  text\\n"\n}\n',
        })
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-qm', 'fixture profile with a leftover agent_help hook')
        templated = dict(self.old_files, **{
            'network/a.py': 'a = 4\n',
            'docs/templates/help/main.txt.tmpl': 'Usage: {{WRAPPER_SH}} [{{DEFAULT_MODE}}]\n{{HELP_AGENT}}end\n',
            'docs/templates/help/acl.txt.tmpl': 'ACL help of {{ENV_PREFIX}}\n',
        })
        self.commit_tag(templated, 'hull-ref-3')
        before = self.snapshot()
        dry = self.run_tool(new='hull-ref-3')
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertIn('rendered docs: help/acl.txt, help/main.txt\n', dry.stdout)
        self.assertIn('migration: agent/launcher.sh still defines agent_help: move the agent_help text verbatim to '
                      'agent/help.txt', dry.stdout)
        self.assertEqual(self.snapshot(), before)

        applied = self.run_tool('--apply', new='hull-ref-3')
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertEqual((self.target / 'help/main.txt').read_text(), 'Usage: fixture-agent.sh [provider]\nend\n')
        self.assertEqual((self.target / 'help/acl.txt').read_text(), 'ACL help of FIXTURE_AGENT\n')
        self.assertFalse((self.target / 'docs/templates').exists())
        self.assertNotIn('help/', (self.target / 'tests/test_reference_copy.py').read_text())

        # With the text moved, the same tool renders it into the main help, and the step disappears.
        git(self.target, 'reset', '-q', '--hard')
        git(self.target, 'clean', '-fdq')
        git(self.target, 'switch', '-q', 'main')
        git(self.target, 'branch', '-qD', 'adopt-hull-ref-3')
        write(self.target, {'agent/help.txt': '  FIXTURE_AGENT_EXTRA  text\n', 'agent/launcher.sh': '# no hooks\n'})
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-qm', 'agent help moved')
        moved = self.run_tool('--apply', new='hull-ref-3')
        self.assertEqual(moved.returncode, 0, moved.stderr)
        self.assertNotIn('agent_help', moved.stdout)
        self.assertEqual((self.target / 'help/main.txt').read_text(),
                         'Usage: fixture-agent.sh [provider]\n  FIXTURE_AGENT_EXTRA  text\nend\n')

    def test_templated_docs_render_on_dry_run_and_apply(self):
        # Full valid profile matching network/agent_profile.py so tools/render_docs.py renders all fields.
        full_profile = (ROOT / 'tests/fixtures/agent/profile.json').read_text()
        contract = CONTRACT.replace('| Pi |', '| Fixture |').format(tag='hull-ref-1', commit=self.old_commit)
        write(self.target, {
            'agent/profile.json': full_profile,
            'agent/readme-notes.md': '## Fixture Notes\n\nKeep me intact.\n',
            'docs/network-contract.md': contract,
        })
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-qm', 'full fixture profile and notes')
        templated = dict(self.old_files, **{
            'network/a.py': 'a = 4\n',
            'docs/templates/README.md.tmpl': '{{GENERATED_NOTICE}}\n# {{DISPLAY_NAME}}\n\n{{NETWORK_AND_AUTH_SECTION}}\n\n{{AGENT_NOTES}}\n\n{{CONTRACTS_FOOTER}}\n',
            'docs/templates/macos.md.tmpl': '{{GENERATED_NOTICE}}\n# macOS for {{NAME}} ({{ENV_PREFIX}})\n',
        })
        self.commit_tag(templated, 'hull-ref-3')
        before = self.snapshot()
        dry = self.run_tool(new='hull-ref-3')
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertIn('rendered docs: README.md, docs/macos.md\n', dry.stdout)
        # README.md is rendered from template, so it is excluded from legacy regex DOCUMENTS rewriting.
        self.assertNotIn('documents: README.md', dry.stdout)
        self.assertEqual(self.snapshot(), before)

        applied = self.run_tool('--apply', new='hull-ref-3')
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertIn('rendered docs: README.md, docs/macos.md\n', applied.stdout)
        self.assertFalse((self.target / 'docs/templates').exists())
        readme = (self.target / 'README.md').read_text()
        self.assertIn('# Fixture\n', readme)
        self.assertIn('Keep me intact.', readme)
        self.assertIn('hull-ref-3', readme)
        self.assertIn('api.provider.test', readme)
        self.assertIn('# macOS for fixture-agent (FIXTURE_AGENT)', (self.target / 'docs/macos.md').read_text())
        # Rendered docs must not appear in MANIFEST.
        self.assertNotIn('docs/macos.md', (self.target / 'tests/test_reference_copy.py').read_text())
        self.assertNotIn('docs/templates/', (self.target / 'tests/test_reference_copy.py').read_text())

        # Also works without agent/readme-notes.md, and fails closed on unknown placeholder.
        git(self.target, 'reset', '-q', '--hard')
        git(self.target, 'clean', '-fdq')
        git(self.target, 'switch', '-q', 'main')
        git(self.target, 'branch', '-qD', 'adopt-hull-ref-3')
        (self.target / 'agent/readme-notes.md').unlink()
        git(self.target, 'add', '-A')
        git(self.target, 'commit', '-qm', 'drop notes')
        applied_no_notes = self.run_tool('--apply', new='hull-ref-3')
        self.assertEqual(applied_no_notes.returncode, 0, applied_no_notes.stderr)
        self.assertNotIn('Keep me intact.', (self.target / 'README.md').read_text())

        git(self.target, 'reset', '-q', '--hard')
        git(self.target, 'clean', '-fdq')
        git(self.target, 'switch', '-q', 'main')
        git(self.target, 'branch', '-qD', 'adopt-hull-ref-3')
        broken = dict(self.old_files, **{'docs/templates/README.md.tmpl': 'Bad {{NO_SUCH_TOKEN}}\n'})
        self.commit_tag(broken, 'hull-ref-4')
        before_broken = self.snapshot()
        failed = self.run_tool('--apply', new='hull-ref-4')
        self.assertEqual(failed.returncode, 1)
        self.assertIn('unknown placeholder {{NO_SUCH_TOKEN}}', failed.stderr)
        self.assertEqual(self.snapshot(), before_broken)
        self.assertEqual(git(self.target, 'branch', '--show-current').strip(), 'main')

    def test_mode_only_change_propagated_and_apply_rolls_back_on_error(self):
        # Mode-only change (100644 -> 100755) on an adopted shared file must be propagated.
        (self.reference / 'network/a.py').chmod(0o755)
        git(self.reference, 'add', 'network/a.py')
        git(self.reference, 'commit', '-qm', 'chmod a.py')
        git(self.reference, 'tag', '-a', 'hull-ref-mode', '-m', 'mode only')
        applied = self.run_tool('--apply', new='hull-ref-mode')
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertIn('network/a.py', applied.stdout)
        self.assertEqual((self.target / 'network/a.py').stat().st_mode & 0o777, 0o755)

        # Reset target and verify apply() rolls back cleanly when an exception happens mid-apply.
        git(self.target, 'reset', '-q', '--hard')
        git(self.target, 'clean', '-fdq')
        git(self.target, 'switch', '-q', 'main')
        git(self.target, 'branch', '-qD', 'adopt-hull-ref-mode')
        import importlib.util
        spec = importlib.util.spec_from_file_location('propagate_mod', ROOT / 'tools/propagate.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.REFERENCE = self.reference
        planned = mod.plan(self.target, 'hull-ref-1', 'hull-ref-mode')
        orig_write = mod.write_atomic
        calls = [0]
        def fail_second(path, data, mode):
            calls[0] += 1
            if calls[0] == 2:
                raise OSError('simulated disk error')
            return orig_write(path, data, mode)
        mod.write_atomic = fail_second
        with self.assertRaisesRegex(mod.PropagationError, 'rolled back'):
            mod.apply(planned)
        self.assertEqual(git(self.target, 'branch', '--show-current').strip(), 'main')
        self.assertEqual(git(self.target, 'branch', '--list', 'adopt-hull-ref-mode').strip(), '')
        self.assertEqual(git(self.target, 'status', '--porcelain').strip(), '')


class RealSharedInventory(unittest.TestCase):
    """The tagged-file reader still parses the reference's real shared inventory."""

    # An exact tag ref: a branch of the same name must never stand in for it.
    HISTORICAL_REF = 'refs/tags/hull-ref-12'

    @staticmethod
    def real_tool():
        tool = load_tool(REAL_MAP)
        tool.REFERENCE = ROOT
        return tool

    def test_old_tag_inventory_is_readable(self):
        tool = self.real_tool()
        ref = self.HISTORICAL_REF
        try:
            tree = tool.tree(ref)
            directories, shared, tests = tool.shared_set(ref, tree)
        except tool.PropagationError as exc:
            self.fail(
                f'historical inventory input {ref} is unavailable: {exc}. '
                f'Check the tag on origin with '
                f"`git ls-remote --exit-code origin '{ref}^{{}}'` and fetch it with "
                f"`git fetch origin '{ref}:{ref}'` before running CI."
            )
        self.assertEqual(directories, ('.github', 'network', 'setup', 'launcher'))
        self.assertEqual(len(shared), 103)
        self.assertEqual(len(tests), 41)
        self.assertEqual([name for name in tests if '/help' in name], [])

    def test_working_inventory_is_literal_and_covers_the_help_fixtures(self):
        tool = self.real_tool()
        values = {}
        for node in ast.parse((ROOT / 'tests/test_alignment.py').read_text()).body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 \
                    and isinstance(node.targets[0], ast.Name) \
                    and node.targets[0].id in ('SHARED_DIRECTORIES', 'SHARED_TESTS'):
                values[node.targets[0].id] = ast.literal_eval(node.value)
        self.assertEqual(set(values), {'SHARED_DIRECTORIES', 'SHARED_TESTS'})
        help_paths = [name for name in values['SHARED_TESTS']
                      if name.endswith('help.txt') or '/help/' in name]
        self.assertEqual(len(help_paths), 14)
        for name in help_paths:
            self.assertTrue((ROOT / name).is_file(), name)
        files = {str(path.relative_to(ROOT)) for path in ROOT.rglob('*') if path.is_file()
                 and not {'.git', '__pycache__'} & set(path.relative_to(ROOT).parts)}
        original_git = tool.git

        def working_git(repo, *args, **kwargs):
            if args and args[0] == 'show' and args[1].startswith('HEAD:'):
                return (ROOT / args[1][len('HEAD:'):]).read_text()
            return original_git(repo, *args, **kwargs)

        tool.git = working_git
        _, shared, _ = tool.shared_set('HEAD', files)
        for name in help_paths:
            self.assertIn(name, shared)


if __name__ == '__main__':
    unittest.main()
