#!/usr/bin/env python3
"""Check and copy the texts that must be identical across the Hull family.

Usage:
  python3 -I tools/parity.py [--workspace DIR] check [table|block|section|specs ...]
  python3 -I tools/parity.py [--workspace DIR] sync [--from REPO]

Reference-only: this tool lives in hull-core and is never copied. It works on
the checkouts beside this one (the workspace, or DIR) and covers four texts:
- table: the parity table of docs/network-contract.md in the seven Hull
  repositories that setup/family-paths.json lists as products. The reference
  row comes from hull-core, and each wrapper's row from that wrapper, found by
  the display_name of its agent/profile.json. sync --from REPO takes every row
  of the table from REPO instead.
- block: the "Family workspace" block of AGENTS.md, from its start marker to
  its end marker, in those seven, in the toolchain kits of KITS and in the
  workspace root. It comes from hull-core. With the block, every CLAUDE.md
  must hold exactly @AGENTS.md.
- section: the body of the "Change workflow and validation environments"
  section of AGENTS.md in the seven Hull repositories. It comes from
  hull-core, and each repository keeps its own heading.
- specs: each wrapper's product specs compared with hull-core's main specs at
  the tag its tests/test_reference_copy.py pins, using the capability classes
  of the checkout this tool runs from. The expected manifest is built with the
  reference module of that tag, or this checkout's module for a tag without
  one. Exceptions and a wrapper's own manifest are checked too, and a different
  requirement prints a short word diff. Nothing under openspec/ is written.

check compares every copy with its source (all four texts without names) and
prints one line per difference, then one summary line per item. sync writes
the source into each copy that differs, in the working tree only: it never
stages, commits, writes a CLAUDE.md or touches openspec/. Both read and parse
every required input first. The exit status is 0 when everything is aligned or
synced, 1 when check finds a difference, and 2 when a checkout, a marker, the
section, a parity row, a pinned tag, a spec, a manifest or an exception is
missing or unreadable, or the usage is wrong; then nothing is written.
"""
import argparse
import difflib
import importlib.util
import json
from pathlib import Path
import re
import sys
import types

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = 'hull-core'
# The kits named in docs/propagation.md, "Toolchain kits"; tests/test_parity.py keeps the two equal.
KITS = ('go-toolchain', 'node-toolchain', 'python-toolchain', 'rust-toolchain', 'jvm-toolchain',
        'openspec-toolchain', 'powershell-toolchain', 'al2023-systemd-toolchain', 'rocky9-systemd-toolchain',
        'docgen-toolchain')
ITEMS = ('table', 'block', 'section', 'specs')
SYNC_ITEMS = ('table', 'block', 'section')
REFERENCE_TAG_FILE = 'tests/test_reference_copy.py'
SPEC_MODULE_FILE = 'tests/spec_alignment.py'
CLASSES_FILE = 'tools/spec-classes.json'
MANIFEST_FILE = 'openspec/reference-requirements.json'
EXCEPTIONS_FILE = 'openspec/reference-exceptions.json'
PROFILE_FILE = 'agent/profile.json'
START = '<!-- family-workspace:start -->'
END = '<!-- family-workspace:end -->'
SECTION = 'Change workflow and validation environments'
AGENTS = 'AGENTS.md'
CLAUDE = 'CLAUDE.md'
CLAUDE_TEXT = '@AGENTS.md\n'
HEADING = re.compile(r'(#{1,6}) +(.*?)\s*$')
FENCE = re.compile(r'\s*(```|~~~)')


def load_propagate():
    """tools/propagate.py, for its parity table format; -I keeps this directory off sys.path."""
    spec = importlib.util.spec_from_file_location('parity_propagate', Path(__file__).resolve().parent / 'propagate.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


propagate = load_propagate()


class Refused(Exception):
    """An input the tool cannot parse: nothing is written."""


def hull_repositories():
    products = list(json.loads((ROOT / 'setup/family-paths.json').read_text())['products'])
    if REFERENCE not in products:
        raise Refused(f'setup/family-paths.json does not list {REFERENCE}')
    return products


def read(workspace, rel):
    try:
        return (workspace / rel).read_bytes().decode('utf-8')
    except FileNotFoundError:
        raise Refused(f'{rel} is missing') from None
    except (OSError, UnicodeDecodeError) as error:
        raise Refused(f'cannot read {rel}: {error}') from None


def offsets(lines):
    """The character offset of each line start, plus the end of the text."""
    result = [0]
    for line in lines:
        result.append(result[-1] + len(line))
    return result


def block_span(text, rel):
    starts, ends = text.count(START), text.count(END)
    if starts != 1 or ends != 1:
        raise Refused(f'{rel}: expected one {START} and one {END}, found {starts} and {ends}')
    start, end = text.index(START), text.index(END) + len(END)
    if end < start:
        raise Refused(f'{rel}: {END} comes before {START}')
    return start, end


def section_span(text, rel):
    """The section body without its leading and trailing blank lines; fenced lines are never headings."""
    lines = text.splitlines(keepends=True)
    headings, fenced = [], False
    for index, line in enumerate(lines):
        if FENCE.match(line):
            fenced = not fenced
            continue
        match = None if fenced else HEADING.fullmatch(line.rstrip('\n'))
        if match:
            headings.append((index, len(match.group(1)), match.group(2)))
    own = [heading for heading in headings if heading[2] == SECTION]
    if len(own) != 1:
        raise Refused(f'{rel}: expected one "{SECTION}" heading, found {len(own)}')
    index, level, _ = own[0]
    end = next((other for other, other_level, _ in headings if other > index and other_level <= level), len(lines))
    starts = offsets(lines)
    body_start, body_end = starts[index + 1], starts[end]
    body = text[body_start:body_end]
    core_start = body_start + len(body) - len(body.lstrip('\n'))
    return core_start, max(core_start, body_start + len(body.rstrip('\n')))


class Table:
    """A parity table: its header and separator, its rows by label, and its span in the file."""

    def __init__(self, text, rel):
        lines = text.splitlines(keepends=True)
        headers = [index for index, line in enumerate(lines)
                   if (propagate.row_cells(line) or [])[:2] == propagate.PARITY_HEADER]
        if len(headers) != 1:
            raise Refused(f'{rel}: expected one parity table, found {len(headers)}')
        start = headers[0]
        width = len(propagate.row_cells(lines[start]))
        end = start + 1
        while end < len(lines) and lines[end].startswith('|'):
            end += 1
        if end - start < 2 or not set(propagate.row_cells(lines[start + 1]) or ['']) <= {'---'}:
            raise Refused(f'{rel} line {start + 2}: the parity table has no separator line')
        self.rel = rel
        self.head = ''.join(lines[start:start + 2])
        self.rows = []
        for index in range(start + 2, end):
            cells = propagate.row_cells(lines[index])
            if cells is None or len(cells) != width:
                raise Refused(f'{rel} line {index + 1}: a parity row needs the {width} cells of the header, '
                              'separated by " | "')
            self.rows.append((cells[0], lines[index]))
        starts = offsets(lines)
        self.span = (starts[start], starts[end])
        self.text = text[self.span[0]:self.span[1]]

    def row(self, label):
        return dict(self.rows)[label]

    def check_labels(self, owners):
        labels = [label for label, _ in self.rows]
        for label in labels:
            if label not in owners:
                raise Refused(f'{self.rel}: the parity row {label!r} belongs to no repository of '
                              'setup/family-paths.json')
        for label, owner in owners.items():
            if labels.count(label) != 1:
                raise Refused(f'{self.rel}: expected one parity row {label!r} for {owner}, '
                              f'found {labels.count(label)}')


class Family:
    """Every file the tool covers, read and parsed before anything is compared or written."""

    def __init__(self, workspace):
        self.workspace = workspace
        self.hull = hull_repositories()
        self.repositories = self.hull + list(KITS)
        for repo in self.repositories:
            if not (workspace / repo).is_dir():
                raise Refused(f'{repo}: no checkout in {workspace}')
        self.texts = {}
        for rel in self.agents_files() + [f'{repo}/{propagate.CONTRACT}' for repo in self.hull]:
            self.texts[rel] = read(workspace, rel)
        self.blocks = {rel: block_span(self.texts[rel], rel) for rel in self.agents_files()}
        self.sections = {f'{repo}/{AGENTS}': section_span(self.texts[f'{repo}/{AGENTS}'], f'{repo}/{AGENTS}')
                         for repo in self.hull}
        self.owners = {}
        for repo in self.hull:
            try:
                name = propagate.display_name(workspace / repo)
            except propagate.PropagationError as error:
                raise Refused(f'{repo}/{propagate.PROFILE_FILE}: {error}') from None
            label = name + propagate.REFERENCE_ROW if repo == REFERENCE else name
            if label in self.owners:
                raise Refused(f'{repo}/{propagate.PROFILE_FILE}: the display_name {name!r} is also '
                              f"{self.owners[label]}'s")
            self.owners[label] = repo
        self.tables = {}
        for repo in self.hull:
            rel = f'{repo}/{propagate.CONTRACT}'
            self.tables[repo] = Table(self.texts[rel], rel)
            self.tables[repo].check_labels(self.owners)
        self.claude = {}
        for rel in [f'{repo}/{CLAUDE}' for repo in self.repositories] + [CLAUDE]:
            path = workspace / rel
            self.claude[rel] = path.read_bytes().decode('utf-8', 'replace') if path.is_file() else None

    def agents_files(self):
        return [f'{repo}/{AGENTS}' for repo in self.repositories] + [AGENTS]

    def text_at(self, rel, span):
        return self.texts[rel][span[0]:span[1]]

    def expected_table(self, source=None):
        """The table every copy should hold: one repository's, or each row from its owner."""
        if source:
            return self.tables[source].text
        reference = self.tables[REFERENCE]
        return reference.head + ''.join(self.tables[self.owners[label]].row(label) for label, _ in reference.rows)

    def differences(self, items, source=None):
        """(item, rel, message, span, new text) for every copy that differs from its source."""
        found = []
        if 'table' in items:
            expected = self.expected_table(source)
            for repo in self.hull:
                table = self.tables[repo]
                if table.text == expected:
                    continue
                messages = []
                if source is None:
                    for label, line in table.rows:
                        owner = self.owners[label]
                        if line != self.tables[owner].row(label):
                            messages.append(f"table: {table.rel}: row '{label}' differs from {owner}")
                messages = messages or [f'table: {table.rel} differs from {source or REFERENCE}']
                found += [('table', table.rel, message, table.span, expected) for message in messages]
        source_agents = f'{REFERENCE}/{AGENTS}'
        if 'block' in items:
            block = self.text_at(source_agents, self.blocks[source_agents])
            for rel, span in self.blocks.items():
                if self.text_at(rel, span) != block:
                    found.append(('block', rel, f'block: {rel} differs from {REFERENCE}', span, block))
        if 'section' in items:
            section = self.text_at(source_agents, self.sections[source_agents])
            for rel, span in self.sections.items():
                if self.text_at(rel, span) != section:
                    found.append(('section', rel, f'section: {rel} differs from {REFERENCE}', span, section))
        return found

    def claude_differences(self):
        return [f'claude: {rel} ' + ('is missing' if text is None else f'does not hold only {CLAUDE_TEXT.strip()}')
                for rel, text in self.claude.items() if text != CLAUDE_TEXT]


def load_spec_module():
    path = ROOT / SPEC_MODULE_FILE
    try:
        spec = importlib.util.spec_from_file_location('parity_spec_alignment', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    except Exception as error:
        raise Refused(f'cannot load {SPEC_MODULE_FILE}: {error}') from None
    return module


def load_tag_module(source, tag):
    module = types.ModuleType('parity_spec_alignment_at_' + re.sub(r'\W', '_', tag))
    module.__file__ = f'{tag}:{SPEC_MODULE_FILE}'
    try:
        exec(compile(source, module.__file__, 'exec'), module.__dict__)
    except Exception as error:
        raise Refused(f'cannot load {SPEC_MODULE_FILE} at {tag}: {error}') from None
    return module


def word_diff(reference_text, wrapper_text):
    """The first three differing word spans, each side cut to 80 characters."""
    old_words, new_words = (reference_text or '').split(), (wrapper_text or '').split()
    spans = []
    for operation, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old_words, new_words).get_opcodes():
        if operation == 'equal':
            continue
        old = ' '.join(old_words[i1:i2])[:80]
        new = ' '.join(new_words[j1:j2])[:80]
        if operation == 'delete':
            spans.append(f'- {old}')
        elif operation == 'insert':
            spans.append(f'+ {new}')
        else:
            spans.append(f'- {old} + {new}')
        if len(spans) == 3:
            break
    return '; '.join(spans)


def manifest_differences(repo, expected, actual):
    """One line per field or requirement of a wrapper manifest that differs from the expected one."""
    lines = []
    prefix = f'{repo}: manifest: {MANIFEST_FILE}'
    for field in ('schema', 'normalization', 'tag', 'commit'):
        if expected.get(field) != actual.get(field):
            lines.append(f'{prefix}: {field} {actual.get(field)!r} differs from {expected.get(field)!r}')
    expected_family, actual_family = set(expected['family']), set(actual['family'])
    for capability in sorted(expected_family - actual_family):
        lines.append(f'{prefix}: family capability {capability} is missing')
    for capability in sorted(actual_family - expected_family):
        lines.append(f'{prefix}: family capability {capability} is unexpected')
    expected_product, actual_product = expected['product'], actual['product']
    for capability in sorted(expected_product):
        if capability not in actual_product:
            lines.append(f'{prefix}: product capability {capability} is missing')
            continue
        expected_titles, actual_titles = expected_product[capability], actual_product[capability]
        for title in sorted(expected_titles):
            if title not in actual_titles:
                lines.append(f'{prefix}: {capability}: {title}: requirement is missing')
            elif actual_titles[title] != expected_titles[title]:
                lines.append(f'{prefix}: {capability}: {title}: digest differs')
        for title in sorted(set(actual_titles) - set(expected_titles)):
            lines.append(f'{prefix}: {capability}: {title}: requirement is unexpected')
    for capability in sorted(set(actual_product) - set(expected_product)):
        lines.append(f'{prefix}: product capability {capability} is unexpected')
    return lines


class TagSnapshot:
    def __init__(self, module, profile, specs, manifest):
        self.module = module
        self.profile = profile
        self.specs = specs
        self.manifest = manifest


class SpecReferences:
    """Reference specs, profiles and manifests read from hull-core at each pinned tag."""

    def __init__(self, reference, running_module, classes):
        self.reference = reference
        self.running_module = running_module
        self.classes = classes
        self.cache = {}

    def snapshot(self, wrapper, tag):
        if tag in self.cache:
            return self.cache[tag]
        try:
            commit = propagate.git(self.reference, 'rev-parse', '--verify', '-q', tag + '^{commit}').strip()
        except propagate.PropagationError:
            raise Refused(f'{wrapper}: {REFERENCE_TAG_FILE} names {tag}, which {REFERENCE} does not have') from None
        try:
            source = propagate.git(self.reference, 'show', f'{tag}:{SPEC_MODULE_FILE}')
            module = load_tag_module(source, tag)
        except propagate.PropagationError:
            module = self.running_module
        try:
            profile = json.loads(propagate.git(self.reference, 'show', f'{tag}:{PROFILE_FILE}'))
        except (propagate.PropagationError, ValueError) as error:
            raise Refused(f'{wrapper}: cannot read {PROFILE_FILE} at {tag}: {error}') from None
        try:
            listing = propagate.git(self.reference, 'ls-tree', '-r', '--name-only', f'{tag}:openspec/specs')
        except propagate.PropagationError as error:
            raise Refused(f'{wrapper}: cannot read openspec/specs at {tag}: {error}') from None
        specs = {}
        for path in listing.splitlines():
            if not path.endswith('/spec.md'):
                continue
            capability = path[:-len('/spec.md')]
            try:
                specs[capability] = propagate.git(self.reference, 'show', f'{tag}:openspec/specs/{path}')
            except propagate.PropagationError as error:
                raise Refused(f'{wrapper}: cannot read spec {path} at {tag}: {error}') from None
        try:
            manifest = module.build_manifest(specs, profile, self.classes, tag, commit)
        except Exception as error:
            raise Refused(f'{wrapper}: pinned tag {tag}: {error}') from None
        snapshot = TagSnapshot(module, profile, specs, manifest)
        self.cache[tag] = snapshot
        return snapshot


class Specs:
    """The family spec check: each wrapper's specs against hull-core at its pinned tag."""

    def __init__(self, family):
        self.workspace = family.workspace
        self.wrappers = [repo for repo in family.hull if repo != REFERENCE]
        self.running_module = load_spec_module()
        try:
            data = json.loads((ROOT / CLASSES_FILE).read_text())
            classes = self.running_module.parse_classes(data)
        except Exception as error:
            raise Refused(f'cannot read {CLASSES_FILE}: {error}') from None
        self.references = SpecReferences(self.workspace / REFERENCE, self.running_module, classes)
        self.reports = []
        for wrapper in self.wrappers:
            lines = self.wrapper_differences(wrapper)
            if lines:
                self.reports.append((wrapper, lines))

    def wrapper_differences(self, wrapper):
        path = self.workspace / wrapper
        tag_file = path / REFERENCE_TAG_FILE
        try:
            tags = propagate.TAG_LINE.findall(tag_file.read_text())
        except OSError as error:
            raise Refused(f'{wrapper}: cannot read {REFERENCE_TAG_FILE}: {error}') from None
        if len(tags) != 1:
            raise Refused(f'{wrapper}/{REFERENCE_TAG_FILE}: expected one REFERENCE_TAG line')
        tag = tags[0]
        snapshot = self.references.snapshot(wrapper, tag)
        module = snapshot.module
        try:
            profile = json.loads((path / PROFILE_FILE).read_text())
        except (OSError, ValueError) as error:
            raise Refused(f'{wrapper}: cannot read {PROFILE_FILE}: {error}') from None
        try:
            specs = module.read_specs(path / 'openspec/specs')
        except Exception as error:
            raise Refused(f'{wrapper}: cannot read openspec/specs: {error}') from None
        exceptions_path = path / EXCEPTIONS_FILE
        try:
            exceptions = module.load_exceptions(exceptions_path)
        except Exception as error:
            raise Refused(f'{wrapper}: {EXCEPTIONS_FILE}: {error}') from None
        manifest_path = path / MANIFEST_FILE
        wrapper_manifest = None
        if manifest_path.is_file():
            try:
                wrapper_manifest = module.load_manifest(manifest_path)
            except Exception as error:
                raise Refused(f'{wrapper}: {MANIFEST_FILE}: {error}') from None
        try:
            departures = module.compare_specs(specs, profile, snapshot.manifest, exceptions)
        except Exception as error:
            raise Refused(f'{wrapper} pinned tag {tag}: {error}') from None
        lines, reference_blocks, wrapper_blocks = [], {}, {}
        for departure in departures:
            subject = departure.capability + (
                f': {departure.requirement}' if departure.requirement else '')
            line = f'{wrapper}: {departure.kind}: {subject}'
            if departure.kind == 'different':
                capability = departure.capability
                if capability not in reference_blocks:
                    reference_blocks[capability] = module.normalized_requirements(
                        snapshot.specs.get(capability, ''), snapshot.profile)[0]
                    wrapper_blocks[capability] = module.normalized_requirements(
                        specs.get(capability, ''), profile)[0]
                difference = word_diff(reference_blocks[capability].get(departure.requirement, ''),
                                       wrapper_blocks[capability].get(departure.requirement, ''))
                if difference:
                    line += ': ' + difference
            lines.append(line)
        if wrapper_manifest is not None:
            lines.extend(manifest_differences(wrapper, snapshot.manifest, wrapper_manifest))
        return lines

    def lines(self):
        return [line for _, lines in self.reports for line in lines]


def counted(item, copies):
    if not copies:
        return f'{item}: aligned'
    return f'{item}: {copies} ' + ('copy differs' if copies == 1 else 'copies differ')


def counted_specs(specs):
    if not specs.reports:
        return 'specs: aligned'
    count = len(specs.reports)
    return f"specs: {count} wrapper{'s' if count != 1 else ''} differ"


def check(family, items):
    specs = Specs(family) if 'specs' in items else None
    differences = family.differences(items)
    claude = family.claude_differences() if 'block' in items else []
    for difference in differences:
        print(difference[2])
    for line in claude:
        print(line)
    if specs is not None:
        for line in specs.lines():
            print(line)
    for item in ITEMS:
        if item not in items:
            continue
        if item == 'specs':
            print(counted_specs(specs))
        else:
            print(counted(item, len({difference[1] for difference in differences if difference[0] == item})))
    if 'block' in items:
        print(counted('claude', len(claude)))
    return 1 if differences or claude or (specs is not None and specs.reports) else 0


def sync(family, source):
    edits = {}
    for item, rel, _, span, text in family.differences(SYNC_ITEMS, source):
        edits.setdefault(rel, {})[span] = (item, text)
    written = {}
    for rel, spans in edits.items():
        content = family.texts[rel]
        for span in sorted(spans, reverse=True):
            content = content[:span[0]] + spans[span][1] + content[span[1]:]
        written[rel] = (content, sorted({item for item, _ in spans.values()}, key=ITEMS.index))
    for rel, (content, items) in written.items():
        (family.workspace / rel).write_bytes(content.encode('utf-8'))
        print(f'wrote {rel} ({", ".join(items)})')
    for line in family.claude_differences():
        print(line + ' (not written)')
    print(f'wrote {len(written)} file{"s" if len(written) != 1 else ""}' if written else 'nothing to write')
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--workspace', type=Path, default=ROOT.parent,
                        help='the directory that holds the checkouts (default: the parent of this checkout)')
    commands = parser.add_subparsers(dest='command', required=True)
    checker = commands.add_parser('check', help='report the copies that differ from their source')
    checker.add_argument('items', nargs='*', metavar='item',
                         help='table, block, section or specs (default: all)')
    syncer = commands.add_parser('sync', help='write the source into the copies that differ')
    syncer.add_argument('--from', dest='source', metavar='REPO', help='take every parity row from this repository')
    args = parser.parse_args(argv)
    try:
        hull = hull_repositories()
        if args.command == 'check':
            unknown = [item for item in args.items if item not in ITEMS]
            if unknown:
                parser.error(f'unknown item {unknown[0]!r}; the items are {", ".join(ITEMS)}')
        elif args.source is not None and args.source not in hull:
            parser.error(f'--from names {args.source!r}; it must be one of {", ".join(hull)}')
        family = Family(args.workspace.resolve())
        if args.command == 'check':
            return check(family, set(args.items or ITEMS))
        return sync(family, args.source)
    except Refused as error:
        print(f'parity: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
