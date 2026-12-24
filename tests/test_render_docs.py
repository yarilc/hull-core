"""Reference-only tests for docs/templates/ and tools/render_docs.py."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools/render_docs.py'

LINK_RE = re.compile(r'\[[^\]]+\]\(([^)]+)\)')
HEADING_RE = re.compile(r'^#{1,6}\s+(.*)$', re.M)
TOOL_PACKAGES = {'bwrap': 'bubblewrap', 'rg': 'ripgrep', 'nano': 'nano', 'jq': 'jq'}


def load_tool():
    spec = importlib.util.spec_from_file_location('render_docs_tool', TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_quiet(tool, argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = tool.main(argv)
    return code, out.getvalue(), err.getvalue()


def github_slug(heading):
    # GitHub Flavored Markdown anchor slugging: lowercase, strip inline formatting
    # and punctuation except hyphens/spaces, then spaces -> '-'.
    text = heading.strip().lower()
    text = text.replace('`', '')
    text = re.sub(r'[^a-z0-9 _-]', '', text)
    return text.replace(' ', '-')


def file_slugs(path):
    counts = {}
    slugs = set()
    for match in HEADING_RE.finditer(path.read_text(encoding='utf-8')):
        base = github_slug(match.group(1))
        seen = counts.get(base, 0)
        counts[base] = seen + 1
        slugs.add(base if seen == 0 else f'{base}-{seen}')
    return slugs


class RenderDocsTests(unittest.TestCase):
    def setUp(self):
        self.tool = load_tool()
        self.ap = self.tool._agent_profile()
        self.templates = self.tool.load_templates_from_dir(ROOT)
        self.help_templates = self.tool.load_help_templates(ROOT)

    def test_templates_contain_no_agent_identifiers(self):
        identifiers = set(self.ap.load(ROOT / self.ap.PROFILE).identifiers)
        identifiers.update(self.ap.load(ROOT / 'tests/fixtures/agent/profile.json').identifiers)
        for path in sorted(ROOT.parent.glob('*/' + self.ap.PROFILE)):
            identifiers.update(json.loads(path.read_text(encoding='utf-8'))['identifiers'])
        pattern = re.compile('|'.join(map(re.escape, sorted(identifiers))), re.IGNORECASE)
        hits = []
        for name, text in (*self.templates.items(), *self.help_templates.items()):
            for lineno, line in enumerate(text.splitlines(), 1):
                if pattern.search(line):
                    hits.append(f'{name}:{lineno}: {line}')
        self.assertEqual([], hits)

    def test_security_tool_sentence_holds_for_every_image(self):
        checkouts = [ROOT]
        for profile_path in sorted(ROOT.parent.glob('*/' + self.ap.PROFILE)):
            repo = profile_path.parent.parent
            if repo.resolve() != ROOT.resolve() and (repo / 'Containerfile').is_file():
                checkouts.append(repo)
        for repo in checkouts:
            with self.subTest(checkout=repo.name):
                _, profile, notes = self.tool.load_target_inputs(repo)
                rendered = self.tool.render_all(
                    self.templates, profile, notes=notes, reference_tag='hull-ref-50',
                    is_reference=repo.resolve() == ROOT.resolve(),
                )
                security = rendered['docs/security.md']
                heading = '## Included Tools & Image Pinning\n'
                self.assertIn(heading, security)
                section = security.split(heading, 1)[1].split('\n## ', 1)[0]

                containerfile = (repo / 'Containerfile').read_text(encoding='utf-8')
                if 'no npm package' in section:
                    self.assertNotIn('npm install', containerfile)

                self.assertIn('install --no-install-recommends -y', containerfile)
                apt_step = containerfile.split('install --no-install-recommends -y', 1)[1].split('&&', 1)[0]
                container_packages = set(apt_step.replace('\\', ' ').split())
                match = re.search(r'\bbundles\b(.*?)\binstalled from\b', section, re.S)
                self.assertIsNotNone(match)
                for tool in re.findall(r'`([^`]+)`', match.group(1)):
                    self.assertIn(tool, TOOL_PACKAGES, f'unknown tool {tool}')
                    self.assertIn(TOOL_PACKAGES[tool], container_packages)

                if 'EDITOR' in section or 'VISUAL' in section:
                    launcher = (ROOT / 'launcher/core.sh').read_text(encoding='utf-8')
                    self.assertIn('--env "EDITOR=nano"', launcher)
                    self.assertIn('--env "VISUAL=nano"', launcher)

    def test_reference_docs_match_templates_check(self):
        code, _, err = run_quiet(self.tool, ['--check', '--target', str(ROOT), '--templates', str(ROOT)])
        self.assertEqual(0, code, err)
        with tempfile.TemporaryDirectory(prefix='render-docs-check-') as tmp:
            copy = Path(tmp) / 'ref'
            (copy / 'agent').mkdir(parents=True)
            shutil.copy2(ROOT / 'agent/profile.json', copy / 'agent/profile.json')
            if (ROOT / 'agent/readme-notes.md').is_file():
                shutil.copy2(ROOT / 'agent/readme-notes.md', copy / 'agent/readme-notes.md')
            shutil.copy2(ROOT / 'agent/help.txt', copy / 'agent/help.txt')
            shutil.copytree(ROOT / 'docs/templates', copy / 'docs/templates')
            code, _, err = run_quiet(self.tool, ['--target', str(copy), '--templates', str(copy)])
            self.assertEqual(0, code, err)
            code, _, err = run_quiet(self.tool, ['--check', '--target', str(copy), '--templates', str(copy)])
            self.assertEqual(0, code, err)
            (copy / 'docs/macos.md').write_text('# stale\n', encoding='utf-8')
            code, _, err = run_quiet(self.tool, ['--check', '--target', str(copy), '--templates', str(copy)])
            self.assertEqual(1, code)
            self.assertIn('docs/macos.md', err)

    def reference_copy(self, tmp):
        copy = Path(tmp) / 'ref'
        (copy / 'agent').mkdir(parents=True)
        for name in ('agent/profile.json', 'agent/help.txt'):
            shutil.copy2(ROOT / name, copy / name)
        shutil.copytree(ROOT / 'docs/templates', copy / 'docs/templates')
        return copy

    def check(self, copy):
        return run_quiet(self.tool, ['--check', '--target', str(copy), '--templates', str(copy)])

    def test_help_files_are_rendered_and_checked(self):
        with tempfile.TemporaryDirectory(prefix='render-help-') as tmp:
            copy = self.reference_copy(tmp)
            code, _, err = run_quiet(self.tool, ['--target', str(copy), '--templates', str(copy)])
            self.assertEqual(0, code, err)
            topics = sorted(path.name for path in (copy / 'help').iterdir())
            self.assertEqual(['acl.txt', 'cache.txt', 'main.txt', 'mirror.txt', 'netlog.txt', 'toolchain.txt'], topics)
            for name in topics:
                text = (copy / 'help' / name).read_text(encoding='ascii')
                self.assertNotIn('Generated', text)
                self.assertTrue(text.endswith('\n') and not text.endswith('\n\n'), name)
                self.assertEqual((ROOT / 'help' / name).read_text(encoding='ascii'), text)
            self.assertEqual(0, self.check(copy)[0])
            (copy / 'help/toolchain.txt').write_text('stale\n', encoding='ascii')
            code, _, err = self.check(copy)
            self.assertEqual(1, code)
            self.assertIn('help/toolchain.txt', err)
            self.assertNotIn('help/main.txt', err)
            (copy / 'help/toolchain.txt').unlink()
            code, _, err = self.check(copy)
            self.assertEqual(1, code)
            self.assertIn('help/toolchain.txt', err)

    def test_agent_help_is_inserted_after_the_common_variables(self):
        with tempfile.TemporaryDirectory(prefix='render-help-agent-') as tmp:
            copy = self.reference_copy(tmp)
            (copy / 'agent/help.txt').write_text('  SYNTHETIC_VARIABLE  synthetic text\n', encoding='ascii')
            self.assertEqual(0, run_quiet(self.tool, ['--target', str(copy), '--templates', str(copy)])[0])
            text = (copy / 'help/main.txt').read_text(encoding='ascii')
            self.assertLess(text.index('_READONLY_STATE'), text.index('SYNTHETIC_VARIABLE'))
            self.assertLess(text.index('SYNTHETIC_VARIABLE'), text.index('Restricted use needs'))
            code, _, err = self.check(copy)
            self.assertEqual(0, code, err)
            (copy / 'agent/help.txt').write_text('  CHANGED  other text\n', encoding='ascii')
            code, _, err = self.check(copy)
            self.assertEqual(1, code)
            self.assertIn('help/main.txt', err)

    def test_agent_help_rejects_carriage_returns_and_non_ascii(self):
        with tempfile.TemporaryDirectory(prefix='render-help-bad-') as tmp:
            copy = self.reference_copy(tmp)
            for data, reason in ((b'line\r\n', 'carriage return'), ('caf\u00e9\n'.encode(), 'non-ASCII')):
                with self.subTest(reason=reason):
                    (copy / 'agent/help.txt').write_bytes(data)
                    code, _, err = run_quiet(self.tool, ['--target', str(copy), '--templates', str(copy)])
                    self.assertEqual(1, code)
                    self.assertIn('agent/help.txt', err)
                    self.assertIn(reason, err)
            (copy / 'agent/help.txt').unlink()
            code, _, err = run_quiet(self.tool, ['--target', str(copy), '--templates', str(copy)])
            self.assertEqual(1, code)
            self.assertIn('agent/help.txt', err)

    def test_provider_wrapper_help_lists_hosts_and_mode(self):
        for name, provider in (('agent', True), ('shell-agent', False)):
            with self.subTest(fixture=name):
                profile = self.ap.load(ROOT / 'tests/fixtures' / name / 'profile.json')
                agent_help = (ROOT / 'tests/fixtures' / name / 'help.txt').read_text(encoding='ascii')
                rendered = self.tool.render_help(self.help_templates, profile, agent_help=agent_help)
                text = rendered['help/main.txt']
                self.assertEqual(provider, 'Allowed hosts:' in text)
                self.assertEqual(provider, f'to {profile.default_mode} mode' in text and provider)
                self.assertIn('Sessions default\nto ' + profile.default_mode + ' mode.', text)
                self.assertNotIn('{{', text)
                self.assertNotIn('@', text)

    def test_fixture_help_files_match_the_renderer(self):
        # The shared tests print these committed copies; they have no renderer in a sibling wrapper.
        for name in ('agent', 'shell-agent'):
            with self.subTest(fixture=name):
                fixture = ROOT / 'tests/fixtures' / name
                profile = self.ap.load(fixture / 'profile.json')
                rendered = self.tool.render_help(self.help_templates, profile,
                                                 agent_help=(fixture / 'help.txt').read_text(encoding='ascii'))
                for rel, text in rendered.items():
                    self.assertEqual(text, (fixture / rel).read_text(encoding='ascii'), rel)
                self.assertEqual(sorted(rendered), sorted(f'help/{p.name}' for p in (fixture / 'help').iterdir()))

    def test_topic_help_names_every_subcommand_and_its_guide(self):
        expected = {
            'toolchain': (('add <recipe.json>', 'check <recipe.json>', 'list', 'remove <name>', 'verify [<name>]', 'restore [<name>]', 'help'),
                          'docs/toolchains.md', 'TOOLCHAINS_DIR'),
            'mirror': (('add <profile.json>', 'list', 'remove <name>', 'verify [<name>]', 'help'),
                       'docs/mirrors.md', '.hull-mirrors.json'),
            'acl': (('add <rule>', 'list', 'remove <id>', 'help', 'https://<host>[:<port>]/<prefix>',
                     'github.com/<owner>/<repo>', 'hull-fetch'), 'docs/mirrors.md', 'hull-acl'),
            'netlog': (('--follow', '--session <n>', '--json', 'help'), 'docs/mirrors.md', 'Examples:'),
            'cache': (('list [--json]', 'prune <targets...>', '--project', '--all-projects', '--orphaned',
                       '--mirror', '--scratch', '--netlog', '--all', '--older-than <days>', '--dry-run',
                       '--json', 'help'), 'docs/security.md', 'Examples:'),
        }
        main = (ROOT / 'help/main.txt').read_text(encoding='ascii')
        for topic, (items, guide, marker) in expected.items():
            with self.subTest(topic=topic):
                text = (ROOT / f'help/{topic}.txt').read_text(encoding='ascii')
                self.assertTrue(text.startswith(f'Usage: <wrapper> --hull-{topic} '), text[:60])
                for item in items:
                    self.assertIn(item, text)
                self.assertIn(guide, text)
                self.assertIn(marker, text)
                self.assertIn('Examples:', text)
                self.assertIn(f'details: --hull-{topic} help', main)
        # Subcommands and options named in the module usage lines are documented.
        for module, topic in (('toolchains', 'toolchain'), ('mirrors', 'mirror'), ('acl', 'acl'),
                              ('netlog', 'netlog'), ('cache', 'cache')):
            usage = re.search(r"^USAGE = '([^']*)'", (ROOT / f'setup/{module}.py').read_text(), re.M).group(1)
            text = (ROOT / f'help/{topic}.txt').read_text(encoding='ascii')
            for word in re.findall(r'(?<![<\w-])(?:--)?[a-z][a-z-]*(?![\w>-])', usage.split('--hull-' + topic, 1)[1]):
                self.assertIn(word, text, f'{module}: {word}')

    def test_reference_readme_is_concise_and_complete(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        lines = readme.splitlines()
        self.assertLessEqual(len(lines), 160)
        for expected in (
            'brew update && brew install podman',
            'hull',
            '/Users',
            '/Volumes',
            'export PATH="$HOME/.local/bin:$PATH"',
            './hull-core.sh --hull-setup',
            '.\\hull-core.ps1 --hull-install',
            'offline',
            'Reference Role',
            'docs/linux.md',
            'docs/macos.md',
            'docs/windows.md',
            'docs/toolchains.md',
            'docs/mirrors.md',
            'docs/security.md',
        ):
            self.assertIn(expected, readme)

    def test_render_fixture_agent_profile_with_and_without_notes(self):
        profile = self.ap.load(ROOT / 'tests/fixtures/agent/profile.json')
        rendered = self.tool.render_all(
            self.templates,
            profile,
            notes='## Fixture Agent Notes\n\nCustom tip for fixture agent.\n',
            reference_tag='hull-ref-50',
            is_reference=False,
        )
        self.assertEqual(
            {'README.md', 'docs/linux.md', 'docs/macos.md', 'docs/windows.md',
             'docs/toolchains.md', 'docs/mirrors.md', 'docs/security.md'},
            set(rendered),
        )
        readme = rendered['README.md']
        self.assertLessEqual(len(readme.splitlines()), 160)
        self.assertIn('fixture-agent --hull-shell -c', readme)
        self.assertIn('`provider`', readme)
        self.assertIn('Remote inference sends prompts', readme)
        self.assertIn('hull-ref-50', readme)
        self.assertIn('Custom tip for fixture agent.', readme)
        for item in profile.auth.values():
            for host in item['hosts']:
                self.assertIn(f'`{host}`', readme)
        self.assertIn('fixture-agent --hull-git-worktree --hull-shell', rendered['docs/security.md'])
        self.assertIn(profile.approval_bypass_env, rendered['docs/security.md'])
        self.assertIn(profile.credential_envs[0], rendered['docs/windows.md'])
        # Without notes, there must be no triple blank lines.
        rendered_no_notes = self.tool.render_all(
            self.templates, profile, notes='', reference_tag='hull-ref-50', is_reference=False
        )
        self.assertNotIn('\n\n\n', rendered_no_notes['README.md'])
        self.assertNotIn('Custom tip', rendered_no_notes['README.md'])

    def test_title_tagline_and_affiliation_notice(self):
        # rename-to-hull D4: the README names the product; a wrapper's README names its harness and vendor.
        agent = self.ap.load(ROOT / 'tests/fixtures/agent/profile.json')
        shell = self.ap.load(ROOT / 'tests/fixtures/shell-agent/profile.json')
        readme = self.tool.render_all(self.templates, agent, notes='', reference_tag='hull-ref-50',
                                      is_reference=False)['README.md']
        lines = readme.splitlines()
        self.assertEqual(lines[1], '# ' + agent.name)
        self.assertIn('Hardened Unprivileged Landlock Launcher for ' + agent.harness['name'] + '.', readme)
        notice = [line for line in lines if 'not affiliated with or endorsed by' in line]
        self.assertEqual(len(notice), 1)
        self.assertIn(agent.harness['vendor'], notice[0])
        self.assertIn(f"({agent.harness['name']})", readme)
        self.assertIsNone(shell.harness)
        readme = self.tool.render_all(self.templates, shell, notes='', reference_tag='hull-ref-50',
                                      is_reference=False)['README.md']
        self.assertEqual(readme.splitlines()[1], '# ' + shell.name)
        self.assertNotIn('not affiliated', readme)
        self.assertNotIn('\n\n\n', readme)

    def test_render_preview_against_sibling_wrappers(self):
        siblings = [p.parent.parent for p in sorted(ROOT.parent.glob('*/' + self.ap.PROFILE))
                    if p.parent.parent.resolve() != ROOT.resolve()]
        if not siblings:
            self.skipTest('no sibling wrapper checkout next to hull-core')
        for repo in siblings:
            with self.subTest(wrapper=repo.name):
                raw = json.loads((repo / self.ap.PROFILE).read_text(encoding='utf-8'))
                if raw.get('auth') and 'harness' not in raw:
                    # A sibling that has not yet adopted hull-ref-1 lacks the harness metadata it requires.
                    self.skipTest(f'{repo.name} has not adopted a release with harness metadata')
                _, profile, notes = self.tool.load_target_inputs(repo)
                rendered = self.tool.render_all(
                    self.templates, profile, notes=notes, reference_tag='hull-ref-50', is_reference=False
                )
                self.assertLessEqual(len(rendered['README.md'].splitlines()), 160)
                for rel, text in rendered.items():
                    self.assertNotIn('\r', text, rel)
                    self.assertIsNone(self.tool.PLACEHOLDER_RE.search(text), rel)
                for item in profile.auth.values():
                    for host in item['hosts']:
                        self.assertIn(f'`{host}`', rendered['README.md'])

    def test_unknown_and_unclosed_placeholders_fail_closed(self):
        profile = self.ap.load(ROOT / self.ap.PROFILE)
        with self.assertRaises(self.tool.RenderError):
            self.tool.render_all({'README.md.tmpl': 'Hello {{UNKNOWN_TOKEN}}\n'}, profile)
        with self.assertRaises(self.tool.RenderError):
            self.tool.render_all({'README.md.tmpl': 'Hello {{NAME\n'}, profile)
        with tempfile.TemporaryDirectory(prefix='render-docs-fail-') as tmp:
            base = Path(tmp)
            (base / 'docs/templates').mkdir(parents=True)
            (base / 'docs/templates/README.md.tmpl').write_text('Broken {{NO_SUCH_KEY}}\n', encoding='utf-8')
            (base / 'agent').mkdir()
            shutil.copy2(ROOT / 'agent/profile.json', base / 'agent/profile.json')
            code, _, err = run_quiet(self.tool, ['--target', str(base), '--templates', str(base)])
            self.assertEqual(1, code)
            self.assertIn('NO_SUCH_KEY', err)
            self.assertFalse((base / 'README.md').exists())

    def test_rendered_relative_links_and_anchors_resolve(self):
        rendered_files = [ROOT / 'README.md', *(ROOT / 'docs' / f'{name}.md'
                          for name in ('linux', 'macos', 'windows', 'toolchains', 'mirrors', 'security'))]
        for source in rendered_files:
            text = source.read_text(encoding='utf-8')
            for match in LINK_RE.finditer(text):
                raw_target = match.group(1)
                if raw_target.startswith(('http://', 'https://', 'mailto:')):
                    continue
                path_part, _, anchor = raw_target.partition('#')
                target = (source.parent / path_part).resolve() if path_part else source.resolve()
                self.assertTrue(target.is_file(), f'{source.relative_to(ROOT)}: broken link {raw_target}')
                if anchor:
                    self.assertIn(
                        anchor,
                        file_slugs(target),
                        f'{source.relative_to(ROOT)}: missing anchor #{anchor} in {target.relative_to(ROOT)}',
                    )


if __name__ == '__main__':
    unittest.main()
