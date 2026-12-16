"""The map of source areas to checks, and the selection it drives.

`tools/test-areas.json` maps path patterns of the reference to the unit test
modules, runner modes and `-k` selections, images to prepare, lint, checks and
manual steps that exercise them (the test-selection capability). Python imports
between repository files need no entry: `import_graph()` resolves them from the
source. `tools/select-tests.py` prints a selection, `tools/propagate.py` derives
a wrapper's checklist from it, and `tests/test_areas.py` keeps the map complete.

Standard library only, Python 3.9 or later. Load this file by path.
"""
import ast
import fnmatch
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / 'tools/test-areas.json'
VERSION = 1
AREA_KEYS = {'name', 'paths', 'unit', 'modes', 'selections', 'prepare', 'lint', 'checks', 'manual'}
SELECTION_KEYS = {'mode', 'name', 'file', 'pattern', 'selection'}
TIERS = ('default', 'tag', 'full')
TEST_MODULE = re.compile(r'tests/(test_\w+)\.py$')
CHANGE_DIRECTORY = re.compile(r'openspec/changes/(?!archive/)([^/]+)/')
SPEC_DIRECTORY = re.compile(r'openspec/specs/([^/]+)/')


class MapError(ValueError):
    pass


def _strings(value, where, empty=False):
    if not isinstance(value, list) or not all(isinstance(item, str) and (item or empty) for item in value):
        raise MapError(f'{where} must be a list of {"" if empty else "non-empty "}strings')
    return value


def validate(value):
    """Check the map's structure and cross-references; return it."""
    if not isinstance(value, dict) or value.get('version') != VERSION:
        raise MapError(f'the map must be an object with "version": {VERSION}')
    # '' is the runner's default runtime mode.
    order = _strings(value.get('mode_order'), 'mode_order', empty=True)
    if len(set(order)) != len(order):
        raise MapError('mode_order names a mode twice')
    modes = value.get('modes')
    if not isinstance(modes, dict) or not all(isinstance(mode, str) for mode in modes.values()):
        raise MapError('modes must map test modules to runner modes')
    unselected = value.get('unselected_modes', {})
    if not isinstance(unselected, dict):
        raise MapError('unselected_modes must map modes to reasons')
    for key in ('ignore', 'full'):
        _strings(value.get(key), key)
    for key in ('prepare', 'lint', 'checks', 'manual'):
        if not isinstance(value.get(key), dict) or not all(isinstance(text, str) for text in value[key].values()):
            raise MapError(f'{key} must map names to commands')
    images = value.get('images')
    if not isinstance(images, dict) or set(images) != {'always', 'modes', 'tags'}:
        raise MapError('images must name always, modes and tags')
    lint_rules = value.get('lint_rules')
    if not isinstance(lint_rules, list) or not all(isinstance(rule, list) and len(rule) == 2 for rule in lint_rules):
        raise MapError('lint_rules must be [pattern, lint] pairs')
    known = set(order)

    def mode(name, where):
        if name not in known:
            raise MapError(f'{where} names the unknown mode {name!r}')

    for module, name in modes.items():
        mode(name, 'modes.' + module)
    # The modes a wrapper's checklist keeps: its own image, profile and tests.
    for name in _strings(value.get('wrapper_modes'), 'wrapper_modes', empty=True):
        mode(name, 'wrapper_modes')
    # The checks that need every sibling checkout: --checklist marks them for the host runners.
    for name in _strings(value.get('workspace_checks', []), 'workspace_checks'):
        if name not in value['checks']:
            raise MapError(f'workspace_checks names the unknown check {name!r}')
    for pattern, lint in lint_rules:
        if lint not in value['lint']:
            raise MapError(f'lint_rules names the unknown lint {lint!r}')
    names = set()
    areas = value.get('areas')
    if not isinstance(areas, list) or not areas:
        raise MapError('areas must be a non-empty list')
    for area in areas:
        if not isinstance(area, dict) or not set(area) <= AREA_KEYS or 'name' not in area or 'paths' not in area:
            raise MapError(f'area {area!r} needs a name and paths, and only the keys {sorted(AREA_KEYS)}')
        where = 'area ' + str(area['name'])
        if area['name'] in names:
            raise MapError(f'{where} is defined twice')
        names.add(area['name'])
        _strings(area['paths'], where + ' paths')
        for key in ('unit', 'prepare', 'lint', 'checks', 'manual'):
            _strings(area.get(key, []), f'{where} {key}')
        _strings(area.get('modes', []), where + ' modes', empty=True)
        if not isinstance(area.get('selections', []), list):
            raise MapError(where + ' selections must be a list')
        for name in area.get('modes', []):
            mode(name, where)
        for key in ('prepare', 'lint', 'checks', 'manual'):
            for name in area.get(key, []):
                if name not in value[key]:
                    raise MapError(f'{where} names the unknown {key} {name!r}')
        for selection in area.get('selections', []):
            if not isinstance(selection, dict) or set(selection) != SELECTION_KEYS:
                raise MapError(f'{where} selections need exactly {sorted(SELECTION_KEYS)}')
            mode(selection['mode'], where + ' selection')
            re.compile(selection['pattern'])
    return value


def load(path=MAP):
    try:
        return validate(json.loads(Path(path).read_text()))
    except (OSError, ValueError) as error:
        if isinstance(error, MapError):
            raise
        raise MapError(f'cannot read {path}: {error}') from None


def digest(path=MAP):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def matches(pattern, path):
    """A pattern ending in / matches everything below that directory; others match the whole path."""
    if pattern.endswith('/'):
        return path.startswith(pattern)
    return fnmatch.fnmatchcase(path, pattern)


def matched_areas(amap, path):
    return [area for area in amap['areas'] if any(matches(pattern, path) for pattern in area['paths'])]


def classify(amap, path):
    """'ignore', 'full', 'test', 'helper' (under tests/ but not a test module), 'area' or 'unmapped'."""
    if any(matches(pattern, path) for pattern in amap['ignore']):
        return 'ignore'
    if any(matches(pattern, path) for pattern in amap['full']):
        return 'full'
    if TEST_MODULE.match(path):
        return 'test'
    if matched_areas(amap, path):
        return 'area'
    if path.startswith('tests/'):
        return 'helper'
    return 'unmapped'


def _imports(source):
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return set()
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split('.')[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split('.')[0])
    return names


def import_graph(root, files):
    """Repository Python file -> the repository files it imports by module name."""
    root = Path(root)
    python = [path for path in files if path.endswith('.py')]
    by_name = {}
    for path in python:
        by_name.setdefault(Path(path).stem, []).append(path)
    graph = {}
    for path in python:
        try:
            source = (root / path).read_text(errors='replace')
        except OSError:
            continue
        targets = set()
        for name in _imports(source):
            # The importing file's own directory wins; otherwise a name the tests could
            # reach through several sys.path entries resolves to every candidate.
            candidates = by_name.get(name, [])
            own = [c for c in candidates if Path(c).parent == Path(path).parent]
            targets.update(own or candidates)
        targets.discard(path)
        graph[path] = targets
    return graph


def closure(graph, start):
    seen, pending = set(), [start]
    while pending:
        path = pending.pop()
        if path not in seen:
            seen.add(path)
            pending.extend(graph.get(path, ()))
    seen.discard(start)
    return seen


_CLOSURES = {}
_TEXTS = {}


def module_closures(root, files):
    """Test module -> the repository files it reaches through imports, cached per tree."""
    key = (str(root), tuple(sorted(files)))
    if key not in _CLOSURES:
        graph = import_graph(root, files)
        _CLOSURES[key] = {module: closure(graph, module) for module in test_modules(files)}
    return _CLOSURES[key]


def _text(path):
    key = str(path)
    if key not in _TEXTS:
        try:
            _TEXTS[key] = Path(path).read_text(errors='replace')
        except OSError:
            _TEXTS[key] = ''
    return _TEXTS[key]


def test_modules(files):
    return sorted(path for path in files if TEST_MODULE.match(path))


def naming_modules(root, files, helper):
    """The test modules that name a test helper: by import, or by reading its file."""
    word = re.compile(r'\b' + re.escape(Path(helper).name.split('.')[0]) + r'\b')
    found = []
    for module in test_modules(files):
        if module != helper and word.search(_text(Path(root) / module)):
            found.append(module)
    return found


def module_name(path):
    return TEST_MODULE.match(path).group(1)


def select(amap, root, files, changed, tier='default', shared_code=()):
    """The checks for ``changed`` paths: a dict of plain lists (design D3)."""
    if tier not in TIERS:
        raise ValueError('tier must be one of ' + ', '.join(TIERS))
    root, files, changed = Path(root), list(files), sorted(dict.fromkeys(changed))
    result = {'unit': set(), 'modes': set(), 'selections': [], 'prepare': [], 'lint': [], 'checks': ['diff'],
              'manual': [], 'unmapped': [], 'full': [], 'py39': [], 'openspec': []}
    everything = tier == 'full'
    for path in changed:
        kind = classify(amap, path)
        if kind == 'ignore':
            continue
        if kind == 'unmapped':
            result['unmapped'].append(path)
            everything = True
        elif kind == 'full':
            result['full'].append(path)
            everything = True
        if kind == 'test':
            result['unit'].add(module_name(path))
            if module_name(path) in amap['modes']:
                result['modes'].add(amap['modes'][module_name(path)])
        if kind == 'helper':
            named = naming_modules(root, files, path)
            # A deleted helper has no users left: the modules that used it changed too.
            if not named and (root / path).exists():
                result['unmapped'].append(path)
                everything = True
            for module in named:
                result['unit'].add(module_name(module))
                if module_name(module) in amap['modes']:
                    result['modes'].add(amap['modes'][module_name(module)])
        for area in matched_areas(amap, path):
            result['unit'].update(area.get('unit', []))
            result['modes'].update(area.get('modes', []))
            for key in ('prepare', 'checks', 'manual', 'lint'):
                result[key].extend(area.get(key, []))
            result['selections'].extend(area.get('selections', []))
        if path in shared_code:
            result['modes'].add('--qualification')
        for pattern, lint in amap['lint_rules']:
            if matches(pattern, path):
                result['lint'].append(lint)
        if path.endswith('.py') and (root / path).exists():
            result['py39'].append(path)
        change = CHANGE_DIRECTORY.match(path) or SPEC_DIRECTORY.match(path)
        if change:
            kind_name = ('change ' if path.startswith('openspec/changes/') else 'spec ') + change.group(1)
            result['openspec'].append(kind_name)
        if path.endswith('.py'):
            reached = module_closures(root, files)
            for module, paths in reached.items():
                if path in paths:
                    result['unit'].add(module_name(module))
                    # A test module that imports a changed test module runs in its own mode.
                    if kind == 'test' and module_name(module) in amap['modes']:
                        result['modes'].add(amap['modes'][module_name(module)])
    if everything:
        result['unit'].update(module_name(path) for path in test_modules(files))
        result['modes'].update(amap['mode_order'])
        for area in amap['areas']:
            for key in ('prepare', 'checks', 'manual', 'lint'):
                result[key].extend(area.get(key, []))
            result['selections'].extend(area.get('selections', []))
    if tier in ('tag', 'full'):
        result['modes'].update(selection['mode'] for selection in result['selections'])
    order = amap['mode_order']
    modes = [mode for mode in order if mode in result['modes']]
    selections = []
    for selection in result['selections']:
        if selection['mode'] not in result['modes'] and selection not in selections:
            selections.append(selection)
    return {'unit': sorted(result['unit']), 'whole_discovery': tier in ('tag', 'full') or everything,
            'modes': modes, 'selections': selections,
            'prepare': list(dict.fromkeys(result['prepare'])), 'lint': list(dict.fromkeys(result['lint'])),
            'checks': list(dict.fromkeys(result['checks'])), 'manual': list(dict.fromkeys(result['manual'])),
            'py39': sorted(set(result['py39'])), 'openspec': list(dict.fromkeys(result['openspec'])),
            'unmapped': result['unmapped'], 'full': result['full']}
