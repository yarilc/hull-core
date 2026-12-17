"""Unit tests for the toolchain kit packager and smoke record check."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sandbox_profile import test_setting  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]
KIT_TEMPLATE = REPO_ROOT / 'toolchain-kit'
PACKAGER_PATH = KIT_TEMPLATE / '.github/scripts/package_kit.py'
FULL_SHA = __import__('re').compile(r'uses: [^@\s]+@[0-9a-f]{40}(?:\s|$)')


def load_packager():
    spec = importlib.util.spec_from_file_location('kit_package_release', PACKAGER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


packager = load_packager()

GIT_IDENTITY = ['-c', 'user.email=kit@example.invalid', '-c', 'user.name=Kit Test', '-c', 'commit.gpgsign=false']


def git(repo, *args):
    return subprocess.run(['git', *GIT_IDENTITY, *args], cwd=repo, check=True, capture_output=True,
                          text=True).stdout.strip()


def write(repo, rel, content, mode=None):
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        path.write_bytes(content)
    else:
        path.write_text(content, encoding='utf-8')
    if mode is not None:
        path.chmod(mode)


INSTALL = ('Download `demo-toolchain-v1.0.0.tar.gz` from '
           'https://github.com/example/demo-toolchain/releases/download/v1.0.0/ and extract it.\n')


def make_kit(base, *, config=None, extra=None):
    repo = base / 'demo-toolchain'
    files = {
        'VERSION': '1.0.0\n',
        'LICENSE': 'MIT License\n',
        'CHANGELOG.md': '# Changelog\n\n## [1.0.0] - 2026-12-11\n\n### Added\n\n- Go 1.27.5.\n',
        'README.md': ('# demo-toolchain\n\nBuild with [build.sh](build.sh), see [recipes](recipes/) and the '
                      '[validation log](docs/validation.md#results) and [tests](tests/).\n\n' + INSTALL),
        'AGENTS.md': '# Maintainer guidance\n',
        'CLAUDE.md': '@AGENTS.md\n',
        'build.ps1': 'Write-Output "build"\n',
        'recipes/go.x86_64.json': '{}\n',
        'docs/validation.md': '# Validation\n\n## Results\n',
        'tests/smoke-demo.sh': '#!/usr/bin/env bash\n',
        'tests/test_release.py': '# test\n',
        'openspec/specs/x/spec.md': '# spec\n',
        'tools/lock.sh': '#!/bin/sh\n',
        'tools/machine_lease.py': '# lease\n',
        '.github/workflows/ci.yml': 'name: CI\n',
        '.claude/skills/x/SKILL.md': '# skill\n',
        '.gitignore': '*.pyc\n',
        '.gitattributes': '* text=auto eol=lf\n',
    }
    files.update(extra or {})
    for rel, content in files.items():
        write(repo, rel, content)
    write(repo, 'build.sh', '#!/usr/bin/env bash\necho build\n', 0o755)
    release = {'name': 'demo-toolchain', 'smoke': ['tests/smoke-demo.sh']}
    release.update(config or {})
    write(repo, 'release.json', json.dumps(release) + '\n')
    subprocess.run(['git', 'init', '-q', str(repo)], check=True)
    git(repo, 'remote', 'add', 'origin', 'git@github.com:example/demo-toolchain.git')
    git(repo, 'add', '-A')
    git(repo, 'commit', '-qm', 'kit')
    return repo


def members(archive):
    if archive.suffix == '.zip':
        with zipfile.ZipFile(archive) as zf:
            return {info.filename: (zf.read(info), (info.external_attr >> 16) & 0o777) for info in zf.infolist()}
    with tarfile.open(archive, 'r:gz') as tar:
        return {info.name: (tar.extractfile(info).read(), info.mode) for info in tar.getmembers()}


class KitPackagingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='kit-pkg-', dir=test_setting('TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)

    def package(self, repo, name='out', **kwargs):
        return packager.package_release(repo, self.base / name, source_date_epoch=1796942969, **kwargs)

    def test_payload_excludes_maintenance_trees_and_archives_match(self):
        repo = make_kit(self.base)
        result = self.package(repo)
        self.assertEqual(result['files'], ['CHANGELOG.md', 'LICENSE', 'README.md', 'VERSION', 'build.ps1',
                                           'build.sh', 'recipes/go.x86_64.json'])
        tar_members = members(result['tarball'])
        zip_members = members(result['zipfile'])
        self.assertEqual(tar_members, zip_members)
        self.assertEqual(tar_members['demo-toolchain-v1.0.0/build.sh'][1], 0o755)
        self.assertEqual(tar_members['demo-toolchain-v1.0.0/build.ps1'][1], 0o644)
        sums = result['checksums'].read_text(encoding='utf-8')
        for artifact in (result['tarball'], result['zipfile']):
            digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
            self.assertIn(f'{digest}  {artifact.name}\n', sums)

    def test_packaging_is_reproducible(self):
        repo = make_kit(self.base)
        first = self.package(repo, 'one')
        second = self.package(repo, 'two')
        self.assertEqual(first['checksums'].read_bytes(), second['checksums'].read_bytes())
        self.assertEqual(first['tarball'].read_bytes(), second['tarball'].read_bytes())
        self.assertEqual(first['zipfile'].read_bytes(), second['zipfile'].read_bytes())

    def test_include_and_exclude(self):
        repo = make_kit(self.base, config={'include': ['tools/machine_lease.py'], 'exclude': ['build.ps1']})
        files = self.package(repo)['files']
        self.assertIn('tools/machine_lease.py', files)
        self.assertNotIn('tools/lock.sh', files)
        self.assertNotIn('build.ps1', files)

    def test_build_script_reference_to_excluded_file_fails(self):
        cases = {
            'literal path': {'build.sh': '#!/usr/bin/env bash\npython3 "$kit/tools/lock.sh"\n'},
            'backslash path': {'build.ps1': "& (Join-Path $kit 'tools\\lock.sh')\n"},
            'quoted directory and name': {'build.ps1': "$a = Join-Path (Join-Path $kit 'tools') 'lock.sh'\n"},
        }
        for label, extra in cases.items():
            with self.subTest(label):
                base = self.base / label.replace(' ', '-')
                base.mkdir()
                repo = make_kit(base, extra=extra)
                if 'build.sh' in extra:
                    (repo / 'build.sh').write_text(extra['build.sh'], encoding='utf-8')
                    git(repo, 'commit', '-qam', 'reference')
                with self.assertRaisesRegex(packager.PackagingError, r'left out of the release payload.*tools/lock\.sh'):
                    packager.package_release(repo, base / 'out', source_date_epoch=1796942969)

    def test_build_script_reference_kept_by_include(self):
        repo = make_kit(self.base, config={'include': ['tools/lock.sh']},
                        extra={'build.ps1': "$a = Join-Path (Join-Path $kit 'tools') 'lock.sh'\n"})
        self.assertIn('tools/lock.sh', self.package(repo)['files'])

    def test_unrelated_names_are_not_references(self):
        repo = make_kit(self.base, extra={'build.ps1': "$tools = 'podman'\n# see the lock file\n"})
        self.assertNotIn('tools/lock.sh', self.package(repo)['files'])

    def test_include_cannot_publish_release_metadata(self):
        repo = make_kit(self.base, config={'include': ['release-smoke.json']},
                        extra={'release-smoke.json': '{}\n'})
        self.assertNotIn('release-smoke.json', self.package(repo)['files'])

    def test_explicit_and_directory_includes_cannot_publish_private_records(self):
        for source in ('docs/validation.md', 'docs/'):
            with self.subTest(include=source):
                base = self.base / source.replace('/', '-')
                base.mkdir()
                repo = make_kit(base, config={'include': [source, 'AGENTS.md', 'CLAUDE.md']})
                result = packager.package_release(repo, base / 'out')
                for archive in (result['tarball'], result['zipfile']):
                    payload = {name.split('/', 1)[1] for name in members(archive)}
                    self.assertTrue({'docs/validation.md', 'AGENTS.md', 'CLAUDE.md'}.isdisjoint(payload))

    def test_build_reference_to_a_forbidden_record_fails_even_with_an_include(self):
        for source in ('docs/validation.md', 'AGENTS.md', 'CLAUDE.md'):
            with self.subTest(record=source):
                base = self.base / source.replace('/', '-')
                base.mkdir()
                repo = make_kit(base, config={'include': [source]},
                               extra={'build.ps1': f'Get-Content "{source}"\n'})
                with self.assertRaisesRegex(packager.PackagingError, 'forbidden repository records') as ctx:
                    packager.package_release(repo, base / 'out')
                self.assertIn(source, str(ctx.exception))
                self.assertIn('Separate the build input', str(ctx.exception))
                self.assertFalse((base / 'out').exists())

    def test_include_without_match_fails(self):
        repo = make_kit(self.base, config={'include': ['tools/missing.py']})
        with self.assertRaisesRegex(packager.PackagingError, 'matches no tracked file'):
            self.package(repo)

    def test_links_outside_payload_are_pinned_to_the_commit(self):
        repo = make_kit(self.base)
        result = self.package(repo)
        head = git(repo, 'rev-parse', 'HEAD')
        readme = members(result['tarball'])['demo-toolchain-v1.0.0/README.md'][0].decode()
        self.assertIn('](build.sh)', readme)
        self.assertIn('](recipes/)', readme)
        self.assertIn(f'](https://github.com/example/demo-toolchain/blob/{head}/docs/validation.md#results)', readme)
        self.assertIn(f'](https://github.com/example/demo-toolchain/tree/{head}/tests)', readme)

    def test_broken_links_fail(self):
        for target in ('missing.md', 'docs/validation.md#nowhere', '../outside.md'):
            with self.subTest(target=target):
                base = self.base / hashlib.sha256(target.encode()).hexdigest()[:8]
                base.mkdir()
                repo = make_kit(base, extra={'README.md': f'# kit\n\n[x]({target})\n\n{INSTALL}'})
                with self.assertRaises(packager.PackagingError) as raised:
                    packager.package_release(repo, base / 'out', source_date_epoch=1796942969)
                self.assertIn('README.md', str(raised.exception))

    def test_crlf_and_metadata_errors(self):
        repo = make_kit(self.base, extra={'recipes/go.x86_64.json': '{}\r\n'})
        with self.assertRaisesRegex(packager.PackagingError, 'CRLF'):
            self.package(repo)
        self.assertEqual(packager.main(['--root', str(repo), '--check-tag', 'v1.0.1']), 1)
        self.assertEqual(packager.main(['--root', str(repo), '--check-tag', 'v1.0.0']), 0)
        write(repo, 'release.json', '{"name": "demo-toolchain", "smoke": []}\n')
        self.assertEqual(packager.main(['--root', str(repo), '--check-version']), 1)

    def readme_check(self, readme, version='1.0.0'):
        repo = make_kit(self.base, extra={'README.md': readme, 'VERSION': f'{version}\n',
                                         'CHANGELOG.md': f'# Changelog\n\n## [{version}]\n\n- Release.\n'})
        return packager.main(['--root', str(repo), '--check-version']), repo

    def test_readme_naming_both_archives_of_version_passes(self):
        readme = ('# kit\n\n```sh\ncurl -fLO https://github.com/example/demo-toolchain/releases/download/v1.1.0/'
                  'demo-toolchain-v1.1.0.tar.gz\n```\n\nOn Windows, use `demo-toolchain-v1.1.0.zip`.\n')
        status, repo = self.readme_check(readme, '1.1.0')
        self.assertEqual(status, 0)
        self.assertIn('demo-toolchain-v1.1.0/README.md', members(self.package(repo)['tarball']))

    def test_readme_naming_another_version_fails(self):
        cases = {
            'archive name': INSTALL + 'Then `demo-toolchain-v1.0.0.zip` on Windows.\n',
            'download path': ('Download `demo-toolchain-v1.1.0.tar.gz` from '
                              'https://github.com/example/demo-toolchain/releases/download/v1.0.0/.\n'),
        }
        for label, readme in cases.items():
            with self.subTest(label):
                base = self.base / label.replace(' ', '-')
                base.mkdir()
                repo = make_kit(base, extra={'README.md': readme, 'VERSION': '1.1.0\n'})
                with self.assertRaises(packager.PackagingError) as raised:
                    packager.package_release(repo, base / 'out', source_date_epoch=1796942969)
                self.assertRegex(str(raised.exception), r'README\.md names another release than VERSION 1\.1\.0: '
                                 r'.*demo-toolchain(?:-v|/releases/download/v)1\.0\.0')
                self.assertFalse((base / 'out').exists())
                self.assertEqual(packager.main(['--root', str(repo), '--check-version']), 1)

    def test_readme_naming_no_archive_of_version_fails(self):
        for readme in ('# kit\n\nClone the repository.\n',
                       '# kit\n\nSee https://github.com/example/demo-toolchain/releases/download/v1.0.0/.\n'):
            with self.subTest(readme=readme):
                base = self.base / hashlib.sha256(readme.encode()).hexdigest()[:8]
                base.mkdir()
                repo = make_kit(base, extra={'README.md': readme})
                with self.assertRaisesRegex(packager.PackagingError,
                                            r'README\.md names no release archive of VERSION 1\.0\.0'):
                    packager.check_readme_release(repo, 'demo-toolchain', '1.0.0')
                self.assertEqual(packager.main(['--root', str(repo), '--check-version']), 1)

    def test_readme_placeholders_and_other_projects_are_ignored(self):
        readme = (INSTALL + 'In general, the archive is `demo-toolchain-vX.Y.Z.tar.gz` under '
                  '`releases/download/vX.Y.Z/`. The engine comes from '
                  'https://github.com/containers/podman/releases/download/v7.5.0/podman-v7.5.0.tar.gz, '
                  'and `my-demo-toolchain-v0.9.0.tar.gz` is another kit.\n')
        status, _ = self.readme_check(readme)
        self.assertEqual(status, 0)

    def test_unit_test_selection(self):
        repo = make_kit(self.base, extra={'tests/test_build_sh.py': '# t\n', 'tests/host/test_x.py': '# t\n'})
        config = packager.read_config(repo)
        self.assertEqual(packager.unit_tests(repo, config), ['tests/test_build_sh.py', 'tests/test_release.py'])
        config['unit'] = ['tests/host/test_x.py']
        self.assertEqual(packager.unit_tests(repo, config), ['tests/host/test_x.py'])
        config['unit'] = ['tests/host/missing.py']
        with self.assertRaisesRegex(packager.PackagingError, 'not a tracked Python file'):
            packager.unit_tests(repo, config)

    def test_extract_notes(self):
        repo = make_kit(self.base)
        self.assertEqual(packager.extract_changelog_section(repo, '1.0.0'), '### Added\n\n- Go 1.27.5.\n')
        with self.assertRaisesRegex(packager.PackagingError, 'missing'):
            packager.extract_changelog_section(repo, '2.0.0')

    def test_privacy_checks_final_kit_notes_before_any_output(self):
        sentinel = 'sentinel-mailbox@invalid-contact.demo'
        repo = make_kit(self.base, extra={
            'CHANGELOG.md': f'# Changelog\n\n## [1.0.0]\n\n- Contact {sentinel}.\n',
        })
        with self.assertRaisesRegex(packager.PackagingError, 'personal mailbox at release-notes.md') as ctx:
            self.package(repo)
        self.assertNotIn(sentinel, str(ctx.exception))
        self.assertFalse((self.base / 'out').exists())

    def test_privacy_checks_the_actual_kit_zip(self):
        repo = make_kit(self.base, config={'exclude': ['docs/validation.md']})
        sentinel = b'C:\\Users\\sentinel-profile\\workspace\n'
        writestr = zipfile.ZipFile.writestr

        def zip_only(archive, member, data):
            if member.filename.endswith('/README.md'):
                data = sentinel
            return writestr(archive, member, data)

        with patch.object(zipfile.ZipFile, 'writestr', zip_only):
            with self.assertRaisesRegex(packager.PackagingError, 'personal profile path at README.md') as ctx:
                self.package(repo)
        self.assertNotIn(sentinel.decode().strip(), str(ctx.exception))
        self.assertEqual(list((self.base / 'out').iterdir()), [])


class SmokeRecordTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='kit-smoke-', dir=test_setting('TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        self.repo = make_kit(Path(self.tmp.name))
        self.candidate = git(self.repo, 'rev-parse', 'HEAD')

    def record(self, runs=None, version='1.0.0', commit_record=True):
        if runs is None:
            runs = [self.run_entry(arch) for arch in ('x86_64', 'aarch64')]
        write(self.repo, 'release-smoke.json', json.dumps({'version': version, 'runs': runs}) + '\n')
        if commit_record:
            git(self.repo, 'add', 'release-smoke.json')
            git(self.repo, 'commit', '-qm', 'Record smoke')

    def run_entry(self, arch, **overrides):
        entry = {'arch': arch, 'commit': self.candidate, 'date': '2026-12-12', 'operator': 'Operator',
                 'host': 'lab', 'tests': {'tests/smoke-demo.sh': 'pass'}}
        entry.update(overrides)
        return entry

    def assertRejected(self, pattern):
        with self.assertRaisesRegex(packager.PackagingError, pattern):
            packager.check_smoke(self.repo, 'v1.0.0')

    def test_valid_record(self):
        self.record()
        accepted = packager.check_smoke(self.repo, 'v1.0.0')
        self.assertEqual(sorted(accepted), ['aarch64', 'x86_64'])
        self.assertEqual(packager.main(['--root', str(self.repo), '--check-smoke', 'v1.0.0']), 0)

    def test_wrong_version(self):
        self.record(version='0.9.0')
        self.assertRejected('does not record version 1.0.0')

    def test_one_architecture_missing(self):
        self.record(runs=[self.run_entry('aarch64')])
        self.assertRejected('x86_64: no run recorded')

    def test_required_test_missing_or_failed(self):
        self.record(runs=[self.run_entry('x86_64'), self.run_entry('aarch64', tests={'tests/smoke-demo.sh': 'fail'})])
        self.assertRejected('aarch64: .*lacks a pass for tests/smoke-demo.sh')

    def test_code_changed_after_candidate(self):
        write(self.repo, 'recipes/go.x86_64.json', '{"changed": true}\n')
        git(self.repo, 'commit', '-qam', 'Change recipe')
        self.record()
        self.assertRejected('predates changes to recipes/go.x86_64.json')

    def test_candidate_not_an_ancestor(self):
        git(self.repo, 'checkout', '-qb', 'side')
        write(self.repo, 'VERSION', '1.0.0\n')
        git(self.repo, 'commit', '-q', '--allow-empty', '-m', 'side')
        side = git(self.repo, 'rev-parse', 'HEAD')
        git(self.repo, 'checkout', '-q', '-')
        self.record(runs=[self.run_entry('x86_64', commit=side), self.run_entry('aarch64')])
        self.assertRejected('not an ancestor')

    def test_run_without_operator(self):
        self.record(runs=[self.run_entry('x86_64', operator=''), self.run_entry('aarch64')])
        self.assertRejected('without operator')

    def test_report_never_fails(self):
        self.assertEqual(packager.main(['--root', str(self.repo), '--report-smoke']), 0)


class KitWorkflowTests(unittest.TestCase):
    def test_actions_are_pinned_to_full_commit_shas(self):
        workflows = sorted((KIT_TEMPLATE / '.github/workflows').glob('*.yml'))
        self.assertEqual([path.name for path in workflows], ['ci.yml', 'release.yml'])
        for path in workflows:
            for line in path.read_text(encoding='utf-8').splitlines():
                if 'uses:' in line and not line.strip().startswith('#') and 'uses: ./' not in line:
                    with self.subTest(workflow=path.name, line=line.strip()):
                        self.assertRegex(line.strip() + '\n', FULL_SHA)

    def test_release_checks_smoke_before_publishing(self):
        text = (KIT_TEMPLATE / '.github/workflows/release.yml').read_text(encoding='utf-8')
        self.assertLess(text.index('--check-smoke'), text.index('gh release create'))
        self.assertIn('needs: verify', text)
        ci = (KIT_TEMPLATE / '.github/workflows/ci.yml').read_text(encoding='utf-8')
        self.assertIn('workflow_call', ci)
        self.assertIn('--report-smoke', ci)


if __name__ == '__main__':
    unittest.main()
