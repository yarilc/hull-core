#!/usr/bin/env python3
"""Print the checks a change needs, from tools/test-areas.json.

Usage (from the repository root):

    python3 -I tools/select-tests.py [--tag | --full] [--json] [BASE [HEAD]]

Without HEAD, the changed files are the working tree's against BASE (default
HEAD), untracked files included; with HEAD, the files changed between the two
commits. The default tier keeps the map's -k selections; --tag prints the modes
in full and the whole unit discovery, as required before a reference tag;
--full prints everything. A changed file the map does not cover selects
everything and is named. Git and the Python standard library only; Python 3.9+.
"""
import argparse
import ast
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
RUNNER = 'tests/run-runtime.sh'
QUALIFICATION_FILE = 'network/qualification_records.py'


def library():
    spec = importlib.util.spec_from_file_location('areas_library', ROOT / 'tools/areas.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


areas = library()


def git(*args, root=ROOT):
    result = subprocess.run(['git', '-C', str(root), *args], capture_output=True, text=True)
    if result.returncode:
        raise SystemExit('select-tests: git ' + ' '.join(args) + ' failed: ' + result.stderr.strip())
    return result.stdout


def tracked_files():
    return [line for line in git('ls-files').splitlines() if line]


def changed_files(base='HEAD', head=None, root=ROOT):
    if head:
        return [line for line in git('diff', '--name-only', '--no-renames', base, head, root=root).splitlines() if line]
    changed = git('diff', '--name-only', '--no-renames', base, root=root).splitlines()
    changed += git('ls-files', '--others', '--exclude-standard', root=root).splitlines()
    return [line for line in dict.fromkeys(changed) if line]


def shared_code(root=ROOT):
    """The literal paths of SHARED_CODE: the files the qualification gate digests."""
    source = (Path(root) / QUALIFICATION_FILE).read_text()
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], 'id', '') == 'SHARED_CODE':
            return tuple(element.value for element in node.value.elts
                         if isinstance(element, ast.Constant) and isinstance(element.value, str))
    return ()


def profile_images(root=ROOT):
    try:
        return json.loads((Path(root) / 'agent/profile.json').read_text()).get('images', {})
    except (OSError, ValueError):
        return {}


def select_paths(changed, tier='default', amap=None, files=None):
    amap = amap if amap is not None else areas.load()
    files = files if files is not None else tracked_files()
    # Untracked new files take part in the import closure and the naming rule.
    files = list(dict.fromkeys(files + [path for path in changed if (ROOT / path).is_file()]))
    return areas.select(amap, ROOT, files, changed, tier=tier, shared_code=shared_code())


def mode_command(mode, selection=''):
    return ' '.join(part for part in ('bash', RUNNER, mode, selection) if part)


def commands(selection, amap=None, images=None):
    """[(group, command)] in output order."""
    amap = amap if amap is not None else areas.load()
    images = images if images is not None else profile_images()
    lines = []
    modes = list(selection['modes']) + [item['mode'] for item in selection['selections']]
    if modes:
        needed = list(amap['images']['always'])
        for mode in modes:
            needed += amap['images']['modes'].get(mode, [])
        for role in dict.fromkeys(needed):
            if images.get(role):
                lines.append(('Images', f"{images[role]}:{amap['images']['tags'][role]}"))
    for name in selection['prepare']:
        lines.append(('Prepare', amap['prepare'][name].format(**images)))
    unit = 'python3 -B tools/parallel_tests.py'
    if selection['whole_discovery']:
        lines.append(('Unit tests', unit))
    elif selection['unit']:
        lines.append(('Unit tests', unit + ' ' + ' '.join(selection['unit'])))
    for name in selection['lint']:
        lines.append(('Lint', amap['lint'][name]))
    if selection['py39']:
        lines.append(('Lint', 'compile with Python 3.9 (Rocky 9 image): ' + ' '.join(selection['py39'])))
    for name in selection['checks']:
        lines.append(('Checks', amap['checks'][name]))
    for item in selection['openspec']:
        kind, name = item.split(' ', 1)
        lines.append(('Checks', f'openspec validate {name} --strict' + (' --type spec' if kind == 'spec' else '')))
    for mode in amap['mode_order']:
        if mode in selection['modes']:
            lines.append(('Runner modes', mode_command(mode)))
        for item in selection['selections']:
            if item['mode'] == mode:
                lines.append(('Runner modes', mode_command(mode, item['selection'])))
    for name in selection['manual']:
        lines.append(('Manual', amap['manual'][name]))
    return list(dict.fromkeys(lines))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    tier = parser.add_mutually_exclusive_group()
    tier.add_argument('--tag', action='store_const', const='tag', dest='tier', help='modes in full, whole discovery')
    tier.add_argument('--full', action='store_const', const='full', dest='tier', help='everything')
    parser.add_argument('--json', action='store_true', help='print the selection as JSON')
    parser.add_argument('base', nargs='?', default='HEAD')
    parser.add_argument('head', nargs='?')
    args = parser.parse_args(argv)
    amap = areas.load()
    changed = changed_files(args.base, args.head)
    selection = select_paths(changed, args.tier or 'default', amap)
    lines = commands(selection, amap)
    if args.json:
        print(json.dumps({'changed': changed, 'selection': selection,
                          'commands': [{'group': group, 'command': command} for group, command in lines],
                          'map_sha256': areas.digest()}, indent=1))
        return 0
    print(f"{len(changed)} changed path{'s' if len(changed) != 1 else ''} "
          f"since {args.base}{' to ' + args.head if args.head else ' (working tree)'}, tier {args.tier or 'default'}")
    group = None
    for name, command in lines:
        if name != group:
            print(name + ':')
            group = name
        print('  ' + command)
    for path in selection['unmapped']:
        print('Selects everything: ' + path + ' (no area of tools/test-areas.json covers it)')
    for path in selection['full']:
        print('Selects everything: ' + path + ' (listed in "full")')
    print('map sha256 ' + areas.digest())
    return 0


if __name__ == '__main__':
    sys.exit(main())
