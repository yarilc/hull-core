# Interactive sandbox setup

The durable contract is [container-setup](../openspec/specs/container-setup/spec.md).
The [archived change](../openspec/changes/archive/2026-11-07-add-interactive-container-setup/)
retains the design, completed tasks and delta specifications.

Setup is the mandatory first step for new users. Run
`bash ./hull-core.sh --hull-setup` from a reviewed checkout,
as the non-root Linux/WSL user who will use the sandbox. Podman and its rootless
dependencies must already be installed. Host Python 3, Bash and GNU coreutils
are also required. Setup needs terminal stdin/stdout; redirected answers and
combinations with launch flags or shell arguments are rejected. Help is always
available through `--hull-help` without loading preferences or using Podman.

## Choices and preparation

Use `--hull-setup` for routine installation. Press Enter to accept a
default.

| Question | Default |
| --- | --- |
| Agent memory limit | `6g` |
| Agent CPU limit | `4` |
| Agent process limit | `1024` |
| Trust a host CA bundle? | `no` |
| CA bundle file, if trust is enabled | `/etc/ssl/certs/ca-certificates.crt` |

Invalid budget answers are asked again. A budget requires a positive limit,
and memory requires a unit. On Windows and macOS, the CA file must be readable
inside the Linux Podman Machine.

Basic setup selects `provider` for profiles with authentication methods and
`mirror` for profiles without them, including this reference shell. The setup plan names the provider profile used for remote inference.
For the destinations allowed by each profile, see the README. Scripts that drive
the setup prompts should omit the former provider acknowledgement answer.
Both setup commands reuse the first mirror acknowledgement in the protected
installation. Approved dependency upstreams can observe request paths and timing.

For wrappers that enable the basic provider question, setup lists the methods
declared by the protected profile. Choose one explicitly on a fresh install.
On rerun, Enter keeps a compatible method from the active release or restored
desktop preferences. The selected method determines the protected provider
policy and credential instructions. Setup saves the method when it activates
the release and never asks for an API key.

On a fresh installation, basic setup uses shared state and the current
workspace. On native Linux, shared state defaults to `~/.config/<wrapper>` and
the profile's shared directories; on macOS and Windows Podman Machine hosts, shared state
defaults to `${HOME}/.config/hull/<wrapper>/config` (and isolated state
defaults to `${HOME}/.config/hull/<wrapper>/state`) with shared
directories under `${HOME}/.config/hull/shared/<relative>`, so user data
survives machine recreation. When a host sandbox directory is active, setup
saves portable non-secret choices (`schema_version: 1`) atomically to
`${HOME}/.config/hull/<wrapper>/preferences.json` on activation and seeds
fresh-machine setup defaults from it without copying or importing guest-local
credentials. Reruns offer the same resource and CA defaults and reuse
applicable defaults for omitted choices such as installation location, state
and session lifetime. Basic setup enables YOLO for agent profiles that support
it.

Run `--hull-advanced-setup` to choose networking, authentication, state,
workspace scope, installation paths, Podman endpoint, permission bypass where
supported, CA settings, session lifetime and maintenance. Fresh advanced setup
proposes `provider` where available and `offline` for this reference shell.
Advanced setup offers the saved settings on rerun.

Basic setup checks explicit, saved and default Unix endpoints for a verified
same-host rootless Podman service. If none works, start the service or point
`CONTAINER_HOST` at a working same-host Unix endpoint and rerun setup. On
Windows and macOS, check the selected Podman Machine and its service. Advanced
setup can offer to start the user socket with consent. If there is no reachable
or startable service, it offers only unrestricted networking with explicit
confirmation and uses the local engine if accepted.

A managed launch uses the saved mode unless an explicit environment override
takes precedence. A direct invocation with `HULL_CORE_NETWORK` unset
or empty, or a managed invocation with an explicit empty override, selects
`offline`. Offline launches need a protected installation and have no external
network access.

The setup plan lists the values. They are saved in schema 3 preferences and
supplied by the managed launcher as `HULL_CORE_MEMORY_LIMIT`,
`HULL_CORE_CPU_LIMIT`, `HULL_CORE_PIDS_LIMIT` and
`HULL_CORE_RUN_TIMEOUT` unless those are exported. Setup smoke and
qualification use the saved values. An exported value overrides the saved value
for that invocation. Managed restricted launches qualify the effective settings
when a matching report is unavailable. Preferences saved by an
earlier release are upgraded: schema 1 gets the default budgets proposed, and
schema 1 and 2 lose the removed host Podman delegation settings. Saved
preferences that still enable delegation stop every managed launch with
guidance to rerun setup, which states that delegation was removed and that
image toolchains replace it, and saves the preferences without it.

Setup smoke and qualification run in a private temporary workspace, never in
the directory from which setup was started. Ordinary launches refuse sensitive
workspace roots such as `/`, your home, system directories and WSL drive roots
unless exact `HULL_CORE_ALLOW_UNSAFE_WORKSPACE=1` is set.

Operators can still invoke a manually prepared wrapper with explicit `offline`
or `unrestricted` mode. All existing prerequisites, protected paths,
qualification and authority checks apply. Image maintenance additionally
requires exact `HULL_CORE_MAINTENANCE=1`; that consent alone does not
select a mode. Help and standalone setup/qualification retain their own dispatch checks.
Standalone `--hull-qualify` keeps its offline default when no mode is set
and can run only fixed controls, never a supplied command.

This repository took over the reference role from `hull-amber`; its
history and earlier validation entries were recorded for the Claude wrapper.
The installation, command, state and image names differ from that wrapper, so
an existing Claude installation is untouched and this shell needs its own setup.

The toolchain library (`add-toolchain-library`) changes the wrapper and adds
`setup/toolchains.py` to the installed and qualified code, so rerun
`--hull-setup` after upgrading. Setup does not manage toolchains: the
operator adds them with `--hull-toolchain`, and every session mounts the
library read-only at `/toolchains` (see [docs/toolchains.md](toolchains.md)).
`--hull-toolchain add` pulls digest-pinned images and downloads
SHA-256-pinned archives without maintenance consent, because it runs no code
while fetching; it never builds an image, and image builds keep requiring
`HULL_CORE_MAINTENANCE=1`. After it selects a new release, setup reruns
the check of each installed toolchain verified on another base image, with the
new runtime image, and prints `Re-verifying toolchains checked on another base
image: …` followed by one result per toolchain. A failed check does not fail
setup; that toolchain gets no default environment until
`--hull-toolchain verify <name>` succeeds. Setup checks nothing when every
toolchain was verified on the new base. On macOS and Windows Podman Machine
hosts, if `${HOME}/.config/hull/shared/toolchains/` holds saved toolchain
recipes that are not yet installed in the machine's guest library (for example
after recreating the dedicated machine), setup lists them after activation and
re-verification and offers interactively to restore them via
`--hull-toolchain restore`; declining or encountering a restore failure
leaves the activated sandbox ready and prints the manual restore command.

Setup and qualification refuse provider mode for this profile before any
image, proxy or container operation. Each agent wrapper documents its provider profiles.

Restricted modes admit native Linux and WSL2 x86_64, and Linux aarch64 on Apple
Silicon Podman Machine, with a matching guard and usable Landlock ABI >= 3,
rootless same-host Unix Netavark/Podman >= 4.9 and standard OCI seccomp, followed
by mandatory local qualification. There are no exact kernel pins or server upper
bounds. Enabled SELinux/AppArmor is permitted without guaranteeing compatibility;
denials stop preparation while policies stay active.

When the verified engine reports SELinux enabled
(`podman info --format '{{.Host.Security.SELinuxEnabled}}'`), the plan lists each
planned state directory, the toolchain library, existing toolchain state
subdirectories under `<shared_dirs_base>/.config/hull-toolchain-state`, and any
existing guest cache roots (`${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects` and
`${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror`)
that confined containers cannot use yet:
`label for container use (SELinux, container_file_t:s0, recursive): <path>`.
A directory needs no label when it already has the shared container label or
lies on a filesystem mounted with a fixed `context=` option, such as the Podman
machine's host share on a Mac. Applying the basic plan or approving the advanced plan covers the listed labels. After preparing the state directories, setup creates a missing
library, labels each listed directory with `chcon -R -t container_file_t -l s0`
and reports `Labeled for container use (SELinux): <path>` among the persistent
preparation effects. Per-session guest scratch mounts (`/hull-scratch`, ephemeral
home, profile `scratch_dirs`, and `READONLY_STATE=1` scratch caches) use private
`:Z` labels at launch without touching host state, while shared project caches
and the trusted proxy-only mirror cache use `container_file_t:s0`. A failing `chcon` stops setup with its error. Setup also
labels its disposable smoke workspace, which it removes afterwards, and stages
any opted-in host CA bundle as a private `0400` copy in a labeled temporary
directory for `build-ca` image build secrets without relabeling the operator's
CA file. It never lists or labels an operator workspace, and host-sandbox control
directories (`machine.json`, `preferences.json`, `shared/mirrors/`, `shared/acl/`,
`shared/toolchains/`, and `shared/.agents`) remain excluded from writable state
mounts. `container_file_t` is a customizable
type in the targeted policy, so a plain `restorecon` keeps the labels. Rerun
setup after `restorecon -F` or a forced relabel of the operating system has
reset them; launches stop with that guidance until then. Setup diagnoses missing
Podman, UID/GID mappings/helpers, runtime directories and unsupported engines.
Fix those host prerequisites separately. Setup never installs host packages,
uses sudo, edits subordinate-ID mappings, enables lingering, changes WSL init,
disables security policy or silently selects unrestricted networking.

Every shell container, in every mode, drops all capabilities and enables
no-new-privileges. Setup smoke verifies zero capability sets, no-new-privileges
and the effective `memory.max`, `pids.max` and `cpu.max` in every mode.
Setup adapts to the cgroup v2 controllers the rootless engine delegates
(`podman info --format '{{.Host.CgroupControllers}}'`). Reported controllers
count as delegated only with the `systemd` cgroup manager
(`{{.Host.CgroupManager}}`): a rootless `cgroupfs` engine, such as a Podman
machine on WSL, reports every controller and applies none, so the plan prints
`enforced agent budgets: none` and names the `cgroupfs` manager. A budget whose
controller is not delegated is not enforced: the setup plan, the smoke and every
launch name it, and setup continues without asking. Without `pids`, the process
budget falls back to a per-session process rlimit at the saved value, set by
the session's first process, when the engine kernel
(`podman info --format '{{.Host.Kernel}}'`) is Linux 5.14 or later. The plan then prints
`agent process budget enforced through the process rlimit (512 tasks of the session user, threads included)`,
and the smoke compares the effective `Max processes` with the saved budget. On
older or unrecognized kernels the plan line names the reason the fallback was
not applied. Enforced budgets are still verified exactly, unenforced ones must
be absent, and the enforced set and the process-budget mechanism are bound into
restricted qualification. Without memory or process budgets an agent can
exhaust host memory or processes for your user; without a CPU budget it can
saturate every CPU.
The installed wrapper verifies the effective limits before its smoke shell
starts. An ignored delegated limit or an incompatible image
makes setup incomplete and preserves the previous working release. Setup never
adds privileges, changes host security policy or asks for host changes.

Before activation, setup runs `--hull-qualify` against its protected
candidate using fixed disposable IP/IPC/TLS controls and no real credentials.
Only a complete passing result is published atomically under the release's
private `qualification/` directory. A failed or interrupted candidate keeps the
previous release selected. Authentication remains a separate status.

Rerun setup from the updated checkout to deploy automatic qualification to an
existing installation. The installed command runs the gate when current evidence
is missing, including after a guest reboot. That first launch can take longer and
prints its progress before opening the session. `--hull-qualify` remains
available for diagnostics and manually prepared installations. Help and
unrestricted launches do not require a report.

Reports bind kernel/boot, ABI, engine/backend/security artifacts, protected code,
immutable images, selected policy/profile, CA trust and hardening. Managed
launches qualify changes to those inputs before starting the application.
Unobservable active LSM policy state forces a new gate each ordinary launch.
Unsafe reports and failed or unavailable controls block startup.
Setup distinguishes `locally-qualified` from an exact `release-measured` record.
Local success is not a claim about every native distribution, LSM or auth flow.

For restricted launch, setup verifies the selected same-host rootless Unix
service. `default` derives the socket from the current
`XDG_RUNTIME_DIR` (or `/run/user/<uid>`) on every invocation; an explicit
`unix:///absolute/socket` is retained literally. `local` is available for
unrestricted launch. TCP/SSH, named contexts and implicitly
remote engines remain unsupported. Bind/build paths must exist at their real
absolute paths on that same Linux host, including when running from a container.

When available, advanced setup can run `systemctl --user enable --now podman.socket`
after separate confirmation. This persistent user-service change gives no
session access to the socket. Without a working user manager, setup
prints foreground `podman system service --time=0` instructions and stays
incomplete until an endpoint is verified. It does not leave a background daemon
or repair an administrator-owned `/run` directory. A service enabled before
later cancellation is reported and retained, since other clients may use it.

Basic setup displays the plan and then applies it, refreshing prepared images
and recompiling the guard where applicable. Advanced setup offers separate
refresh and apply questions. Builds and pulls are
host maintenance: their network traffic, including build-time package downloads,
is outside runtime egress filtering even when the chosen session mode is offline.
Preparation needs outbound HTTPS (443) to the container registry (`docker.io`),
Debian (`deb.debian.org`), Alpine (`cdn.alpinelinux.org`) and npm
(`registry.npmjs.org`); it does not need port 80. Debian packages are fetched
over verified HTTPS, so hosts that block plain HTTP can still build. On networks
that intercept TLS, answer yes to host CA trust and select a bundle containing the
interception CA: setup passes it to the runtime image and guard toolchain builds
as a non-persisted build secret. Without it, such builds fail with a certificate verification error.
On Windows, the Podman machine must first import the Windows CAs
([Windows with Podman machine](#windows-with-podman-machine)).
Maintenance authorization applies to the preparation commands in that setup run. Ordinary launches still require separate authorization.

Every mode needs a runtime image. Restricted modes also need the static guard and its digest manifest. Advanced setup can reuse suitable inspected artifacts and prepares missing ones from the existing recipes. Compiler tools are installed only in the
pinned toolchain image. Compilation uses that immutable image without
networking. Failed recipe/package acquisition does not change pins
automatically; resolve the reported maintenance stage and rerun. Unrestricted
mode skips the guard and toolchain.

Every mode also gets the session container engine image, which every session
runs unless `HULL_CORE_ENGINE=0`. Setup builds it from
`launcher/engine/Containerfile` on a digest-pinned `quay.io/podman/stable` `-immutable` tag, with
no network access in the build, and tags it `<engine image>:setup-<release>`.
It reuses the previous engine image when the engine inputs (the Containerfile,
its configuration and entrypoint) are unchanged and no refresh was requested.
On every run, setup also derives the engine's seccomp profile from the engine
host's default profile (`podman info --format
'{{.Host.Security.SECCOMPProfilePath}}'`): the only change is that `sethostname`
and `setdomainname` are always allowed, so nested containers get their own host
name. The profile is written to `launcher/engine/seccomp.json` in the release,
and its SHA-256 is saved with the engine image ID; a changed host default
therefore gives a new profile and a new qualification identity.

Each release names the images it uses with its own tag,
`<image>:setup-<release>`: the runtime, engine and proxy images, and the
toolchain image when setup compiles the guard with it. Setup adds this tag to a
reused image as well; the image keeps its earlier tags. The setup output lists
each one as `Prepared runtime image tag`, `Prepared engine image tag`,
`Prepared proxy image tag` or `Prepared toolchain image tag`. When the guard
sources are unchanged, setup copies the previous guard and neither runs nor tags
a toolchain image.

### Dependency mirror profiles

Manage profiles from the host with `--hull-mirror list`,
`--hull-mirror add <profile.json>`, `--hull-mirror remove <name>`
and `--hull-mirror verify [<name>]`. Verification uses the trusted HTTPS
and address checks and reports the result for each upstream. The private library is shared across
wrappers at `${XDG_DATA_HOME:-$HOME/.local/share}/hull-mirrors`. On Windows
the managed launcher uses that directory inside Podman Machine. Ready-to-use
public RPM and language mirror profile files are distributed with the standalone
toolchain kit repositories (`rocky9-systemd-toolchain`,
`al2023-systemd-toolchain`, `jvm-toolchain`, `python-toolchain`,
`node-toolchain`, `rust-toolchain`, `go-toolchain`).

An operator file uses JSON with `schema` set to `1`, a `name`, a `revision`,
a Boolean `default` and an `upstreams` array. Each upstream has an `id`, an
`ecosystem` and an HTTPS `base_url` directory prefix. A LAN repository also
lists its approved IP `addresses`. A Go upstream names its approved
`module_prefixes` and can declare an optional separate `sumdb` origin
(`{"base_url": "https://sum.golang.org/"}`, with optional LAN `addresses`). A
split repository can also list `artifact_bases`. Each
entry names one HTTPS `base_url` and can declare its own LAN `addresses`.
On native Linux and standalone WSL, keep these files in native protected
storage outside the workspace and state mounts, including the parent workspace
when worktree scope is selected. Through the Windows entry, operator profile
files may also live on a local Windows drive outside the workspace, widened
worktree, state and Windows entry directories; the installed library itself
always stays in protected native storage inside the Podman machine. A profile
contains only routing information.

In a mirror-enabled session, installed profiles marked as defaults are
selected in name order. A project can select other installed profiles in
`.hull-mirrors.json` at its workspace root. The file contains a single
`profiles` array. Selections from the file follow its array order, with
matching default toolchain declarations (`registries`) appended in toolchain
name order. The launcher keeps the first occurrence of each name, warns about
uninstalled names requested by `.hull-mirrors.json`, silently omits
uninstalled names declared only by toolchain `registries`, and reports the
selected revisions. Edits apply to subsequent sessions. Existing installed
toolchains can be refreshed to pick up updated `registries` and `notes` by
rerunning `--hull-toolchain add <recipe.json>`.

For DNF, configure a scenario repository with `baseurl` pointing to the
active local mirror URL and `gpgcheck=1`. Set `gpgkey` to the distribution or
operator signing key already trusted inside the target. Enable
`repo_gpgcheck=1` for repositories that publish signed metadata. Use only the
scenario repositories during the test. For example:

```ini
[scenario-rocky]
name=Rocky Linux 9 BaseOS through the dependency mirror
baseurl=http://127.0.0.1:18081/mirror/rocky9/baseos/
gpgcheck=1
gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9
```

Run `dnf --disablerepo='*' --enablerepo=scenario-rocky --refresh makecache`,
then use the same repository selection for package installation. A nested
Podman container or build step joins this session's network namespace with
`--network=host` and uses its already registered images with `--pull=never`.
For a split RPM repository, append the entire upstream base path to the
mirror URL. This keeps relative RPM paths inside the same local upstream
route while allowing only approved upstream artifact prefixes.

`rocky9-systemd-toolchain` provides Rocky Linux 9 (`x86_64` and `aarch64`)
BaseOS, AppStream and Extras profiles under `rocky9`. `al2023-systemd-toolchain`
provides release-pinned Amazon Linux 2023 (`x86_64` and `aarch64`) split-CDN
profiles under `al2023`. After installing an `al2023` profile file via
`--hull-mirror add <profile.json>`, use the `core` local route and append
the `/al2023/core/guids/<guid>/<arch>/` path from that profile's `base_url`.
When reviewing a new AL2023 release, retrieve its `mirror.list` for the
specific release and architecture, review the direct HTTPS prefix and the
linked RPM prefix, then update the profile file and test DNF and signatures with
that release. The runtime reads the pinned prefixes from the installed profile.

Run `python3 -B -I tests/mirror_rpm_runtime.py` from the working session with
the Rocky Linux 9 init and AL2023 systemd toolchains registered. The runner
selects the Rocky Linux image for the host's architecture. It starts a
temporary local HTTPS fixture and checks DNF through the mirror in both target
containers and build steps. To also exercise package signatures and a service,
pass `--repo /path/to/signed-repository --package NAME --unit NAME.service`.
The test repository needs a signed package, signed metadata and its test
public key at `fixture-key.asc`. The service starts, remains active and writes
`hull-mirror-fixture` to the journal.

For Molecule, run `molecule test` from `tests/fixtures/mirror-molecule/`
with an Ansible-native controller in the mirror-enabled session. Set
`MIRROR_TEST_ROCKY_URL` and `MIRROR_TEST_AL2023_URL` to the two active
loopback repository URLs. Supply the signed fixture's package and service
as `MIRROR_TEST_PACKAGE` and `MIRROR_TEST_UNIT`, and the absolute public
key path as `MIRROR_TEST_GPG_KEY`. The scenario uses the session Podman
client, selects the Rocky Linux image for the controller's architecture,
and uses the fixture marker above.

The standalone language toolchain repositories (`jvm-toolchain`,
`python-toolchain`, `node-toolchain`, `rust-toolchain`) also ship opt-in
(`default: false`) public language profile files (`maven-central`, `pypi`,
`npm` and `crates-io`). Install them via `--hull-mirror add <profile.json>`
and verify with `--hull-mirror verify`. Their companion toolchain recipes
declare these profile names in `registries` and print mirror guidance when
added.

With an active Maven upstream (`maven-central`), the launcher sets Maven 3.9's
`MAVEN_ARGS` to the generated settings path. To select it explicitly, pass
`mvn --settings /opt/hull-egress/client/maven-settings.xml`. The settings
apply to dependency and plugin repositories for the Maven invocation.

For PyPI (`pypi`), use the index origin root as `base_url` and approve any
separate wheel or source-distribution prefixes under `artifact_bases`. The
launcher sets `PIP_INDEX_URL` to the local `/simple/` route. The mirror
preserves the hashes and metadata attributes the client needs to verify and
select files.

For npm (`npm`), the launcher sets `npm_config_registry` and disables automatic
audit requests. Approve any separate tarball origin under `artifact_bases`.
Use a lockfile generated with the active mirror settings, or a lockfile whose
resolved URLs already point within its approved routes. Rejecting registry
write requests is part of the mirror policy.

For Cargo (`crates-io`), use `cargo --config /opt/hull-egress/client/cargo.toml fetch`.
The generated file selects the approved sparse index and replaces the default
crates.io source. Approve the crate download prefix under `artifact_bases`.

For Go, the generated environment uses one `GOPROXY` URL, with the checksum
database enabled (`GOSUMDB=sum.golang.org`). Because `module_prefixes` are an
explicit operator trust decision, Go is configured through an explicit operator
profile (see the template in `go-toolchain`) rather than a wildcard entry. Public `https://proxy.golang.org/` does
not serve `/sumdb/sum.golang.org/supported`, so declare `sumdb` pointing to
`https://sum.golang.org/`; the mirror then answers `/sumdb/sum.golang.org/supported`
locally with `200` and forwards verified checksum lookups for approved modules
to `sum.golang.org`. Corporate Go proxies that already serve
`/sumdb/sum.golang.org/` natively can omit `sumdb`. For `@v/list` and `@latest`
discovery probes on strict path-segment ancestors of an approved prefix (for
example `golang.org/@v/list` when `golang.org/x/text` is approved), the mirror
returns a local `404` without contacting any upstream. `probe_path` selects a
small approved module index when the first prefix is a broad host or org prefix:

```json
{
  "schema": 1,
  "name": "go",
  "revision": "1",
  "default": false,
  "upstreams": [
    {
      "id": "goproxy",
      "ecosystem": "go",
      "base_url": "https://proxy.golang.org/",
      "probe_path": "golang.org/x/text/@v/list",
      "module_prefixes": ["golang.org/x/text", "github.com/google/uuid"],
      "sumdb": {
        "base_url": "https://sum.golang.org/"
      }
    }
  ]
}
```

## Managed installation and launch

Default paths:

- Installation: `$HOME/.local/lib/hull-core` on native Linux storage.
- Command: `$HOME/.local/bin/hull-core`.
- Optional fresh isolated home: `$HOME/.local/share/hull-core/home`.

Source may be on a Windows mount; installation, private state and executable
guard output need permission-enforcing native storage with protected ancestors.
Setup copies an explicit input manifest, never a whole checkout or credentials.

Every manifest input must have LF line endings. Bash cannot run a script with
CRLF line endings. Setup refuses an input that contains a carriage return,
names the file, and creates no release. The repository's `.gitattributes`
keeps scripts LF even when Git for Windows has `core.autocrlf=true`. However, a
clone made before that file existed keeps its CRLF working files. In such a
checkout without local changes, rewrite the files with LF:

```bash
git rm -r -q --cached . && git reset --hard
```

Cloning the repository again works too. `git add --renormalize .` does not
help: it fixes the index, not the working files.

Group/other-writable ancestors, unsafe existing modes and paths overlapping the
writable workspace/worktree/state are rejected without recursive repairs.
An existing safe flat manual installation can coexist with managed releases.
An absent installation directory is created with mode `0700`. An existing
caller-owned `0755` installation root is accepted without changing its mode:
installation code requires write protection, while credential/state directories
and managed releases retain their private permission checks. Invalid ownership
or inaccessible existing roots are diagnosed before maintenance confirmation.

The configuration directory, or the isolated state directory, must belong to
the caller, permit read/write/traverse access and deny all group/other
permissions. Whether shared directories (the profile's `native.shared_dirs`;
this shell declares none) must also be private depends on the optional
profile field `native.private_shared_dirs`:

- `false`, the default and this shell's value: shared directories are created
  privately when missing and must be accessible. Existing modes are kept.
- `true`: the wrapper refuses non-private shared directories. Setup then checks
  them the same way as the configuration directory, before any image work.

A refusal names the path and the reason: not a directory, another owner,
missing access, or group/other permissions with the observed mode. Setup never
changes permissions itself; for example, a host tool that created a directory
with mode `755` is reported with the fix `chmod 700 <path>`, or with native
Linux storage when the filesystem does not enforce Unix modes. The setup
summary calls a state directory `private` only when it passed this check;
other directories are listed as `shared`.

Toolchain state (`~/.config/hull-toolchain-state/<toolchain>/<path>`, or
`${HOME}/.config/hull/shared/.config/hull-toolchain-state/...` on macOS and
Windows) replaces the former OpenSpec shared directory. Setup does not create
it: the launcher creates each declared directory privately at launch, with the
same checks, and always requires it to be private. See
[toolchain state](toolchains.md#toolchain-state).

Each `releases/<id>/` contains its runtime/setup/build inputs and private
versioned `setup.json`. `current` selects the active release. Setup holds
`.setup.lock` during preparation/activation and publishes the pointer only after
the candidate smoke check passes. A failed candidate is removed; the last
working release and credential state are preserved. Concurrent setup fails with
a busy message. Remove a stale empty `.setup.lock` only after confirming that
no setup process is active. An unrelated command file or reserved-path symlink
is never overwritten.

Use the absolute completion command, or add its directory to PATH yourself:

```bash
cd /path/to/my-project
"$HOME/.local/bin/hull-core"
"$HOME/.local/bin/hull-core" -c 'git status'
"$HOME/.local/bin/hull-core" --hull-setup
```

Setup does not edit shell startup files. If the command directory is absent from
PATH, the plan and completion output
show a shell-quoted `export PATH=/absolute/command/directory:"$PATH"` command and
suggest adding that line to the appropriate shell startup file for persistence.
The managed command loads validated
non-secret JSON and execs the installed wrapper; preferences are never sourced
as shell code. It preserves current directory, stdin, arguments, terminal and
exit/signal handling. Settings provide defaults only for variables absent from
the environment. Explicit values, including empty values, take precedence and
must pass normal validation. A nonempty `HULL_CORE_CONFIG_DIR` conflicts with an
isolated home; unset it deliberately rather than expecting setup to discard it.

The installation and command remain outside writable mounts on every managed
launch, including unrestricted mode. A future worktree parent containing them
is rejected with relocation guidance. Rerun setup to change saved workspace
scope, or invoke the installed wrapper directly for per-invocation choices.
The invoked command's own path is checked as well as the configured path,
including relative invocation, copied dispatchers and symlink aliases. A command
or alias inside the effective writable workspace/state is rejected before launch.
When setup changes the managed command path, it retires the previous owned
command after publishing the new one. A retirement/publication failure restores
the previous activation and leaves the previous command intact. The plan names
the command to be retired; unrelated files are never removed.

Existing dispatchers from before this path-check protocol are upgraded
atomically by setup. Such a dispatcher can still request help/setup, but normal
launch against the new helper fails closed until the upgrade. Run setup from the
updated checkout to install both matching components; no image refresh is needed.
Direct `hull-core.sh` retains its existing environment-based behavior and
does not load a global configuration. Managed help bypasses preferences and
Python, including when preferences are corrupt. Setup rerun uses saved choices;
to repair invalid JSON, first review/restore the affected file or use a reviewed
checkout and a different installation root.

Rerunning from the installed command reconfigures that installed source version.
To install updated source, run setup from the reviewed updated checkout and
select the same installation root. Runtime images use distinct candidate tags;
proxy, engine and toolchain references are immutable IDs. An explicitly
authorized ordinary `--hull-build` still operates on the selected named runtime
image and is separate from setup's release transaction.

Shared host stores are not guaranteed backward-compatible across Hull upgrades.
All Hull wrappers on a host share the toolchain library (`hull-toolchains` and
host-saved recipe snapshots on macOS/Windows), dependency mirror profiles
(`hull-mirrors`), and project egress ACLs (`hull-acl`). Before upgrading Hull to
a new version, remove existing entries from each shared store; after upgrading,
reload them:

```bash
# Before upgrading Hull:
hull-core --hull-toolchain list
hull-core --hull-toolchain remove <name>
hull-core --hull-mirror list
hull-core --hull-mirror remove <name>
# In each project directory that defines ACLs:
hull-core --hull-acl list
hull-core --hull-acl remove <id>

# After upgrading Hull (run setup from the reviewed updated checkout):
hull-core --hull-toolchain add <recipe.json>
hull-core --hull-mirror add <profile.json>
# In each project directory that needs ACLs:
hull-core --hull-acl add <rule>
```

On macOS and Windows, `--hull-toolchain remove <name>` also deletes the
matching host-saved recipe snapshot under `~/.config/hull/shared/toolchains/`.
Removing entries from these stores never touches wrapper credentials, project
files, or persistent toolchain state (`~/.config/hull-toolchain-state/` on
Linux/WSL, or `~/.config/hull/shared/.config/hull-toolchain-state/` on macOS and
Windows).

The first release whose session engine runs nested containers on the kernel's
overlay file system needs the toolchain image store rebuilt once. Earlier
releases wrote the store's layers for fuse-overlayfs, which containers/storage
records as `true` in `.images/storage/overlay/.has-mount-program` inside the
library. Before it prepares anything, setup checks that marker:

- With no installed toolchain listing an image, setup lists the deletion of the
  old store in its plan and deletes it after your consent, once no session
  engine uses it. The next image toolchain you add creates the store again.
- On macOS and Windows, with image toolchains installed, setup stops. Close the
  wrapper sessions, remove the dedicated machine (`podman machine stop hull`,
  then `podman machine rm hull` for the default machine name), and rerun setup:
  it recreates the machine and offers to restore the toolchains saved on the
  host. Everything inside the machine can be recreated this way, except local
  images: setup names the toolchains that use one, and the restore reports
  them. Build each of those images again in the new machine, for example with
  the kit that built it, and add the recipe that build writes with
  `--hull-toolchain add <recipe.json>`; then run `--hull-toolchain restore`
  again for the toolchains that require them.
- On native Linux, with image toolchains installed, setup stops and names them.
  Remove them with `--hull-toolchain remove <name>`, which the installed release
  still runs, rerun setup, and add them again with
  `--hull-toolchain add <recipe.json>`.

Until the store is rebuilt, `--hull-toolchain add`, `restore` and `verify`
refuse image toolchains, and sessions start their container engine without
the library's image store and warn. Rolling back to an earlier release keeps
working, because its engine reads the new store; its toolchain command marks
the store `true` again, though, so moving forward afterwards needs the rebuild
once more.

The previous release is retained. For rollback, stop setup updates, take the
same installation lock, inspect the previous release and its `setup.json`, then
atomically replace `current` with a symlink to that release. Alternatively run
the prior manual wrapper with its explicit environment. Never delete state to
roll back. Automatic pruning is not provided. A setup that does not activate
its candidate, because it failed, was cancelled or was interrupted, removes the
`setup-<release>` tags it created for that candidate (runtime, engine, proxy,
toolchain), including the tags it added to images it reused. It keeps every
other name of those images, and reports an image left without a name with
`podman image rm <id>`. Enabled user sockets and other
persistent effects remain and are reported; setup does not remove shared
engine resources or undo service enablement automatically.

Each wrapper owns its setup image IDs. Setup labels the proxy, engine and
guard toolchain images it builds with `io.hull.product=<wrapper>`, so different
wrappers on the same Podman engine get distinct immutable image IDs while
Podman still shares their underlying filesystem layers on disk. Multiple
releases of the same wrapper can still share an image ID when build inputs are
unchanged, and pre-migration installations built before this label existed may
still share an unlabeled image ID across wrappers until setup reruns (causing
`podman ps` to display another wrapper's tag for those older containers). Setup
records these images by immutable ID, so a launch always uses the image its
release recorded. To inspect the immutable image ID of each running container
and every tag naming an image:

```bash
podman ps --format '{{.Names}}  {{.ImageID}}'
podman image inspect --format '{{.RepoTags}}' <id>
```

Tags of older releases, of earlier runs that ended before the cleanup rule
above, or of killed runs can remain. Setup does not remove them on its own,
because an image may be in use by any installation root of any wrapper on the
same Podman engine. A `setup-*` tag can be removed by hand only when no release
names it and no release records its image ID, in every installation root of
every wrapper that uses that engine. Run the commands below where the
installations and their images are: on Linux and WSL as the user who ran setup,
and on macOS and Windows inside the machine (`podman machine ssh hull`). The
glob covers the default installation roots, `~/.local/lib/<wrapper>`; add
`<root>/releases/*/setup.json` for every other root, which the `installation=`
line of its managed command names. The commands change nothing: they print the
tags that can be removed, and stop when they find no release.

```bash
(
  files=(~/.local/lib/hull-*/releases/*/setup.json)   # add the other roots here
  [[ -f ${files[0]} ]] || { echo 'No setup.json found: run this where setup installed the wrappers.' >&2; exit 1; }
  keep=$(grep -hoE '"(image|image_id|proxy_image|engine_image|toolchain_image)": "[^"]+"' "${files[@]}" \
      | cut -d'"' -f4 | sed 's/^sha256://')
  podman images --format '{{.Repository}}:{{.Tag}}' | grep ':setup-' | while read -r tag; do
      id=$(podman image inspect --format '{{.Id}}' "$tag") && [[ -n $id ]] || continue
      grep -qxF -e "$tag" -e "${id#sha256:}" <<<"$keep" || printf '%s\n' "$tag"
  done
)
```

Remove each printed tag with `podman untag <tag> <tag>`. Untagging removes only
that name: an image left without names stays until `podman image rm <id>` or a
prune deletes it. Do not remove an image by ID with `podman image rm --force`,
which deletes it for every release or pre-migration installation that records it.

If rolling back across a command-path or dispatcher-protocol change, restore
the matching command/configuration as well; changing only `current` does not
recreate a retired command or adapt an older launch helper's interface.

## Windows with Podman machine

On Windows, setup runs from the checkout through the PowerShell entry, in an
interactive window:

```powershell
.\hull-core.ps1 --hull-setup
```

The entry first checks these things, and stops with status 1 when one fails:

- `hull-core.sh`, `launcher/core.sh`, `agent/launcher.sh` and
  `launcher/windows/enter.sh` have LF line endings; the message names the
  first file with CRLF and the command above;
- both `podman.exe` and `wsl.exe` are available on `PATH`;
- no other Podman Machine (such as `podman-machine-default`) is currently
  running; if one is running, stop it with `podman machine stop <name>` first;
- if the dedicated `hull` machine (override: `HULL_CORE_WINDOWS_MACHINE`)
  does not exist yet, setup initializes it as a rootless WSL machine (leaving
  CPU, memory, drives and `.wslconfig` to WSL), configures `--import-native-ca`
  if you opt into Windows host CA trust, saves `%USERPROFILE%\.config\hull\machine.json`,
  acquires a session lock under `%LOCALAPPDATA%\hull`, and starts the machine;
- the user's runtime directory `/run/user/<uid>` exists and is writable in the
  resolved WSL distribution (typically `podman-hull`, override:
  `HULL_CORE_WSL_DISTRO`). Podman creates it when it starts the machine.
  A distribution that `wsl.exe` alone started lacks it, and no `podman` command
  works there (status 125). Run `wsl --terminate <distro>`, then retry.

When setup finishes, the entry releases its session lock and stops the dedicated
machine if no other sandbox wrapper session is active.

It then runs `bash hull-core.sh --hull-setup` inside that
distribution as its user (`user`, or `HULL_CORE_WSL_USER`), starting in
the checkout's drive mount, for example `/mnt/c/Work/hull-core`.

Setup runs through the checkout's `launcher/windows/enter.sh`. The machine runs
systemd, its user manager and the Podman service in PID and mount namespaces
of their own; its login shells enter them with `/usr/local/bin/enterns`.
The helper enters them the same way:

- `sudo -n nsenter --target <systemd> --mount --pid`, then `sudo -n -u <user>`
  back to the user;
- the environment crosses `sudo` in a private file under `/run/user/<uid>`,
  which the inner part reads and removes;
- the working directory, the terminal and the exit status stay;
- `XDG_RUNTIME_DIR` becomes `/run/user/<uid>`.

The machine's user needs `sudo` without a password, which Podman machines
provide; otherwise setup stops with status 1 and says so. Inside those
namespaces setup and the machine's service share one rootless user namespace,
and the service check and the user manager work as on Linux.

No Windows variable is forwarded to setup, except `WRAPPER_WINDOWS_SETUP=1`,
`WRAPPER_HOST_CA_TRUST=0|1` (forwarding the host CA opt-in captured before
machine start so guest setup does not ask a second time), and an optional
`WRAPPER_WINDOWS_INSTALLATION`. That setup marker makes setup leave out the
Linux `PATH` guidance and the managed-command lines, and print that the Windows
entry starts sessions; the entry then prints the exact command. In an agent
wrapper, the pending authentication steps are for PowerShell too:

- a login that the user postpones is `<name>.ps1` followed by the login
  arguments, for example `hull-amber.ps1 auth login --claudeai`, or
  `<name>.ps1` alone for an interactive sign-in;
- an API key method asks to set `$env:<KEY> = '...'` in PowerShell before
  `<name>.ps1`, for example `$env:ANTHROPIC_API_KEY`. The entry forwards that
  variable by name.

`.\hull-core.ps1 --hull-install` runs the same checks, copies
the checkout's setup inputs and Windows scripts into
`%LOCALAPPDATA%\Programs\hull-core`, adds that folder to the user
`PATH`, and then runs setup from that copy. Later, `hull-core
--hull-setup` also runs from the installed copy, so the checkout can be
deleted.

Setup then works as on Linux:

- the checkout on drvfs is only the source; the installation, the command and
  the state go to the distribution's native storage, at the default paths
  above;
- setup finds the machine's own service at
  `/run/user/<uid>/podman/podman.sock`. Basic setup selects the network mode
  from the profile. Advanced setup offers every mode the profile allows
  (see [Choices and preparation](#choices-and-preparation));
- host CA trust is captured once on the Windows host before starting the
  dedicated `hull` machine. On a network that intercepts TLS (Podman 6.0
  or later), opting in configures `--import-native-ca` on the machine before
  boot, persists the choice in `%USERPROFILE%\.config\hull\machine.json`,
  and passes `WRAPPER_HOST_CA_TRUST=1` to guest setup so basic setup selects
  the machine's imported system bundle automatically without prompting a second
  time (see [Trusting a host CA on Windows](windows.md#trusting-a-host-ca-on-windows));
- the engine uses the `cgroupfs` manager: the memory and CPU budgets are not
  enforced, and the process budget uses the process rlimit, as the launch
  notices state;
- the images are built by the machine's engine.

After a successful setup the entry says to start sessions with
`hull-core.ps1` from a project directory. A launch looks for the
installation at `~/.local/lib/hull-core` in the distribution. When
setup installed it elsewhere, set `HULL_CORE_WSL_INSTALLATION` to that
absolute path before running basic setup or launching. When the machine is recreated, the installation is gone, and a
launch asks to rerun setup.

## Apple Silicon Podman Machine

Follow the [macOS guide](macos.md)
from a Mac terminal. The selected `libkrun` machine must already be running
and expose the same absolute writable project path in its Linux guest. Verify
the parent share as well when worktree mode is enabled. Keep the Mac launcher
checkout and machine control files outside the effective workspace.

Setup from the macOS entry also installs the managed command on the Mac
(`install-macos-managed-command`):
- Before contacting the guest, the entry refuses an unrelated file at
  `~/.local/bin/<name>`, or a `~/.local/lib/<name>` that is not a private
  directory of the operator.
- Both setup plans list `macOS command: <path>` before applying. Basic setup
  resolves the Linux paths automatically. In advanced setup, the path prompts
  identify settings that refer to the Linux guest.
- Only when the guest setup completes does the entry write the Mac copy:
  - every setup input, with the bytes sent to the guest, into a new private
    `~/.local/lib/<name>/releases/<id>`;
  - an atomic replacement of `~/.local/lib/<name>/current`;
  - the managed command, a `/bin/sh` script that runs the copy's entry.

  Setup run from the installed copy keeps that copy. A declined, failed or
  interrupted setup changes nothing on the Mac.
- If the Mac step fails after the guest activated its release, the entry says
  so, exits non-zero and keeps the previous command and copy.
- The last step names the command. When `~/.local/bin` is not on the Mac
  `PATH`, the entry prints the `export` line to add to `~/.zshrc`. Setup never
  edits shell startup files. Older copies stay, as on Linux; remove them by
  hand together with the command when uninstalling.

The host entry sends setup inputs to private staging in the guest. The guided
workflow prepares and activates the release on Linux storage, with the usual
review and rollback. Use native guest paths for settings, credentials, the
mirror and toolchain libraries, CA bundles and launch policy. The guest uses
its own rootless Podman service. macOS engine and SSH agent environment values
are excluded by the entry.

Add pinned Linux `aarch64` toolchain recipes and `aarch64` RPM or language
mirror profiles from protected guest paths (for example from the standalone
toolchain kit repositories' `aarch64` recipes and mirror profiles) using
`--hull-toolchain add <recipe.json>` and
`--hull-mirror add <profile.json>`.

### ARM64 nested systemd check

From the guest, prepare the disposable upstream Rocky Linux 9 init image and
verify that Podman selected Linux ARM64. Its default command is `/sbin/init`.
The guest's launch engine must delegate a cgroup v2 subtree with the systemd
cgroup manager for this check.

```bash
sample=docker.io/rockylinux/rockylinux:9-ubi-init@sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25
podman pull "$sample"
podman image inspect --format '{{.Os}}/{{.Architecture}}' "$sample"
HULL_RUNTIME_TESTS=1 \
  python3 -m unittest discover -s tests -p test_runtime.py -k test_systemd_runs_in_nested_containers
```

Run the check from the reference checkout inside the guest with the runtime
and session-engine images prepared. It builds the ARM64 sample offline from
the local Rocky Linux image, starts a nested systemd container, and checks a
unit and its journal. The platform and
manifest digest are published in the [Rocky Linux ARM64 manifest](https://hub.docker.com/layers/rockylinux/rockylinux/9-ubi-init/images/sha256-583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25).

## Readiness and authentication

Setup smoke-checks the actual installed wrapper with the selected state, network
and CA settings, without credentials in its environment. It checks the Bash
shell; offline smoke also exercises enforced Unix socket denial, direct egress
denial and own-loopback/pair compatibility. ABI query success alone is not
accepted. Failure prevents activation and returns nonzero.

When the smoke launch fails, or does not confirm readiness, setup prints the
last lines of the wrapper's standard error, labeled `hull-core: smoke:`,
before `setup incomplete`. For example, a wrapper refusal of a state directory
appears there. The excerpt holds at most 5 non-empty lines of at most 2048
characters, with control characters removed. A successful smoke prints none of
it, so routine wrapper notices stay hidden.

Completion distinguishes:

| Result | Meaning |
| --- | --- |
| `Sandbox: ready`, authentication not applicable | Installation and smoke passed. The reference profile has nothing to authenticate. |
| setup incomplete | A prerequisite/preparation/smoke step failed. Setup returns nonzero and leaves the last activated release selected. |

Profiles with authentication methods (the agent wrappers) add login assistance
and a separate authentication status here; the reference shell never asks for
a login or a key.

The wrapper reclassifies Podman 4.3's successful `Should restart: false` message
as informational (`INFO[...]` or `level=info`), preserving its timestamp and
message. All other stderr bytes, including actual restart-check errors, remain
unchanged; interactive prompts do not wait for a newline. The host-side adapter
is installed by setup and its owned process shares the wrapper shutdown budget.
Legacy direct unrestricted installations lacking host Python or the adapter keep
their original Podman diagnostics instead of gaining a Python prerequisite.

## Verification

Synthetic tests use fake engines, PTYs and disposable native state:

```bash
python3 -m unittest discover -s tests -p test_setup.py -v
bash tests/run-runtime.sh --setup       # container-provided Python/native storage
bash tests/run-runtime.sh --setup-runtime  # opt-in real rootless setup acceptance
bash tests/run-runtime.sh --qualification  # installed-path gate and report checks
```

Runtime checks use existing prepared images, disposable installation/state and
an existing same-host service; they do not enable user services or access real
credentials. Real systemd activation requires a user to accept its setup
prompt. Record unexercised variants as unavailable in `docs/validation.md`.

The `container-setup` requirement coverage is:

| Requirement | Verification |
| --- | --- |
| Dedicated interactive setup invocation | PTY early-dispatch, mixed-argument/pipeline rejection and help precedence tests |
| Workflow questionnaire with explicit defaults | Default/retry/conflict PTY checks; fixture profiles with and without methods; saved-choice rerun; real offline/unrestricted paths |
| Setup without a launch service offers only unrestricted networking | Probe order and user-manager unit tests; confirmed, declined and saved-offline questionnaires; real-wrapper PTY run with a failing `systemctl` |
| Optional authority requires deliberate selection | Questionnaire without delegation; separate service confirmation; saved worktree/TTY checks |
| Saved delegation preferences are migrated | Schema 2 preferences with delegation migrated by setup with a notice; managed launches refused until then |
| Installed host prerequisites only | Missing command, unsupported context/platform and strict failed/malformed engine-response tests |
| User-scoped Podman service preparation | Synthetic accepted/declined/unavailable systemd and exact-endpoint tests; real existing-service reuse |
| Reviewed setup mutations and maintenance | Declined plan has no filesystem/image mutation; scoped maintenance/environment tests |
| Protected complete installation | Native manifest copy from Windows checkout; path/ancestor/overlap/state/privacy checks |
| Installation inputs with carriage returns are refused | CRLF manifest input refused before a release exists, with the LF re-checkout command |
| Mode-specific image and guard preparation | Inspection/recipe pin/build failure/guard preflight tests; real compilation and offline/unrestricted smoke |
| Persistent non-secret managed launch preferences | Schema/privacy/secret rejection, empty overrides, argv/stdin/cwd/TTY/status/signal and future-mount tests |
| Credential-preserving authentication assistance | Fixture-profile login success/failure/cancellation and absent-key cases; no-method profile skips authentication |
| Verified readiness with separate authentication status | Actual installed guard, CA off/on, shell smoke and not-applicable authentication |
| Repeatable setup with owned recovery | Lock/publication/interruption/container cleanup tests; real rerun and failed-candidate rollback |

Adversarial regression checks additionally cover managed-command relocation,
retirement failure/rollback, legacy dispatcher upgrade and writable aliases.
Timeout checks include an already-exited group leader and a descendant that
closes pipes on TERM while continuing to run. Tests use a separate Linux
subreaper to collect their own orphaned descendants without leaving zombies.
