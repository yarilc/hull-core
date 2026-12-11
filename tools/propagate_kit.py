#!/usr/bin/env python3
"""Copy the shared toolchain kit files at a kit-ref tag into a kit checkout.

Usage: python3 -I tools/propagate_kit.py [--apply] KIT_DIR kit-ref-N

Without --apply it prints what would change. The kit's .github/ becomes the
tag's toolchain-kit/.github/ tree, and tests/test_reference_copy.py is
rendered from toolchain-kit/test_reference_copy.py.in with the tag, its commit
and the SHA-256 of every copied file. The kit tree must be clean.
"""
import argparse
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TAG_RE = re.compile(r'kit-ref-[1-9][0-9]*')


def git(cwd, *args, binary=False):
    result = subprocess.run(['git', *args], cwd=cwd, capture_output=True)
    if result.returncode != 0:
        raise SystemExit(f'propagate_kit: git {" ".join(args)} failed: {result.stderr.decode().strip()}')
    return result.stdout if binary else result.stdout.decode().strip()


def tag_files(tag):
    names = git(ROOT, 'ls-tree', '-r', '--name-only', tag, '--', 'toolchain-kit/.github').splitlines()
    return {name.removeprefix('toolchain-kit/'): git(ROOT, 'show', f'{tag}:{name}', binary=True) for name in names}


def render(tag, commit, files):
    template = git(ROOT, 'show', f'{tag}:toolchain-kit/test_reference_copy.py.in', binary=True).decode()
    manifest = '\n'.join(f'    "{rel}": "{hashlib.sha256(data).hexdigest()}",'
                         for rel, data in sorted(files.items()))
    return template.replace('@TAG@', tag).replace('@COMMIT@', commit).replace('@MANIFEST@', manifest)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('kit', type=Path)
    parser.add_argument('tag')
    args = parser.parse_args(argv)
    if not TAG_RE.fullmatch(args.tag):
        raise SystemExit('propagate_kit: the tag must be kit-ref-N')
    if git(ROOT, 'cat-file', '-t', args.tag) != 'tag':
        raise SystemExit(f'propagate_kit: {args.tag} is not an annotated tag here')
    kit = args.kit.resolve()
    if git(kit, 'status', '--porcelain'):
        raise SystemExit(f'propagate_kit: {kit} has uncommitted changes')
    commit = git(ROOT, 'rev-parse', f'{args.tag}^{{commit}}')
    files = tag_files(args.tag)
    wanted = {f'.github/{rel.removeprefix(".github/")}': data for rel, data in files.items()}
    wanted['tests/test_reference_copy.py'] = render(args.tag, commit, files).encode()
    current = {str(p.relative_to(kit)) for p in (kit / '.github').rglob('*') if p.is_file()} if (kit / '.github').is_dir() else set()
    for rel in sorted(current - set(wanted)):
        print(f'remove {rel}')
    for rel, data in sorted(wanted.items()):
        path = kit / rel
        if not path.is_file() or path.read_bytes() != data:
            print(f'write  {rel}')
    if not args.apply:
        print('dry run: pass --apply to write')
        return 0
    if (kit / '.github').is_dir():
        shutil.rmtree(kit / '.github')
    for rel, data in wanted.items():
        path = kit / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        if rel.endswith('.py') and rel.startswith('.github/scripts/'):
            path.chmod(0o755)
    print(f'{kit.name}: adopted {args.tag} ({commit[:12]})')
    return 0


if __name__ == '__main__':
    sys.exit(main())
