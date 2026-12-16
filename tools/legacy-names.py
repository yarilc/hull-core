#!/usr/bin/env python3
"""Report the family's pre-rename names in the current-state files of a checkout.

Usage:
  python3 -I tools/legacy-names.py [<checkout>]

Reference-only: this tool lives in hull-core and is never copied. It checks
hull-core itself (the default), a wrapper checkout (the adoption checklist runs
it) or a toolchain checkout. It scans the files Git tracks, skips history
(planning changes, the workspace history, the validation record, released
changelog sections and the parity table, whose adoption cells name each
wrapper's current pin) and the citations listed in CITATIONS, and prints one
`path:line: name` line for every old name it finds. It exits 1 when it finds
one, 0 when it finds none and 2 when the checkout cannot be read.
"""
import re
import subprocess
import sys
from pathlib import Path

STEMS = ('ref|egress|engine|home|test|toolchains|toolchain|mirrors|mirror|macos|runtime|build|wrapper|state|'
         'setup|tools|tls|image|fixture|dependency|agent')
# A name starts after a non-word character or right after an escape sequence such as \n in source code.
START = r'(?:(?<![A-Za-z0-9_])|(?<=\\[nrt]))'
OLD_NAMES = re.compile('|'.join((
    r'sandbox-container', r'SANDBOX_CONTAINER',
    START + r'(?:claude|codex|antigravity|opencode)-container', START + r'pi-container',
    START + r'(?:CLAUDE|CODEX|ANTIGRAVITY|OPENCODE)_CONTAINER', START + r'PI_CONTAINER',
    START + r'(?:CLAUDE|CODEX|ANTIGRAVITY)_YOLO\b',
    r'podman-sandboxes', r'(?<=[/\\\'"`])sandboxes\b', r'configsandboxes',
    START + r'sandbox-(?:' + STEMS + r')\b', r'SANDBOX-EGRESS', START + r'SANDBOX_',
    r'--container-',
    r'localhost/(?:claude-code|codex-cli|antigravity-cli|opencode-cli)\b',
    r'/(?:claude|codex|antigravity|opencode|pi)-home\b',
    r'\bio\.(?:opencode|claude|codex|antigravity|pi)\b',
    START + r'(?:OPENCODE|CLAUDE|CODEX|ANTIGRAVITY|PI)_(?:RUNTIME_TESTS|TEST_TOOLS_IMAGE|TEST_STATE_ROOT)\b',
)))
# The workspace directory keeps its name, so example paths below it are not product names.
WORKSPACE_PATH = re.compile(r'[Ww]orkspace[\\/]$')
SKIPPED_PREFIXES = ('openspec/changes/', 'openspec/workspace-history/')
SKIPPED_FILES = ('docs/validation.md', 'tools/legacy-names.py', 'tests/test_legacy_names.py')
PARITY_HEADER = '| Wrapper | Contract adoption |'
# Deliberate citations: (path, old name, text the line must contain). The same
# name on any other line of the file is still reported.
CITATIONS = (
    ('openspec/specs/container-launcher/spec.md', '--container-', 'An argument that starts with `--container-`'),
    ('openspec/specs/container-launcher/spec.md', '--container-', 'runs `hull-core --container-setup`'),
    ('openspec/specs/container-launcher/spec.md', '--container-', 'receives `--container-setup` as its argument'),
    ('openspec/specs/reference-propagation/spec.md', '', 'pre-rename label prefixes (`io.opencode`, `io.claude`, '
                                                         '`io.codex`, `io.antigravity`, `io.pi`)'),
    ('openspec/specs/reference-propagation/spec.md', '', 'names `SANDBOX_CONTAINER_NETWORK`, `--container-setup`, '
                                                         '`/opt/sandbox-egress`, `io.opencode`, or '
                                                         '`OPENCODE_RUNTIME_TESTS`'),
    ('tests/test_launcher.py', '--container-', "OLD_OPTION = '--container-setup'"),
    ('AGENTS.md', 'io.opencode', 'earlier `io.opencode.*` prefix'),
    ('openspec/specs/container-session/spec.md', 'io.opencode', 'earlier `io.opencode.` prefix'),
    ('openspec/specs/container-session/spec.md', 'io.opencode', 'no `io.opencode.*` label'),
    ('openspec/specs/container-session/spec.md', 'io.opencode', 'labeled `io.opencode.managed=true`'),
    ('openspec/specs/product-naming/spec.md', 'CODEX_CONTAINER', 'and `CODEX_CONTAINER_NETWORK` has no effect'),
    ('openspec/specs/product-naming/spec.md', 'localhost/claude-code', 'not `localhost/claude-code`'),
    ('openspec/specs/product-naming/spec.md', 'CLAUDE_YOLO', 'and `CLAUDE_YOLO` has no effect'),
    ('openspec/specs/product-naming/spec.md', '--container-', 'give `--container-*` arguments no special meaning'),
    ('openspec/specs/product-naming/spec.md', '--container-', 'runs `hull-amber --container-setup`'),
    ('openspec/specs/product-naming/spec.md', 'sandbox-mirrors', 'and `.sandbox-mirrors.json` is ignored'),
    ('openspec/specs/product-naming/spec.md', 'sandbox-ref', 'Existing `sandbox-ref-N` tags SHALL remain as history'),
    ('openspec/specs/product-naming/spec.md', 'claude-container', 'who used `claude-container` runs'),
    ('openspec/specs/product-naming/spec.md', '', 'adds `SANDBOX_CONTAINER_NETWORK` or `sandbox-ref-` '
                                                   'to a current-state file'),
)


def tracked_files(root):
    result = subprocess.run(['git', '-C', str(root), 'ls-files', '-z'], capture_output=True)
    if result.returncode:
        raise OSError(result.stderr.decode(errors='replace').strip() or f'{root} is not a Git checkout')
    return [name for name in result.stdout.decode().split('\0') if name]


def cited(path, name, line):
    return any(path == cited_path and name.startswith(cited_name) and text in line
               for cited_path, cited_name, text in CITATIONS)


def current_lines(path, text):
    """(number, line) for the lines that describe the current state."""
    in_parity = released = False
    for number, line in enumerate(text.split('\n'), 1):
        if path == 'CHANGELOG.md' and line.startswith('## [') and not line.startswith('## [Unreleased]'):
            released = True
        if released:
            continue
        if line.startswith(PARITY_HEADER):
            in_parity = True
            continue
        if in_parity and line.startswith('|'):
            continue
        in_parity = False
        yield number, line


def findings(root):
    root = Path(root)
    found = []
    for path in tracked_files(root):
        if path.startswith(SKIPPED_PREFIXES) or path in SKIPPED_FILES:
            continue
        try:
            data = (root / path).read_bytes()
        except OSError:
            continue
        if b'\0' in data:
            continue
        text = data.decode('utf-8', errors='replace')
        for number, line in current_lines(path, text):
            for match in OLD_NAMES.finditer(line):
                if WORKSPACE_PATH.search(line[:match.start()]) or cited(path, match.group(0), line):
                    continue
                found.append((path, number, match.group(0)))
    return found


def main(argv):
    if len(argv) > 1:
        print(__doc__.strip().split('\n\n')[1], file=sys.stderr)
        return 2
    root = Path(argv[0] if argv else Path(__file__).resolve().parents[1])
    try:
        found = findings(root)
    except OSError as error:
        print(f'legacy-names: {error}', file=sys.stderr)
        return 2
    for path, number, name in found:
        print(f'{path}:{number}: {name}')
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
