"""Tests for the map of source areas (tools/test-areas.json), its library and the selector.

The library cases use synthetic maps and trees; the guard cases check the
reference's real map against its tree; the command cases run
tools/select-tests.py on temporary Git repositories (they need Git).
"""
import copy
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SELECTOR = ROOT / 'tools/select-tests.py'


def load_library():
    spec = importlib.util.spec_from_file_location('areas_library', ROOT / 'tools/areas.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


areas = load_library()
MAP = areas.load()

SYNTHETIC = {
    'version': 1,
    'modes': {'test_alpha': '--alpha', 'test_gamma': ''},
    'mode_order': ['--alpha', '', '--beta'],
    'wrapper_modes': ['', '--beta'],
    'workspace_checks': ['render'],
    'unselected_modes': {},
    'images': {'always': ['agent'], 'modes': {'--beta': ['toolchain']},
               'tags': {'agent': 'latest', 'toolchain': 'development'}},
    'prepare': {'thing': 'build {agent}-thing'},
    'lint': {'shellcheck': 'bash tools/shellcheck.sh .'},
    'lint_rules': [['*.sh', 'shellcheck']],
    'checks': {'diff': 'git diff --check', 'render': 'render --check'},
    'manual': {'step': 'do it by hand'},
    'ignore': ['LICENSE', 'docs/validation.md'],
    'full': ['tests/fixtures/', 'core/loader.py'],
    'areas': [
        {'name': 'core', 'paths': ['core/'], 'unit': ['test_alpha'], 'modes': ['--alpha']},
        {'name': 'engine', 'paths': ['engine/', 'core/engine.py'], 'prepare': ['thing'],
         'selections': [{'mode': '', 'name': 'gamma-engine', 'file': 'tests/test_gamma.py',
                         'pattern': '(?m)^class EngineTests', 'selection': '-k EngineTests'}]},
        {'name': 'scripts', 'paths': ['bin/*.sh'], 'modes': ['--beta'], 'manual': ['step']},
        {'name': 'docs', 'paths': ['docs/'], 'checks': ['render']},
    ],
}
TREE = {
    'LICENSE': '',
    'core/__init__.py': '',
    'core/util.py': 'VALUE = 1\n',
    'core/service.py': 'import util\n',
    'core/engine.py': 'import json\n',
    'core/loader.py': '',
    'engine/start.sh': 'true\n',
    'bin/run.sh': 'true\n',
    'docs/guide.md': '',
    'docs/validation.md': '',
    'tests/helper_fixture.py': 'X = 1\n',
    'tests/test_alpha.py': 'import service\n',
    'tests/test_gamma.py': 'class EngineTests: pass\nimport helper_fixture\n',
    'tests/test_delta.py': 'import util\n',
    'tests/fixtures/profile.json': '{}',
}


class Library(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='areas-', dir=os.environ.get('HULL_TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for path, text in TREE.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)
        self.files = sorted(TREE)
        self.amap = areas.validate(copy.deepcopy(SYNTHETIC))

    def select(self, changed, **options):
        return areas.select(self.amap, self.root, self.files, changed, **options)

    def test_patterns(self):
        self.assertTrue(areas.matches('core/', 'core/deep/file.py'))
        self.assertFalse(areas.matches('core/', 'corex/file.py'))
        self.assertTrue(areas.matches('bin/*.sh', 'bin/run.sh'))
        self.assertTrue(areas.matches('*.ps1', 'launcher/windows/core.ps1'))
        self.assertFalse(areas.matches('LICENSE', 'docs/LICENSE'))
        for path, kind in (('LICENSE', 'ignore'), ('docs/validation.md', 'ignore'), ('core/loader.py', 'full'),
                           ('tests/fixtures/x.json', 'full'), ('tests/test_alpha.py', 'test'),
                           ('tests/helper_fixture.py', 'helper'), ('core/util.py', 'area'),
                           ('other/new.py', 'unmapped')):
            with self.subTest(path=path):
                self.assertEqual(areas.classify(self.amap, path), kind)

    def test_deleted_path_matches_its_directory_area(self):
        selection = self.select(['core/removed.txt'])
        self.assertEqual(selection['modes'], ['--alpha'])
        self.assertEqual(selection['unmapped'], [])

    def test_import_closure_two_steps_and_ambiguity(self):
        graph = areas.import_graph(self.root, self.files)
        self.assertEqual(graph['core/service.py'], {'core/util.py'})
        self.assertEqual(areas.closure(graph, 'tests/test_alpha.py'), {'core/service.py', 'core/util.py'})
        # util is reached directly by test_delta and through service by test_alpha.
        self.assertEqual(self.select(['core/util.py'])['unit'], ['test_alpha', 'test_delta'])
        # An ambiguous name resolves to every candidate outside the importer's directory.
        (self.root / 'tools').mkdir()
        (self.root / 'tools/util.py').write_text('')
        files = self.files + ['tools/util.py']
        graph = areas.import_graph(self.root, files)
        self.assertEqual(graph['tests/test_delta.py'], {'core/util.py', 'tools/util.py'})
        # The importer's own directory wins.
        self.assertEqual(graph['core/service.py'], {'core/util.py'})

    def test_helper_selects_the_modules_that_name_it(self):
        selection = self.select(['tests/helper_fixture.py'])
        self.assertEqual(selection['unit'], ['test_gamma'])
        self.assertEqual(selection['modes'], [''])

    def test_changed_test_module_selects_itself_and_its_mode(self):
        selection = self.select(['tests/test_alpha.py'])
        self.assertEqual(selection['unit'], ['test_alpha'])
        self.assertEqual(selection['modes'], ['--alpha'])

    def test_selection_dropped_by_its_full_mode(self):
        selection = self.select(['engine/start.sh'])
        self.assertEqual(selection['modes'], [])
        self.assertEqual([item['name'] for item in selection['selections']], ['gamma-engine'])
        self.assertEqual(selection['prepare'], ['thing'])
        self.assertEqual(selection['lint'], ['shellcheck'])
        selection = self.select(['engine/start.sh', 'tests/test_gamma.py'])
        self.assertEqual(selection['modes'], [''])
        self.assertEqual(selection['selections'], [])

    def test_tiers(self):
        tag = self.select(['engine/start.sh'], tier='tag')
        self.assertEqual(tag['modes'], [''])
        self.assertEqual(tag['selections'], [])
        self.assertTrue(tag['whole_discovery'])
        full = self.select([], tier='full')
        self.assertEqual(full['modes'], ['--alpha', '', '--beta'])
        self.assertEqual(full['unit'], ['test_alpha', 'test_delta', 'test_gamma'])
        self.assertEqual(full['manual'], ['step'])
        self.assertIn('render', full['checks'])
        default = self.select(['docs/guide.md'])
        self.assertFalse(default['whole_discovery'])
        self.assertEqual(default['checks'], ['diff', 'render'])
        with self.assertRaises(ValueError):
            self.select([], tier='nightly')

    def test_unmapped_and_full_paths_select_everything(self):
        for path, key in (('other/new.py', 'unmapped'), ('core/loader.py', 'full'), ('tests/fixtures/x.json', 'full')):
            with self.subTest(path=path):
                selection = self.select([path])
                self.assertEqual(selection[key], [path])
                self.assertEqual(selection['modes'], ['--alpha', '', '--beta'])
                self.assertTrue(selection['whole_discovery'])
        # A test helper that no test module names is unmapped.
        (self.root / 'tests/orphan_fixture.py').write_text('')
        self.files.append('tests/orphan_fixture.py')
        self.assertEqual(self.select(['tests/orphan_fixture.py'])['unmapped'], ['tests/orphan_fixture.py'])
        # A deleted helper selects nothing: its former users changed and select themselves.
        self.assertEqual(self.select(['tests/removed_fixture.py'])['unmapped'], [])

    def test_ignored_paths_select_nothing_but_the_diff_check(self):
        selection = self.select(['LICENSE', 'docs/validation.md'])
        self.assertEqual((selection['unit'], selection['modes'], selection['checks']), ([], [], ['diff']))

    def test_shared_code_selects_qualification(self):
        amap = copy.deepcopy(SYNTHETIC)
        amap['mode_order'].append('--qualification')
        amap = areas.validate(amap)
        selection = areas.select(amap, self.root, self.files, ['core/util.py'], shared_code=('core/util.py',))
        self.assertIn('--qualification', selection['modes'])
        selection = areas.select(amap, self.root, self.files, ['core/util.py'])
        self.assertNotIn('--qualification', selection['modes'])

    def test_python_files_and_openspec_items(self):
        selection = self.select(['core/util.py', 'core/gone.py', 'openspec/changes/add-x/tasks.md',
                                 'openspec/changes/archive/2026-01-01-old/tasks.md', 'openspec/specs/cap/spec.md'])
        self.assertEqual(selection['py39'], ['core/util.py'])
        self.assertEqual(selection['openspec'], ['change add-x', 'spec cap'])

    def test_validation_refuses_malformed_maps(self):
        cases = (
            (lambda m: m.update(version=2), 'version'),
            (lambda m: m['areas'][0]['modes'].append('--missing'), 'unknown mode'),
            (lambda m: m['areas'][1]['prepare'].append('nothing'), 'unknown prepare'),
            (lambda m: m['areas'].append(dict(m['areas'][0])), 'defined twice'),
            (lambda m: m['areas'][0].update(extra=1), 'only the keys'),
            (lambda m: m['lint_rules'].append(['*.py', 'pylint']), 'unknown lint'),
            (lambda m: m['areas'][1]['selections'][0].pop('pattern'), 'selections need'),
            (lambda m: m['modes'].update(test_x='--missing'), 'unknown mode'),
            (lambda m: m['wrapper_modes'].append('--gamma'), 'wrapper_modes names the unknown mode'),
            (lambda m: m.pop('wrapper_modes'), 'wrapper_modes must be a list'),
            (lambda m: m['workspace_checks'].append('nothing'), "workspace_checks names the unknown check 'nothing'"),
            (lambda m: m.update(workspace_checks='render'), 'workspace_checks must be a list'),
            (lambda m: m.update(workspace_checks=[1]), 'workspace_checks must be a list'),
        )
        for mutate, message in cases:
            with self.subTest(message=message):
                amap = copy.deepcopy(SYNTHETIC)
                mutate(amap)
                with self.assertRaisesRegex(areas.MapError, message):
                    areas.validate(amap)

    def test_workspace_checks_are_optional(self):
        amap = copy.deepcopy(SYNTHETIC)
        amap.pop('workspace_checks')
        areas.validate(amap)



def load_selector():
    spec = importlib.util.spec_from_file_location('select_tests', SELECTOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


selector = load_selector()
SKIPPED_DIRECTORIES = {'.git', '__pycache__', '.test-state', 'openspec'}
ENTRY_POINT = re.compile(r'python3 -I "?\$[a-z_]+/([\w/]+\.py)')
RUNNER_MODE = re.compile(r'==\s*(--[a-z][a-z-]*)')


def repository_files(root=ROOT):
    """Tracked files outside openspec/; the tree walk where Git is absent (Docgen)."""
    if shutil.which('git') and (root / '.git').exists():
        listed = subprocess.run(['git', '-C', str(root), 'ls-files'], capture_output=True, text=True)
        if listed.returncode == 0:
            return [line for line in listed.stdout.splitlines() if line and not line.startswith('openspec/')]
    # Without Git, the top-level names .gitignore lists are skipped as well.
    ignored = {line.strip().strip('/') for line in (root / '.gitignore').read_text().splitlines()
               if line.strip() and not line.startswith('#')}
    files = []
    for directory, names, entries in os.walk(root):
        names[:] = [name for name in names if name not in SKIPPED_DIRECTORIES | ignored]
        files += [str((Path(directory) / entry).relative_to(root)) for entry in entries if entry not in ignored]
    return sorted(files)


def guard_problems(amap, root, files, shared_code, select=None):
    """Every way the map can be stale (design D6), each naming its item."""
    problems = []
    for path in files:
        if path.startswith('openspec/'):
            continue
        kind = areas.classify(amap, path)
        if kind == 'unmapped' or (kind == 'helper' and not areas.naming_modules(root, files, path)):
            problems.append(f'uncovered file: {path}')
    offered = set(RUNNER_MODE.findall((root / 'tests/run-runtime.sh').read_text())) | {''}
    selected = set(amap['modes'].values())
    for area in amap['areas']:
        selected.update(area.get('modes', []))
        selected.update(item['mode'] for item in area.get('selections', []))
    for mode in sorted(offered):
        if mode not in amap['mode_order'] and mode not in amap['unselected_modes']:
            problems.append(f'runner mode outside the map: {mode or "default"}')
    for mode in amap['mode_order']:
        if mode not in selected:
            problems.append(f'runner mode never selected: {mode or "default"}')
    # The selector's own reading of SHARED_CODE is what selects --qualification.
    select = select or (lambda paths: selector.select_paths(paths, 'default', amap, files))
    for path in shared_code:
        if not path.startswith('network/bin/') and '--qualification' not in select([path])['modes']:
            problems.append(f'qualified file without --qualification: {path}')
    for path in sorted(set(ENTRY_POINT.findall((root / 'launcher/core.sh').read_text()))):
        if 'test_launcher' not in areas.select(amap, root, files, [path])['unit']:
            problems.append(f'launcher entry point without test_launcher: {path}')
    for area in amap['areas']:
        for name in area.get('unit', []):
            if not (root / 'tests' / (name + '.py')).is_file():
                problems.append(f'area {area["name"]} names a missing test module: {name}')
        for item in area.get('selections', []):
            if not (root / item['file']).is_file():
                problems.append(f'area {area["name"]} names a missing selection file: {item["file"]}')
    for module in amap['modes']:
        if not (root / 'tests' / (module + '.py')).is_file():
            problems.append(f'modes names a missing test module: {module}')
    return problems


class Guard(unittest.TestCase):
    """The real map against the real tree, and one mutation per check."""

    @classmethod
    def setUpClass(cls):
        cls.files = repository_files()
        cls.shared = selector.shared_code()

    def problems(self, amap=None, files=None, shared=None):
        return guard_problems(amap if amap is not None else MAP, ROOT, files if files is not None else self.files,
                              self.shared if shared is None else shared)

    def test_map_is_complete(self):
        self.assertEqual(self.problems(), [])
        self.assertIn('launcher/macos/guest.py', self.shared)

    def test_mutations_are_named(self):
        def without(name, key, value):
            amap = copy.deepcopy(MAP)
            area = next(area for area in amap['areas'] if area['name'] == name)
            area[key] = [item for item in area[key] if item != value]
            return amap

        def renamed_unit():
            amap = copy.deepcopy(MAP)
            amap['areas'][0]['unit'].append('test_missing')
            return amap
        no_network_policy = copy.deepcopy(MAP)
        for area in no_network_policy['areas']:
            area['modes'] = [mode for mode in area.get('modes', []) if mode != '--network-policy']
        no_network_policy['modes'] = {k: v for k, v in MAP['modes'].items() if v != '--network-policy'}
        cases = (
            (dict(files=self.files + ['network/new_helper.py']), 'uncovered file: network/new_helper.py'),
            (dict(amap=no_network_policy), 'runner mode never selected: --network-policy'),
            (dict(amap=without('core-entry-points', 'paths', 'setup/diagnostics.py')),
             'launcher entry point without test_launcher: setup/diagnostics.py'),
            (dict(amap=renamed_unit()), 'area launcher-core names a missing test module: test_missing'),
        )
        for options, message in cases:
            with self.subTest(message=message):
                self.assertIn(message, self.problems(**options))
        # A selector that does not read SHARED_CODE leaves qualified files without the gate.
        with mock.patch.object(selector, 'shared_code', return_value=()):
            self.assertIn('qualified file without --qualification: launcher/macos/guest.py', self.problems())

    def test_runner_mode_outside_the_map(self):
        amap = copy.deepcopy(MAP)
        amap['unselected_modes'] = {}
        self.assertIn('runner mode outside the map: --guard-idle', self.problems(amap=amap))


class Scenarios(unittest.TestCase):
    """The test-selection spec's scenarios on the real map."""

    def select(self, changed, tier='default'):
        return selector.select_paths(changed, tier, MAP, repository_files())

    def test_file_executed_by_the_launcher(self):
        self.assertIn('test_launcher', self.select(['setup/toolchains.py'])['unit'])

    def test_imported_module(self):
        self.assertIn('test_mirror_profiles', self.select(['network/mirror_policy.py'])['unit'])

    def test_tools_only_change(self):
        selection = self.select(['tools/render_docs.py'])
        self.assertEqual(selection['unit'], ['test_propagate', 'test_render_docs'])
        self.assertEqual((selection['modes'], selection['selections']), ([], []))
        self.assertIn('render', selection['checks'])

    def test_spec_or_documentation_change(self):
        for path in ('openspec/specs/product-naming/spec.md', 'docs/setup.md', 'README.md', 'AGENTS.md'):
            with self.subTest(path=path):
                selection = self.select([path])
                self.assertEqual(selection['checks'][:1], ['diff'])
                self.assertIn('legacy', selection['checks'])

    def test_help_files_select_the_help_tests(self):
        for path in ('help/main.txt', 'help/netlog.txt', 'agent/help.txt', 'docs/templates/help/acl.txt.tmpl'):
            with self.subTest(path=path):
                selection = self.select([path])
                self.assertLessEqual({'test_render_docs', 'test_launcher', 'test_macos_launcher', 'test_alignment'},
                                     set(selection['unit']))
                self.assertIn('--wrapper', selection['modes'])
                self.assertIn('render', selection['checks'])
                self.assertEqual(self.select([path]).get('unmapped', []), [])

    def test_launcher_core_change(self):
        selection = self.select(['launcher/core.sh'])
        self.assertLessEqual({'test_launcher', 'test_wrapper'}, set(selection['unit']))
        self.assertIn('shellcheck', selection['lint'])
        self.assertLessEqual({'--wrapper', '', '--network', '--qualification'}, set(selection['modes']))

    def test_engine_change_before_a_tag(self):
        selection = self.select(['launcher/engine/start.sh'], 'tag')
        self.assertLessEqual({'', '--network'}, set(selection['modes']))
        self.assertEqual(selection['selections'], [])
        self.assertTrue(selection['whole_discovery'])

    def test_shared_engine_cases_change(self):
        selection = self.select(['tests/engine_runtime_cases.py'])
        self.assertEqual(selection['unit'], ['test_runtime', 'test_update_check'])
        self.assertEqual(selection['modes'], [''])
        self.assertEqual(selection['selections'], [])
        self.assertEqual(selection['prepare'], ['engine'])

    def test_shared_common_runtime_cases_change(self):
        selection = self.select(['tests/common_runtime_cases.py'])
        self.assertEqual(selection['unit'], ['test_runtime'])
        self.assertEqual(selection['modes'], [''])
        self.assertEqual(selection['selections'], [])
        self.assertEqual(selection['prepare'], [])

    def test_new_top_level_file(self):
        selection = self.select(['NEWS.md'])
        self.assertEqual(selection['unmapped'], ['NEWS.md'])
        self.assertEqual(selection['modes'], MAP['mode_order'])

    def test_fixture_profile_changed(self):
        selection = self.select(['tests/fixtures/agent/profile.json'])
        self.assertEqual(selection['full'], ['tests/fixtures/agent/profile.json'])
        self.assertTrue(selection['whole_discovery'])

    def test_session_code_does_not_select_the_guard(self):
        modes = self.select(['network/session.py'])['modes']
        self.assertLessEqual({'--network', '--qualification'}, set(modes))
        self.assertNotIn('--guard', modes)


class Checklist(unittest.TestCase):
    """The --checklist entries: kind, name and command, in the grouped output's order."""

    IMAGES = {'agent': 'img/agent', 'toolchain': 'img/toolchain'}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='checklist-', dir=os.environ.get('HULL_TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for path, text in TREE.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)
        amap = copy.deepcopy(SYNTHETIC)
        amap['areas'].append({'name': 'specs', 'paths': ['openspec/']})
        self.amap = areas.validate(amap)

    def test_synthetic_selection(self):
        changed = ['core/util.py', 'bin/run.sh', 'engine/start.sh', 'docs/guide.md',
                   'openspec/changes/add-x/tasks.md']
        selection = areas.select(self.amap, self.root, sorted(TREE), changed)
        entries = selector.entries(selection, self.amap, self.IMAGES)
        self.assertEqual([entry[1:] for entry in entries], [
            ('image', 'runtime', 'img/agent:latest'),
            ('image', 'toolchain', 'img/toolchain:development'),
            ('prepare', 'thing', 'build img/agent-thing'),
            ('unit', 'unit', 'python3 -B tools/parallel_tests.py test_alpha test_delta'),
            ('lint', 'shellcheck', 'bash tools/shellcheck.sh .'),
            ('manual', 'py39', 'compile with Python 3.9 (Rocky 9 image): core/util.py'),
            ('check', 'diff', 'git diff --check'),
            ('workspace', 'render', 'render --check'),
            ('check', 'openspec-change-add-x', 'openspec validate add-x --strict'),
            ('mode', 'alpha', 'bash tests/run-runtime.sh --alpha'),
            # A -k selection keeps its map name.
            ('mode', 'gamma-engine', 'bash tests/run-runtime.sh -k EngineTests'),
            ('mode', 'beta', 'bash tests/run-runtime.sh --beta'),
            ('manual', 'step', 'do it by hand'),
        ])
        # The grouped output still lists the workspace check under Checks.
        commands = selector.commands(selection, self.amap, self.IMAGES)
        self.assertIn(('Checks', 'render --check'), commands)
        self.assertEqual(commands, [(group, command) for group, _, _, command in entries])

    def test_default_mode_is_named_runtime(self):
        selection = areas.select(self.amap, self.root, sorted(TREE), ['tests/test_gamma.py'])
        modes = [entry[2:] for entry in selector.entries(selection, self.amap, self.IMAGES) if entry[1] == 'mode']
        self.assertEqual(modes, [('runtime', 'bash tests/run-runtime.sh')])

    def run_selector(self, *args):
        return subprocess.run([sys.executable, '-I', str(SELECTOR), *args], cwd=ROOT, capture_output=True,
                              text=True, timeout=60)

    @unittest.skipUnless(shutil.which('git') and (ROOT / '.git').exists(), 'needs this checkout and git')
    def test_full_tier_of_this_checkout(self):
        result = self.run_selector('--full', '--checklist')
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = [line.split('\t') for line in result.stdout.splitlines()]
        self.assertTrue(lines)
        self.assertTrue(all(len(fields) == 3 and all(fields) for fields in lines), result.stdout)
        # Images and preparations name the builds; the other names are what --only takes.
        for builds in (True, False):
            names = [name for kind, name, _ in lines if (kind in ('image', 'prepare')) == builds]
            self.assertEqual(len(names), len(set(names)), names)
        self.assertEqual([name for kind, name, _ in lines if kind in ('image', 'prepare')],
                         ['runtime', 'toolchain', 'engine'])
        kinds = {name: kind for kind, name, _ in lines if kind not in ('image', 'prepare')}
        self.assertLessEqual({kind for kind, _, _ in lines},
                             {'image', 'prepare', 'unit', 'lint', 'check', 'workspace', 'mode', 'manual'})
        self.assertEqual([fields for fields in lines if fields[0] == 'unit'],
                         [['unit', 'unit', 'python3 -B tools/parallel_tests.py']])
        modes = [name for kind, name, _ in lines if kind == 'mode']
        self.assertEqual(modes, [mode[2:] if mode else 'runtime' for mode in MAP['mode_order']])
        self.assertEqual((modes[0], modes[-1]), ('setup', 'network'))
        self.assertIn('runtime', modes)
        self.assertEqual(kinds['windows'], 'manual')
        self.assertEqual(kinds['macos'], 'manual')
        self.assertEqual(kinds['guidelines'], 'workspace')
        self.assertEqual({name for name in MAP['checks'] if kinds.get(name) == 'check'},
                         set(MAP['checks']) - {'guidelines'})
        # The same commands, in the same order, as the grouped output.
        full = json.loads(self.run_selector('--full', '--json').stdout)
        self.assertEqual([command for _, _, command in lines], [item['command'] for item in full['commands']])

    def test_checklist_excludes_json(self):
        result = self.run_selector('--checklist', '--json')
        self.assertEqual(result.returncode, 2)
        self.assertIn('not allowed with argument', result.stderr)


@unittest.skipUnless(shutil.which('git'), 'needs git')
class Command(unittest.TestCase):
    """tools/select-tests.py on a temporary Git repository and on this checkout."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='select-tests-', dir=os.environ.get('HULL_TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        self.git('init', '-q')
        (self.repo / 'a.txt').write_text('a\n')
        (self.repo / 'b.txt').write_text('b\n')
        self.git('add', '.')
        self.git('-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-qm', 'one')

    def git(self, *args):
        subprocess.run(['git', '-C', str(self.repo), *args], check=True, capture_output=True)

    def test_working_tree_untracked_and_range(self):
        (self.repo / 'a.txt').write_text('changed\n')
        (self.repo / 'new.txt').write_text('new\n')
        self.assertEqual(selector.changed_files(root=self.repo), ['a.txt', 'new.txt'])
        self.git('add', '.')
        self.git('-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-qm', 'two')
        (self.repo / 'b.txt').unlink()
        self.git('rm', '-q', 'b.txt')
        self.git('-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-qm', 'three')
        self.assertEqual(selector.changed_files('HEAD~2', 'HEAD', root=self.repo), ['a.txt', 'b.txt', 'new.txt'])
        self.assertEqual(selector.changed_files(root=self.repo), [])

    def run_selector(self, *args):
        return subprocess.run([sys.executable, '-I', str(SELECTOR), *args], cwd=ROOT, capture_output=True,
                              text=True, timeout=60)

    @unittest.skipUnless((ROOT / '.git').exists(), 'needs this checkout\'s history')
    def test_reference_range_and_json(self):
        tags = subprocess.run(['git', '-C', str(ROOT), 'tag', '-l', 'hull-ref-52', 'hull-ref-53'],
                              capture_output=True, text=True).stdout.split()
        if len(tags) < 2:
            self.skipTest('needs the hull-ref-52 and hull-ref-53 tags')
        result = self.run_selector('hull-ref-52', 'hull-ref-53')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('  bash tests/run-runtime.sh --qualification\n', result.stdout)
        self.assertIn('  bash tests/run-runtime.sh --network\n', result.stdout)
        # test_guard imports test_network_runtime, which the range changed.
        self.assertIn('  bash tests/run-runtime.sh --guard\n', result.stdout)
        self.assertRegex(result.stdout, r'parallel_tests\.py [\w ]*test_network_runtime')
        self.assertRegex(result.stdout, r'\nmap sha256 [0-9a-f]{64}\n$')
        result = self.run_selector('--json', '--tag', 'hull-ref-52', 'hull-ref-53')
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data['selection']['whole_discovery'])
        self.assertIn({'group': 'Unit tests', 'command': 'python3 -B tools/parallel_tests.py'}, data['commands'])
        self.assertEqual(data['map_sha256'], areas.digest())

if __name__ == '__main__':
    unittest.main()
