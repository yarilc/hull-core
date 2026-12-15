#!/usr/bin/env python3
"""Render user-facing Markdown documentation from hull-core templates.

Usage:
  python3 -I tools/render_docs.py [--target DIR] [--check] [--tag TAG] [--commit SHA]

Reference-only: templates live in ``hull-core/docs/templates/*.md.tmpl``
and are never copied into sibling wrappers. Both ``hull-core`` itself
and ``tools/propagate.py`` render target-specific documentation from those
templates using ``<target>/agent/profile.json`` and optional
``<target>/agent/readme-notes.md``.

The help templates ``docs/templates/help/<topic>.txt.tmpl`` render into the
per-wrapper files ``<target>/help/<topic>.txt``, which every launcher entry
prints unchanged. They carry no generated-file notice and use the static
agent text ``<target>/agent/help.txt`` (LF, ASCII).
"""
import argparse
import importlib.util
import os
from pathlib import Path
import re
import sys
import tempfile

REFERENCE = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = 'docs/templates'
NOTES_FILE = 'agent/readme-notes.md'
HELP_TEMPLATE_DIR = 'docs/templates/help'
HELP_DIR = 'help'
HELP_TEXT_FILE = 'agent/help.txt'
HELP_TEMPLATE_RE = re.compile(r'^[a-z][a-z0-9-]*\.txt\.tmpl$')
TEMPLATE_NAME_RE = re.compile(r'^(?:README|[a-z0-9][a-z0-9-]*)\.md\.tmpl$')
# Matches {{TOKEN}} placeholders while ignoring Podman Go templates such as {{.Id}}.
PLACEHOLDER_RE = re.compile(r'\{\{(?!\.)([^}\r\n]+)\}\}')
UNCLOSED_RE = re.compile(r'\{\{(?!\.)')
MULTI_BLANK_RE = re.compile(r'\n{3,}')
_AGENT_PROFILE = None


def _agent_profile():
    global _AGENT_PROFILE
    if _AGENT_PROFILE is not None:
        return _AGENT_PROFILE
    # Load under a private module name so importing tools/render_docs.py in a
    # test process never caches REAL_ROOT's agent_profile ahead of sandbox_profile.py.
    if 'agent_profile' in sys.modules:
        _AGENT_PROFILE = sys.modules['agent_profile']
        return _AGENT_PROFILE
    path = REFERENCE / 'network/agent_profile.py'
    spec = importlib.util.spec_from_file_location('_render_docs_agent_profile', path)
    module = importlib.util.module_from_spec(spec)
    before = list(sys.path)
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path[:] = before
    _AGENT_PROFILE = module
    return module


class RenderError(Exception):
    pass


def output_path(template_name):
    if not TEMPLATE_NAME_RE.fullmatch(template_name):
        raise RenderError(f'unsupported template name: {template_name}')
    stem = template_name[:-len('.tmpl')]
    return 'README.md' if stem == 'README.md' else 'docs/' + stem


def load_templates_from_dir(root):
    directory = Path(root) / TEMPLATE_DIR
    if not directory.is_dir():
        raise RenderError(f'missing template directory: {directory}')
    templates = {}
    for path in sorted(directory.iterdir()):
        if not path.is_file() or not path.name.endswith('.md.tmpl'):
            continue
        raw = path.read_bytes()
        if b'\r' in raw:
            raise RenderError(f'{TEMPLATE_DIR}/{path.name}: carriage return byte found; use LF line endings')
        templates[path.name] = raw.decode('utf-8')
    if not templates:
        raise RenderError(f'no *.md.tmpl files found in {directory}')
    return templates


def load_help_templates(root):
    directory = Path(root) / HELP_TEMPLATE_DIR
    if not directory.is_dir():
        raise RenderError(f'missing help template directory: {directory}')
    templates = {}
    for path in sorted(directory.iterdir()):
        if not path.is_file() or not path.name.endswith('.txt.tmpl'):
            continue
        if not HELP_TEMPLATE_RE.fullmatch(path.name):
            raise RenderError(f'unsupported help template name: {path.name}')
        raw = path.read_bytes()
        if b'\r' in raw:
            raise RenderError(f'{HELP_TEMPLATE_DIR}/{path.name}: carriage return byte found; use LF line endings')
        if not raw.isascii():
            raise RenderError(f'{HELP_TEMPLATE_DIR}/{path.name}: non-ASCII byte found; help text is ASCII')
        templates[path.name] = raw.decode('ascii')
    if not templates:
        raise RenderError(f'no *.txt.tmpl files found in {directory}')
    return templates


def help_output_path(template_name):
    return f'{HELP_DIR}/{template_name[:-len(".txt.tmpl")]}.txt'


def _help_network(profile):
    prefix = profile.env_prefix
    if profile.auth:
        return (f'  {prefix}_NETWORK offline, mirror, provider (default when unset or empty), or\n'
                '                           unrestricted\n')
    return (f'  {prefix}_NETWORK offline (default when unset or empty), mirror or unrestricted;\n'
            '                           provider is unavailable: the profile declares no\n'
            '                           authentication method\n')


def _help_provider(profile):
    if not profile.auth:
        return ''
    prefix = profile.env_prefix
    lines = [
        f'  {prefix}_NETWORK_PROFILE protected provider policy profile name',
        f'  {prefix}_NETWORK_POLICY  absolute operator policy JSON path',
        f'  {prefix}_NETWORK_RUNTIME_DIR private native directory at its host path',
        f'  {prefix}_EGRESS_IMAGE    immutable proxy image ID or registry digest',
        '',
        'Provider mode connects the harness to approved hosts for remote inference.',
        'Offline and mirror modes cannot reach a hosted model. Allowed hosts:',
    ]
    for item in sorted(profile.auth.values(), key=lambda value: value['policy_profile']):
        lines.append(f'  {item["policy_profile"]}: ' + ', '.join(item['hosts']))
    return '\n'.join(lines) + '\n'


def _help_tokens(profile, agent_help):
    tokens = _tokens(profile, 'help', is_reference=False)
    agent_text = agent_help.rstrip('\n')
    tokens.update({
        'DEFAULT_MODE': profile.default_mode,
        'HELP_NETWORK': _help_network(profile),
        'HELP_PROVIDER': _help_provider(profile),
        'HELP_AGENT': agent_text + '\n' if agent_text else '',
    })
    return tokens


def render_help(help_templates, profile, *, agent_help=''):
    """Render {template_name: text} -> {relative_output_path: rendered_text} for the help files."""
    check_agent_help(agent_help)
    tokens = _help_tokens(profile, agent_help)
    return {help_output_path(name): render_template(name, text, tokens)
            for name, text in sorted(help_templates.items())}


def check_agent_help(text):
    if '\r' in text:
        raise RenderError(f'{HELP_TEXT_FILE}: carriage return found; use LF line endings')
    if not text.isascii():
        raise RenderError(f'{HELP_TEXT_FILE}: non-ASCII character found; help text is ASCII')


def _harness_name(profile):
    return profile.harness['name'] if profile.harness else profile.display_name


def _harness_description(profile):
    """The tagline under the title: what the product launches."""
    if profile.harness:
        return f'Hardened Unprivileged Landlock Launcher for {profile.harness["name"]}.'
    return 'Hardened Unprivileged Landlock Launcher: the reference shell and source of the shared hull components.'


def _affiliation_notice(profile):
    """The non-affiliation notice of a wrapper that runs a third-party harness; empty for the reference."""
    if not profile.harness:
        return ''
    return (f'> `{profile.name}` is an independent project and is not affiliated with or endorsed by '
            f'{profile.harness["vendor"]} or its affiliates. {profile.harness["name"]} is named only to identify '
            'the software this launcher runs.')


def _hero_summary(profile):
    if profile.command == 'bash':
        return (
            f'`{profile.name}` opens a Bash shell inside a read-only, rootless Podman container '
            'with offline-by-default networking (Landlock + seccomp), local qualification, resource '
            'budgets, a shared host toolchain library, optional dependency mirroring, and a private '
            'container engine for container-based tests.'
        )
    return (
        f'`{profile.name}` runs `{profile.command}` ({_harness_name(profile)}) inside a read-only, '
        'rootless Podman container with restricted networking (Landlock + seccomp), local '
        'qualification, resource budgets, a shared host toolchain library, optional dependency '
        'mirroring, and a private container engine for container-based tests.'
    )


def _everyday_usage_table(profile):
    name = profile.name
    ps1 = name + '.ps1'
    is_shell = profile.command == 'bash'
    shell_cmd = f"`{name} -c 'git status'`" if is_shell else f"`{name} --hull-shell -c 'git status'`"
    rows = [
        '| Task | Command |',
        '| --- | --- |',
        f'| Start an interactive session in the current project | `{name}` |',
        f'| Run a command in the container shell | {shell_cmd} |',
        f'| Work inside a Git worktree (mounts parent directory) | `{name} --hull-git-worktree` |',
        f'| Add or list host toolchains | `{name} --hull-toolchain add <recipe.json>` / `list` |',
        f'| Add or list dependency mirror profiles | `{name} --hull-mirror add <profile.json>` / `list` |',
        f'| Grant this project read-only web access | `{name} --hull-acl add <rule>` / `list` / `remove <id>` |',
        f'| Show the session traffic log | `{name} --hull-netlog [--follow] [--session <n>] [--json]` |',
        f'| Inspect or prune guest cache and scratch | `{name} --hull-cache list` / `prune <targets...>` |',
        f'| Run basic setup or refresh after an update | `{name} --hull-setup` (Windows: `.\\{ps1} --hull-install`) |',
        f'| Choose networking, paths and other setup options | `{name} --hull-advanced-setup` |',
        f'| Show the installed product version | `{name} --hull-version` |',
        f'| Show all options and environment variables | `{name} --hull-help` |',
        f'| Show the subcommands of a management command | `{name} --hull-toolchain help` (also `--hull-mirror`, `--hull-acl`, `--hull-netlog`, `--hull-cache`) |',
    ]
    return '\n'.join(rows)


def _auth_how(profile, item):
    parts = []
    if 'login_args' in item:
        args = item['login_args']
        if args:
            parts.append(f"`{profile.name} {' '.join(args)}`")
        else:
            parts.append('interactive sign-in inside the session')
    if 'credential_env' in item:
        var = item['credential_env']
        parts.append(f'export `{var}` (Windows: `$env:{var}`)')
    return '; '.join(parts) if parts else item['description']


def _network_and_auth_section(profile):
    prefix = profile.env_prefix
    if not profile.auth:
        lines = [
            f'| `{prefix}_NETWORK` | Behavior |',
            '| --- | --- |',
            '| `offline` *(default)* | No external network (`--network=none` + Landlock/seccomp guard); loopback only |',
            '| `mirror` | Restricted read-only access to operator-approved dependency mirrors ([docs/mirrors.md](docs/mirrors.md)) |',
            '| `unrestricted` | Explicit ordinary runtime networking (same capability drop and resource budgets) |',
            '',
            'Sessions are **offline by default** and never fall back to `unrestricted` automatically. '
            '`provider` mode is not offered because this reference shell declares no authentication '
            'method. Each agent wrapper lists its own approved provider hosts.',
        ]
        return '\n'.join(lines)

    lines = [
        f'| `{prefix}_NETWORK` | Behavior |',
        '| --- | --- |',
        '| `provider` *(setup default)* | Restricted CONNECT proxy to the selected auth profile hosts + optional `/mirror/` |',
        '| `offline` | No external network (`--network=none` + Landlock/seccomp guard); loopback only |',
        '| `mirror` | Restricted read-only access to operator-approved dependency mirrors without provider access |',
        '| `unrestricted` | Explicit ordinary runtime networking (same capability drop and resource budgets) |',
        '',
        'Restricted modes never fall back to `unrestricted` automatically.',
        '',
        '### Authentication & allowed provider hosts',
        '',
        '| Method | How to authenticate | Allowed hosts |',
        '| --- | --- | --- |',
    ]
    for method, item in profile.auth.items():
        hosts = ', '.join(f'`{host}`' for host in item['hosts'])
        lines.append(f'| `{method}` | {_auth_how(profile, item)} | {hosts} |')
    lines += [
        '',
        'Remote inference sends prompts and selected context to the configured provider. '
        'Offline and mirror modes cannot reach a hosted model. '
        'See the [network contract](docs/network-contract.md#remote-inference-and-data-confidentiality).',
    ]
    return '\n'.join(lines)


def _direct_launch_section(profile):
    prefix = profile.env_prefix
    wrapper = profile.wrapper
    if not profile.auth:
        intro = (
            f'With `{prefix}_NETWORK` unset or empty, `{wrapper}` selects `offline` mode, which '
            'requires a protected installation; invoking it directly from a repository checkout stops '
            'with setup guidance before querying Podman or creating state.'
        )
    else:
        intro = (
            f'With `{prefix}_NETWORK` unset or empty, a direct invocation of `{wrapper}` exits with '
            'setup guidance before querying Podman or creating state; use the managed command '
            f'`{profile.name}` created by `--hull-setup` for everyday launches.'
        )
    return '\n'.join([
        intro,
        '',
        'Operators who want an explicit direct launch from a checkout can select `unrestricted` '
        'networking (image builds still require separate maintenance consent with '
        f'`{prefix}_MAINTENANCE=1`; mode selection alone does not establish restricted readiness):',
        '',
        '```bash',
        f'{prefix}_NETWORK=unrestricted {prefix}_MAINTENANCE=1 ./{wrapper} --hull-build',
        f'{prefix}_NETWORK=unrestricted ./{wrapper}',
        '```',
        '',
        'Direct `offline`, `mirror`, or `provider` launches require a protected installation '
        'outside writable workspaces and a current local qualification report (`--hull-qualify`).',
    ])


def _worktree_shell_example(profile):
    name = profile.name
    if profile.command == 'bash':
        second = f"{name} --hull-git-worktree -c 'git status'"
    else:
        second = f'{name} --hull-git-worktree --hull-shell'
    return '\n'.join([
        '```bash',
        'cd /path/to/root/main',
        f'{name} --hull-git-worktree',
        second,
        '```',
    ])


def _state_and_approval_details(profile):
    lines = [
        f'- **Shared state (default):** `~/{profile.config_home}` (override with `{profile.config_dir_env}`) '
        f'is mounted read/write at `{profile.home}/{profile.config_home}`. '
        + (
            'Additional shared directories: '
            + ', '.join(f'`~/{item}` (`{profile.home}/{item}`)' for item in profile.shared_dirs)
            + (' — required to be caller-owned and private (`0700`).' if profile.private_shared_dirs else '.')
            if profile.shared_dirs
            else 'No additional host shared directories are mounted.'
        ),
        f'- **Ephemeral home, guest scratch & tmpfs:** in shared and read-only state modes, the rest of `{profile.home}` '
        'is backed by a fresh per-session native Linux guest scratch directory (removed on exit and crash-reconciled); '
        '`/tmp` (128 MiB), `/run` (32 MiB), and `/var/tmp` (64 MiB) remain bounded RAM-backed `tmpfs` mounts. '
        + (
            '`/tmp` and the ephemeral home allow execution for native runtime components, while `/var/tmp` and `/run` remain `noexec`.'
            if profile.exec_tmp
            else '`/tmp`, `/var/tmp`, `/run`, and the ephemeral home all use `nosuid,nodev,noexec`.'
        ),
    ]
    if profile.cache_dirs:
        lines.append(
            '- **Profile guest cache directories:** '
            + ', '.join(
                f'`{profile.home}/{item["path"]}` (`{"exec" if item["exec"] else "noexec"}`)'
                for item in profile.cache_dirs
            )
            + ' — isolated per project and state scope on native Linux guest storage (substituted with scratch under '
            f'`{profile.env("READONLY_STATE")}=1`).'
        )
    if profile.scratch_dirs:
        lines.append(
            '- **Profile guest scratch directories:** '
            + ', '.join(f'`{profile.home}/{item}` (`noexec`)' for item in profile.scratch_dirs)
            + ' — ephemeral per-session native Linux guest scratch removed on exit.'
        )
    if profile.approval_bypass_env:
        lines.append(
            f'- **Application approval bypass:** `{profile.approval_bypass_env}` controls only '
            f'`{profile.command}`\'s internal prompts and never relaxes container capabilities, mounts, '
            'resource budgets, or network restrictions.'
        )
    else:
        lines.append(
            '- **No application approval bypass:** the shell profile has no approval-bypass variable.'
        )
    return '\n'.join(lines)


def _windows_forwarded_creds(profile):
    if profile.credential_envs:
        names = ', '.join(f'`{name}`' for name in profile.credential_envs)
        return (
            f'It also forwards the declared credential variables ({names}) when set in PowerShell '
            '(for example `$env:' + profile.credential_envs[0] + " = '...'`)."
        )
    return 'This profile declares no provider credential variables.'


def _contracts_footer(is_reference, reference_tag):
    links = [
        '[Setup reference](docs/setup.md)',
        '[Network contract](docs/network-contract.md)',
        '[Validation record](docs/validation.md)',
    ]
    if is_reference:
        links += [
            '[Launcher contract](docs/launcher-contract.md)',
            '[Propagation guide](docs/propagation.md)',
        ]
    line = '**Contracts & maintainers:** ' + ' · '.join(links)
    if not is_reference and reference_tag:
        line += f'\n\nShared components and user guides adopted from `hull-core` `{reference_tag}`.'
    return line


def _tokens(profile, template_name, *, notes='', reference_tag=None, is_reference=False):
    ps1 = profile.name + '.ps1'
    is_shell = profile.command == 'bash'
    notice = (
        f'<!-- Generated from docs/templates/{template_name} via tools/render_docs.py. '
        'Edit the template or agent/readme-notes.md, then rerun tools/render_docs.py. -->'
        if is_reference
        else f'<!-- Generated from hull-core docs/templates/{template_name}. '
             'Put wrapper-specific notes in agent/readme-notes.md. -->'
    )
    return {
        'GENERATED_NOTICE': notice,
        'NAME': profile.name,
        'TITLE': profile.name,
        'HARNESS_DESCRIPTION': _harness_description(profile),
        'AFFILIATION_NOTICE': _affiliation_notice(profile),
        'DISPLAY_NAME': profile.display_name,
        'WRAPPER_SH': profile.wrapper,
        'WRAPPER_PS1': ps1,
        'ENV_PREFIX': profile.env_prefix,
        'AGENT_IMAGE': profile.images['agent'],
        'PROXY_IMAGE': profile.images['proxy'],
        'TOOLCHAIN_IMAGE': profile.images['toolchain'],
        'ENGINE_IMAGE': profile.images['engine'],
        'STATE_NAME': profile.state_name,
        'NATIVE_HOME': profile.home,
        'NATIVE_COMMAND': profile.command,
        'CONFIG_DIR_ENV': profile.config_dir_env,
        'CONFIG_HOME': profile.config_home,
        'SESSION_NOUN': 'shell' if is_shell else profile.display_name,
        'SHELL_CMD_EXAMPLE': f"{profile.name} -c 'git status'" if is_shell else f"{profile.name} --hull-shell -c 'git status'",
        'SHELL_PS1_EXAMPLE': f".\\{ps1} -c 'git status'" if is_shell else f".\\{ps1} --hull-shell -c 'git status'",
        'HERO_SUMMARY': _hero_summary(profile),
        'EVERYDAY_USAGE_TABLE': _everyday_usage_table(profile),
        'NETWORK_AND_AUTH_SECTION': _network_and_auth_section(profile),
        'AGENT_NOTES': notes.strip(),
        'DIRECT_LAUNCH_SECTION': _direct_launch_section(profile),
        'WORKTREE_SHELL_EXAMPLE': _worktree_shell_example(profile),
        'STATE_AND_APPROVAL_DETAILS': _state_and_approval_details(profile),
        'WINDOWS_FORWARDED_CREDS': _windows_forwarded_creds(profile),
        'CONTRACTS_FOOTER': _contracts_footer(is_reference, reference_tag),
    }


def render_template(template_name, text, tokens):
    if '\r' in text:
        raise RenderError(f'{template_name}: carriage return found in template')

    def replace(match):
        key = match.group(1)
        if key not in tokens:
            raise RenderError(f'{template_name}: unknown placeholder {{{{{key}}}}}')
        return tokens[key]

    rendered = PLACEHOLDER_RE.sub(replace, text)
    # Check only template-originated stray '{{' (skipping substituted content? Verify overall has no unclosed/unresolved).
    # Verify any remaining '{{' in the rendered output is a Podman Go template ({{.Field}}).
    leftover = PLACEHOLDER_RE.search(rendered)
    if leftover:
        raise RenderError(f'{template_name}: unresolved placeholder {leftover.group(0)}')
    unclosed = UNCLOSED_RE.search(rendered)
    if unclosed:
        raise RenderError(f'{template_name}: malformed placeholder near {rendered[unclosed.start():unclosed.start() + 24]!r}')
    rendered = MULTI_BLANK_RE.sub('\n\n', rendered).rstrip('\n') + '\n'
    return rendered


def render_all(templates, profile, *, notes='', reference_tag=None, is_reference=False):
    """Render {template_name: text} -> {relative_output_path: rendered_text}."""
    if '\r' in notes:
        raise RenderError(f'{NOTES_FILE}: carriage return found; use LF line endings')
    outputs = {}
    for template_name in sorted(templates):
        target_rel = output_path(template_name)
        tokens = _tokens(profile, template_name, notes=notes, reference_tag=reference_tag, is_reference=is_reference)
        outputs[target_rel] = render_template(template_name, templates[template_name], tokens)
    return outputs


def load_target_inputs(target, with_notes=True):
    target = Path(target).resolve()
    ap = _agent_profile()
    try:
        profile = ap.load(target / ap.PROFILE)
    except ap.ProfileError as error:
        raise RenderError(f'{target}: {error}') from None
    notes_path = target / NOTES_FILE
    notes = ''
    if with_notes and notes_path.is_file():
        raw = notes_path.read_bytes()
        if b'\r' in raw:
            raise RenderError(f'{notes_path}: carriage return byte found; use LF line endings')
        notes = raw.decode('utf-8')
    return target, profile, notes


def load_agent_help(target):
    path = Path(target) / HELP_TEXT_FILE
    if not path.is_file():
        raise RenderError(f'{path}: missing; add the static agent help text (an empty file when there is none)')
    raw = path.read_bytes()
    if b'\r' in raw:
        raise RenderError(f'{path}: carriage return byte found; use LF line endings')
    if not raw.isascii():
        raise RenderError(f'{path}: non-ASCII byte found; help text is ASCII')
    return raw.decode('ascii')


def write_atomic(path, data, mode=0o644):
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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--target', default=str(REFERENCE), help='repository to render docs for (default: hull-core)')
    parser.add_argument('--templates', default=str(REFERENCE), help='reference checkout holding docs/templates/')
    parser.add_argument('--tag', default=None, help='reference tag recorded in non-reference footers')
    parser.add_argument('--help-only', action='store_true',
                        help='render only help/*.txt (for the fixture profiles, which have no documentation)')
    parser.add_argument('--check', action='store_true', help='fail if rendered docs differ from files on disk')
    args = parser.parse_args(argv)
    try:
        templates_root = Path(args.templates).resolve()
        templates = {} if args.help_only else load_templates_from_dir(templates_root)
        target, profile, notes = load_target_inputs(args.target, with_notes=not args.help_only)
        is_reference = target == templates_root
        rendered = {} if args.help_only else render_all(templates, profile, notes=notes,
                                                        reference_tag=args.tag, is_reference=is_reference)
        rendered.update(render_help(load_help_templates(templates_root), profile, agent_help=load_agent_help(target)))
        if args.check:
            stale = []
            for rel, expected in rendered.items():
                path = target / rel
                if not path.is_file() or path.read_bytes() != expected.encode('utf-8'):
                    stale.append(rel)
            if stale:
                print('render_docs: out-of-date rendered docs: ' + ', '.join(stale), file=sys.stderr)
                return 1
            return 0
        for rel, content in rendered.items():
            write_atomic(target / rel, content.encode('utf-8'), 0o644)
        print('Rendered ' + ', '.join(sorted(rendered)) + f' in {target}')
        return 0
    except RenderError as error:
        print('render_docs: ' + str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
