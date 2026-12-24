"""Checks for tools/legacy-names.py, the reference-only scan for pre-rename names."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sandbox_profile import test_setting

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools/legacy-names.py'
# The old names are assembled here so that this file shows what each case covers.
OLD = {
    'reference': 'sandbox' + '-container',
    'prefix': 'SANDBOX' + '_CONTAINER_NETWORK',
    'wrapper': 'claude' + '-container',
    'wrapper prefix': 'PI' + '_CONTAINER_YOLO',
    'bypass': 'CODEX' + '_YOLO',
    'machine': '`sand' + 'boxes`',
    'distribution': 'podman-sand' + 'boxes',
    'path': '/opt/sandbox' + '-egress',
    'mirror file': '.sandbox' + '-mirrors.json',
    'shared variable': 'SANDBOX' + '_TEST_TMPDIR',
    'chain': 'SANDBOX' + '-EGRESS',
    'option': '--container' + '-setup',
    'tag': 'sandbox' + '-ref-59',
    'image': 'localhost/claude' + '-code',
    'home': '/codex' + '-home',
    'after an escape': '\\nSANDBOX' + '_QUALIFICATION_OK',
}


class LegacyNames(unittest.TestCase):
    def setUp(self):
        parent = test_setting('TEST_TMPDIR')
        self.tmp = tempfile.TemporaryDirectory(prefix='hull-legacy-', dir=parent)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
        subprocess.run(['git', '-C', str(self.root), 'add', path], check=True)

    def run_tool(self):
        return subprocess.run([sys.executable, '-I', str(TOOL), str(self.root)], capture_output=True, text=True,
                              timeout=60)

    def test_each_old_name_is_reported_with_its_line(self):
        for case, name in OLD.items():
            with self.subTest(case=case):
                self.write('docs/guide.md', f'first line\nuse {name} here\n')
                result = self.run_tool()
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn('docs/guide.md:2: ', result.stdout)

    def test_new_names_prose_and_internal_identifiers_pass(self):
        self.write('docs/guide.md', 'hull-core, HULL_CORE_NETWORK, --hull-setup, /opt/hull-egress, hull-ref-1, '
                                    '`hull` machine, a sandbox session, sandbox-derived budgets, '
                                    'persist-sandbox-data-on-host, WRAPPER_HOST_SANDBOX_DIR, host_sandbox_dir, '
                                    'tests/sandbox_profile.py, D:\\Workspace\\sand' + 'boxes\\hull-core\n')
        result = self.run_tool()
        self.assertEqual((result.returncode, result.stdout), (0, ''), result.stderr)

    def test_history_is_not_scanned(self):
        tag = OLD['tag']
        self.write('openspec/changes/archive/2026-01-01-old/proposal.md', tag + '\n')
        self.write('openspec/changes/active-change/design.md', tag + '\n')
        self.write('openspec/workspace-history/changes/2026-01-01-workspace-old/proposal.md', tag + '\n')
        self.write('docs/validation.md', tag + '\n')
        self.write('CHANGELOG.md', '# Changelog\n\n## [Unreleased]\n\n- hull names\n\n## [0.1.0] - 2026-06-30\n\n- '
                   + tag + '\n')
        self.write('docs/network-contract.md', '| Wrapper | Contract adoption | Real enforcement |\n| --- | --- | --- |\n'
                   f'| Claude | Adopted `{tag}` | `{tag}` modes passed |\n\nAfter the table.\n')
        result = self.run_tool()
        self.assertEqual((result.returncode, result.stdout), (0, ''), result.stderr)

    def test_unreleased_changelog_and_text_after_the_table_are_scanned(self):
        tag = OLD['tag']
        self.write('CHANGELOG.md', '# Changelog\n\n## [Unreleased]\n\n- ' + tag + '\n')
        self.write('docs/network-contract.md', '| Wrapper | Contract adoption |\n| --- | --- |\n| Pi | x |\n\n' + tag + '\n')
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn('CHANGELOG.md:5: ', result.stdout)
        self.assertIn('docs/network-contract.md:5: ', result.stdout)

    def test_deliberate_citation_and_the_same_name_elsewhere(self):
        option = OLD['option']
        self.write('tests/test_launcher.py', f"OLD_OPTION = '{option}'\nother = '{option}'\n")
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.splitlines(), ['tests/test_launcher.py:2: ' + OLD['option'][:12]])

    def test_naming_spec_citation_and_the_same_name_elsewhere(self):
        image = OLD['image']
        self.write('openspec/specs/product-naming/spec.md',
                   f'- **THEN** the image is `localhost/hull-amber`, not `{image}`\n'
                   f'- **THEN** the image `{image}` is still used\n')
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.splitlines(), ['openspec/specs/product-naming/spec.md:2: ' + image])

    def test_container_launcher_citation_matches_wrapper_scenario_and_reports_another_line(self):
        option = OLD['option']
        self.write('openspec/specs/container-launcher/spec.md',
                   f'- **WHEN** an operator runs `hull-amber {option}`\n'
                   f'- **THEN** the session receives `{option}` as its argument\n'
                   f'- **WHEN** another line has `{option}` elsewhere\n')
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.splitlines(),
                         ['openspec/specs/container-launcher/spec.md:3: ' + OLD['option'][:12]])

    def test_untracked_files_and_binary_files_are_ignored(self):
        (self.root / 'scratch.txt').write_text(OLD['reference'] + '\n')
        self.write('image.bin', '\0' + OLD['reference'])
        result = self.run_tool()
        self.assertEqual((result.returncode, result.stdout), (0, ''), result.stderr)

    def test_not_a_checkout(self):
        with tempfile.TemporaryDirectory(dir=test_setting('TEST_TMPDIR')) as empty:
            result = subprocess.run([sys.executable, '-I', str(TOOL), empty], capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 2)
        self.assertIn('legacy-names:', result.stderr)


if __name__ == '__main__':
    unittest.main()
