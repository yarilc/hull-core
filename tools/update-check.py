#!/usr/bin/env python3
"""Read, audit and check the Hull family's pinned upstream inputs.

Usage:
    python3 -I tools/update-check.py inventory [scope] [--workspace DIR] [--inventory FILE]
    python3 -I tools/update-check.py check [scope] [--now UTC] [--json] [--workspace DIR] [--inventory FILE]

Scope: repeat --group products|kits, --repo NAME and --input ID as needed.
Values within one option are alternatives; different options are combined.

Reference-only: this tool lives in hull-core and is never copied. It reads
the checkouts beside this one (the workspace, or DIR) and never writes to
them. tools/update-inputs.json declares every pinned upstream input of the
family, with the locations that hold its pin.

inventory reads each declared location offline and prints each input with
its owner's pins. It also scans the tracked files of the checkouts in scope
for pin-shaped text that no location reads, and lists the copies whose pin
differs from their owner's.

check runs the same scan, then queries the source of each input in scope. It
applies the mechanical conditions of the update admission policy
(docs/propagation.md, "Updating pinned upstream inputs"), marks the signals
for the review, and prints a Markdown draft of the record, or JSON with
--json. --now sets the check time (UTC). An input may declare
wait_exempt_below: a version release below that final semantic version is not
pending for its age and carries a signal instead. The draft decides nothing:
the agent completes the review. Requests carry the user agent hull-update-check/1 and
reach only the hosts that the inventory declares for each source kind.
GITHUB_TOKEN, when set, is sent only to api.github.com, and never printed.

Exit codes: 0 complete and covered, 1 gaps, stale locations or unavailable
inputs, 2 invalid inventory or scope, missing Git or checkout, or ambiguous
location.
"""
import argparse
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from fnmatch import fnmatchcase
import hashlib
import http.client
import json
import os
from pathlib import Path, PurePosixPath
import re
import socket
import subprocess
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urljoin, urlsplit
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
INVENTORY = 'tools/update-inputs.json'
GROUPS = ('products', 'kits')
FORMS = {'version', 'index', 'amd64', 'arm64', 'commit', 'guid', 'snapshot', 'lock'}
DIGEST_FORMS = ('index', 'amd64', 'arm64')
LOCK_PARSERS = {'requirements-lock': 'pypi', 'npm-lock': 'npm'}
SCHEMES = ('semver', 'date')
# Required fields of each source kind; npm and pypi name a package unless the input is a lock file.
SOURCE_FIELDS = {
    'npm': (), 'pypi': (), 'github-releases': ('repo',), 'github-tag': ('repo',),
    'docker-hub': ('repository', 'follow'), 'quay': ('repository', 'follow'),
    'oci': ('registry', 'repository', 'follow'), 'nodejs-dist': (), 'go-dl': (), 'rust-channel': (),
    'adoptium': ('feature',), 'powershell-gallery': ('package',), 'vendor-manifest': ('url',),
    'http-download': ('pinned_url', 'latest_url'), 'al2023-mirror': (), 'ubuntu-snapshot': ('suites',),
    'osv': (),
}
SOURCE_REGEXES = ('tag', 'versions', 'line_tags')
SOURCE_NAMES = {
    'npm': 'npm registry', 'pypi': 'PyPI JSON', 'github-releases': 'GitHub Releases',
    'github-tag': 'GitHub tags and action.yml', 'docker-hub': 'Docker Hub tags', 'quay': 'Quay tags',
    'oci': 'OCI registry manifests and configs', 'nodejs-dist': 'nodejs.org index and downloads',
    'go-dl': 'go.dev downloads', 'rust-channel': 'Rust stable channel', 'adoptium': 'Adoptium API',
    'powershell-gallery': 'PowerShell Gallery', 'vendor-manifest': 'vendor update manifests',
    'http-download': 'vendor download headers', 'al2023-mirror': 'Amazon Linux 2023 mirror list',
    'ubuntu-snapshot': 'Ubuntu archive snapshots', 'osv': 'OSV',
}
TABLE_HEADER = ('| Input | Current pin | Releases after the pin (publication time, source) | '
                'Excluded (condition, source read) | Decision | Pending (candidate at) |')

USER_AGENT = 'hull-update-check/1'
TIMEOUT = 30
MAX_BYTES = 128 * 1024 * 1024
MAX_REDIRECTS = 5
REDIRECTS = (301, 302, 303, 307, 308)
WINDOW = timedelta(hours=36)
FINAL_SEMVER = re.compile(r'^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$')
HORIZON = timedelta(days=180)
BURST = 3
GITHUB_PER_PAGE = 100
GITHUB_PAGES = 10
GALLERY_PAGES = 5
SNAPSHOT_DAYS = 31
GA_WORDS = re.compile(r'(?<![a-z])(?:nightly|canary|alpha|beta|rc|preview|insiders|next|dev|test|snapshot|'
                      r'experimental)(?![a-z])')
OCI_INDEX = ', '.join((
    'application/vnd.oci.image.index.v1+json', 'application/vnd.docker.distribution.manifest.list.v2+json',
    'application/vnd.oci.image.manifest.v1+json', 'application/vnd.docker.distribution.manifest.v2+json'))
OCI_MANIFEST = 'application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json'


class InventoryError(ValueError):
    """The inventory or workspace cannot be used."""


class SourceError(Exception):
    """A query failed: the input becomes unavailable with this reason."""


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


def compile_pattern(value, label, named=None):
    require(nonempty_string(value), f'{label} requires a regex')
    try:
        pattern = re.compile(value, re.MULTILINE)
    except re.error as exc:
        raise InventoryError(f'{label} has an invalid regex: {exc}') from exc
    if named:
        require(named in pattern.groupindex, f'{label} requires a named {named} group')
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
            compile_pattern(location.get('pattern'), name, named='pin')
    for form, count in owners.items():
        require(count == 1, f'{label} requires one owner for {form}, found {count}')


def validate_source(source, entry, sources, label):
    require(isinstance(source, dict) and nonempty_string(source.get('kind')) and source['kind'] in sources,
            f'{label} names an undeclared source kind')
    kind = source['kind']
    require(kind in SOURCE_FIELDS, f'{label} names an unknown source kind {kind}')
    fields = SOURCE_FIELDS[kind]
    if kind in ('npm', 'pypi') and not any(loc.get('form') == 'lock' for loc in entry.get('locations') or []):
        fields += ('package',)
    for field in fields:
        value = source.get(field)
        if field == 'suites':
            require(strings(value), f'{label} {kind} requires a list of suites')
        elif field == 'feature':
            require(type(value) is int or nonempty_string(value), f'{label} {kind} requires a feature')
        else:
            require(nonempty_string(value), f'{label} {kind} requires {field}')
    for field in ('url', 'pinned_url', 'latest_url'):
        if field in source:
            require(nonempty_string(source[field]) and https_url(source[field].replace('{pin}', 'pin')),
                    f'{label} {kind} requires an https {field}')
    for field in SOURCE_REGEXES:
        if field in source:
            compile_pattern(source[field], f'{label} {kind} {field}', named='version' if field != 'versions' else None)
    if 'per_page' in source:
        # A repository whose releases carry hundreds of assets needs smaller pages than the default.
        require(kind == 'github-releases' and type(source['per_page']) is int and 1 <= source['per_page'] <= 100,
                f'{label} {kind}: per_page must be an integer from 1 to 100 on github-releases')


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
    names = set()
    for rule in scan['patterns']:
        require(isinstance(rule, dict) and nonempty_string(rule.get('name')), 'scan pattern requires a name')
        compile_pattern(rule.get('regex'), f'scan pattern {rule["name"]}')
        names.add(rule['name'])
        if 'glob' in rule:
            require(nonempty_string(rule['glob']), f'scan pattern {rule["name"]} has an invalid glob')
    for rule in scan['skip']:
        require(isinstance(rule, dict) and all(nonempty_string(rule.get(key)) for key in ('glob', 'reason')),
                'scan skip requires a glob and a reason')
        if 'pattern' in rule:
            require(rule['pattern'] in names, f'scan skip {rule["glob"]} names an unknown pattern')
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
        require(entry.get('scheme', 'semver') in SCHEMES, f'{label} has an unknown scheme')
        if 'final_suffix' in entry:
            require(nonempty_string(entry['final_suffix']), f'{label} has an invalid final_suffix')
        if 'pin_id' in entry:
            compile_pattern(entry['pin_id'], f'{label} pin_id', named='id')
        if 'wait_exempt_below' in entry:
            bound = entry['wait_exempt_below']
            require(isinstance(bound, str) and FINAL_SEMVER.fullmatch(bound),
                    f'{label} wait_exempt_below must be a final semantic version X.Y.Z')
            require(entry.get('scheme', 'semver') == 'semver',
                    f'{label} wait_exempt_below requires the semver scheme')
        validate_locations(entry.get('locations'), repos, label)
        if 'wait_exempt_below' in entry:
            require(any(loc.get('form') == 'version' for loc in entry.get('locations') or []),
                    f'{label} wait_exempt_below requires a version location')
        require(isinstance(entry.get('sources'), list) and entry['sources'], f'{label} requires sources')
        for source in entry['sources']:
            validate_source(source, entry, sources, label)
        validate_support(entry.get('support'), label)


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
    pins = {path: {'name': value.get('name') or path.rsplit('node_modules/', 1)[-1],
                   'version': value['version'], 'ranges': []} for path, value in packages.items() if path}
    # A locked package's release line is what its dependents accept: each declared range goes to the copy
    # that npm resolves it to, the nearest node_modules/<name> from the dependent upwards. The root's own
    # dependencies are pins of the family, not a line.
    for path, value in packages.items():
        if not path:
            continue
        dependent = value.get('name') or path.rsplit('node_modules/', 1)[-1]
        for field in ('dependencies', 'optionalDependencies', 'peerDependencies', 'devDependencies'):
            for name, spec in sorted((value.get(field) or {}).items()):
                base = path
                while True:
                    resolved = f'{base}/node_modules/{name}' if base else f'node_modules/{name}'
                    if resolved in pins or not base:
                        break
                    base = base.rpartition('/node_modules/')[0] if '/node_modules/' in base else ''
                if resolved in pins and isinstance(spec, str):
                    pins[resolved]['ranges'].append([spec, dependent])
    return pins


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
    patterns = [(rule['name'], rule.get('glob', '*'), re.compile(rule['regex'], re.MULTILINE))
                for rule in data['scan']['patterns']]
    skip_files = [rule['glob'] for rule in data['scan']['skip'] if 'pattern' not in rule]
    skip_patterns = [(rule['glob'], rule['pattern']) for rule in data['scan']['skip'] if 'pattern' in rule]
    found = set()

    for repo, files in tracked.items():
        for path in files:
            label = f'{repo}/{path}'
            scan = repo in scan_repos and not any(fnmatchcase(path, glob) for glob in skip_files)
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
                for name, glob, pattern in patterns:
                    if not fnmatchcase(path, glob) or any(
                            rule == name and fnmatchcase(path, skip) for skip, rule in skip_patterns):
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


# Times and versions

TIME = re.compile(r'(\d{4})-(\d\d)-(\d\d)(?:[T ](\d\d):(\d\d)(?::(\d\d)(?:\.\d+)?)?)?\s*(Z|[+-]\d\d:?\d\d)?$')


def parse_time(value):
    """Return an aware UTC datetime for an ISO 8601 or RFC 2822 time, or None."""
    if isinstance(value, datetime):
        return value
    if not nonempty_string(value):
        return None
    text = value.strip()
    match = TIME.match(text)
    if match:
        year, month, day, hour, minute, second, zone = match.groups()
        try:
            moment = datetime(int(year), int(month), int(day), int(hour or 0), int(minute or 0), int(second or 0),
                              tzinfo=timezone.utc)
        except ValueError:
            return None
        if zone and zone != 'Z':
            digits = zone[1:].replace(':', '')
            offset = timedelta(hours=int(digits[:2]), minutes=int(digits[2:]))
            moment -= offset if zone[0] == '+' else -offset
        return moment
    try:
        moment = parsedate_to_datetime(text)
    except (TypeError, ValueError, IndexError):
        return None
    if moment is None:
        return None
    return moment.astimezone(timezone.utc) if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def fmt(moment):
    return moment.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%MZ') if moment else None


def check_time(value):
    moment = parse_time(value)
    if moment is None:
        raise argparse.ArgumentTypeError(f'expected a UTC time such as 2026-12-22T10:00Z, got {value!r}')
    return moment


def plain_version(text, final_suffix=None):
    version = text.strip()
    if version[:1] in ('v', 'V') and version[1:2].isdigit():
        version = version[1:]
    if final_suffix and version.endswith(final_suffix):
        version = version[:-len(final_suffix)]
    return version.split('+', 1)[0]


def version_key(text, scheme='semver', final_suffix=None):
    """Order versions of one scheme; None when the text is not a version of it."""
    if not isinstance(text, str):
        return None
    if scheme == 'date':
        match = re.fullmatch(r'(\d{8})(?:T(\d{6})Z)?', text.strip())
        return (int(match.group(1)), int(match.group(2) or 0)) if match else None
    match = re.match(r'(\d+(?:\.\d+)*)(.*)$', plain_version(text, final_suffix))
    if not match:
        return None
    numbers = tuple(int(part) for part in match.group(1).split('.'))
    numbers += (0,) * max(0, 8 - len(numbers))
    rest = match.group(2)
    if not rest:
        return (numbers, 1, ())
    post = re.fullmatch(r'[.-]?post(\d*)', rest)
    if post:
        return (numbers, 2, ((0, int(post.group(1) or 0), ''),))
    parts = tuple((0, int(part), '') if part.isdigit() else (1, 0, part)
                  for part in re.split(r'[.\-_]', rest) if part)
    return (numbers, 0, parts)


NPM_PARTIAL = re.compile(r'[v=]*(\d+|[xX*])(?:\.(\d+|[xX*]))?(?:\.(\d+|[xX*]))?(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?')
NPM_COMPARATOR = re.compile(r'(\^|~>?|>=|<=|>|<|=)?(.*)')


def npm_partial(text):
    """[major, minor, patch] of an npm version or x-range, None for each missing or wildcard part."""
    match = NPM_PARTIAL.fullmatch(text)
    if match is None:
        raise ValueError(text)
    parts = [None if part in (None, 'x', 'X', '*') else int(part) for part in match.groups()]
    for index in range(1, 3):
        if parts[index - 1] is None:
            parts[index] = None
    return parts


def npm_bounds(op, parts):
    """The (operator, version) bounds of one npm comparator, as node-semver desugars it."""
    major, minor, patch = parts
    low = (major or 0, minor or 0, patch or 0)
    if major is None:
        return [('<', (0, 0, 0))] if op in ('<', '>') else []
    if op in ('', '='):
        if patch is not None:
            return [('>=', low), ('<=', low)]
        return [('>=', low), ('<', (major, minor + 1, 0) if minor is not None else (major + 1, 0, 0))]
    if op == '^':
        if major > 0 or minor is None:
            high = (major + 1, 0, 0)
        elif minor > 0 or patch is None:
            high = (0, minor + 1, 0)
        else:
            high = (0, 0, patch + 1)
        return [('>=', low), ('<', high)]
    if op in ('~', '~>'):
        return [('>=', low), ('<', (major, minor + 1, 0) if minor is not None else (major + 1, 0, 0))]
    if op == '>':
        if patch is not None:
            return [('>', low)]
        return [('>=', (major, minor + 1, 0) if minor is not None else (major + 1, 0, 0))]
    if op == '<=':
        if patch is not None:
            return [('<=', low)]
        return [('<', (major, minor + 1, 0) if minor is not None else (major + 1, 0, 0))]
    return [(op, low)]


def npm_satisfies(version, spec):
    """Whether a final version meets an npm range; None for a range or version this check does not read."""
    match = re.fullmatch(r'v?(\d+)\.(\d+)\.(\d+)(?:\+[0-9A-Za-z.-]+)?', version)
    if match is None:
        return None
    value = tuple(int(part) for part in match.groups())
    compare = {'<': lambda a, b: a < b, '<=': lambda a, b: a <= b,
               '>': lambda a, b: a > b, '>=': lambda a, b: a >= b}
    try:
        for alternative in spec.split('||'):
            alternative = re.sub(r'(\^|~>?|>=|<=|>|<|=)\s+', r'\1', alternative.strip())
            hyphen = re.fullmatch(r'(\S+)\s+-\s+(\S+)', alternative)
            if hyphen:
                bounds = npm_bounds('>=', npm_partial(hyphen.group(1))) + npm_bounds('<=', npm_partial(hyphen.group(2)))
            else:
                bounds = []
                for token in alternative.split():
                    op, rest = NPM_COMPARATOR.fullmatch(token).groups()
                    bounds += npm_bounds(op or '', npm_partial(rest))
            if all(compare[op](value, bound) for op, bound in bounds):
                return True
    except ValueError:
        return None
    return False


def is_prerelease(text, scheme='semver', final_suffix=None):
    """True for a release that is not general availability by its version text."""
    if GA_WORDS.search(text.lower()):
        return True
    if scheme == 'date':
        return False
    key = version_key(text, scheme, final_suffix)
    return key is not None and key[1] == 0


def short(value):
    text = str(value)
    if re.fullmatch(r'sha256:[0-9a-f]{64}', text):
        return text[7:19]
    if re.fullmatch(r'[0-9a-f]{40,64}', text):
        return text[:12]
    return text


# Requests

class Response:
    def __init__(self, status, headers, body, url):
        self.status = status
        self.headers = {str(key).lower(): value for key, value in (headers or {}).items()}
        self.body = body or b''
        self.url = url

    def header(self, name):
        return self.headers.get(name.lower())

    def text(self):
        try:
            return self.body.decode('utf-8')
        except UnicodeDecodeError as exc:
            raise SourceError(f'unparsable answer from {urlsplit(self.url).hostname}') from exc

    def json(self):
        try:
            return json.loads(self.body)
        except (ValueError, UnicodeDecodeError) as exc:
            raise SourceError(f'unparsable answer from {urlsplit(self.url).hostname}') from exc


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Hand every redirect back to the client, which checks each hop."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class UrllibTransport:
    """One attempt per request, with a timeout and a size limit; redirects are returned, not followed."""

    def __init__(self, opener=None):
        self.opener = opener or urllib.request.build_opener(NoRedirect)

    def __call__(self, method, url, headers, body):
        host = urlsplit(url).hostname
        request = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            try:
                answer = self.opener.open(request, timeout=TIMEOUT)
            except HTTPError as exc:
                answer = exc
            try:
                status = getattr(answer, 'code', None) or answer.status
                data = answer.read(MAX_BYTES + 1) if method != 'HEAD' else b''
                answer_headers = dict(answer.headers.items()) if answer.headers is not None else {}
            finally:
                answer.close()
        except (socket.timeout, TimeoutError) as exc:
            raise SourceError(f'timeout after {TIMEOUT} seconds from {host}') from exc
        except URLError as exc:
            if isinstance(exc.reason, (socket.timeout, TimeoutError)):
                raise SourceError(f'timeout after {TIMEOUT} seconds from {host}') from exc
            raise SourceError(f'network error reaching {host}: {exc.reason}') from exc
        except (OSError, http.client.HTTPException) as exc:
            raise SourceError(f'network error reaching {host}: {exc}') from exc
        if len(data) > MAX_BYTES:
            raise SourceError(f'answer over 128 MiB from {host}')
        return Response(status, answer_headers, data, url)


def status_reason(response):
    reason = f'HTTP {response.status} from {urlsplit(response.url).hostname}'
    if response.status == 429 or response.header('x-ratelimit-remaining') == '0':
        reason += ' (rate limit)'
    return reason


class Client:
    """Requests for one run: declared hosts only, every redirect hop checked, answers cached."""

    def __init__(self, transport, sources, environ):
        self.transport = transport
        self.sources = sources
        self.token = environ.get('GITHUB_TOKEN') or None
        self.cache = {}
        self.queried = set()
        self.registry_tokens = {}

    def allowed(self, kind, host):
        return any(host == pattern or (pattern.startswith('*.') and host.endswith(pattern[1:]))
                   for pattern in self.sources.get(kind, {}).get('hosts', []))

    def request(self, kind, url, *, method='GET', headers=None, body=None, allow=(200,)):
        headers = dict(headers or {})
        key = (method, url, body, tuple(sorted(
            (name.lower(), '' if name.lower() == 'authorization' else value) for name, value in headers.items())))
        if key not in self.cache:
            try:
                self.cache[key] = self.fetch(kind, method, url, headers, body)
            except SourceError as exc:
                self.cache[key] = exc
        result = self.cache[key]
        if isinstance(result, SourceError):
            raise result
        if result.status not in allow:
            raise SourceError(status_reason(result))
        return result

    def fetch(self, kind, method, url, headers, body):
        self.queried.add(kind)
        for hop in range(MAX_REDIRECTS + 1):
            parts = urlsplit(url)
            host = parts.hostname or ''
            if parts.scheme != 'https' or not self.allowed(kind, host):
                raise SourceError(f'refused host {host or parts.scheme}, not declared for {kind}')
            sent = {'User-Agent': USER_AGENT, **headers}
            if hop == 0 and host == 'api.github.com' and self.token and 'Authorization' not in headers:
                sent['Authorization'] = f'Bearer {self.token}'
            response = self.transport(method, url, sent, body)
            location = response.header('location')
            if response.status in REDIRECTS and location:
                url = urljoin(url, location)
                headers = {name: value for name, value in headers.items() if name.lower() != 'authorization'}
                if response.status == 303:
                    method, body = 'GET', None
                continue
            return response
        raise SourceError(f'too many redirects from {host}')


# Observations

class Found:
    """What one source says about the releases of one input."""

    def __init__(self):
        self.releases = {}
        self.designated = None
        self.pin_withdrawn = None
        self.signals = []
        self.manifest = None
        self.newest = None

    def add(self, release_id, kind='version'):
        if release_id not in self.releases:
            self.releases[release_id] = {
                'id': release_id, 'kind': kind, 'times': [], 'prerelease': False, 'withdrawn': None,
                'notes': [], 'digests': {}, 'labels': [], 'signals': [],
            }
        return self.releases[release_id]


def add_time(release, value, source):
    moment = parse_time(value)
    if moment is not None and (moment, source) not in release['times']:
        release['times'].append((moment, source))


def counted(release):
    return max((moment for moment, _ in release['times']), default=None)


class Target:
    """One input, or one package of a lock input, as the check evaluates it."""

    def __init__(self, entry, pins, sources, *, package=None, label=None, ranges=()):
        self.entry = entry
        self.pins = pins
        self.sources = sources
        self.package = package
        self.ranges = list(ranges)
        self.label = label or entry['id']
        self.scheme = entry.get('scheme', 'semver') if package is None else 'semver'
        self.final_suffix = entry.get('final_suffix') if package is None else None
        self.wait_exempt_below = entry.get('wait_exempt_below') if package is None else None
        self.status = 'answered'
        self.reason = None
        self.releases = []
        self.candidate = None
        self.designated = None
        self.signals = []
        self.emergencies = []
        self.notes = []

    def fail(self, reason):
        self.status, self.reason = 'unavailable', reason
        self.releases, self.candidate, self.signals, self.emergencies = [], None, [], []

    @property
    def version_pin(self):
        pin = self.pins.get('version')
        if pin is None:
            raise SourceError('no version pin was read')
        if self.package is None and 'pin_id' in self.entry:
            match = re.search(self.entry['pin_id'], pin)
            if match is None:
                raise SourceError(f'the pin {pin} does not match pin_id')
            return match.group('id')
        return pin

    def key(self, version):
        return version_key(version, self.scheme, self.final_suffix)

    def after(self, version):
        key, pin = self.key(version), self.key(self.version_pin)
        if pin is None:
            raise SourceError(f'the pin {self.version_pin} is not a {self.scheme} version')
        return key is not None and key > pin

    def same(self, version):
        key = self.key(version)
        return key is not None and key == self.key(self.version_pin)

    def digest_pins(self):
        return {form: self.pins[form] for form in DIGEST_FORMS if form in self.pins}


def followed(target, source):
    """The tag an image source follows; {version} stands for the input's version pin."""
    if '{version}' not in source['follow']:
        return source['follow']
    return source['follow'].replace('{version}', target.version_pin)


def in_line(source, version):
    return 'versions' not in source or re.search(source['versions'], version) is not None


def newer(target, current, version):
    """The higher of two versions by the target's scheme."""
    if current is None or (target.key(version) or ()) > (target.key(current) or ()):
        return version
    return current


# Source adapters

def from_npm(client, target, source):
    package = source.get('package') or target.package
    doc = client.request('npm', 'https://registry.npmjs.org/' + quote(package, safe='@'),
                         headers={'Accept': 'application/json'}).json()
    versions = doc.get('versions') or {}
    found = Found()
    for version, published in (doc.get('time') or {}).items():
        if version in ('created', 'modified') or not in_line(source, version):
            continue
        found.newest = newer(target, found.newest, version)
        if not target.after(version):
            continue
        release = found.add(version)
        add_time(release, published, 'npm')
        meta = versions.get(version)
        if meta is None:
            release['withdrawn'] = 'unpublished from npm'
        elif meta.get('deprecated'):
            release['withdrawn'] = 'deprecated on npm'
    channel = source.get('channel')
    if channel:
        tags = doc.get('dist-tags') or {}
        if channel not in tags:
            raise SourceError(f'npm lists no {channel} dist-tag for {package}')
        found.designated = (channel, tags[channel])
    pin = target.version_pin
    if pin not in versions:
        found.pin_withdrawn = f'{pin} is not listed on npm'
    elif versions[pin].get('deprecated'):
        found.pin_withdrawn = f'{pin} is deprecated on npm: {versions[pin]["deprecated"]}'
    return found


def from_pypi(client, target, source):
    package = source.get('package') or target.package
    doc = client.request('pypi', f'https://pypi.org/pypi/{quote(package)}/json').json()
    found = Found()
    pin = target.version_pin
    releases = doc.get('releases') or {}
    for version, files in releases.items():
        if not files or not in_line(source, version):
            continue
        found.newest = newer(target, found.newest, version)
        if not target.after(version):
            continue
        release = found.add(version)
        add_time(release, min(item['upload_time_iso_8601'] for item in files), 'PyPI')
        if all(item.get('yanked') for item in files):
            release['withdrawn'] = 'yanked on PyPI'
    files = releases.get(pin)
    if not files:
        found.pin_withdrawn = f'{pin} is not listed on PyPI'
    elif all(item.get('yanked') for item in files):
        found.pin_withdrawn = f'{pin} is yanked on PyPI'
    return found


def from_github_releases(client, target, source):
    repo = source['repo']
    tag = re.compile(source.get('tag', r'^v?(?P<version>\d[\w.+-]*)$'))
    found = Found()
    seen_pin = False
    per_page = source.get('per_page', GITHUB_PER_PAGE)
    for page in range(1, GITHUB_PAGES + 1):
        items = client.request('github-releases',
                               f'https://api.github.com/repos/{repo}/releases?per_page={per_page}&page={page}',
                               headers={'Accept': 'application/vnd.github+json'}).json()
        if not isinstance(items, list):
            raise SourceError('unparsable answer from api.github.com')
        for item in items:
            match = tag.search(item.get('tag_name') or '')
            if match is None or not in_line(source, match.group('version')):
                continue
            version = match.group('version')
            seen_pin = seen_pin or target.same(version)
            if not item.get('draft'):
                found.newest = newer(target, found.newest, version)
            if not target.after(version):
                continue
            release = found.add(version)
            add_time(release, item.get('published_at'), 'GitHub')
            if item.get('draft'):
                release['withdrawn'] = 'draft on GitHub'
            release['prerelease'] = release['prerelease'] or bool(item.get('prerelease'))
            if item.get('html_url'):
                release['notes'].append(item['html_url'])
        if seen_pin or len(items) < per_page:
            break
    if not seen_pin:
        found.signals.append(f'the release of the pin {target.version_pin} is not listed on GitHub {repo}')
    return found


def hub_children(images):
    """The Linux amd64 and arm64 images of a tag; Windows images of the same architecture are not children."""
    children = {}
    for image in images or []:
        arch = image.get('architecture')
        if arch in ('amd64', 'arm64') and image.get('digest') and image.get('os', 'linux') == 'linux':
            children[arch] = (image['digest'], image.get('last_pushed'))
    return children


def moved_image(found, target, follow, digest, children, label):
    """Record the followed tag's digest as a release unless it still holds every pinned form."""
    pinned = target.digest_pins()
    current = {digest} | {value for value, _ in children.values()}
    matched = {form for form, pin in pinned.items() if pin in current}
    if not pinned or matched == set(pinned):
        return None
    release = found.add(digest, 'digest')
    release['labels'].append(f'tag {follow}')
    release['digests'] = {arch: value for arch, (value, _) in children.items()}
    if matched:
        # One recipe may pin the index and another a child: the image of the other forms may have changed.
        found.signals.append(f'{label} tag {follow} still holds the pinned {", ".join(sorted(matched))}, but not '
                             f'the pinned {", ".join(sorted(set(pinned) - matched))}')
    return release


def line_releases(found, target, source, tags, source_name):
    if 'line_tags' not in source:
        return
    pattern = re.compile(source['line_tags'])
    pinned = set(target.digest_pins().values())
    for name, digest, published in tags:
        match = pattern.search(name)
        if match is None or digest in pinned:
            continue
        version = match.group('version')
        found.newest = newer(target, found.newest, version)
        if target.after(version):
            release = found.add(version)
            add_time(release, published, source_name)
            release['labels'].append(f'tag {name}')
            release['digests']['index'] = digest


def from_docker_hub(client, target, source):
    base = f'https://hub.docker.com/v2/repositories/{source["repository"]}/tags'
    follow = followed(target, source)
    tag = client.request('docker-hub', f'{base}/{quote(follow)}').json()
    found = Found()
    children = hub_children(tag.get('images'))
    release = moved_image(found, target, follow, tag['digest'], children, 'Docker Hub')
    if release is not None:
        add_time(release, tag.get('tag_last_pushed'), 'Docker Hub')
    if 'line_tags' in source:
        page = client.request('docker-hub', f'{base}?page_size=100&name={quote(source.get("line_query", ""))}').json()
        line_releases(found, target, source, [(item['name'], item.get('digest'), item.get('tag_last_pushed'))
                                              for item in page.get('results') or []], 'Docker Hub')
    return found


def from_quay(client, target, source):
    base = f'https://quay.io/api/v1/repository/{source["repository"]}/tag/'
    follow = followed(target, source)
    tags = client.request('quay', f'{base}?specificTag={quote(follow)}&onlyActiveTags=true').json()['tags']
    if not tags:
        raise SourceError(f'quay.io lists no tag {follow}')
    found = Found()
    release = moved_image(found, target, follow, tags[0]['manifest_digest'], {}, 'Quay')
    if release is not None:
        add_time(release, tags[0].get('last_modified'), 'Quay')
    if 'line_tags' in source:
        page = client.request('quay', f'{base}?filter_tag_name=like:{quote(source.get("line_query", ""))}'
                                      f'&onlyActiveTags=true&limit=100').json()
        line_releases(found, target, source, [(item['name'], item.get('manifest_digest'), item.get('last_modified'))
                                              for item in page.get('tags') or []], 'Quay')
    return found


def oci_get(client, registry, url, accept):
    """GET from a registry, answering its anonymous bearer challenge once."""
    headers = {'Accept': accept}
    token = client.registry_tokens.get(registry)
    if token:
        headers['Authorization'] = f'Bearer {token}'
    response = client.request('oci', url, headers=headers, allow=(200, 401))
    if response.status != 401:
        return response
    challenge = response.header('www-authenticate') or ''
    params = dict(re.findall(r'(\w+)="([^"]*)"', challenge))
    if not challenge.lower().startswith('bearer') or 'realm' not in params:
        raise SourceError(status_reason(response))
    query = urlencode({key: params[key] for key in ('service', 'scope') if key in params})
    data = client.request('oci', params['realm'] + ('?' + query if query else '')).json()
    token = data.get('token') or data.get('access_token')
    if not token:
        raise SourceError(f'no anonymous token from {urlsplit(params["realm"]).hostname}')
    client.registry_tokens[registry] = token
    return client.request('oci', url, headers={'Accept': accept, 'Authorization': f'Bearer {token}'})


def from_oci(client, target, source):
    registry, repository, follow = source['registry'], source['repository'], followed(target, source)
    base = f'https://{registry}/v2/{repository}'
    response = oci_get(client, registry, f'{base}/manifests/{follow}', OCI_INDEX)
    digest = response.header('docker-content-digest') or 'sha256:' + hashlib.sha256(response.body).hexdigest()
    manifest = response.json()
    children = {}
    for item in manifest.get('manifests') or []:
        platform = item.get('platform') or {}
        if platform.get('architecture') in ('amd64', 'arm64') and platform.get('os', 'linux') == 'linux':
            children[platform['architecture']] = (item['digest'], None)
    found = Found()
    release = moved_image(found, target, follow, digest, children, registry)
    if release is not None:
        configs = []
        if children:
            for arch, (child, _) in sorted(children.items()):
                child_manifest = oci_get(client, registry, f'{base}/manifests/{child}', OCI_MANIFEST).json()
                configs.append((arch, child_manifest['config']['digest']))
        else:
            configs.append(('image', manifest['config']['digest']))
        for arch, config in configs:
            blob = oci_get(client, registry, f'{base}/blobs/{config}', 'application/json').json()
            add_time(release, blob.get('created'), f'{registry} {arch} config created')
    return found


def head_modified(client, kind, url):
    return client.request(kind, url, method='HEAD').header('last-modified')


def from_nodejs_dist(client, target, source):
    found = Found()
    for item in client.request('nodejs-dist', 'https://nodejs.org/dist/index.json').json():
        version = item['version'].lstrip('v')
        if not in_line(source, version):
            continue
        found.newest = newer(target, found.newest, version)
        if not target.after(version):
            continue
        release = found.add(version)
        add_time(release, item.get('date'), 'nodejs.org index')
        if item.get('lts'):
            release['labels'].append(f'LTS {item["lts"]}')
        add_time(release, head_modified(client, 'nodejs-dist',
                                        f'https://nodejs.org/dist/v{version}/node-v{version}-linux-x64.tar.xz'),
                 'nodejs.org Last-Modified')
    return found


def from_go_dl(client, target, source):
    found = Found()
    for item in client.request('go-dl', 'https://go.dev/dl/?mode=json&include=all').json():
        version = item['version'].removeprefix('go')
        if not in_line(source, version):
            continue
        found.newest = newer(target, found.newest, version)
        if not target.after(version):
            continue
        release = found.add(version)
        release['prerelease'] = not item.get('stable', False)
        archive = next((file['filename'] for file in item.get('files') or []
                        if (file.get('os'), file.get('arch'), file.get('kind')) == ('linux', 'amd64', 'archive')), None)
        if archive:
            add_time(release, head_modified(client, 'go-dl', f'https://dl.google.com/go/{archive}'),
                     'go.dev download Last-Modified')
    return found


def from_rust_channel(client, target, source):
    response = client.request('rust-channel', 'https://static.rust-lang.org/dist/channel-rust-stable.toml')
    text = response.text()
    match = re.search(r'^\[pkg\.rust\]\s*\nversion = "(\d+\.\d+\.\d+) \(', text, re.M)
    day = re.search(r'^date = "(\d{4}-\d\d-\d\d)"', text, re.M)
    if match is None:
        raise SourceError('unparsable answer from static.rust-lang.org')
    found = Found()
    found.newest = match.group(1)
    if target.after(match.group(1)):
        release = found.add(match.group(1))
        add_time(release, day.group(1) if day else None, 'channel date')
        add_time(release, response.header('last-modified'), 'static.rust-lang.org Last-Modified')
    return found


def from_adoptium(client, target, source):
    url = (f'https://api.adoptium.net/v3/assets/feature_releases/{source["feature"]}/ga?architecture=x64'
           '&image_type=jdk&os=linux&page_size=20&sort_order=DESC&vendor=eclipse')
    found = Found()
    for item in client.request('adoptium', url).json():
        version = re.sub(r'^jdk-?', '', item['release_name'])
        found.newest = newer(target, found.newest, version)
        if in_line(source, version) and target.after(version):
            add_time(found.add(version), item.get('timestamp'), 'Adoptium')
    return found


def from_powershell_gallery(client, target, source):
    url = f"https://www.powershellgallery.com/api/v2/FindPackagesById()?id='{quote(source['package'])}'"
    found = Found()
    for _ in range(GALLERY_PAGES):
        text = client.request('powershell-gallery', url).text()
        for entry in re.findall(r'<entry>(.*?)</entry>', text, re.S):
            fields = dict(re.findall(r'<d:(Version|Published|IsPrerelease)(?:\s[^>]*)?>([^<]*)</d:\1>', entry))
            version = fields.get('Version')
            if not version or not in_line(source, version):
                continue
            found.newest = newer(target, found.newest, version)
            if not target.after(version):
                continue
            release = found.add(version)
            published = fields.get('Published', '')
            if published.startswith('1900-'):
                release['withdrawn'] = 'unlisted on the PowerShell Gallery'
            else:
                add_time(release, published, 'PowerShell Gallery')
            release['prerelease'] = fields.get('IsPrerelease') == 'true'
        following = re.search(r'<link rel="next" href="([^"]+)"', text)
        if following is None:
            break
        url = following.group(1).replace('&amp;', '&')
    return found


def from_vendor_manifest(client, target, source):
    doc = client.request('vendor-manifest', source['url']).json()
    version = str(doc[source.get('field', 'version')])
    found = Found()
    found.manifest = version
    if in_line(source, version) and target.after(version):
        release = found.add(version)
        artifact = doc.get(source.get('url_field', 'url'))
        if artifact:
            add_time(release, head_modified(client, 'vendor-manifest', artifact), 'artifact Last-Modified')
    return found


def from_http_download(client, target, source):
    pin = target.pins.get('version')
    if pin is None:
        raise SourceError('no version pin was read')
    pinned = client.request('http-download', source['pinned_url'].replace('{pin}', pin), method='HEAD')
    latest = client.request('http-download', source['latest_url'], method='HEAD')
    if pinned.header('etag') and latest.header('etag'):
        same = pinned.header('etag') == latest.header('etag')
    else:
        same = all(pinned.header(name) == latest.header(name) for name in ('content-length', 'last-modified'))
    found = Found()
    if not same:
        release = found.add('newer build', 'build')
        add_time(release, latest.header('last-modified'), 'download Last-Modified')
        release['labels'].append(f'{source["latest_url"]}: {latest.header("content-length")} bytes')
        found.signals.append(f'the latest download differs from the pinned {pin}: '
                             'read the vendor notes for its version')
    return found


def from_al2023_mirror(client, target, source):
    arch = source.get('arch', 'x86_64')
    response = client.request('al2023-mirror',
                              f'https://cdn.amazonlinux.com/al2023/core/mirrors/latest/{arch}/mirror.list')
    base = next((line.strip() for line in response.text().splitlines() if line.strip()), '')
    match = re.search(r'/guids/([0-9a-f]{64})/', base)
    if match is None:
        raise SourceError('unparsable answer from cdn.amazonlinux.com')
    found = Found()
    if match.group(1) != target.pins.get('guid'):
        release = found.add(match.group(1), 'guid')
        add_time(release, response.header('last-modified'), 'mirror.list Last-Modified')
        add_time(release, head_modified(client, 'al2023-mirror', base.rstrip('/') + '/repodata/repomd.xml'),
                 'repomd.xml Last-Modified')
    return found


def from_ubuntu_snapshot(client, target, source, now):
    pin = target.pins.get('snapshot') or ''
    start = parse_time(re.sub(r'^(\d{4})(\d\d)(\d\d)T(\d\d)(\d\d)(\d\d)Z$', r'\1-\2-\3T\4:\5:\6Z', pin))
    if start is None:
        raise SourceError(f'the pin {pin} is not a snapshot id')
    found = Found()
    first = start.date() + timedelta(days=1)
    days = []
    day = first
    while datetime(day.year, day.month, day.day, tzinfo=timezone.utc) <= now:
        days.append(day)
        day += timedelta(days=1)
    baseline = pin
    if len(days) > SNAPSHOT_DAYS:
        found.signals.append(f'the pin {pin} is older than {SNAPSHOT_DAYS} days: '
                             f'only the last {SNAPSHOT_DAYS} daily snapshots were compared')
        days = days[-SNAPSHOT_DAYS:]
        baseline = f'{days[0] - timedelta(days=1):%Y%m%d}T000000Z'

    def state(snapshot):
        return tuple(head_modified(client, 'ubuntu-snapshot',
                                   f'https://snapshot.ubuntu.com/ubuntu/{snapshot}/dists/{suite}/InRelease')
                     for suite in source['suites'])

    previous = state(baseline)
    for day in days:
        snapshot = f'{day:%Y%m%d}T000000Z'
        current = state(snapshot)
        if current != previous:
            release = found.add(snapshot, 'snapshot')
            add_time(release, datetime(day.year, day.month, day.day, tzinfo=timezone.utc), 'snapshot id')
        previous = current
    return found


ADAPTERS = {
    'npm': from_npm, 'pypi': from_pypi, 'github-releases': from_github_releases, 'docker-hub': from_docker_hub,
    'quay': from_quay, 'oci': from_oci, 'nodejs-dist': from_nodejs_dist, 'go-dl': from_go_dl,
    'rust-channel': from_rust_channel, 'adoptium': from_adoptium, 'powershell-gallery': from_powershell_gallery,
    'vendor-manifest': from_vendor_manifest, 'http-download': from_http_download,
    'al2023-mirror': from_al2023_mirror, 'ubuntu-snapshot': from_ubuntu_snapshot,
}
PARSE_ERRORS = (KeyError, TypeError, ValueError, AttributeError, IndexError, re.error)


def tag_commit(client, repo, tag):
    data = client.request('github-tag', f'https://api.github.com/repos/{repo}/git/ref/tags/{quote(tag)}').json()
    target = data['object']
    for _ in range(3):
        if target['type'] != 'tag':
            break
        target = client.request('github-tag', target['url']).json()['object']
    return target['sha']


def runs_using(client, repo, commit):
    for name in ('action.yml', 'action.yaml'):
        response = client.request('github-tag', f'https://raw.githubusercontent.com/{repo}/{commit}/{name}',
                                  allow=(200, 404))
        if response.status == 200:
            match = re.search(r'^\s+using:\s*[\'"]?([\w.-]+)', response.text(), re.M)
            return match.group(1) if match else 'not stated'
    raise SourceError(f'no action.yml in {repo} at {commit[:12]}')


def check_action(client, target, source):
    repo, prefix = source['repo'], source.get('tag_prefix', 'v')
    pin, pin_commit = target.version_pin, target.pins.get('commit')
    commit = tag_commit(client, repo, prefix + pin)
    if pin_commit and commit != pin_commit:
        text = f'tag {prefix}{pin} of {repo} now points at {commit[:12]}, while the pin holds {pin_commit[:12]}'
        target.signals.append(text)
        target.emergencies.append(text)
    if target.candidate is not None:
        candidate = target.candidate
        candidate['commit'] = tag_commit(client, repo, prefix + candidate['id'])
        using = runs_using(client, repo, candidate['commit'])
        pinned = runs_using(client, repo, pin_commit or commit)
        target.signals.append(f'{candidate["id"]} runs.using {using} (the pin: {pinned})')


def order_key(target, release):
    key = target.key(release['id']) if release['kind'] == 'version' else None
    moment = counted(release) or datetime.max.replace(tzinfo=timezone.utc)
    return (1, key, moment) if key is not None else (0, (), moment)


def evaluate(target, releases, now):
    boundary = now - WINDOW
    ordered = sorted(releases.values(), key=lambda release: order_key(target, release))
    designated = target.designated
    for release in ordered:
        moment = counted(release)
        release['status'], release['condition'], release['pending_until'] = 'eligible', None, None
        version = release['kind'] == 'version'
        outside = next((pair for pair in target.ranges if npm_satisfies(release['id'], pair[0]) is False), None)
        if release['prerelease'] or (version and is_prerelease(release['id'], target.scheme, target.final_suffix)):
            release['status'], release['condition'] = 'excluded', 'not general availability'
        elif version and outside:
            release['status'] = 'excluded'
            release['condition'] = f'outside the release line (`{outside[0]}` required by `{outside[1]}`)'
        elif (designated and version and target.key(release['id']) is not None
              and target.key(designated[1]) is not None and target.key(release['id']) > target.key(designated[1])):
            release['status'] = 'excluded'
            release['condition'] = f'outside the stability channel (`{designated[0]}` designates {designated[1]})'
        elif release['withdrawn']:
            release['status'], release['condition'] = 'excluded', f'withdrawn ({release["withdrawn"]})'
        elif moment is None:
            release['status'], release['condition'] = 'excluded', 'no publication time found'
        elif moment > boundary:
            exempt = (version and target.wait_exempt_below is not None
                      and target.key(release['id']) is not None
                      and target.key(release['id']) < version_key(target.wait_exempt_below, 'semver'))
            if exempt:
                release['signals'].append(
                    f'under 36 hours: the 36-hour condition does not apply below {target.wait_exempt_below}')
            else:
                release['status'], release['condition'] = 'pending', 'under 36 hours'
                release['pending_until'] = moment + WINDOW
    eligible = [release for release in ordered if release['status'] == 'eligible']
    target.candidate = eligible[-1] if eligible else None
    for release in eligible[:-1]:
        release['status'] = 'superseded'
    if target.candidate is not None:
        target.candidate['status'] = 'candidate'
        later = ordered[ordered.index(target.candidate) + 1:]
        for release in later:
            release['signals'].append(f'after the candidate {target.candidate["id"]}: read as a possible hotfix')
        if later:
            target.signals.append(f'after the candidate {short(target.candidate["id"])}: '
                                  f'{", ".join(short(release["id"]) for release in later)} (possible hotfixes to read)')
    target.releases = ordered
    # A pre-release is no hotfix of a candidate: only general-availability releases form a burst.
    target.signals.extend(bursts([release for release in ordered
                                  if release['condition'] != 'not general availability']))


def bursts(releases):
    timed = sorted((counted(release), release['id']) for release in releases if counted(release))
    clusters = []
    for start, (moment, _) in enumerate(timed):
        members = [index for index in range(start, len(timed)) if timed[index][0] - moment <= WINDOW]
        if len(members) >= BURST:
            if clusters and members[0] <= clusters[-1][-1]:
                clusters[-1] = sorted(set(clusters[-1]) | set(members))
            else:
                clusters.append(members)
    return [f'burst: {len(cluster)} releases from {fmt(timed[cluster[0]][0])} to {fmt(timed[cluster[-1]][0])} '
            f'({short(timed[cluster[0]][1])} to {short(timed[cluster[-1]][1])}), at least {BURST} within 36 hours'
            for cluster in clusters]


def query_target(client, target, now):
    merged = {}
    manifests, newest = [], None
    try:
        for source in target.sources:
            kind = source['kind']
            if kind in ('github-tag', 'osv'):
                continue
            try:
                if kind == 'ubuntu-snapshot':
                    found = from_ubuntu_snapshot(client, target, source, now)
                else:
                    found = ADAPTERS[kind](client, target, source)
            except PARSE_ERRORS as exc:
                raise SourceError(f'unparsable answer for {kind} ({type(exc).__name__})') from exc
            for release_id, release in found.releases.items():
                if release_id not in merged:
                    merged[release_id] = release
                    continue
                into = merged[release_id]
                into['times'] += [item for item in release['times'] if item not in into['times']]
                into['prerelease'] = into['prerelease'] or release['prerelease']
                into['withdrawn'] = into['withdrawn'] or release['withdrawn']
                into['notes'] += [note for note in release['notes'] if note not in into['notes']]
                into['labels'] += release['labels']
                into['digests'].update(release['digests'])
            target.designated = target.designated or found.designated
            target.signals += found.signals
            if found.pin_withdrawn:
                target.signals.append(f'current pin withdrawn: {found.pin_withdrawn}')
                target.emergencies.append(f'current pin withdrawn: {found.pin_withdrawn}')
            if found.manifest is not None:
                manifests.append(found.manifest)
            if kind == 'github-releases' and found.newest is not None:
                newest = newer(target, newest, found.newest)
        evaluate(target, merged, now)
        for manifest in manifests:
            if newest is not None and (target.key(manifest) or ()) < (target.key(newest) or ()):
                target.signals.append(f'the update manifest names {manifest}, older than the newest GitHub '
                                      f'release {newest}: possible rollback or lag to review')
        for source in target.sources:
            if source['kind'] == 'github-tag':
                try:
                    check_action(client, target, source)
                except PARSE_ERRORS as exc:
                    raise SourceError(f'unparsable answer for github-tag ({type(exc).__name__})') from exc
    except SourceError as exc:
        target.fail(str(exc))


def osv_queries(target):
    if not any(source['kind'] == 'osv' for source in target.sources):
        return []
    queries = []
    for source in target.sources:
        package = source.get('package') or target.package
        ecosystem = {'npm': 'npm', 'pypi': 'PyPI', 'go-dl': 'Go'}.get(source['kind'])
        if source['kind'] == 'go-dl':
            package = 'stdlib'
        if ecosystem and package and target.pins.get('version'):
            queries.append((ecosystem, package, target.pins['version']))
    return queries


def query_osv(client, targets):
    queries = [(target, query) for target in targets if target.status == 'answered' for query in osv_queries(target)]
    if not queries:
        return
    body = json.dumps({'queries': [{'package': {'ecosystem': ecosystem, 'name': name}, 'version': version}
                                   for _, (ecosystem, name, version) in queries]}, sort_keys=True).encode()
    try:
        data = client.request('osv', 'https://api.osv.dev/v1/querybatch', method='POST', body=body,
                              headers={'Content-Type': 'application/json'}).json()
        results = data['results']
        if not isinstance(results, list) or len(results) != len(queries):
            raise SourceError('unparsable answer from api.osv.dev')
        found = [[vuln['id'] for vuln in result.get('vulns') or []] for result in results]
    except PARSE_ERRORS:
        found = None
        reason = 'unparsable answer from api.osv.dev'
    except SourceError as exc:
        found, reason = None, str(exc)
    for index, (target, (ecosystem, name, version)) in enumerate(queries):
        if found is None:
            target.fail(reason)
        elif found[index]:
            more = ' (and more)' if results[index].get('next_page_token') else ''
            text = f'OSV lists {", ".join(found[index])}{more} for {name} {version} ({ecosystem})'
            target.signals.append(text)
            target.emergencies.append(text)


def build_targets(row):
    entry = row['input']
    if 'lock' not in row['pins']:
        return Target(entry, row['pins'], entry['sources']), []
    parser = next(loc['parser'] for loc in entry['locations'] if loc['form'] == 'lock')
    kind = LOCK_PARSERS[parser]
    sources = [source for source in entry['sources'] if source['kind'] in (kind, 'osv')]
    parent = Target(entry, row['pins'], entry['sources'])
    packages, seen = [], set()
    names = [item['name'] for item in row['pins']['lock'].values()]
    for item in row['pins']['lock'].values():
        if (item['name'], item['version']) in seen:
            continue
        seen.add((item['name'], item['version']))
        label = item['name'] if names.count(item['name']) == 1 else f'{item["name"]}@{item["version"]}'
        ranges = sorted({tuple(pair) for other in row['pins']['lock'].values()
                         if (other['name'], other['version']) == (item['name'], item['version'])
                         for pair in other.get('ranges', [])})
        packages.append(Target(entry, {'version': item['version']}, sources, package=item['name'], label=label,
                               ranges=ranges))
    return parent, packages


def decision(target):
    if target.status != 'answered':
        return f'unavailable: {target.reason}'
    if not target.releases:
        return 'keep: nothing newer'
    if target.candidate is not None:
        return f'review: candidate {target.candidate["id"]}'
    return 'keep: no candidate yet'


def release_json(release):
    times = sorted(release['times'], key=lambda item: item[0], reverse=True)
    data = {
        'id': release['id'], 'kind': release['kind'], 'time': fmt(counted(release)),
        'times': [{'time': fmt(moment), 'source': source} for moment, source in times],
        'status': release['status'], 'condition': release['condition'],
        'pending_until': fmt(release['pending_until']), 'signals': release['signals'],
        'notes': release['notes'], 'digests': release['digests'], 'labels': release['labels'],
    }
    if 'commit' in release:
        data['commit'] = release['commit']
    return data


def target_json(target):
    return {
        'id': target.label, 'status': target.status, 'reason': target.reason, 'pins': target.pins,
        'decision': decision(target),
        'candidate': target.candidate['id'] if target.candidate else None,
        'designated': ({'channel': target.designated[0], 'version': target.designated[1]}
                       if target.designated else None),
        'releases': [release_json(release) for release in target.releases],
        'pending': [{'id': release['id'], 'at': fmt(release['pending_until'])}
                    for release in target.releases if release['status'] == 'pending'],
        'signals': target.signals,
    }


def input_json(row, parent, packages):
    entry = row['input']
    data = target_json(parent)
    pins = {form: pin for form, pin in row['pins'].items() if form != 'lock'}
    data.update(id=entry['id'], name=entry['name'], group=entry['group'], table=entry['table'],
                line=entry['line'], notes=entry['notes'], support=entry['support'], pins=pins,
                copies=row['copies'])
    if 'lock' in row['pins']:
        failed = [package for package in packages if package.status != 'answered']
        data['packages'] = [target_json(package) for package in packages]
        data['status'] = 'unavailable' if failed else 'answered'
        data['reason'] = f'{len(failed)} of {len(packages)} packages unavailable' if failed else None
        data['decision'] = (f'unavailable: {data["reason"]}' if failed
                            else 'see the package rows')
    return data


def support_report(entries, now):
    ending, undated = [], []
    for entry in entries:
        support = entry['support']
        if support['end'] is None:
            undated.append({'input': entry['id'], 'name': entry['name'], 'reason': support['reason']})
            continue
        end = date.fromisoformat(support['end'])
        if end <= (now + HORIZON).date():
            ending.append({'input': entry['id'], 'name': entry['name'], 'end': support['end'],
                           'page': support['page'], 'read': support['read'], 'past': end < now.date()})
    return {'ending': ending, 'undated': undated}


def hull_commit(inventory):
    try:
        commit = subprocess.run(['git', '-C', os.fspath(ROOT), 'rev-parse', '--short=12', 'HEAD'],
                                capture_output=True, text=True, check=True).stdout.strip()
        if inventory.resolve() == (ROOT / INVENTORY).resolve() and subprocess.run(
                ['git', '-C', os.fspath(ROOT), 'status', '--porcelain', '--', INVENTORY],
                capture_output=True, text=True, check=True).stdout.strip():
            commit += ' (inventory not committed)'
        return commit
    except (OSError, subprocess.CalledProcessError):
        return 'unknown'


def scope_text(args):
    parts = [f'{option} {value}' for option, values in (('--group', args.group), ('--repo', args.repo),
                                                         ('--input', args.input)) for value in values]
    return ' '.join(parts) or 'every input'


def run_check(args, transport, environ):
    data, inventory_sha256 = load_inventory(args.inventory)
    rows, gaps = scan_inventory(data, args.workspace, args)
    client = Client(transport or UrllibTransport(), data['sources'], environ)
    now = args.now.astimezone(timezone.utc)
    checked = []
    for row in rows:
        parent, packages = build_targets(row)
        if not row['pins']:
            parent.fail('no pin was read: see the stale locations')
        elif packages:
            for package in packages:
                query_target(client, package, now)
        else:
            query_target(client, parent, now)
        checked.append((row, parent, packages))
    query_osv(client, [target for _, parent, packages in checked for target in (packages or [parent])])
    inputs = [input_json(row, parent, packages) for row, parent, packages in checked]
    emergencies = [{'input': row['input']['id'], 'name': row['input']['name'],
                    'text': (f'{target.label}: {text}' if target.package else text)}
                   for row, parent, packages in checked for target in (packages or [parent])
                   for text in target.emergencies]
    follow_up = []
    for row, parent, packages in checked:
        entry = row['input']
        for target in packages or [parent]:
            label = f'{entry["name"]} (`{entry["id"]}`)' + (f' `{target.label}`' if target.package else '')
            if target.status != 'answered':
                follow_up.append(f'Recheck {label} with `--input {entry["id"]}`, or check it by hand: {target.reason}.')
            for release in target.releases:
                if release['status'] == 'pending':
                    follow_up.append(f'At or after {fmt(release["pending_until"])}: recheck {label} '
                                     f'{short(release["id"])}.')
    report = {
        'check_time': fmt(now), 'boundary': fmt(now - WINDOW), 'scope': scope_text(args),
        'inventory': os.fspath(args.inventory), 'inventory_sha256': inventory_sha256,
        'commit': hull_commit(args.inventory),
        'sources': [SOURCE_NAMES[kind] for kind in sorted(client.queried)],
        'inputs': inputs, 'gaps': gaps, 'support': support_report([row['input'] for row in rows], now),
        'emergencies': emergencies, 'follow_up': follow_up,
    }
    unavailable = any(item['status'] != 'answered' for item in inputs)
    return report, 1 if gaps or unavailable else 0, data


# The draft

def cell(text):
    return str(text).replace('|', '\\|').replace('\n', ' ')


def release_text(release):
    text = short(release['id'])
    details = [f'{item["time"]}, {item["source"]}' for item in release['times']] or ['no time found']
    if release['digests'] and release['kind'] == 'digest':
        details.append(', '.join(f'{arch} {short(value)}' for arch, value in sorted(release['digests'].items())))
    return f'{text} ({"; ".join(details)})'


def collapse(releases):
    parts, run = [], []

    def flush():
        sources = {release['times'][0]['source'] for release in run if len(release['times']) == 1}
        if len(run) >= 2 and len(sources) == 1 and all(len(release['times']) == 1 for release in run):
            parts.append(f'{short(run[0]["id"])} to {short(run[-1]["id"])} '
                         f'({run[0]["time"]} to {run[-1]["time"]}, {sources.pop()})')
        else:
            parts.extend(release_text(release) for release in run)

    for release in releases:
        if run and release['status'] != run[-1]['status']:
            flush()
            run = []
        run.append(release)
    if run:
        flush()
    return ', '.join(parts) or 'none'


def excluded_text(releases):
    parts, run = [], []

    def flush():
        ids = short(run[0]['id']) if len(run) == 1 else f'{short(run[0]["id"])} to {short(run[-1]["id"])}'
        parts.append(f'{ids}: {run[0]["condition"]}')

    for release in releases:
        if release['condition'] is None:
            if run:
                flush()
                run = []
            continue
        if run and release['condition'] != run[-1]['condition']:
            flush()
            run = []
        run.append(release)
    if run:
        flush()
    return '; '.join(parts) or 'none'


def pins_text(pins):
    if len(pins) == 1:
        return f'`{short(next(iter(pins.values())))}`'
    return ', '.join(f'{form} `{short(pin)}`' for form, pin in pins.items()) or 'not read'


def row_text(label, pins, data):
    if data['status'] != 'answered':
        releases = excluded = 'not known'
    else:
        releases, excluded = collapse(data['releases']), excluded_text(data['releases'])
    pending = ', '.join(f'{short(item["id"])} at {item["at"]}' for item in data['pending']) or 'none'
    return '| ' + ' | '.join(cell(part) for part in (label, pins, releases, excluded, data['decision'], pending)) + ' |'


def owner_repo(entry):
    return next((loc['repo'] for loc in entry['locations'] if loc.get('owner', False)), entry['locations'][0]['repo'])


def print_draft(report, entries):
    by_id = {entry['id']: entry for entry in entries}
    print(f'## Update check draft ({report["check_time"]})\n')
    print('Draft of `tools/update-check.py check`. It applies the mechanical conditions of the update admission '
          'policy and decides nothing: the agent completes the "Excluded" and "Decision" columns after the '
          'review, and the record keeps the agent\'s decisions.\n')
    print(f'- **Check time:** {report["check_time"]}. A release counts as 36 hours old when it was published '
          f'by {report["boundary"]}. Times are UTC.')
    print(f'- **Scope:** {report["scope"]}.')
    print(f'- **Inventory:** `{INVENTORY}`, SHA-256 `{report["inventory_sha256"]}`, at `hull-core` commit '
          f'`{report["commit"]}`.')
    print(f'- **Sources queried:** {", ".join(report["sources"]) or "none"}.')
    print('- Digests are shortened to 12 hexadecimal digits, except the candidates\'.')
    tables = []
    for data in report['inputs']:
        if data['table'] not in tables:
            tables.append(data['table'])
    for table in tables:
        print(f'\n### {table}\n')
        print(TABLE_HEADER)
        print('| --- | --- | --- | --- | --- | --- |')
        for data in report['inputs']:
            if data['table'] != table:
                continue
            entry = by_id[data['id']]
            owner = f'`{owner_repo(entry)}`'
            label = entry['name'] if owner in entry['name'] else f'{entry["name"]} ({owner})'
            if 'packages' not in data:
                print(row_text(label, pins_text(data['pins']), data))
                continue
            quiet = 0
            for package in data['packages']:
                if package['status'] == 'answered' and not package['releases'] and not any(
                        item['input'] == data['id'] and item['text'].startswith(package['id'] + ':')
                        for item in report['emergencies']):
                    quiet += 1
                    continue
                print(row_text(f'`{package["id"]}` ({label})', f'`{package["pins"]["version"]}`', package))
            if quiet:
                print(row_text(f'{quiet} other packages ({label})', 'locked versions',
                               {'status': 'answered', 'releases': [], 'pending': [],
                                'decision': 'keep: nothing newer'}))
    print('\n### Inventory gaps\n')
    print('\n'.join(f'- `{gap}`' for gap in report['gaps']) or 'None.')
    print('\n### Copies that differ\n')
    copies = [f'- {data["name"]}: `{copy["repo"]}/{copy["path"]}` ({copy["form"]}) holds `{short(copy["pin"])}`, '
              f'the owner `{short(copy["owner_pin"])}`' for data in report['inputs'] for copy in data['copies']]
    print('\n'.join(copies) or 'None.')
    print('\n### Support windows past or within 180 days\n')
    ending = [f'- **{item["name"]}** (`{item["input"]}`): ' + ('ended' if item['past'] else 'ends') +
              f' on {item["end"]} ({item["page"]}, read on {item["read"]}).' for item in report['support']['ending']]
    print('\n'.join(ending) or 'None with a dated end.')
    if report['support']['undated']:
        print('\nInputs whose line has no dated end:\n')
        print('\n'.join(f'- **{item["name"]}** (`{item["input"]}`): {item["reason"]}'
                        for item in report['support']['undated']))
    print('\n### Emergencies to review\n')
    print('\n'.join(f'- **{item["name"]}** (`{item["input"]}`): {item["text"]}' for item in report['emergencies'])
          or 'None found by the tool. Distribution security feeds are read by the agent.')
    print('\n### Notes to read\n')
    notes = []
    for data in report['inputs']:
        targets = data.get('packages') or [data]
        for target in targets:
            if not target['releases'] and not target['signals']:
                continue
            label = data['name'] + (f' `{target["id"]}`' if 'packages' in data else '')
            urls = list(data['notes'])
            if target['candidate'] is not None:
                for release in target['releases'][[r['id'] for r in target['releases']].index(target['candidate']):]:
                    urls += [url for url in release['notes'] if url not in urls]
            span = ''
            if target['releases']:
                first = short(target['pins'].get('version') or next(iter(target['pins'].values()), ''))
                span = f'from {first} to {short(target["releases"][-1]["id"])}: '
            notes.append(f'- **{label}** (`{data["id"]}`): {span}{", ".join(urls)}')
            notes.extend(f'  - {signal}' for signal in target['signals'])
    print('\n'.join(notes) or 'None.')
    print('\n### Follow-up\n')
    print('\n'.join(f'- {item}' for item in report['follow_up']) or 'None.')


def add_scope(parser):
    parser.add_argument('--workspace', type=Path, default=ROOT.parent)
    parser.add_argument('--inventory', type=Path, default=ROOT / INVENTORY)
    parser.add_argument('--group', action='append', choices=GROUPS, default=[])
    parser.add_argument('--repo', action='append', default=[])
    parser.add_argument('--input', action='append', default=[])


def main(argv=None, transport=None, environ=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest='command', required=True)
    add_scope(commands.add_parser('inventory', help='read current pins and scan for coverage gaps'))
    check = commands.add_parser('check', help='query the sources and print a draft of the record')
    add_scope(check)
    check.add_argument('--now', type=check_time, default=datetime.now(timezone.utc).replace(second=0, microsecond=0))
    check.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    try:
        if args.command == 'inventory':
            data, _ = load_inventory(args.inventory)
            rows, gaps = scan_inventory(data, args.workspace, args)
        else:
            report, status, data = run_check(args, transport, os.environ if environ is None else environ)
    except InventoryError as exc:
        print(f'update-check: {exc}', file=sys.stderr)
        return 2
    if args.command == 'inventory':
        print_inventory(rows, gaps)
        return int(bool(gaps))
    if args.json:
        print(json.dumps(report, indent=1))
    else:
        print_draft(report, data['inputs'])
    return status


if __name__ == '__main__':
    sys.exit(main())
