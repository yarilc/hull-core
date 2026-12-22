#!/usr/bin/env python3
"""Read and audit the Hull family's pinned upstream inputs.

Usage:
    python3 -I tools/update-check.py inventory [scope] [--workspace DIR] [--inventory FILE]

Scope: repeat --group products|kits, --repo NAME and --input ID as needed.
Values within one option are alternatives; different options are combined.

Exit codes: 0 complete and covered, 1 gaps or stale locations, 2 invalid
inventory or scope, missing Git or checkout, or ambiguous location.
"""
import argparse
from collections import defaultdict
from datetime import date
from fnmatch import fnmatchcase
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
GROUPS = ('products', 'kits')
FORMS = {'version', 'index', 'amd64', 'arm64', 'commit', 'guid', 'snapshot', 'lock'}
LOCK_PARSERS = {'requirements-lock', 'npm-lock'}


class InventoryError(ValueError):
    """The inventory or workspace cannot be used."""


def require(condition, message):
    if not condition:
        raise InventoryError(message)


def nonempty_string(value):
    return isinstance(value, str) and bool(value.strip())


def strings(value):
    return isinstance(value, list) and bool(value) and all(map(nonempty_string, value))


def relative_path(value):
    if not nonempty_string(value):
        return False
    path = PurePosixPath(value)
    return bool(path.parts) and not path.is_absolute() and '..' not in path.parts and str(path) == value


def https_url(value):
    if not nonempty_string(value):
        return False
    parts = urlsplit(value)
    return parts.scheme == 'https' and bool(parts.hostname) and parts.username is None


def compile_pattern(value, label, named_pin=False):
    require(nonempty_string(value), f'{label} requires a regex')
    try:
        pattern = re.compile(value, re.MULTILINE)
    except re.error as exc:
        raise InventoryError(f'{label} has an invalid regex: {exc}') from exc
    if named_pin:
        require('pin' in pattern.groupindex, f'{label} requires a named pin group')
    return pattern


def validate_support(support, label):
    require(isinstance(support, dict) and 'end' in support, f'{label} requires support.end')
    if support['end'] is None:
        require(nonempty_string(support.get('reason')), f'{label} requires a support.reason')
        return
    require(https_url(support.get('page')), f'{label} requires a vendor support.page URL')
    for field in ('end', 'read'):
        value = support.get(field)
        try:
            normalized = date.fromisoformat(value).isoformat()
        except (ValueError, TypeError):
            normalized = None
        require(normalized is not None and value == normalized, f'{label} requires an ISO support.{field} date')


def validate_locations(locations, repositories, label):
    require(isinstance(locations, list) and locations, f'{label} requires locations')
    owners = defaultdict(int)
    for location in locations:
        require(isinstance(location, dict), f'{label} has an invalid location')
        repo, path, form = (location.get(key) for key in ('repo', 'path', 'form'))
        require(isinstance(repo, str) and repo in repositories and relative_path(path),
                f'{label} has an invalid repository or path in a location')
        name = f'{label} at {repo}/{path}'
        require(isinstance(form, str) and form in FORMS, f'{name} has an invalid form')
        require(isinstance(location.get('owner', False), bool), f'{name} owner must be a boolean')
        owners[form] += location.get('owner', False)
        if form == 'lock':
            parser = location.get('parser')
            require(isinstance(parser, str) and parser in LOCK_PARSERS and 'pattern' not in location,
                    f'{name} requires a lock parser')
        else:
            compile_pattern(location.get('pattern'), name, named_pin=True)
    for form, count in owners.items():
        require(count == 1, f'{label} requires one owner for {form}, found {count}')


def validate_inventory(data):
    require(isinstance(data, dict) and type(data.get('schema')) is int and data['schema'] == 1,
            'expected inventory schema 1')
    repositories = data.get('repositories')
    require(isinstance(repositories, dict) and set(repositories) == set(GROUPS),
            'repositories must declare products and kits')
    repos = []
    for names in repositories.values():
        require(isinstance(names, list) and all(relative_path(name) and '/' not in name for name in names),
                'repository names must be single paths')
        repos.extend(names)
    require(len(repos) == len(set(repos)), 'duplicate repository names')
    sources = data.get('sources')
    require(isinstance(sources, dict), 'sources must be an object')
    for kind, source in sources.items():
        require(isinstance(source, dict) and strings(source.get('hosts')), f'{kind} requires a list of hosts')
    scan = data.get('scan')
    require(isinstance(scan, dict) and all(isinstance(scan.get(key), list) for key in ('patterns', 'skip')),
            'scan requires patterns and skip lists')
    for rule in scan['patterns']:
        require(isinstance(rule, dict) and nonempty_string(rule.get('name')), 'scan pattern requires a name')
        compile_pattern(rule.get('regex'), f'scan pattern {rule["name"]}')
        if 'glob' in rule:
            require(nonempty_string(rule['glob']), f'scan pattern {rule["name"]} has an invalid glob')
    for rule in scan['skip']:
        require(isinstance(rule, dict) and all(nonempty_string(rule.get(key)) for key in ('glob', 'reason')),
                'scan skip requires a glob and a reason')
    inputs = data.get('inputs')
    require(isinstance(inputs, list), 'inputs must be a list')
    seen = set()
    for entry in inputs:
        require(isinstance(entry, dict) and nonempty_string(entry.get('id')), 'input requires an id')
        input_id = entry['id']
        label = f'input {input_id}'
        require(input_id not in seen, f'duplicate {label}')
        seen.add(input_id)
        require(entry.get('group') in GROUPS, f'{label} requires a valid group')
        for field in ('name', 'table', 'line'):
            require(nonempty_string(entry.get(field)), f'{label} requires {field}')
        require(strings(entry.get('notes')) and all(map(https_url, entry['notes'])),
                f'{label} requires notes URLs')
        require(isinstance(entry.get('sources'), list) and entry['sources'], f'{label} requires sources')
        for source in entry['sources']:
            require(isinstance(source, dict) and nonempty_string(source.get('kind')) and source['kind'] in sources,
                    f'{label} names an undeclared source kind')
        validate_support(entry.get('support'), label)
        validate_locations(entry.get('locations'), repos, label)


def load_inventory(path):
    try:
        raw = path.read_bytes()
        data = json.loads(raw)
        validate_inventory(data)
    except (OSError, ValueError) as exc:
        raise InventoryError(f'{path}: {exc}') from exc
    return data, hashlib.sha256(raw).hexdigest()


def select_inventory(data, args):
    groups = args.group or GROUPS
    repos_by_group = data['repositories']
    all_repos = [repo for names in repos_by_group.values() for repo in names]
    for option, values, known in (('--repo', args.repo, all_repos),
                                  ('--input', args.input, {entry['id'] for entry in data['inputs']})):
        for value in values:
            require(value in known, f'{option}: unknown name {value}')
    entries = [
        entry for entry in data['inputs']
        if entry['group'] in groups
        and (not args.input or entry['id'] in args.input)
        and (not args.repo or any(loc['repo'] in args.repo for loc in entry['locations']))
    ]
    locations = [(entry, loc) for entry in entries for loc in entry['locations']
                 if not args.repo or loc['repo'] in args.repo or loc.get('owner', False)]
    repos = {loc['repo'] for _, loc in locations if not args.repo or loc['repo'] in args.repo}
    if not args.input:
        if args.repo:
            repos.update(args.repo)
        else:
            repos.update(repo for group in groups for repo in repos_by_group[group])
    return entries, locations, repos


def git(workspace, repo, *args):
    path = workspace / repo
    try:
        result = subprocess.run(['git', '-C', os.fspath(path), *args], capture_output=True, check=True)
    except FileNotFoundError as exc:
        raise InventoryError('Git is required on PATH') from exc
    except (OSError, subprocess.CalledProcessError) as exc:
        raise InventoryError(f'{path}: expected a Git checkout ({exc})') from exc
    return result.stdout


def tracked_files(workspace, repo):
    location = workspace / repo
    top = os.fsdecode(git(workspace, repo, 'rev-parse', '--show-toplevel')).rstrip('\n')
    require(Path(top).resolve() == location.resolve(), f'{location}: expected a Git checkout')
    paths = os.fsdecode(git(workspace, repo, 'ls-files', '-z')).split('\0')
    return sorted(set(paths) - {''})


def read_tracked(workspace, repo, path):
    file = workspace / repo / path
    if not file.is_file() or file.is_symlink() or not file.resolve().is_relative_to((workspace / repo).resolve()):
        return None
    try:
        text = file.read_text(encoding='utf-8')
    except UnicodeDecodeError:
        return None
    except OSError as exc:
        raise InventoryError(f'{repo}/{path}: {exc}') from exc
    return text if '\0' not in text else None


def lock_pins(text, parser):
    if parser == 'requirements-lock':
        pins = {}
        for line in text.splitlines():
            if not line.strip() or line.lstrip().startswith(('#', '--hash=')):
                continue
            match = re.fullmatch(r'([\w.-]+)==([^\s;]+)(.*)', line)
            if match is None:
                raise ValueError(f'expected an exact package pin: {line}')
            name, version, suffix = match.groups()
            name = re.sub(r'[-_.]+', '-', name).lower()
            key = name + (suffix.partition(';')[2].strip() if ';' in suffix else '')
            pins[key] = {'name': name, 'version': version}
        return pins
    packages = json.loads(text)['packages']
    return {path: {'name': value.get('name') or path.rsplit('node_modules/', 1)[-1],
                   'version': value['version']} for path, value in packages.items() if path}


def find_location(text, loc, label, *, required):
    if loc['form'] == 'lock':
        if not required:
            return True, [(0, len(text))]
        try:
            return lock_pins(text, loc['parser']), [(0, len(text))]
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            raise InventoryError(f'{label}: unreadable {loc["parser"]}: {exc}') from exc
    matches = list(re.finditer(loc['pattern'], text, re.MULTILINE))
    require(not required or len(matches) <= 1, f'{label}: pattern matches {len(matches)} times')
    matches = [match for match in matches if match.group('pin')]
    return (matches[0].group('pin') if matches else None), [match.span() for match in matches]


def scan_inventory(data, workspace, args):
    entries, locations, scan_repos = select_inventory(data, args)
    tracked = {repo: tracked_files(workspace, repo)
               for repo in sorted(scan_repos | {loc['repo'] for _, loc in locations})}
    selected_paths = {(loc['repo'], loc['path']) for _, loc in locations}
    known_locations = defaultdict(list)
    for entry in data['inputs']:
        for loc in entry['locations']:
            known_locations[loc['repo'], loc['path']].append((entry, loc))
    selected = {id(loc) for _, loc in locations}
    rows = {entry['id']: {'input': entry, 'pins': {}, 'locations': [], 'copies': []} for entry in entries}
    gaps = []
    patterns = [(rule.get('glob', '*'), re.compile(rule['regex'], re.MULTILINE))
                for rule in data['scan']['patterns']]
    skips = [rule['glob'] for rule in data['scan']['skip']]
    found = set()

    for repo, files in tracked.items():
        for path in files:
            label = f'{repo}/{path}'
            scan = repo in scan_repos and not any(fnmatchcase(path, glob) for glob in skips)
            if not scan and (repo, path) not in selected_paths:
                continue
            text = read_tracked(workspace, repo, path)
            if text is None:
                continue
            covered = []
            for entry, loc in known_locations[repo, path]:
                required = id(loc) in selected
                pin, spans = find_location(text, loc, label, required=required)
                covered.extend(spans)
                if required and pin is not None:
                    found.add(id(loc))
                    row = rows[entry['id']]
                    row['locations'].append(dict(loc, pin=pin))
                    if loc.get('owner', False):
                        row['pins'][loc['form']] = pin
            if scan:
                hits = set()
                for glob, pattern in patterns:
                    if not fnmatchcase(path, glob):
                        continue
                    for match in pattern.finditer(text):
                        start, end = match.span('pin') if 'pin' in pattern.groupindex else match.span()
                        if start >= 0 and not any(left <= start and end <= right for left, right in covered):
                            hits.add((start, end))
                for start, end in sorted(hits):
                    line = text.count('\n', 0, start) + 1
                    gaps.append(f'{label}:{line}: undeclared pin {text[start:end]}')

    for entry, loc in locations:
        if id(loc) not in found:
            gaps.append(f'{loc["repo"]}/{loc["path"]}: stale location for {entry["id"]} ({loc["form"]})')
    for row in rows.values():
        for loc in row['locations']:
            owner_pin = row['pins'].get(loc['form'])
            if not loc.get('owner', False) and owner_pin is not None and loc['pin'] != owner_pin:
                row['copies'].append({'repo': loc['repo'], 'path': loc['path'], 'form': loc['form'],
                                      'pin': loc['pin'], 'owner_pin': owner_pin})
    return list(rows.values()), gaps


def display_pin(pin):
    if isinstance(pin, dict):
        return ', '.join(f'{item["name"]} {item["version"]}' for item in pin.values())
    return str(pin)


def print_inventory(rows, gaps):
    for row in rows:
        entry = row['input']
        pins = ', '.join(f'{form}={display_pin(pin)}' for form, pin in row['pins'].items())
        print(f'{entry["id"]} ({entry["group"]}): {pins or "pin unavailable"}')
        for loc in row['locations']:
            role = 'owner' if loc.get('owner', False) else 'copy'
            print(f'  {loc["repo"]}/{loc["path"]} ({loc["form"]}, {role})')
    print('\nInventory gaps')
    for gap in gaps:
        print(f'  {gap}')
    print('\nCopies that differ')
    for row in rows:
        for copy in row['copies']:
            print(f'  {copy["repo"]}/{copy["path"]} ({copy["form"]}): '
                  f'{display_pin(copy["pin"])}; owner {display_pin(copy["owner_pin"])}')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest='command', required=True)
    inventory = commands.add_parser('inventory', help='read current pins and scan for coverage gaps')
    inventory.add_argument('--workspace', type=Path, default=ROOT.parent)
    inventory.add_argument('--inventory', type=Path, default=ROOT / 'tools/update-inputs.json')
    inventory.add_argument('--group', action='append', choices=GROUPS, default=[])
    inventory.add_argument('--repo', action='append', default=[])
    inventory.add_argument('--input', action='append', default=[])
    args = parser.parse_args(argv)
    try:
        data, _ = load_inventory(args.inventory)
        rows, gaps = scan_inventory(data, args.workspace, args)
    except InventoryError as exc:
        print(f'update-check: {exc}', file=sys.stderr)
        return 2
    print_inventory(rows, gaps)
    return int(bool(gaps))


if __name__ == '__main__':
    sys.exit(main())
