#!/usr/bin/env python3
"""Propagate a new reference tag of the shared components to a wrapper checkout.

Usage: python3 -I tools/propagate.py <target> <old-tag> <new-tag> [--apply | --checklist]

Reference-only: this tool lives in hull-core and is never copied.
It reads the tags from this checkout, verifies that the target is a clean,
unforked adopter of <old-tag>, and prints (dry run) or applies the changes:
shared files, the tests/test_reference_copy.py manifest and the tag/commit
references in current-state documents. In docs/network-contract.md these are
the reference line and the contract adoption cells of the target's and the
reference's parity rows; the rest of the table is history. It never runs
suites, commits, merges, tags or pushes. See docs/propagation.md.

The plan also names the commands that validate the adoption, by changed
component, the target's own lines to review, and the reference's OpenSpec
changes of the range. --checklist prints those commands, one tab-separated
line each, for a target that has already adopted <new-tag>; tools/adoption-run.sh
runs them.
"""
import argparse
import ast
import collections
import datetime
import fnmatch
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import types

TOOL_ROOT = Path(__file__).resolve().parents[1]
REFERENCE = TOOL_ROOT
sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_docs  # noqa: E402
MANIFEST_FILE = 'tests/test_reference_copy.py'
ALIGNMENT_FILE = 'tests/test_alignment.py'
SPEC_MODULE_FILE = 'tests/spec_alignment.py'
CLASSES_FILE = 'tools/spec-classes.json'
REQUIREMENTS_FILE = 'openspec/reference-requirements.json'
EXCEPTIONS_FILE = 'openspec/reference-exceptions.json'
SPECS_DIRECTORY = 'openspec/specs'
# Current-state documents; history (docs/validation.md, CHANGELOG.md, todo.md,
# openspec/) is never rewritten.
DOCUMENTS = ('README.md', 'AGENTS.md', 'CONTRIBUTING.md', 'docs/setup.md', 'docs/network-contract.md')
# In the network contract only the reference line and two parity cells are
# current state; the rest of the parity table records history.
CONTRACT = 'docs/network-contract.md'
PROFILE_FILE = 'agent/profile.json'
PARITY_HEADER = ['Wrapper', 'Contract adoption']
REFERENCE_ROW = ' (reference)'
SKIPPED_PARTS = ('__pycache__', 'bin')
TAG_LINE = re.compile(r"^REFERENCE_TAG = '([^']+)'$", re.M)
COMMIT_LINE = re.compile(r"^REFERENCE_COMMIT = '([0-9a-f]{40})'$", re.M)
ENTRY = re.compile(r"^    '([^']+)': '([0-9a-f]{64})',$")
# The reference checkout the manifest's sibling check compares against.
SIBLING_LINE = re.compile(r"^SIBLING = ROOT\.parent / '([^'/]+)'$", re.M)
COPY_LINE = re.compile(r'the [\w-]+ reference copy')
# The qualification gate digests the files of SHARED_CODE (docs/propagation.md).
QUALIFICATION_FILE = 'network/qualification_records.py'
RUNNER = 'tests/run-runtime.sh'
# Each wrapper owns its setup guide. Until an adoption copies the reference's manual tag
# removal and per-wrapper setup image ID note, migration_notes() flags old or missing
# guidance (docs/propagation.md, "First adoption after isolate-wrapper-setup-images").
SETUP_GUIDE = 'docs/setup.md'
UNSAFE_TAG_RULE = 'only for a tag that no setup.json names'
SHARED_IMAGES_NOTE = 'Wrappers share images.'
ISOLATED_IMAGES_NOTE = 'Each wrapper owns its setup image IDs.'
# The first release on kernel overlay needs the image store rebuilt once. Until an adoption
# copies the reference's rebuild steps, with the local-image step, into the wrapper's guide,
# and drops the FUSE device from the wrapper's own engine text, migration_notes() flags them.
NATIVE_OVERLAY_SECTION = ('First adoption after use-native-overlay-in-session-engine and '
                          'rebuild-local-images-after-machine-recreation')
STORE_REBUILD_START = "The first release whose session engine runs nested containers on the kernel's overlay file system"
STORE_REBUILD_END = 'needs the rebuild once more.'
STORE_REBUILD_SENTINELS = ('.has-mount-program', 'Build each of those images again')
FUSE_DOCUMENTS = ('docs/network-contract.md', 'SECURITY.md')
FUSE_WORDING = re.compile(r'/dev/fuse|\bFUSE\s+and\s+TUN\s+devices\b')
# The checklist's modes, selections, images and manual steps come from the map of
# source areas (tools/test-areas.json, read through tools/areas.py).
AREAS_LIBRARY = Path(__file__).resolve().parent / 'areas.py'
AREAS_MAP = None  # tests only: another map than tools/test-areas.json
# Host unit tests need private, executable temporary storage: the toolchain
# library refuses a world-writable ancestor such as /tmp.
PRIVATE_STORAGE = 'HULL_TEST_TMPDIR=<private directory> '
# Lines of the target that are history or planning, never checked for review.
REVIEW_EXCLUDED = ('docs/validation.md', 'CHANGELOG.md')
CHANGES = 'openspec/changes'

# One checklist line: kind is unit, mode, prepare, image or manual.
Entry = collections.namedtuple('Entry', 'kind name command')
# Every adoption checks the target for pre-rename names with the reference's tool, from the sibling checkout.
LEGACY_CHECK = Entry('check', 'legacy', 'python3 -I ../hull-core/tools/legacy-names.py .')


class PropagationError(Exception):
    pass


def git(repo, *args, data=False):
    result = subprocess.run(['git', '-C', str(repo), *args], capture_output=True)
    if result.returncode:
        raise PropagationError('git ' + ' '.join(args) + ' failed: ' + result.stderr.decode(errors='replace').strip())
    return result.stdout if data else result.stdout.decode()


def commit_of(tag):
    try:
        return git(REFERENCE, 'rev-parse', '--verify', '-q', tag + '^{commit}').strip()
    except PropagationError:
        raise PropagationError(f'tag {tag} does not exist in {REFERENCE}') from None


def tree(tag):
    """{path: (mode, blob)} for every file at the tag."""
    files = {}
    for line in git(REFERENCE, 'ls-tree', '-r', tag).splitlines():
        meta, path = line.split('\t', 1)
        mode, kind, blob = meta.split()
        if kind == 'blob':
            files[path] = (mode, blob)
    return files


def shared_set(tag, files):
    """Shared paths at the tag, as listed by its tests/test_alignment.py."""
    source = git(REFERENCE, 'show', f'{tag}:{ALIGNMENT_FILE}')
    values = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) \
                and node.targets[0].id in ('SHARED_DIRECTORIES', 'SHARED_TESTS'):
            values[node.targets[0].id] = ast.literal_eval(node.value)
    if set(values) != {'SHARED_DIRECTORIES', 'SHARED_TESTS'}:
        raise PropagationError(f'{tag}:{ALIGNMENT_FILE} does not declare SHARED_DIRECTORIES and SHARED_TESTS')
    directories = tuple(values['SHARED_DIRECTORIES'])
    shared = {path for path in files if path.split('/', 1)[0] in directories
              and not any(part in SKIPPED_PARTS for part in path.split('/'))}
    tests = {path for path in values['SHARED_TESTS'] if path in files}
    return directories, shared | tests, tests


def load_running_spec_module():
    path = TOOL_ROOT / SPEC_MODULE_FILE
    try:
        spec = importlib.util.spec_from_file_location('propagate_spec_alignment', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    except Exception as error:
        raise PropagationError(f'cannot load {SPEC_MODULE_FILE}: {error}') from None
    return module


def load_tag_module(repo, tag):
    """The tag's tests/spec_alignment.py loaded from the repository, or None when it has none."""
    try:
        source = git(repo, 'show', f'{tag}:{SPEC_MODULE_FILE}')
    except PropagationError:
        return None
    module = types.ModuleType('propagate_spec_alignment_at_' + re.sub(r'\W', '_', tag))
    module.__file__ = f'{tag}:{SPEC_MODULE_FILE}'
    try:
        exec(compile(source, module.__file__, 'exec'), module.__dict__)
    except Exception as error:
        raise PropagationError(f'cannot load {SPEC_MODULE_FILE} at {tag}: {error}') from None
    return module


def tag_spec_info(tag):
    """The tag's spec module and capability classes, or None when either is absent."""
    module = load_tag_module(REFERENCE, tag)
    try:
        classes_text = git(REFERENCE, 'show', f'{tag}:{CLASSES_FILE}')
    except PropagationError:
        classes_text = None
    if module is None or classes_text is None:
        return None
    try:
        classes = module.parse_classes(json.loads(classes_text))
    except Exception as error:
        raise PropagationError(f'cannot read {CLASSES_FILE} at {tag}: {error}') from None
    return module, classes


def specs_at(tag, files):
    specs = {}
    prefix, suffix = SPECS_DIRECTORY + '/', '/spec.md'
    for path in sorted(files):
        if path.startswith(prefix) and path.endswith(suffix):
            capability = path[len(prefix):-len(suffix)]
            if capability:
                specs[capability] = git(REFERENCE, 'show', f'{tag}:{path}')
    return specs


def reference_profile_at(tag):
    try:
        return json.loads(git(REFERENCE, 'show', f'{tag}:{PROFILE_FILE}'))
    except PropagationError as error:
        raise PropagationError(f'cannot read {PROFILE_FILE} at {tag}: {error}') from None
    except ValueError as error:
        raise PropagationError(f'cannot parse {PROFILE_FILE} at {tag}: {error}') from None


def digest_map(specs, profile, module):
    result = {}
    for capability, text in specs.items():
        blocks, _ = module.normalized_requirements(text, profile)
        result[capability] = {title: module.digest(block) for title, block in blocks.items()}
    return result


def running_classes():
    try:
        data = json.loads((TOOL_ROOT / CLASSES_FILE).read_text())
        return load_running_spec_module().parse_classes(data)
    except Exception as error:
        raise PropagationError(f'cannot read {CLASSES_FILE}: {error}') from None


def manifest_problems(expected, actual):
    problems = []
    for field in ('schema', 'normalization', 'tag', 'commit'):
        if expected.get(field) != actual.get(field):
            problems.append(f'{field} {actual.get(field)!r} differs from {expected.get(field)!r}')
    expected_family, actual_family = set(expected['family']), set(actual['family'])
    for capability in sorted(expected_family - actual_family):
        problems.append(f'family capability {capability} is missing')
    for capability in sorted(actual_family - expected_family):
        problems.append(f'family capability {capability} is unexpected')
    expected_product, actual_product = expected['product'], actual['product']
    for capability in sorted(expected_product):
        if capability not in actual_product:
            problems.append(f'{capability}: product capability is missing')
            continue
        expected_titles, actual_titles = expected_product[capability], actual_product[capability]
        for title in sorted(expected_titles):
            if title not in actual_titles:
                problems.append(f'{capability}: {title}: requirement is missing')
            elif actual_titles[title] != expected_titles[title]:
                problems.append(f'{capability}: {title}: digest differs')
        for title in sorted(set(actual_titles) - set(expected_titles)):
            problems.append(f'{capability}: {title}: requirement is unexpected')
    for capability in sorted(set(actual_product) - set(expected_product)):
        problems.append(f'{capability}: product capability is unexpected')
    return problems


def read_manifest(target):
    path = target / MANIFEST_FILE
    if not path.is_file():
        raise PropagationError(f'{MANIFEST_FILE} is missing in {target}')
    text = path.read_text()
    tags, commits = TAG_LINE.findall(text), COMMIT_LINE.findall(text)
    if len(tags) != 1 or len(commits) != 1:
        raise PropagationError(f'{MANIFEST_FILE}: expected one REFERENCE_TAG and one REFERENCE_COMMIT line')
    siblings = SIBLING_LINE.findall(text)
    if len(siblings) != 1:
        raise PropagationError(f"{MANIFEST_FILE}: expected one SIBLING = ROOT.parent / '<reference>' line")
    lines = text.splitlines(keepends=True)
    try:
        start = next(i for i, line in enumerate(lines) if line.rstrip('\n') == 'MANIFEST = {')
        end = next(i for i in range(start + 1, len(lines)) if lines[i].rstrip('\n') == '}')
    except StopIteration:
        raise PropagationError(f'{MANIFEST_FILE}: cannot find the MANIFEST = {{ ... }} block') from None
    entries = {}
    for line in lines[start + 1:end]:
        match = ENTRY.match(line.rstrip('\n'))
        if not match:
            raise PropagationError(f'{MANIFEST_FILE}: unreadable manifest line: {line.strip()}')
        if match[1] in entries:
            raise PropagationError(f'{MANIFEST_FILE}: duplicate manifest entry {match[1]}')
        entries[match[1]] = match[2]
    return text, lines, (start, end), tags[0], commits[0], entries, siblings[0]


def render_target_docs(target, new, new_files):
    """Render docs/templates/*.md.tmpl from <new> using <target>/agent/profile.json, or ({}, set())."""
    prefix = render_docs.TEMPLATE_DIR + '/'
    template_paths = sorted(path for path in new_files
                            if path.startswith(prefix) and '/' not in path[len(prefix):] and path.endswith('.md.tmpl'))
    help_prefix = render_docs.HELP_TEMPLATE_DIR + '/'
    help_paths = sorted(path for path in new_files if path.startswith(help_prefix) and path.endswith('.txt.tmpl'))
    if not template_paths and not help_paths:
        return {}, set()

    def read_templates(paths):
        templates = {}
        for path in paths:
            raw = git(REFERENCE, 'show', f'{new}:{path}', data=True)
            if b'\r' in raw:
                raise PropagationError(f'{new}:{path} contains a carriage return byte')
            templates[Path(path).name] = raw.decode('utf-8')
        return templates

    templates, help_templates = read_templates(template_paths), read_templates(help_paths)
    try:
        _, profile, notes = render_docs.load_target_inputs(target)
        rendered = {}
        if templates:
            rendered = render_docs.render_all(templates, profile, notes=notes, reference_tag=new, is_reference=False)
        if help_templates:
            # A wrapper that has not moved its agent_help text yet renders without an agent part;
            # migration_notes() names the step, and the help is rendered again after the move.
            agent_help = render_docs.load_agent_help(target) if (target / render_docs.HELP_TEXT_FILE).is_file() else ''
            rendered.update(render_docs.render_help(help_templates, profile, agent_help=agent_help))
    except render_docs.RenderError as error:
        raise PropagationError(f'rendering docs from {new}: {error}') from None
    changed = {}
    for rel, text in rendered.items():
        dest = target / rel
        if not dest.is_file() or dest.read_bytes() != text.encode('utf-8'):
            changed[rel] = text
    return changed, set(rendered)


def spec_adoption(target, old, new, old_commit, new_commit, old_files, new_files):
    """Check the old manifest, build the new manifest and list the wrapper's requirement work."""
    old_info = tag_spec_info(old)
    new_info = tag_spec_info(new)
    target_manifest_path = target / REQUIREMENTS_FILE
    if old_info is not None:
        old_module, old_classes = old_info
        try:
            old_manifest = old_module.build_manifest(specs_at(old, old_files), reference_profile_at(old),
                                                     old_classes, old, old_commit)
        except Exception as error:
            raise PropagationError(f'cannot build the requirement manifest at {old}: {error}') from None
        if not target_manifest_path.is_file():
            raise PropagationError(f'{target} has no {REQUIREMENTS_FILE}; {old} requires one')
        try:
            target_manifest = old_module.load_manifest(target_manifest_path)
        except Exception as error:
            raise PropagationError(f'{target}/{REQUIREMENTS_FILE}: {error}') from None
        problems = manifest_problems(old_manifest, target_manifest)
        if problems:
            raise PropagationError(f'{target}/{REQUIREMENTS_FILE} differs from {old}: '
                                   + '; '.join(problems))
    if new_info is None:
        return [], None
    new_module, new_classes = new_info
    new_specs = specs_at(new, new_files)
    new_profile = reference_profile_at(new)
    try:
        new_manifest = new_module.build_manifest(new_specs, new_profile, new_classes, new, new_commit)
        new_manifest_text = new_module.manifest_text(new_manifest)
    except Exception as error:
        raise PropagationError(f'cannot build the requirement manifest at {new}: {error}') from None
    old_module = load_tag_module(REFERENCE, old) or new_module
    old_specs = specs_at(old, old_files)
    old_profile = reference_profile_at(old)
    old_map = digest_map(old_specs, old_profile, old_module)
    new_map = digest_map(new_specs, new_profile, new_module)
    try:
        target_profile = json.loads((target / PROFILE_FILE).read_text())
    except (OSError, ValueError) as error:
        raise PropagationError(f'cannot read {PROFILE_FILE} in {target}: {error}') from None
    try:
        target_specs = new_module.read_specs(target / SPECS_DIRECTORY)
    except Exception as error:
        raise PropagationError(f'cannot read {SPECS_DIRECTORY} in {target}: {error}') from None
    try:
        exceptions = new_module.load_exceptions(target / EXCEPTIONS_FILE)
    except Exception as error:
        raise PropagationError(f'cannot read {EXCEPTIONS_FILE} in {target}: {error}') from None
    try:
        departures = new_module.compare_specs(target_specs, target_profile, new_manifest, exceptions)
    except Exception as error:
        raise PropagationError(f'cannot compare {target} with {new}: {error}') from None
    work = []
    for departure in departures:
        if departure.requirement is not None:
            old_digest = old_map.get(departure.capability, {}).get(departure.requirement)
            new_digest = new_map.get(departure.capability, {}).get(departure.requirement)
            mark = 'range' if old_digest != new_digest else 'before'
        else:
            mark = 'range' if old_map.get(departure.capability) != new_map.get(departure.capability) else 'before'
        work.append((departure.capability, departure.requirement, departure.kind, mark))
    return work, (REQUIREMENTS_FILE, new_manifest_text)


def plan(target, old, new):
    target = Path(target).resolve()
    if not (target / '.git').exists():
        raise PropagationError(f'{target} is not a git checkout')
    old_commit, new_commit = commit_of(old), commit_of(new)
    if git(target, 'status', '--porcelain').strip():
        raise PropagationError(f'{target} has uncommitted changes; commit or stash them first')
    _, _, _, tag, commit, adopted, sibling = read_manifest(target)
    if (tag, commit) != (old, old_commit):
        raise PropagationError(f'{target} adopts {tag} ({commit}), not {old} ({old_commit})')
    branch = 'adopt-' + new
    if git(target, 'branch', '--list', branch).strip():
        raise PropagationError(f'branch {branch} already exists in {target}')
    old_files, new_files = tree(old), tree(new)
    directories, old_shared, old_tests = shared_set(old, old_files)
    new_directories, new_shared, _ = shared_set(new, new_files)
    requirement_work, requirements_manifest = spec_adoption(
        target, old, new, old_commit, new_commit, old_files, new_files)
    for path in sorted(adopted):
        if path not in old_files:
            raise PropagationError(f'manifest entry {path} is not in {old}')
        expected = git(REFERENCE, 'show', f'{old}:{path}', data=True)
        local = target / path
        if not local.is_file() or local.read_bytes() != expected:
            raise PropagationError(f'{path} differs from {old} in {target}; a fork must be fixed in hull-core first')
    complete_directories = {d for d in directories
                            if {p for p in old_shared if p.startswith(d + '/')} <= set(adopted)}
    # A shared directory that the new tag introduces is adopted with the tag.
    complete_directories |= set(new_directories) - set(directories)
    complete_tests = old_tests <= set(adopted)
    modified = sorted(p for p in adopted if p in new_files and new_files[p] != old_files[p])
    removed = sorted(p for p in adopted if p not in new_files)
    added, not_adopted = [], []
    for path in sorted(new_shared - old_shared):
        top = path.split('/', 1)[0]
        if top in complete_directories or (path.startswith('tests/') and top not in directories and complete_tests):
            added.append(path)
        else:
            not_adopted.append(path)
    changed = {p for p in (old_shared | new_shared) if old_files.get(p) != new_files.get(p)}
    not_adopted += sorted(changed - set(adopted) - set(added) - set(not_adopted))
    rendered_docs, templated_paths = render_target_docs(target, new, new_files)
    documents = {}
    for name in DOCUMENTS:
        if name in templated_paths:
            continue
        path = target / name
        if path.is_file():
            # Also for the same tag, so that a contract the tool cannot read is refused.
            _, replaced, kept = rewrite(target, name, path.read_text(), old, new, old_commit, new_commit)
            if old != new and (replaced or kept):
                documents[name] = (replaced, kept)
    return dict(target=target, old=old, new=new, old_commit=old_commit, new_commit=new_commit, branch=branch,
                modified=modified, added=added, removed=removed, not_adopted=sorted(not_adopted),
                documents=documents, rendered_docs=rendered_docs,
                entries=checklist(target, modified + added + removed, qualified_code(new), shared_files=new_shared),
                uncovered=uncovered(modified + added + removed), map_sha256=map_digest(),
                migration=migration_notes(target),
                review=review_lines(target, added + removed, set(adopted) | set(added), old_shared | new_shared),
                changes=range_changes(target, old, new, new_files),
                requirement_work=requirement_work, requirements_manifest=requirements_manifest,
                new_files=new_files, sibling=sibling, reference_name=REFERENCE.name)


def review_lines(target, changed, shared, shared_paths):
    """'<path>:<line>' of the target's own lines that name a shared file of a directory with additions or removals.

    Such a line may belong to a hand-written list of that directory, which the
    added or removed file makes stale (docs/propagation.md, step 2).
    """
    directories = {str(Path(path).parent) for path in changed}
    needles = sorted(path for path in shared_paths if str(Path(path).parent) in directories)
    if not needles:
        return []
    found = []
    for name in git(target, 'ls-files', '-z').split('\0'):
        if not name or name in shared or name == MANIFEST_FILE or name in REVIEW_EXCLUDED \
                or name.startswith('openspec/'):
            continue
        try:
            text = (target / name).read_text()
        except (OSError, UnicodeDecodeError):
            continue
        found += [f'{name}:{number}' for number, line in enumerate(text.splitlines(), 1)
                  if any(needle in line for needle in needles)]
    return found


def change_state_at(files, name):
    if files is None:
        return 'unknown'
    if any(path.startswith(f'{CHANGES}/{name}/') for path in files):
        return 'active'
    archive = re.compile(r'^' + re.escape(CHANGES) + r'/archive/\d{4}-\d{2}-\d{2}-'
                         + re.escape(name) + r'/')
    if any(archive.match(path) for path in files):
        return 'archived'
    return 'absent'


def range_changes(target, old, new, new_files=None):
    """The reference's OpenSpec changes touched between the tags.

    Each item is (name, location at HEAD, state at the new tag, [(capability, is family)]).
    The location is read at this checkout's HEAD, because a change can be
    archived after its tag; the state is read from the new tag's tree.
    """
    names = []
    for path in git(REFERENCE, 'log', '--name-only', '--format=', f'{old}..{new}', '--', CHANGES).splitlines():
        parts = path.split('/')
        if len(parts) >= 5 and parts[2] == 'archive':
            name = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', parts[3])
        elif len(parts) >= 4 and parts[2] != 'archive':
            name = parts[2]
        else:
            continue
        if name not in names:
            names.append(name)
    classes = running_classes()
    found = []
    for name in sorted(names):
        root = REFERENCE / CHANGES / name
        if root.is_dir():
            location = 'active'
        else:
            archived = sorted(path for path in (REFERENCE / CHANGES / 'archive').glob('*-' + name)
                              if re.fullmatch(r'\d{4}-\d{2}-\d{2}-' + re.escape(name), path.name))
            root = archived[-1] if archived else None
            location = 'archive/' + root.name if root else 'not found at HEAD'
        capabilities = []
        if root is not None and (root / 'specs').is_dir():
            for spec in sorted((root / 'specs').rglob('spec.md')):
                capability = spec.parent.relative_to(root / 'specs').as_posix()
                capabilities.append((capability, classes.get(capability) == 'family'))
        found.append((name, location, change_state_at(new_files, name), capabilities))
    return found


def adopted_checklist(target, old, new):
    """The checklist of a target that has already adopted the new tag, for tools/adoption-run.sh."""
    target = Path(target).resolve()
    if not (target / '.git').exists():
        raise PropagationError(f'{target} is not a git checkout')
    old_commit, new_commit = commit_of(old), commit_of(new)
    _, _, _, tag, commit, adopted, _ = read_manifest(target)
    if (tag, commit) != (new, new_commit):
        raise PropagationError(f'{target} adopts {tag} ({commit}), not {new} ({new_commit})')
    old_files, new_files = tree(old), tree(new)
    _, old_shared, _ = shared_set(old, old_files)
    _, new_shared, _ = shared_set(new, new_files)
    changed = sorted({path for path in adopted if old_files.get(path) != new_files.get(path)}
                     | (old_shared - new_shared))
    return checklist(target, changed, qualified_code(new), shared_files=new_shared)


def tag_pattern(tag):
    # Whole word: hull-ref-1 must not match hull-ref-10.
    return re.compile(r'(?<![\w-])' + re.escape(tag) + r'(?![\w-])')


def rewrite(target, name, text, old, new, old_commit, new_commit):
    """(new text, references replaced, old-tag and old-commit mentions kept or None) for a current-state document."""
    if name == CONTRACT:
        return rewrite_contract(target, text, old, new, old_commit, new_commit)
    tag = tag_pattern(old)
    replaced = len(tag.findall(text)) + text.count(old_commit)
    return tag.sub(new, text).replace(old_commit, new_commit), replaced, None


def row_cells(line):
    """The cells of a Markdown table row such as '| a | b |', or None for any other line."""
    body = line.rstrip('\r\n')
    if not (body.startswith('| ') and body.endswith(' |')):
        return None
    return body[2:-2].split(' | ')


def display_name(target):
    """The target's parity row label: its profile's display_name, read as data."""
    try:
        value = json.loads((target / PROFILE_FILE).read_text())
    except (OSError, ValueError) as error:
        raise PropagationError(f'cannot read {PROFILE_FILE} in {target} to find its parity row in {CONTRACT}: '
                               f'{error}') from None
    name = value.get('display_name') if isinstance(value, dict) else None
    if not isinstance(name, str) or not name.strip():
        raise PropagationError(f'{PROFILE_FILE} in {target} has no display_name to find its parity row in {CONTRACT}')
    return name


def parity_table(target, lines):
    """None without a parity table; else its adoption column, the indexes of the
    target's and the reference's rows, and the table's line range."""
    headers = [i for i, line in enumerate(lines) if (row_cells(line) or [])[:2] == PARITY_HEADER]
    if not headers:
        return None
    if len(headers) > 1:
        raise PropagationError(f'{CONTRACT} has {len(headers)} parity tables; expected one')
    start = headers[0]
    header = row_cells(lines[start])
    end, labels = start + 2, []
    while end < len(lines) and lines[end].startswith('|'):
        cells = row_cells(lines[end])
        if cells is None or len(cells) != len(header):
            raise PropagationError(f'{CONTRACT} line {end + 1}: a parity row needs the {len(header)} cells of the '
                                   'header, separated by " | "')
        labels.append((end, cells[0]))
        end += 1
    name = display_name(target)
    own = [i for i, label in labels if label == name]
    if len(own) != 1:
        raise PropagationError(f'{CONTRACT} has {len(own)} parity rows for {name!r}, the display_name of '
                               f'{PROFILE_FILE}; expected one')
    reference = [i for i, label in labels if label.endswith(REFERENCE_ROW)]
    if len(reference) > 1:
        raise PropagationError(f'{CONTRACT} has {len(reference)} reference parity rows; expected at most one')
    return PARITY_HEADER.index('Contract adoption'), own + reference, range(start, end)


def rewrite_contract(target, text, old, new, old_commit, new_commit):
    """Replace only the current references of the network contract.

    In the parity table, the old tag and the old commit move only in the contract
    adoption cell of the target's row and of the reference row: the other cells,
    such as real enforcement, record the tag each result ran at and link records
    at the commit they were made from. Outside the table, the old tag moves only
    where the reference line names it with its commit, and the old commit moves
    anywhere. Kept counts the old-tag and old-commit mentions left in place."""
    lines = text.splitlines(keepends=True)
    table = parity_table(target, lines)
    tag = tag_pattern(old)
    pair = re.compile('`' + re.escape(old) + r'`(?= \(commit `' + re.escape(old_commit) + r'`\))')
    tags = commits = kept_commits = 0
    for index, line in enumerate(lines):
        if table and index in table[1]:
            cells = row_cells(line)
            cell, count = tag.subn(new, cells[table[0]])
            kept_commits += line.count(old_commit) - cell.count(old_commit)
            commits += cell.count(old_commit)
            cells[table[0]] = cell.replace(old_commit, new_commit)
            lines[index] = '| ' + ' | '.join(cells) + ' |' + line[len(line.rstrip('\r\n')):]
        elif table and index in table[2]:
            kept_commits += line.count(old_commit)
            continue
        else:
            moved, count = pair.subn(f'`{new}`', line)
            commits += moved.count(old_commit)
            lines[index] = moved.replace(old_commit, new_commit)
        tags += count
    kept = len(tag.findall(text)) - tags + kept_commits
    return ''.join(lines), tags + commits, kept


def runner_modes(target):
    path = target / 'tests/run-runtime.sh'
    if not path.is_file():
        return set()
    text = path.read_text()
    labels = re.findall(r'^\s*(--[a-z][a-z-]*)(?:\|[^)]*)?\)', text, re.M)
    labels += re.findall(r'\|(--[a-z][a-z-]*)\)', text)
    # [[ "$1" == --mode ]], also when || joins a second test of the same argument.
    labels += re.findall(r'==\s*(--[a-z][a-z-]*)\s*(?:\]\]|\|\|)', text)
    return set(labels)


def qualified_code(tag):
    """The copied files the qualification gate digests at the tag (SHARED_CODE), or () without them.

    Only the literal paths: the computed entries name the built guard binary
    and the wrapper's own profile and policy, which are not copied files.
    """
    try:
        source = git(REFERENCE, 'show', f'{tag}:{QUALIFICATION_FILE}')
    except PropagationError:
        return ()
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) \
                and node.targets[0].id == 'SHARED_CODE' and isinstance(node.value, (ast.Tuple, ast.List)):
            return tuple(element.value for element in node.value.elts
                         if isinstance(element, ast.Constant) and isinstance(element.value, str))
    return ()


def profile_section(target, key):
    """Read an optional object from the wrapper profile without executing wrapper code."""
    try:
        section = json.loads((target / PROFILE_FILE).read_text()).get(key)
    except (OSError, ValueError, AttributeError):
        return {}
    return section if isinstance(section, dict) else {}


def naming_modules(target, helper):
    """The target's test modules that name a test helper: by import, or by reading its file."""
    word = re.compile(r'\b' + re.escape(Path(helper).stem) + r'\b')
    return sorted('tests/' + path.name for path in (target / 'tests').glob('test_*.py')
                  if word.search(path.read_text(errors='replace')))


def mode_entry(mode, selection=''):
    name = mode.removeprefix('--') or 'runtime'
    return Entry('mode', name, ' '.join(['bash', RUNNER] + [part for part in (mode, selection) if part]))


def areas_library():
    spec = importlib.util.spec_from_file_location('areas_library', AREAS_LIBRARY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_map(areas):
    return areas.load(AREAS_MAP or areas.MAP)


def map_digest():
    areas = areas_library()
    return areas.digest(AREAS_MAP or areas.MAP)


def migration_notes(target):
    """The manual adoption steps the wrapper has not done yet (docs/propagation.md)."""
    notes = []
    part = target / 'agent/launcher.sh'
    launcher = part.read_text(errors='replace') if part.is_file() else ''
    if re.search(r'^\s*(?:function\s+)?agent_help\b\s*(?:\(\s*\))?\s*\{?', launcher, re.M):
        notes.append('agent/launcher.sh still defines agent_help: move the agent_help text verbatim to '
                     'agent/help.txt (LF, ASCII), remove the hook, and render help/ again with tools/render_docs.py')
    if '.agents' in profile_section(target, 'native').get('shared_dirs', ()):
        notes.append(f'{PROFILE_FILE}: remove .agents from native.shared_dirs and use the read-only AGENTS_DIR opt-in')
    # Inspect literal mount destinations, including arrays spread over several lines.
    arrays = re.findall(r'^[^#\n]*?\bagent_mount_specs\+?=\(([^)]*)\)', launcher, re.M)
    destinations = set()
    for array in arrays:
        for line in array.splitlines():
            for kind, destination in re.findall(
                    r"""\b(ro:[^:\s]+|tmpfs):([^:\s"'\)]+)""", line.partition('#')[0]):
                destinations.add((kind == 'tmpfs', destination.rsplit('/', 1)[-1]))
    for path, action in (('.agents', 'use the read-only AGENTS_DIR opt-in'),
                         ('.gitconfig', 'keep repository Git settings in .git/config')):
        if any(name == path for _, name in destinations):
            notes.append(f'agent/launcher.sh: remove the /{path} mount and {action}')
    if (True, '.npm') in destinations:
        notes.append('agent/launcher.sh: remove the /.npm tmpfs and use the launcher-managed home and cache')
    guide = target / SETUP_GUIDE
    text = guide.read_text(errors='replace') if guide.is_file() else None
    if text is not None and UNSAFE_TAG_RULE in text:
        notes.append(f'{SETUP_GUIDE} still keeps only the tags that a setup.json names: replace its manual tag '
                     f'removal with the reference\'s text, from "{ISOLATED_IMAGES_NOTE}" through the untag warning '
                     '(docs/propagation.md, "First adoption after isolate-wrapper-setup-images")')
    elif text is not None and SHARED_IMAGES_NOTE in text:
        notes.append(f'{SETUP_GUIDE} still says wrappers share setup image IDs: replace its shared-images note '
                     f'with the reference\'s text starting with "{ISOLATED_IMAGES_NOTE}" '
                     '(docs/propagation.md, "First adoption after isolate-wrapper-setup-images")')
    elif text is not None and ISOLATED_IMAGES_NOTE not in text:
        # A short guide that links to the reference instead of carrying removal steps still documents per-wrapper image IDs.
        notes.append(f'{SETUP_GUIDE} does not describe per-wrapper setup image IDs: add a short note that starts '
                     f'with "{ISOLATED_IMAGES_NOTE}" and links to the reference\'s manual tag removal '
                     '(docs/propagation.md, "First adoption after isolate-wrapper-setup-images")')
    # The guide may wrap the copied text at any width.
    if text is not None and not all(sentinel in ' '.join(text.split()) for sentinel in STORE_REBUILD_SENTINELS):
        notes.append(f'{SETUP_GUIDE} lacks the one-time image store rebuild: copy the reference\'s text from '
                     f'"{STORE_REBUILD_START}" through "{STORE_REBUILD_END}" after its shared-store paragraph '
                     f'(docs/propagation.md, "{NATIVE_OVERLAY_SECTION}")')
    for name in FUSE_DOCUMENTS:
        document = target / name
        if document.is_file() and FUSE_WORDING.search(document.read_text(errors='replace')):
            notes.append(f'{name} still describes a FUSE device for the session engine: name the TUN device and no '
                         f'FUSE device, as the reference\'s network contract does (docs/propagation.md, '
                         f'"{NATIVE_OVERLAY_SECTION}")')
    # The same rule as engine_runtime_case_problems() in the shared tests/test_alignment.py, which a
    # wrapper runs without this tool; tests/test_propagate.py checks that the two agree.
    runtime = target / 'tests/test_runtime.py'
    if runtime.is_file():
        try:
            tree = ast.parse(runtime.read_text(errors='replace'))
        except SyntaxError:
            tree = None
        for module, class_name, message in (
            ('engine_runtime_cases', 'SessionEngineTests',
             'tests/test_runtime.py: replace the own SessionEngineTests, and the helpers and sample '
             'pins that only it used, with from engine_runtime_cases import SessionEngineTests '
             '(docs/propagation.md, "First adoption with the shared engine cases")'),
            ('common_runtime_cases', 'CommonRuntimeTests',
             'tests/test_runtime.py: import CommonRuntimeTests with from common_runtime_cases import '
             'CommonRuntimeTests, remove the cases that the runtime case map marks as dropped, and '
             'keep the image and agent cases (docs/propagation.md, "First adoption with the shared '
             'runtime cases")'),
        ):
            imported = False
            defined = False
            if tree is not None:
                imported = any(isinstance(node, ast.ImportFrom) and node.level == 0
                               and node.module == module
                               and any(alias.name == class_name and alias.asname is None for alias in node.names)
                               for node in tree.body)
                defined = any(isinstance(node, ast.ClassDef) and node.name == class_name
                              for node in ast.walk(tree))
            if not imported or defined:
                notes.append(message)
    runner = target / RUNNER
    if not runner.is_file():
        return notes
    text = runner.read_text(errors='replace')
    if not all(name in text for name in ('HULL_TEST_ENGINE_SAMPLE', 'HULL_TEST_SYSTEMD_SAMPLE')):
        notes.append(f'{RUNNER}: pass HULL_TEST_ENGINE_SAMPLE and HULL_TEST_SYSTEMD_SAMPLE to the runner '
                     'container, as the reference\'s runner does (docs/propagation.md, "First adoption with '
                     'the shared engine cases")')
    if '--shared' in runner_modes(target):
        notes.append(f'{RUNNER} still offers --shared: remove it, the checklist no longer names it')
    # The first pattern= of the --wrapper branch: on its line (case) or within the next three (if).
    lines = text.splitlines()
    branch = next((i for i, line in enumerate(lines)
                   if re.search(r'(?:==\s*["\']?--wrapper\b|^\s*--wrapper\))', line)), None)
    found = None if branch is None else next(
        (m for m in (re.search(r'\bpattern=([^\s;]+)', line) for line in lines[branch:branch + 4]) if m), None)
    pattern = found.group(1).strip('\'"') if found else ''
    if pattern and fnmatch.fnmatchcase('test_launcher.py', pattern):
        notes.append(f'{RUNNER} --wrapper still runs test_launcher.py ({pattern}): run tests/test_wrapper.py only')
    return notes


def uncovered(changed):
    """The changed paths that select every mode: unmapped by the map, or listed as cross-cutting."""
    areas = areas_library()
    amap = load_map(areas)
    return [path for path in changed if areas.classify(amap, path) in ('unmapped', 'full')]


def checklist(target, changed, shared_code=(), *, shared_files=()):
    """The entries that validate an adoption: what the map selects for each changed file (docs/propagation.md)."""
    areas = areas_library()
    amap = load_map(areas)
    offered = runner_modes(target)
    has_runner = (target / RUNNER).is_file()

    def available(mode):
        # The narrow perimeter: only the modes that run the wrapper's own image, profile and tests.
        return has_runner and mode in amap['wrapper_modes'] and (mode == '' or mode in offered)
    # The shared modules that read the wrapper's real profile; fixture-only modules are the reference's.
    unit = ['tests.test_reference_copy', 'tests.test_alignment', 'tests.test_agent_profile']
    modes, selections, prepare, manual = set(), {}, [], []
    images = profile_section(target, 'images')
    for path in changed:
        kind = areas.classify(amap, path)
        if kind in ('unmapped', 'full'):
            modes.update(amap['mode_order'])
        if path in shared_code:
            modes.add('--qualification')
        for area in areas.matched_areas(amap, path):
            for module in area.get('unit', []):
                test_path = f'tests/{module}.py'
                name = f'tests.{module}'
                if (module not in amap['modes'] and test_path not in shared_files
                        and name not in unit and (target / test_path).is_file()):
                    unit.append(name)
            modes.update(area.get('modes', []))
            for name in area.get('prepare', []):
                if not images.get('agent'):
                    raise PropagationError(f'{PROFILE_FILE} names no images.agent, so the {name} image cannot be named')
                entry = Entry('prepare', name, amap['prepare'][name].format(**images))
                if entry not in prepare:
                    prepare.append(entry)
            for item in area.get('selections', []):
                source = target / item['file']
                if source.is_file() and re.search(item['pattern'], source.read_text(errors='replace')):
                    selections[item['mode']] = (item['name'], item['selection'])
                else:
                    modes.add(item['mode'])
            for name in area.get('manual', []):
                entry = Entry('manual', name, amap['manual'][name])
                if entry not in manual:
                    manual.append(entry)
    # The target's test modules, and the changed ones the import resolver must know by name.
    test_files = sorted({'tests/' + path.name for path in (target / 'tests').glob('*.py')}
                        | {path for path in changed if path.startswith('tests/') and path.endswith('.py')})
    for path in sorted(changed):
        if not (path.startswith('tests/') and path.endswith('.py') and path.count('/') == 1):
            continue
        name = Path(path).name
        if name.startswith('test_'):
            # The changed module, and the target's test modules that import it.
            importers = [module for module, reached in areas.module_closures(target, test_files).items()
                         if path in reached]
            modules = [path] + sorted(importers)
        else:
            modules = naming_modules(target, name)
        for module in modules:
            mode = amap['modes'].get(Path(module).stem)
            if mode is not None:
                modes.add(mode)
    entries = [Entry('unit', 'unit', 'python3 -m unittest ' + ' '.join(unit)), LEGACY_CHECK]
    for mode in amap['mode_order']:
        if not available(mode):
            continue
        if mode in modes:
            entries.append(mode_entry(mode))
        elif mode in selections:
            name, selection = selections[mode]
            entries.append(mode_entry(mode, selection)._replace(name=name))
    selected = {entry.name for entry in entries}
    needed = []
    roles = list(amap['images']['always'])
    for mode in amap['mode_order']:
        if mode_entry(mode).name in selected or (mode in selections and selections[mode][0] in selected):
            roles += amap['images']['modes'].get(mode, [])
    for role in dict.fromkeys(roles):
        if images.get(role):
            needed.append(Entry('image', 'runtime' if role == 'agent' else role,
                                f"{images[role]}:{amap['images']['tags'][role]}"))
    return needed + prepare + entries + manual


def display(entry):
    """How the report prints an entry's command."""
    return PRIVATE_STORAGE + entry.command if entry.kind == 'unit' else entry.command


def write_atomic(path, data, mode):
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix='.' + path.name + '.')
    try:
        with os.fdopen(handle, 'wb') as output:
            output.write(data)
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def apply(result):
    target, new = result['target'], result['new']
    original_branch = git(target, 'rev-parse', '--abbrev-ref', 'HEAD').strip()
    git(target, 'switch', '-q', '-c', result['branch'])
    written = []
    created = []
    try:
        for path in result['modified'] + result['added']:
            existed = (target / path).exists()
            mode = 0o755 if result['new_files'][path][0] == '100755' else 0o644
            write_atomic(target / path, git(REFERENCE, 'show', f'{new}:{path}', data=True), mode)
            written.append(path)
            if not existed:
                created.append(path)
        for path in result['removed']:
            removed_path = target / path
            removed_path.unlink()
            parent = removed_path.parent
            while parent != target:
                try:
                    parent.rmdir()
                except OSError:
                    break
                parent = parent.parent
            written.append(path)
        text, lines, (start, end), _, _, entries, sibling = read_manifest(target)
        for path in result['removed']:
            entries.pop(path)
        for path in result['modified'] + result['added']:
            entries[path] = hashlib.sha256((target / path).read_bytes()).hexdigest()
        block = [f"    '{path}': '{digest}',\n" for path, digest in sorted(entries.items())]
        text = ''.join(lines[:start + 1] + block + lines[end:])
        text = TAG_LINE.sub(f"REFERENCE_TAG = '{new}'", text)
        text = COMMIT_LINE.sub(f"REFERENCE_COMMIT = '{result['new_commit']}'", text)
        if sibling != result['reference_name']:
            # The manifest names the repository this tool runs from: its sibling
            # path, docstring and skip message.
            text = text.replace(sibling, result['reference_name'])
            text = COPY_LINE.sub(f"the {result['reference_name']} reference copy", text, count=1)
        manifest = target / MANIFEST_FILE
        write_atomic(manifest, text.encode(), manifest.stat().st_mode & 0o7777)
        written.append(MANIFEST_FILE)
        if result.get('requirements_manifest') is not None:
            rel, content = result['requirements_manifest']
            path = target / rel
            existed = path.exists()
            mode = path.stat().st_mode & 0o7777 if existed else 0o644
            write_atomic(path, content.encode('utf-8'), mode)
            written.append(rel)
            if not existed:
                created.append(rel)
        for name, (replaced, _) in result['documents'].items():
            if not replaced:
                continue
            path = target / name
            text, _, _ = rewrite(target, name, path.read_text(), result['old'], new,
                                 result['old_commit'], result['new_commit'])
            write_atomic(path, text.encode(), path.stat().st_mode & 0o7777)
            written.append(name)
        for name, content in sorted(result.get('rendered_docs', {}).items()):
            existed = (target / name).exists()
            write_atomic(target / name, content.encode('utf-8'), 0o644)
            written.append(name)
            if not existed:
                created.append(name)
    except BaseException as error:
        rollback_note = 'rolled back'
        try:
            for path in reversed(created):
                (target / path).unlink(missing_ok=True)
            git(target, 'checkout', '--', '.')
            if original_branch and original_branch != 'HEAD':
                git(target, 'switch', '-q', original_branch)
                git(target, 'branch', '-D', result['branch'])
        except BaseException as rb_error:
            rollback_note = f'rollback incomplete ({rb_error})'
        raise PropagationError(f'apply stopped after writing {written}: {error}; {rollback_note}') from error


def report(result, applied):
    out = [f"{'Applied' if applied else 'Dry run'}: {result['old']} -> {result['new']} in {result['target']}"]
    if applied:
        out.append(f"Branch: {result['branch']} (uncommitted; review with git diff)")
    for label in ('modified', 'added', 'removed', 'not_adopted'):
        out.append(f"{label.replace('_', ' ')}: " + (', '.join(result[label]) or 'none'))
    out.append('documents: ' + (', '.join(f'{n} ({r})' if k is None else f'{n} ({r}, {k} kept)'
                                          for n, (r, k) in result['documents'].items()) or 'none'))
    if result.get('rendered_docs'):
        out.append('rendered docs: ' + ', '.join(sorted(result['rendered_docs'])))
    out.append('manifest: ' + MANIFEST_FILE + f" -> {result['new']} ({result['new_commit']})")
    if result.get('requirements_manifest') is not None:
        out.append(f"requirement manifest: {REQUIREMENTS_FILE} -> {result['new']} ({result['new_commit']})")
    else:
        out.append('requirement manifest: none')
    out += ['review: ' + line for line in result['review']]
    out.append('reference changes: ' + ('none' if not result['changes'] else str(len(result['changes']))))
    for name, location, state_at_new, capabilities in result['changes']:
        specs = ', '.join(capability + (' [not in target]' if family else '')
                          for capability, family in capabilities)
        out.append(f'  {name}: {location}; at {result["new"]}: {state_at_new}; specs: {specs or "none"}')
    work = result.get('requirement_work') or []
    if work:
        out.append(f'requirement work: {len(work)}')
        for capability, requirement, kind, mark in work:
            subject = f'{capability}: {requirement}' if requirement else f'{capability} (capability)'
            out.append(f'  {subject}: {kind} ({mark})')
    else:
        out.append('requirement work: none')
    if result['sibling'] != result['reference_name']:
        out.append(f"manifest: names {result['reference_name']} instead of {result['sibling']}")
    entries = result['entries']
    runs = [entry for entry in entries if entry.kind in ('unit', 'check', 'mode')]
    prepared = [entry.command for entry in entries if entry.kind == 'prepare']
    if prepared:
        out.append('Prepare in the session: ' + '; '.join(prepared))
    out.append('Run in the session: ' + '; '.join(display(entry) for entry in runs))
    if result.get('map_sha256'):
        out.append('checklist map: tools/test-areas.json sha256 ' + result['map_sha256'])
    out += ['migration: ' + note for note in result.get('migration', [])]
    if result.get('uncovered'):
        out.append('every wrapper mode selected by: ' + ', '.join(result['uncovered'])
                   + ' (unmapped or cross-cutting in tools/test-areas.json)')
    images = [entry.command for entry in entries if entry.kind == 'image']
    if images:
        out.append('Images needed: ' + ', '.join(images))
    # Other environments run after the adoption closes; these bullets also go into the change's tasks.md.
    follow_up = [f"on WSL or the macOS Podman Machine, from hull-core: bash tools/adoption-run.sh "
                 f"{result['target']} {result['old']} {result['new']}"]
    follow_up += [entry.command for entry in entries if entry.kind == 'manual']
    out += ['Follow-up after closure:'] + ['- ' + item for item in follow_up]
    copied = result['modified'] + result['added']
    out += ['', 'Validation record template (docs/validation.md):', '',
            f"## Adoption of `{result['new']}`: {datetime.date.today().isoformat()}", '',
            f"Copied from `hull-core` tag `{result['new']}` (commit `{result['new_commit'][:7]}`): "
            + (', '.join(f'`{p}`' for p in copied) or 'no files') + '.'
            + (' Removed: ' + ', '.join(f'`{p}`' for p in result['removed']) + '.' if result['removed'] else ''),
            'The `tests/test_reference_copy.py` manifest moved to the tag.', '',
            '| Check | Result |', '| --- | --- |']
    out += [f'| `{display(entry)}` | <fill in> |' for entry in runs]
    out += ['', 'Follow-up after closure:', ''] + [f'- {item}: pending' for item in follow_up]
    out += ['', 'Commit message:', '', f"Adopt {result['new']}", '',
            f"Copy the changed shared files from hull-core {result['new']} and move",
            'the reference manifest and the current-state references to the tag.']
    print('\n'.join(out))


def main(argv=None):
    global REFERENCE, AREAS_MAP
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('target')
    parser.add_argument('old')
    parser.add_argument('new')
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--apply', action='store_true', help='write the changes on a new adopt-<new> branch')
    action.add_argument('--checklist', action='store_true',
                        help='print the validation commands of a target that has adopted <new>, one per line')
    parser.add_argument('--reference', default=str(REFERENCE), help=argparse.SUPPRESS)  # tests only
    parser.add_argument('--areas', help=argparse.SUPPRESS)  # tests only
    args = parser.parse_args(argv)
    REFERENCE = Path(args.reference).resolve()
    if args.areas:
        AREAS_MAP = Path(args.areas)
    try:
        if args.checklist:
            for entry in adopted_checklist(args.target, args.old, args.new):
                print('\t'.join(entry))
            return 0
        result = plan(args.target, args.old, args.new)
        if args.apply:
            apply(result)
        report(result, args.apply)
    except PropagationError as error:
        print('propagate: ' + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
