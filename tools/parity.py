#!/usr/bin/env python3
"""Check and copy the texts that must be identical across the Hull family.

Usage:
  python3 -I tools/parity.py [--workspace DIR] check [table|block|section ...]
  python3 -I tools/parity.py [--workspace DIR] sync [--from REPO]

Reference-only: this tool lives in hull-core and is never copied. It works on
the checkouts beside this one (the workspace, or DIR) and covers three texts:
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

check compares every copy with its source (all three texts without names) and
prints one line per difference, then one summary line per item. sync writes
the source into each copy that differs, in the working tree only: it never
stages, commits or writes a CLAUDE.md. Both read and parse every file first.
The exit status is 0 when everything is aligned or synced, 1 when check finds
a difference, and 2 when a checkout, a marker, the section or a parity row is
missing or unreadable, or the usage is wrong; then nothing is written.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = 'hull-core'
# The kits named in docs/propagation.md, "Toolchain kits"; tests/test_parity.py keeps the two equal.
KITS = ('go-toolchain', 'node-toolchain', 'python-toolchain', 'rust-toolchain', 'jvm-toolchain',
        'openspec-toolchain', 'powershell-toolchain', 'al2023-systemd-toolchain', 'rocky9-systemd-toolchain',
        'docgen-toolchain')
ITEMS = ('table', 'block', 'section')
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


def counted(item, copies):
    if not copies:
        return f'{item}: aligned'
    return f'{item}: {copies} ' + ('copy differs' if copies == 1 else 'copies differ')


def check(family, items):
    differences = family.differences(items)
    claude = family.claude_differences() if 'block' in items else []
    for difference in differences:
        print(difference[2])
    for line in claude:
        print(line)
    for item in ITEMS:
        if item in items:
            print(counted(item, len({difference[1] for difference in differences if difference[0] == item})))
    if 'block' in items:
        print(counted('claude', len(claude)))
    return 1 if differences or claude else 0


def sync(family, source):
    edits = {}
    for item, rel, _, span, text in family.differences(ITEMS, source):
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
    checker.add_argument('items', nargs='*', metavar='item', help='table, block or section (default: all)')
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
