# Propagating the shared components

`network/`, `setup/` and the shared tests listed in `tests/test_alignment.py`
are written here and copied unchanged to Claude, Codex, OpenCode, Pi,
Antigravity and Rovo Dev. `hull-core` is the only repository that edits them; it took
over this role from `hull-amber`, and the tags `hull-ref-1` to
`hull-ref-23` keep their commits here, so adoptions continue from them.
Each wrapper pins the copy with `tests/test_reference_copy.py`, which names a
reference tag `hull-ref-N`, its commit and the SHA-256 of every copied file.
The durable contract is
[reference-propagation](../openspec/specs/reference-propagation/spec.md).

A wrapper never edits a shared file. A defect found in a wrapper is fixed here,
published under a new tag and propagated again.

## Publication privacy

Configure a GitHub-provided noreply address for each clone that creates commits
or annotated tags. Copy it from your GitHub email settings, then check the
effective author and committer.

```bash
git config --local user.email '<your GitHub noreply address>'
python3 -I .github/scripts/privacy.py identity
```

Git accepts per-command and environment overrides. If the check reports an author
or committer violation, review those overrides as well as the repository setting.
Both GitHub user noreply formats are supported. GitHub's web-flow service mailbox
is also permitted for the committer role.

The checker reads original Git metadata for every commit reachable beyond the
repository's fixed public baseline and reads each annotated tagger along the
path to the target commit. For a history error, use a complete clone containing
that baseline. For rejected unpublished objects, correct the identities before
offering them for transfer. A mailmap changes display names and addresses only.

Previously distributed commits, tags, archives, checksums and attestations retain
their original contents. The policy covers new objects past the baseline and
current publication candidates.

Enable local checks explicitly from a reviewed checkout of each pushing clone.
Linked worktrees share the installed copies in the clone's Git directory.
Run `install` again from a reviewed revision to update them.

```bash
python3 -I .github/scripts/privacy.py hooks install
python3 -I .github/scripts/privacy.py hooks status
python3 -I .github/scripts/privacy.py hooks remove
```

If Git has a custom hook path or an existing hook conflicts, keep that setup
and integrate the checks into the existing hook chain. Run `identity` and
`staged` before commits and automatic merges. Pass Git's pre-push input to
`python3 -I /path/to/reviewed/privacy.py hook pre-push` from the existing push
hook. Keep the integrated checker in trusted storage. Removal preserves
files edited since installation.

For manual verification, use each proposed branch and tag ref. Substitute the
ref names you intend to push.

```bash
python3 -I .github/scripts/privacy.py check --ref refs/heads/main
python3 -I .github/scripts/privacy.py check --ref refs/tags/v1.2.3
```

GitHub CI repeats the repository and release checks after checkout. Use the
local checks to catch a disclosure before the objects are transferred.

The documentation check recognizes placeholders and the synthetic or system
profiles `agent`, `alice`, `bob`, `core`, `default`, `example`, `me`, `node`,
`operator`, `podman`, `public`, `root`, `runner`, `sandbox`, `test` and `user`.
Prefer `$HOME`, `%USERPROFILE%`, `<workspace>`, `me` or `operator` in new examples.
Example addresses are synthetic at `example.com`, `example.net` and
`example.org`, below `.example`, `.invalid` and `.test`, and with the bare
local part `user` at any domain, as in `user@github.com`.

## 1. Decide whether a new tag is needed

Shared work is a planned change or a maintenance update that modifies, adds
or removes a file under `network/`, `setup/` or `launcher/`, or a test listed
in `SHARED_TESTS`. Tag shared work once per working session with the next
`hull-ref-N` on its last merge into `main` after the checks below. Each piece
of work records that tag and its checks in its own `docs/validation.md`
section. Work outside the shared inventory creates no tag.

Before tagging, run in this repository's working session every mode that
`python3 -I tools/select-tests.py --tag <previous tag>` prints for the files
changed since the previous tag, in full, without `-k` selections. This
includes the fixture-only modes, which the wrappers no longer run (below): the
reference's record is their evidence. A mode the session cannot run, such as a
runtime mode in a session without a container engine, is recorded as
unavailable in the session with its reason, and does not block the tag. A mode
that ran and fails because of the change does.

The wrappers' checklist comes from the map of source areas,
`tools/test-areas.json`, read through `tools/areas.py` (the `test-selection`
capability). It covers only what a wrapper's own inputs can change: its image,
its profile, its own tests and the gate through its own wrapper. The map's
`wrapper_modes` lists the runner modes that run them: `--setup-runtime`,
`--qualification`, `--wrapper`, the default runtime mode and `--network`. The
other modes (`--setup`, `--guard`, `--mux`, `--network-policy`,
`--network-feasibility` and the unit discovery `--shared`) run only the shared
tests with the fixture profiles, so their result in a wrapper equals the
reference's. For each changed shared file the checklist names the runner modes,
`-k` selections, images to prepare and manual steps of the areas that cover the
file, limited to the wrapper modes the target's runner offers:

- **Always:** `unit`, the host unit tests `tests.test_reference_copy` (the
  pin), `tests.test_alignment` and `tests.test_agent_profile` (the shared
  modules that read the wrapper's real profile). For each changed file, the
  checklist appends the unit modules named by its matching areas, in map order,
  if the target has them, they are outside the release's shared inventory and
  no mode in the map runs them. Each module appears once. The command uses
  `HULL_TEST_TMPDIR` on private storage. `--shared` is never named.
- **A changed shared test module:** the mode that runs it, when it is a
  wrapper mode, and the modes of the target's test modules that import it. A
  fixture-only module runs in the reference only.
- **A changed test helper:** the modes of the target's test modules that name
  it.
- **A file in the new tag's `SHARED_CODE`:** `--qualification`.
- **The engine inputs:** the `-k` selections of the engine cases where the
  target defines them, and the full modes otherwise. A selection is dropped
  when its mode is already named in full.
- **A file the map does not cover, or one of its cross-cutting files** (the
  fixture profiles, `tests/sandbox_profile.py`, the runner,
  `network/agent_profile.py`): every wrapper mode the target's runner offers.
  The report names the file.

The report ends with `checklist map: tools/test-areas.json sha256 <digest>`,
the map the checklist came from; the adoption's record keeps it.
Run the adoption checklist on WSL or the macOS Podman Machine as follow-up
after closure (step 5).

The reference uses the same map for its own changes:

```bash
python3 -I tools/select-tests.py                         # the working tree's changes
python3 -I tools/select-tests.py --tag hull-ref-N     # since the previous tag, modes in full
python3 -I tools/select-tests.py --full                  # everything, for a release
```

Run the selector for both planned changes and maintenance updates. Keep
its output with its `map sha256` in the work's `docs/validation.md` section.
Record each command's result, the unavailable checks with their reason and
the follow-up. Cite existing records for any evidence used.

`tests/test_areas.py` fails when a tracked file, a runner mode, a
qualified file or a launcher entry point is outside the map.

The checklist also names the images the entries need: the runtime image
always, and the guard toolchain for `--qualification` and `--network`.
`SHARED_CODE` is read from the new tag: qualification digests
those files, and the shared runtime fixtures must install them.

### Check the historical inventory tag

`hull-core` CI reads the real shared inventory at the historical reference tag
`refs/tags/hull-ref-12`. Before a reference tag is adopted, check that the tag
is published on `origin` and that it peels to the trusted commit. The locally
verified commit is `48fa126e3ee389b7012e8659591aa3aa975ce750`:

```bash
git ls-remote --exit-code origin 'refs/tags/hull-ref-12^{}'
git rev-parse 'refs/tags/hull-ref-12^{commit}'
```

The first command prints the peeled commit on the remote, the second the local
one. An absent remote ref means the verified tag must be published through the
normal procedure first. To make an already published tag available in a fresh
checkout, fetch it with
`git fetch origin 'refs/tags/hull-ref-12:refs/tags/hull-ref-12'`. A commit that
differs from the trusted one needs investigation before release. The shared CI
checkout fetches full history and tags (`fetch-depth: 0` in
`.github/workflows/ci.yml`), so a fresh checkout has this tree; if the tag is
still unavailable, `RealSharedInventory.test_old_tag_inventory_is_readable`
fails naming the exact ref and these recovery commands.

Record every mode and its result in `docs/validation.md`, under a section that
names the new tag. Do not tag while a mode that ran fails because of the change.
Archive each implemented OpenSpec change included in the tag before creating
it, so the tag's main specs hold the change's deltas. A change still active at
a tag leaves its deltas out of that tag's main specs; wrappers receive them
with the first tag whose main specs hold them.
When the change closes, merge it into `main`, then create an annotated tag on the
merge commit:

```bash
git tag -a hull-ref-N -m "Reference hull: <one-line summary>"
```

In the same merge, update this repository's own parity table in
`docs/network-contract.md`: change the `Reference (...)` cell of the
`hull-core` row to the new tag. Each wrapper row keeps the tag that
wrapper has adopted (`Adopted hull-ref-N: ...`). In a wrapper, `--apply`
moves only two cells of the "Contract adoption" column: the wrapper's own and
the reference row's. The "Real enforcement" cells name the tag each result ran
at, and keep it.

### Releases

Host verification runs once per product release `vX.Y.Z`, after its tags.
The release's reference is the latest `hull-ref` tag pinned by every
wrapper at its candidate. At that reference tag, `tools/release-run.sh` runs
every entry of `python3 -I tools/select-tests.py --full` on WSL (`x86_64`)
and on the macOS Podman Machine (`aarch64`, SELinux enforcing), with all
modes in full. Record the release under
``## Product release `vX.Y.Z` (date)`` in `hull-core`
`docs/validation.md`. Name the reference tags it covers since the previous
product release and list a pending entry per host:

```text
- `bash tools/release-run.sh hull-ref-N` on WSL: pending.
- `bash tools/release-run.sh hull-ref-N` on the macOS Podman Machine: pending.
```

The runner builds without pulling base images, so each host first pulls the
digest-pinned bases of the checked-out recipes and the test samples of its
architecture, `x86_64` or `aarch64` as `uname -m` reports it. The recipes
cover the runtime, guard toolchain, session engine, proxy, PowerShell lint
image and the architecture's systemd sample. The Alpine sample comes from
`tests/engine_runtime_cases.py`. Without the systemd sample,
`test_systemd_runs_in_nested_containers` skips as `NOT PREPARED` and the run
fails. Write the pull script once on each host, beside the clones and outside
the `hull-core` clone, because the release runner refuses a clone with
untracked files. The commands use `~/hull-releases`. On the Mac, write it from
the Mac into the directory that the machine shares.

```bash
mkdir -p "$HOME/hull-releases"
cat > "$HOME/hull-releases/pull-release-images.sh" <<'SCRIPT'
#!/usr/bin/env bash
# Pull the pinned bases and test samples of a hull-core checkout for this host.
set -Eeuo pipefail
cd -- "$1"
arch=$(uname -m)
case "$arch" in
    x86_64 | aarch64) ;;
    *) printf 'unsupported architecture: %s\n' "$arch" >&2; exit 1 ;;
esac
bases=$(awk '$1 == "FROM" && $2 ~ /@sha256:/ {print $2}' \
    Containerfile network/guard-build.Containerfile launcher/engine/Containerfile \
    network/Containerfile tools/powershell.Containerfile \
    "tests/systemd-sample.$arch.Containerfile")
mapfile -t images <<< "$bases"
alpine=$(sed -n "s/^ *'$arch': '\([^']*\)',\$/\1/p" tests/engine_runtime_cases.py)
[[ -n "$alpine" ]] || { printf 'no %s engine sample in tests/engine_runtime_cases.py\n' "$arch" >&2; exit 1; }
images+=("$alpine")
for image in "${images[@]}"; do
    podman pull "$image"
done
SCRIPT
```

After the user pushes `main` and the product release tags, run these lines
in the WSL `hull-core` clone. On the Mac, use the machine procedure below.

```bash
git fetch origin --tags
git switch --detach hull-ref-N
bash "$HOME/hull-releases/pull-release-images.sh" "$PWD"
bash tools/release-run.sh hull-ref-N
```

The runner refuses, with exit status 2 and before it writes anything, unless
`hull-ref-N` is an annotated tag, `HEAD` is its commit and
`git status --porcelain` is empty: an untracked change directory would add a
check to the full tier. Then it:

- records the commit and tag, the kernel, Podman, the cgroup manager and
  controllers, the OCI runtime and the free space, and builds and runs nothing
  when less than 1 GiB is free in the home or temporary directory;
- builds from the tag, without pulling base images, the runtime image
  (`--hull-build` under maintenance), the guard toolchain image from
  `network/guard-build.Containerfile` and the engine image, and records each
  ID; when a build fails, no entry runs;
- runs the unit tests with `HULL_TEST_TMPDIR` on a new private directory: on
  the host's Python when it is 3.11 or later, otherwise in the runtime image
  it built (the Rocky 9 lab host has Python 3.9);
- runs every lint, check and runner mode to its own full log, also after a
  failure, and records the image tags around `--setup-runtime`;
- lists the manual steps and the workspace checks as not run. A workspace
  check, such as `python3 -I tools/parity.py check block section`, needs every
  sibling checkout (`workspace_checks` in `tools/test-areas.json`), so the
  session that changes a shared text runs it instead;
- writes `summary.txt`: each build and entry with its exit status and result
  line, then every skipped test with its reason. A skip that asks to prepare an
  image is marked `NOT PREPARED` and fails the run;
- packs the logs, `summary.txt`, `checklist.txt`, `env.txt` and the image lists
  into `~/sbx-logs-hull-core-hull-ref-N-<host>-<time>.tar.gz`, a new archive
  for each run, beside the directory of the same name.

Its exit status is zero only when every build and entry passed. It never
commits, switches branches, fetches, pushes or removes images. To rerun only
some entries, for example after fixing a host problem, name them as
`checklist.txt` does: `unit`, a lint or check name, or a mode without `--`
(`runtime` for the default mode). The preflight and the builds run again, into
a new archive:

```bash
bash tools/release-run.sh --only mux,network hull-ref-N
```

For each host, replace its pending entry in the release section with the
result: the archive's name, then the build, entry and skip lines of its
`summary.txt`, and its `result:` line. When a rerun with `--only` passes an
entry that failed, record both archives. Keep the archives with the operator's
records; the repository holds only the summaries.

Each reference tag's checks are in the work's own record. Its host follow-up
resolves to the next product release and names that release when the runs
pass. Wrappers validate adoptions in their own working session (step 3) and
cite the pending follow-up in their records. Fix a shared failure in a
planned change or maintenance update under a new reference tag, which the
wrappers adopt. The fix ships in a patch release when the user asks.

#### macOS Podman Machine

Keep the `hull-core` and wrapper clones together on the Mac under the home
directory, in a directory shared at the same path by the rootless `hull`
machine. The commands below use `~/hull-releases`. The machine's default user
needs Bash, Git, Python 3.11 or later, GNU tar, coreutils and its rootless
Podman service. Fetch and check out the reference tag from the Mac.

```bash
reference="$HOME/hull-releases/hull-core"
tag=hull-ref-N
git -C "$reference" fetch origin --tags
git -C "$reference" switch --detach "$tag"
```

Write the pull script of the [release procedure](#releases) from the Mac.
The machine runs it from the shared path, with no SSH standard input, and
pulls the `aarch64` images.

```bash
podman machine ssh hull "bash '$HOME/hull-releases/pull-release-images.sh' '$reference'"
```

Start the release runner inside the machine as a user service. It continues
if the SSH connection drops. Follow its output with the user journal.

```bash
unit="hull-release-$tag-$(date +%Y%m%d%H%M%S)"
podman machine ssh hull "cd '$reference' && systemd-run --user --same-dir --collect --unit='$unit' bash tools/release-run.sh '$tag'"
podman machine ssh hull "journalctl --user -f -u '$unit'"
```

For an adoption run, update the wrapper clone to its product release from
the Mac and prepare the images named by its checklist in the machine. From
the same reference checkout, start `tools/adoption-run.sh` (step 5) with
`systemd-run --user --same-dir --collect`, giving the job its own unit name.

Copy each completed archive from the machine's home directory to the Mac.
Use the archive name reported by the runner. The release record cites the
Mac copy, which survives machine recreation.

```bash
archive=sbx-logs-hull-core-hull-ref-N-machine-time.tar.gz
archives="$HOME/hull-releases/archives"
mkdir -p "$archives"
podman machine ssh hull "cp -- \"\$HOME/$archive\" '$archives/'"
test -s "$archives/$archive"
```

### Publication checks on GitHub

Start with the [product release steps](release-cycles.md#product-release).

Pull requests and pushes to `main` run the shared `verify` job in
`.github/workflows/ci.yml`. Make that GitHub Actions check required for merges
into `main` in each repository, through branch protection or a ruleset, after
the repaired `verify` check has passed there. A failed, pending or missing
`verify` check then blocks the merge.

A product release tag (`vX.Y.Z`) may be pushed only for a commit that:
- is reachable from published `main`;
- has a successful `main` CI run for that exact commit;
- has a `release-smoke.json` that confirms the version on `x86_64` and
  `aarch64`.

#### Smoke-test the candidate on real hosts

Choose the candidate commit C, with `VERSION` and the `CHANGELOG.md` section
final. Package it and run the extracted-archive self-check from the checkout
at C:

```bash
export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)
python3 -I -B .github/scripts/package_release.py --output-dir ../candidate-dist
python3 -I -B .github/scripts/package_release.py --verify-archives ../candidate-dist
```

The self-check verifies `SHA256SUMS` and refuses links, absolute paths and
`..` members. It then extracts both formats with their file modes and requires
identical trees. From the extracted tree it requires every path of
`setup/common.py --manifest`, and checks that `bash ./<name>.sh --hull-version`
prints `<name> X.Y.Z`. On macOS, `--hull-help` must print a paragraph that
starts with `<name> on macOS `, a blank line, then exactly `help/main.txt`.
On other hosts, `--hull-help` must print exactly `help/main.txt`. The
self-check needs no network, Podman or installation.

On one `x86_64` host (native Linux, WSL or Windows) and one `aarch64` host
(Apple Silicon macOS), copy the archives and run three checks:

1. `setup`: extract the `.tar.gz` archive (the `.zip` archive on Windows) into
   a new directory. From that directory, run guided setup with the offline
   defaults: `bash ./<name>.sh --hull-setup`, or `.\<name>.ps1 --hull-setup`
   on Windows. The check passes when setup completes, including its sandbox
   smoke check.
2. `version`: the managed command that setup printed reports `<name> X.Y.Z`
   with `--hull-version`.
3. `session`: from an empty scratch workspace, `<command> --hull-shell -c true`
   opens an offline session and exits 0.

Setup makes the candidate the current release of that product's installation.
The previous release stays available for rollback (see
[Managed installation and launch](setup.md#managed-installation-and-launch)).
Use a separate user account when the current installation must stay untouched.

Record each architecture's run in `release-smoke.json` at the repository root.
The file is per repository and never part of the release payload:

```json
{
  "version": "X.Y.Z",
  "runs": [
    {"arch": "x86_64", "commit": "<full C>", "date": "YYYY-MM-DD", "operator": "<name>",
     "host": "<host, OS and engine>", "tests": {"setup": "pass", "version": "pass", "session": "pass"}},
    {"arch": "aarch64", "commit": "<full C>", "date": "YYYY-MM-DD", "operator": "<name>",
     "host": "<host, OS and engine>", "tests": {"setup": "pass", "version": "pass", "session": "pass"}}
  ]
}
```

Commit only `release-smoke.json` on top of C and merge it into `main`. That
commit is the one to tag. The record is valid only when:
- each run's `commit` is the full ID of an ancestor of the tagged commit;
- nothing but `release-smoke.json` changed since that commit;
- `date` and `operator` are set;
- `setup`, `version` and `session` all read `pass` for both architectures.

A code change after the smoke needs a new smoke. CI prints the record's state
with `--report-smoke` and never fails on it.

#### Tag gate for wrapper requirement work

Before creating the tag, run the dry-run plan of each wrapper from the tag it pins to the commit to tag:

```bash
python3 -I tools/propagate.py ../hull-<w> <pinned-tag> <commit-to-tag>
```

No plan may list a requirement work item marked `before`. Resolve each such item in the wrapper, with the reference's text or a reviewed exception, before the tag. Leave items marked `range` for the adoption, which transcribes them with the code that implements them. Run this gate again after any change to the candidate commit's specs before tagging.

#### Check CI and tag

Confirm that the commit to tag is published and verified:

```bash
# Replace <candidate> with the full commit to tag.
git fetch origin main
git merge-base --is-ancestor <candidate> origin/main   # exit 0: reachable
git ls-remote --exit-code origin main                   # published main tip
```

Then open the Actions run for that exact commit and confirm that the `verify`
job passed, including its `Release packaging dry-run` step.

The step runs
`python3 -I -B .github/scripts/package_release.py --output-dir <dir>` with
`SOURCE_DATE_EPOCH` from the commit. The packager:
- refuses a payload whose Python files import a module that the checkout
  tracks outside `tests/`, `tools/` and `.github/` but the payload leaves out;
- verifies local documentation links in both archive formats;
- uses commit-pinned GitHub URLs for repository-only references;
- reports a broken local destination with the referring document.

The step then runs `sha256sum -c SHA256SUMS` and the
`--verify-archives` self-check on the output directory, all offline.

A run on any other commit is not evidence: if the exact commit has a failed,
pending or missing run, defer the tag.

Validate the tag name and the smoke record, then create and push the annotated
tag:

```bash
python3 -I -B .github/scripts/package_release.py --check-tag vX.Y.Z
python3 -I -B .github/scripts/package_release.py --check-smoke vX.Y.Z
git tag -a vX.Y.Z -m "<one-line summary>" <candidate>
git push origin vX.Y.Z
```

`.github/workflows/release.yml` calls the same `ci.yml` `verify` job on the tag.
Its `release` job waits for that job (`needs: verify`), then:
1. runs `--check-tag` and `--check-smoke`;
2. packages the archives and runs `sha256sum -c` and `--verify-archives`;
3. attests the archives and publishes with `gh release create ... --verify-tag`.

An invalid smoke record or a failed self-check stops it before any attestation
or release. The tagged-commit run confirms the release, but does not replace
the `main` check above.

#### Verify the published release

After the Release workflow succeeds, verify the published assets from this
checkout, on a host with `gh` logged in and network access:

```bash
python3 -I tools/verify-published-release.py vX.Y.Z hull-core hull-amber hull-cobalt hull-jade hull-opal hull-quartz hull-slate
python3 -I tools/verify-published-release.py --kit vX.Y.Z <kit repository>...
```

For each repository the tool:
- requires exactly `<repo>-vX.Y.Z.tar.gz`, `<repo>-vX.Y.Z.zip` and
  `SHA256SUMS`;
- reports the release URL and the commit the tag peels to;
- downloads the assets into a new directory and verifies the checksums;
- verifies each archive's build provenance attestation for the repository's
  `.github/workflows/release.yml` (`gh attestation verify --signer-workflow`).

Only then does it run, for a product, the same `--verify-archives` self-check
on the downloaded archives. With `--kit` it compares the two formats and
runs nothing.

The owner defaults to the owner of this checkout's `origin` remote, and
`--owner` overrides it. The downloads stay under `--dest`, by default a new
`release-verify-<tag>-<time>` directory. The exit status is non-zero when any
repository fails, and each failure names the repository and the check. Record
the output, with the tag commit and release URL, in the family release record.

## 2. Adopt the tag in each wrapper

Adopt each new reference tag in the continuous cycle as a maintenance update.
Use a planned change in the wrapper when the adoption needs a wrapper design
decision. Run the tool from this checkout, once per wrapper, starting with a
dry run:

```bash
python3 -I tools/propagate.py ../hull-jade hull-ref-M hull-ref-N
```

The tool refuses to change a target when:

- its tree is not clean;
- its manifest names another tag or commit;
- a tag is missing here;
- a copied file differs from the old tag (a fork);
- the branch `adopt-hull-ref-N` already exists;
- the target's `openspec/reference-requirements.json` is missing or differs
  from the manifest the old tag gives, when the old tag carries
  `tests/spec_alignment.py` and `tools/spec-classes.json`; a target without a
  manifest is accepted only when the old tag has no `tools/spec-classes.json`
  (or no `tests/spec_alignment.py`), as at `hull-ref-22`;
- its `docs/network-contract.md` has a parity table, but the tool cannot find
  the wrapper's row. It looks for one row labeled with the `display_name` of
  the wrapper's `agent/profile.json`, with the header's number of cells.

The dry run prints:

- the files to update, add and remove;
- files that changed but are outside the wrapper's adopted scope ("not adopted");
  a shared directory that the new tag introduces, such as `launcher/`, is
  adopted with the tag and listed under the added files;
- the documents and the number of references to update. For the network
  contract it also counts the old-tag and old-commit mentions it keeps, for
  example `docs/network-contract.md (3, 8 kept)`. When the new tag ships
  `docs/templates/*.md.tmpl`, the plan also prints `rendered docs:` listing
  `README.md` and the six user guides rendered from the target's
  `agent/profile.json` and optional `agent/readme-notes.md` (templates stay
  only in `hull-core`, and rendered docs stay outside
  `tests/test_reference_copy.py`);
- `review: <path>:<line>` for each line of the wrapper's own files that names
  a shared file of a directory where the tag adds or removes files;
- the reference's OpenSpec changes touched between the tags, under
  `reference changes:`, with each change's location at `HEAD` and its state at
  the new tag, and its delta capabilities;
- its `requirement work:` list against the new tag's manifest, or
  `requirement work: none`, and `requirement manifest:` naming the manifest
  the applied run writes;
- the commands to run in the working session, by changed component (step 1):
  `Prepare in the session:` and `Run in the session:`, then the images they
  need under `Images needed:`, and the map's digest under `checklist map:`;
- `migration:` lines while the wrapper's own runner still does what the
  narrow perimeter dropped (below);
- `Follow-up after closure:`, plain bullets with the runner line for WSL or
  the macOS Podman Machine and each manual step. Use the runner line with the
  product release's reference range (step 5);
- a validation-record template, whose table holds the session commands and whose
  follow-up list marks each entry as pending (step 3), and a commit message.

"Not adopted" files are expected while a wrapper has adopted only part of the
shared set, for example `setup/` before its guided-setup change. They are left
alone; the wrapper's own change that adopts them copies them later.

A review line asks one question: is this line part of a hand-written list of
that directory, which the added or removed file makes stale? For example, at
`hull-ref-36` Claude's `tests/test_network_runtime.py` copied the engine's
build inputs from its own list, which lacked the two added files. Fix such a
list on the adoption branch, preferably by reading the shared list (here
`engine.INPUTS`); a line that only mentions a file, such as a comment, needs
nothing. Lines of the shared files, the manifest, `docs/validation.md`,
`CHANGELOG.md` and `openspec/` are never listed.

Each reference change is listed with its location in this checkout, archived
or still active, its state at the new tag, and the capabilities of its delta
specs:

```text
reference changes: 2
  declare-engine-image-capabilities: archive/2026-11-26-declare-engine-image-capabilities; at hull-ref-N: active; specs: session-container-engine
  keep-parity-history-in-propagation: archive/2026-11-26-keep-parity-history-in-propagation; at hull-ref-N: active; specs: reference-propagation [not in target]
```

`[not in target]` marks only capabilities that `tools/spec-classes.json`
classes as `family`; they stay in `hull-core` and the adoption skips their
deltas, including reference-only capabilities such as `reference-propagation`
and `change-validation`. A `product` capability that the wrapper lacks is not
marked there; the plan lists it under requirement work as missing. A change
that is active at the new tag has no deltas in that tag's main specs, so the
adoption does not transcribe them and the requirement arrives with the first
tag whose main specs hold it.

The reference's main specs at the new tag are the source of truth for the
adoption. The plan's `requirement work:` lists each departure that the wrapper
check would report against the new tag's manifest, with its capability,
requirement and kind of departure. Each item is marked `range` when the
reference text of that requirement differs between the old and new tags,
including a requirement added or removed there, and `before` otherwise. When
nothing would be reported, the plan says `requirement work: none`.

For each listed requirement:
1. bring the wrapper's requirement to the new reference text with a three-way
   merge: the wrapper's text, the old reference text and the new reference
   text, with the wrapper's names;
2. or review its entry in `openspec/reference-exceptions.json` and update its
   digest and reason;
3. then run the checklist below, whose `tests/test_alignment.py` includes the
   wrapper check.

An adoption that needs a wrapper design decision, such as a tag whose
replacement for a removed hook has more than one reasonable form, is a planned
change in that wrapper and is adopted through it. In the adoption record, name
each reference change transcribed and the main specs it updates.

When the plan is right, apply it:

```bash
python3 -I tools/propagate.py ../hull-jade hull-ref-M hull-ref-N --apply
```

The applied run also writes `openspec/reference-requirements.json` from the
reference's main specs and `tools/spec-classes.json` at the new tag. Only
`tools/propagate.py --apply` writes that manifest; a failed run restores it or
removes it with the other files. A wrapper check uses it to compare the
wrapper's product specs, and `openspec/reference-exceptions.json` declares its
reviewed departures.

This switches the wrapper to the new branch `adopt-hull-ref-N`, copies the
files byte for byte, deletes removed files, and rewrites `REFERENCE_TAG`,
`REFERENCE_COMMIT` and the manifest. When the manifest's
`SIBLING = ROOT.parent / '<name>'` names another repository (manifests written
while `hull-amber` held the reference role), it also renames that
sibling, the docstring and the skip message to this checkout's directory name,
so the sibling check compares against `hull-core`; the dry run reports
it as `manifest: names ...`. A manifest without a `SIBLING` line is refused. It updates the tag and the full commit
only in current-state documents:

- every mention in `AGENTS.md`, `CONTRIBUTING.md`, `docs/setup.md`, and
  (when the tag has no `docs/templates/README.md.tmpl`) `README.md`;
- in `docs/network-contract.md`:
  - the old tag where the reference line names it with its commit,
    `` `hull-ref-M` (commit `<full commit>`) ``;
  - the old commit outside the parity table;
  - in the parity table, the old tag and the old commit in the "Contract
    adoption" cell of the wrapper's row and of the reference row.

  The rest of the contract keeps the old tag and the old commit: the "Real
  enforcement" cells, whose release-record links pin the commit each record
  was written at, the other wrappers' rows (which may hold the same tag), and
  prose that names the tag without its commit.

When the new tag carries `docs/templates/*.md.tmpl`, `--apply` also renders
`README.md` and `docs/{linux,macos,windows,toolchains,mirrors,security}.md`
via `tools/render_docs.py` using the target's `agent/profile.json` and
optional `agent/readme-notes.md`. Put wrapper-specific README notes in
`agent/readme-notes.md` rather than hand-editing rendered files, because the
next propagation re-renders them from the templates.

When the new tag carries `docs/templates/help/*.txt.tmpl`, the plan also lists
the rendered help files (`help/main.txt` and one file per management command)
under `rendered docs:`, and `--apply` writes them from the target's profile and
its static `agent/help.txt`. Every launcher entry prints these files
unchanged, so the wrapper commits them; `python3 -I tools/render_docs.py
--check --target <wrapper>` reports a stale one.

Adoption step for the help (first adoption of the tag that removes
`agent_help`): move the text that the wrapper's `agent_help` hook printed,
verbatim, to `agent/help.txt` (LF, ASCII, empty when the hook printed nothing),
delete the hook from `agent/launcher.sh`, and render `help/` again with
`tools/render_docs.py --target <wrapper>`. The plan prints this step as a
`migration:` line while the hook is still defined, and `tests/test_alignment.py`
fails on a leftover hook, naming `agent/help.txt`.

Apply the reference's applicable changelog entries from the range to the
wrapper's `## [Unreleased]` section, worded for the wrapper. Keep the
wrapper's past entries. The tool leaves `docs/validation.md`, `CHANGELOG.md`,
`todo.md` and archived OpenSpec changes as written. Commit, merge, tag,
push and test through the steps in this guide.

### Declared spec exceptions

`openspec/reference-requirements.json` holds the reference requirement
manifest written by `tools/propagate.py --apply`. `tests/test_alignment.py`
fails in a wrapper whose product specs depart from that manifest, unless each
departure is declared in the wrapper's own `openspec/reference-exceptions.json`
(hand-written per wrapper; a missing file means no exceptions, and an empty
list is valid):

```json
{
  "schema": 1,
  "exceptions": [
    {
      "capability": "container-launcher",
      "requirement": "Offline is the default runtime mode",
      "kind": "variant",
      "reference": "<sha256 of the reviewed reference requirement>",
      "reason": "Provider mode is the setup default of this wrapper; offline applies only when selected."
    }
  ]
}
```

Each entry names a normalized `capability` and `requirement`, a non-empty
`reason`, and a `reference` digest equal to the manifest's digest for that
requirement (`kind` is `variant` or `omitted`):

- `variant` accepts the wrapper's own text under that requirement title;
- `omitted` accepts the requirement's absence and fails when the wrapper
  carries it.

When the reference changes a requirement, its new manifest digest makes the
entry stale until it is reviewed and its `reference` digest updated, or its
spec text is brought to the reference's and the entry removed. The check also
fails on an unknown, stale or unneeded entry (a `variant` whose wrapper text
equals the reference). Prefer making reference text agent-neutral over declaring an exception; a rule that belongs to one agent belongs in a
wrapper's own capability, not in a shared product capability.

Two rules keep the specs aligned by review:

- every reference product text holds for every wrapper. A product capability's requirement names the session's
  container, application and options by their role, not as the shell or Bash. Behavior only the reference has is a
  requirement of its own, which each wrapper declares `omitted`, and a shared behavior a wrapper states belongs in the
  reference's text;
- a wrapper's own capability holds only the rules of its own agent, such as its CLI, authentication, approvals and
  agent-specific state. It never restates a product requirement, whose text is the one that applies. The wrapper check
  does not compare own capabilities, so each change or adoption that edits one keeps this rule by review.

### First adoption after `validate-releases-in-batches`

The checklist no longer names `--shared` or the fixture-only modes. The first
adoption of each wrapper after that change also narrows the wrapper's own
files, on the same branch, so its runner stops rerunning what the reference
already ran:

- `tests/run-runtime.sh`: `--wrapper` runs `tests/test_wrapper.py` only, and
  the `--shared` mode goes. The plan prints a `migration:` line for each item
  still to do.
- `tests/test_network_runtime.py`: the cases that
  [the launcher test map](launcher-test-map.md#network-runtime-cases) assigns
  to `reference:` go, and the installation copies every path of the qualified
  shared code (`SHARED_CODE`) instead of a hand-written list, as the
  reference's runtime tests do since `hull-ref-53`. A hand-written list
  misses files such as `launcher/macos/guest.py`.
- `AGENTS.md` "Testing Guidelines": no rule that reruns the shared launcher
  tests on every change.
- `tests/test_runtime.py` and `tests/test_network_runtime.py`: each run names
  its workspace with a random suffix, and the checks of remaining containers
  and engines match only that run's names, as the reference's suites do since
  `hull-ref-54`. Runner modes can then run at the same time on one engine.
- `tests/test_runtime.py`: every class that starts unrestricted sessions sets
  `TMPDIR` to its identical-path native volume, as the reference's do since
  `fix-runtime-ca-staging-path`. The launcher's session directory, with the
  staged CA bundle since `hull-ref-48`, must exist at the same path for the
  engine; under the runner's private `/tmp` it does not, and
  `test_ca_mount_and_environment` fails with `statfs …/ca-bundle.pem`.

Record these edits in the adoption's tasks and record, with the cases that
exercise them (step 3).

Two files belong to the shared set but lie outside the copied directories.
When a tag introduces or changes them, copy them by hand on the same branch:

- `hull-core.ps1` becomes `<wrapper>-container.ps1`, byte for byte.
  The thin Windows entry has the same text in every wrapper, and
  `tests/test_alignment.py` checks it.
- `.gitattributes` is copied as is. In a clean wrapper checkout, rewrite the
  working files with LF afterwards: `git rm -r -q --cached . && git reset --hard`.
  The line-ending test in `tests/test_alignment.py` then passes.

### First adoption of `hull-ref-1` (the family rename)

`hull-ref-1` is the first release after the family rename. The wrappers adopt it
from the release tag their manifest pins, which was created before the rename:
pass that tag as `<old>`. The tool resolves it from this repository's history
and moves the manifest to `hull-ref-1`. The same adoption change also renames
the wrapper's own identity, as the workspace change `rename-to-hull` lists for
each wrapper:

- `agent/profile.json` and `agent/launcher.sh`: the hull name, entry script,
  environment prefix, label namespace, images, state name, `/hull-home`,
  wrapper-owned variables, and `identifiers` with the name and its underscore
  form (`hull-amber` and `hull_amber`);
- the profile's new `harness` object (`name` and `vendor`). Shared validation
  requires it once the profile declares authentication methods. The rendered
  README takes its title, tagline and non-affiliation notice from it;
- the entry scripts, moved with `git mv` to `<name>.sh` and `<name>.ps1`;
- `Containerfile`, `.containerignore`, `agent/readme-notes.md`, the per-wrapper
  tests and the wrapper's docs and specs.

The checklist's `legacy` entry runs `tools/legacy-names.py` on the target. It
passes once the wrapper's current-state files name no pre-rename product,
prefix, option, path or tag.

### First adoption with toolchain state (`move-openspec-to-toolchain`)

The release of `move-openspec-to-toolchain` moves OpenSpec out of every image
and adds toolchain state with recipe schema 3, `--hull-toolchain check` and
the family reserved-path table `setup/family-paths.json`. Its adoption edits
the wrapper's own files on the same branch:

- `Containerfile`: remove `ARG OPENSPEC_VERSION`, the `NODE_EXTRA_CA_CERTS`
  export used only by the npm step, the `npm install` of
  `@fission-ai/openspec`, and any `openspec --version` build check. Keep the
  base digest, the Debian bootstrap and the package list. An agent CLI
  installed with npm keeps its own step.
- The image tests (`tests/test_image_pins.py`, `tests/image-smoke.sh`,
  `tests/test_runtime.py`): assert that `openspec` is absent instead of
  checking its version or pin.
- hull-amber only, in this same adoption: remove `.config/openspec` from
  `native.shared_dirs` in `agent/profile.json` and from `AGENT_SHARED_DIRS` in
  `agent/launcher.sh`. Otherwise the OpenSpec toolchain's state conflicts
  with amber's shared directory, and amber sessions stop with a toolchain
  state conflict. After this adoption, the reference removes the matching
  `ADOPTION_PENDING` entry in `tests/test_alignment.py`.
- Rebuild the wrapper's image under maintenance and run the image tests.

Until every wrapper has adopted the release, a wrapper on an older tag shares
the library and the host recipe snapshots with adopted ones. It ignores
toolchain state and refuses schema 3 recipes at `add`. On macOS and Windows,
its `--hull-toolchain restore`, including the restore that setup offers after
the machine is recreated, refuses the whole snapshot directory while it holds
a schema 3 snapshot (`schema must be 1 or 2`). Adopt the release in every
wrapper before recreating a machine, or run `restore` from an adopted
wrapper.

A wrapper that changes its configuration directory, `shared_dirs` or
`agent_mounts` destinations later updates `setup/family-paths.json` in the
reference first: the family table test in `tests/test_alignment.py` compares
the table with every sibling checkout present. It also reports a present
sibling whose profile names its directory but which the table omits, so a new
wrapper cannot escape conflict detection by never being listed.

The table lists all six wrappers. `hull-opal` (Rovo Dev) contributes its
`.rovodev` configuration directory, its `.config/acli` and `.local/share/acli`
shared directories and its optional `.agents` mount. Once listed, a schema 3
recipe from any wrapper that declares one of those paths is refused as a
conflict naming Rovo Dev as the owner.

An entry in `ADOPTION_PENDING` ties one table difference to the product's
exact reference tag. The stale-entry check fails if a present product still
pins that tag and no longer needs the entry. Once the product adopts a later
tag, the entry stops applying, and the reference removes it.

### First adoption after `protect-shared-setup-images`

The release of `protect-shared-setup-images` makes setup tag reused proxy and
toolchain images for the new release, and replaces the manual removal of old
`setup-*` tags in the setup guide. The old steps kept only the tags that a
`setup.json` names, so following them could untag the proxy and engine images
that installations record by ID and that several wrappers share.

Each wrapper owns its `docs/setup.md`, so the adoption edits it by hand on the
same branch. In the wrapper's guide, replace the paragraph that starts with
"Tags of earlier runs" and its code block with the reference's text, from
"Wrappers share images." through the untag warning. Keep the wrapper's own
name wherever the text names one. Also bring over the reference's sentence on
the abandoned candidate's tags (runtime, engine, proxy, toolchain).

Until the guide no longer contains `only for a tag that no setup.json names`,
the plan prints a `migration:` line for `docs/setup.md`. The line disappears
once this step is done.

`hull-opal`'s short guide links to the reference's guide and has no removal
steps. It gets a short section instead, which starts with "Wrappers share
images.":

- the shared proxy, engine and toolchain images;
- the record by image ID, and why `podman ps` can show another wrapper's tag;
- the rule in one sentence: remove a `setup-*` tag only when no `setup.json`
  of any wrapper names it or records its image ID, and never use
  `podman image rm --force`;
- a link to the reference's "Managed installation and launch" section at the
  adopted commit, where the commands are.

Until a guide without the old rule contains `Wrappers share images.`, the plan
prints a `migration:` line that asks for this note. `--apply` rewrites the
commit in the link on later adoptions.

### First adoption after `isolate-wrapper-setup-images`

The release of `isolate-wrapper-setup-images` adds `--label io.hull.product=<wrapper>`
to setup-built proxy, engine, and guard toolchain images and requires a matching
product label before reusing them. Different wrappers on the same Podman engine
therefore get distinct immutable image IDs while Podman continues to share their
filesystem layers on disk, and multiple releases of the same wrapper (as well as
pre-migration installations) keep using the ID-safe manual `setup-*` tag removal
procedure.

Each wrapper owns its `docs/setup.md`, so the adoption edits it by hand on the
same branch:

- In wrappers carrying the full removal steps, replace the paragraph starting
  with "Wrappers share images." (or the older pre-`protect-shared-setup-images`
  removal block) with the reference's text from "Each wrapper owns its setup
  image IDs." through the untag warning. Keep the wrapper's own name wherever
  the text names one.
- In `hull-opal`'s short guide (which links to the reference's removal steps),
  replace the short note starting with "Wrappers share images." with a short
  note starting with "Each wrapper owns its setup image IDs." explaining per-wrapper
  `io.hull.product` image IDs with shared filesystem layers, the ID-safe tag
  removal rule across retained releases and pre-migration installations, and
  the link to the reference's "Managed installation and launch" section at the
  adopted commit.

Until `docs/setup.md` drops both `only for a tag that no setup.json names` and
`Wrappers share images.` and contains `Each wrapper owns its setup image IDs.`,
`tools/propagate.py` prints a `migration:` line for `docs/setup.md`. The line
disappears once this step is done.

### First adoption after `document-upgrade-shared-store-reset`

The release of `document-upgrade-shared-store-reset` documents that shared host
stores (`hull-toolchains` and host-saved recipe snapshots, `hull-mirrors`, and
`hull-acl`) are not guaranteed backward-compatible across Hull upgrades, and
instructs operators to remove entries before upgrading and reload them
afterward.

- `docs/toolchains.md` and `docs/mirrors.md` update automatically from
  `docs/templates/` when `tools/propagate.py` applies the tag.
- Each wrapper owns its `docs/setup.md`, so copy the paragraph starting with
  "Shared host stores are not guaranteed backward-compatible across Hull
  upgrades." (through the note on preserving credentials and persistent
  toolchain state) from the reference's `docs/setup.md` into the wrapper's
  `docs/setup.md` under "Managed installation and launch", substituting the
  wrapper's command name. In `hull-opal`'s short setup guide, include a concise
  reminder and link to the reference's "Managed installation and launch"
  section at the adopted commit.

### First adoption after `storage-classes-foundation`, `trusted-mirror-cache` and `guest-storage-hygiene`

Declare `AGENT_CACHE_DIRS` and `AGENT_SCRATCH_DIRS` in each wrapper's
`agent/launcher.sh`. Keep them aligned with the native profile, including
empty arrays and the `:exec` suffix for an executable cache. The reference
reserves the migrated paths in `setup/family-paths.json` before tagging.

- In Opal, keep `.config/acli` persistent and move `.local/share/acli` to an
  executable guest cache. Document the first-run plugin download.
- In Slate, keep the configuration, data, and state directories persistent.
  Move `.cache/opencode` to an executable guest cache and the nested
  `.local/share/opencode/log` to per-session scratch. Keep the system
  configuration mount and executable temporary storage.
- Remove wrapper hooks for home `.agents` and duplicate help entries.
  Quartz also removes `.agents` from its shared directories, its host
  `.gitconfig` hook and its npm tmpfs override. Document the centralized
  read-only `<PREFIX>_AGENTS_DIR=1` opt-in and repository Git configuration.

Copy the SELinux preparation guidance from the reference setup guide, including
private scratch labels and guest cache roots. Update runtime and smoke checks
for guest-scratch home, the isolated guest npm cache, and the 128/64/32 MiB
limits on `/tmp`, `/var/tmp`, and `/run`. Sync the applicable storage, mirror
and cache-management specifications. Render docs and help from the adopted
tag after changing wrapper-owned profile or help text. Check that the migration
notes are empty and run the printed checklist and archive verification.

### First adoption after `use-native-overlay-in-session-engine` and `rebuild-local-images-after-machine-recreation`

The release of these two changes runs the session engine on the kernel's
overlay file system, without the FUSE device. An image store written by an
earlier release must be rebuilt once. On macOS and Windows, the guidance also
covers the local images that the machine recreation loses. The copy brings the
code, the shared tests and the rendered `docs/toolchains.md`. The adoption
edits the wrapper's own files on the same branch:

- `docs/setup.md`: under "Managed installation and launch", after the
  paragraph "Shared host stores are not guaranteed backward-compatible across
  Hull upgrades." and before "The previous release is retained.", insert the
  reference's text verbatim. It runs from "The first release whose session
  engine runs nested containers on the kernel's overlay file system" through
  "needs the rebuild once more." The text names no wrapper command, and `hull`
  is the default machine name of every wrapper. Until the guide holds both
  `.has-mount-program` and `Build each of those images again`, the plan prints
  a `migration:` line. Line breaks do not matter.
- `docs/network-contract.md` and `SECURITY.md`: where the wrapper's own text
  lists the engine's hardening, name the TUN device and no FUSE device, as the
  reference's contract does. The plan prints a `migration:` line while either
  document mentions `/dev/fuse` or "the FUSE and TUN devices".
- The adoption's OpenSpec change takes its deltas for `container-setup`,
  `session-container-engine` and `toolchain-library` from the two reference
  changes. Begin each MODIFIED block from the wrapper's own requirement, and
  apply the edits the reference delta made: a MODIFIED block replaces the whole
  requirement, including the wrapper's own scenarios. A wrapper without "Local
  images on machine hosts are documented" adds it, in the reference's final
  text, instead of modifying it.

The operator then reruns `--hull-setup` for every installed wrapper. An
earlier release's sessions read the rebuilt store. However, its
`--hull-toolchain add`, `restore` and `remove` mark the store old-format
again. Until every installed wrapper runs an adopted release, run those
commands only from `hull-core` or from an adopted wrapper. A store marked again
needs the documented rebuild once more.

### First adoption with the shared engine cases

The release that shares the session engine runtime cases (`share-runtime-cases`)
adds `tests/engine_runtime_cases.py` and the two
`tests/systemd-sample.<arch>.Containerfile` recipes to the shared set. The
adoption edits the wrapper's own files on the same branch:

- `tests/test_runtime.py`: replace the wrapper's own `SessionEngineTests`
  class, and the helpers and sample pins that only it used, with the shared
  import on its own line:
  `from engine_runtime_cases import SessionEngineTests  # noqa: F401  (shared session engine cases)`.
  Keep the helpers that the wrapper's `RuntimeTests` still use. The plan prints
  a `migration:` line while the class is defined or the shared import is
  missing.
- `tests/run-runtime.sh`: pass `HULL_TEST_ENGINE_SAMPLE` and
  `HULL_TEST_SYSTEMD_SAMPLE` to the runner container when set, as the
  reference's runner does. The plan prints a `migration:` line while either
  name is absent.

`-k SessionEngineTests` is unavailable inside a session: the session engine
stops at `newuidmap` and cannot start the nested rootless engine. Run the
checklist's follow-up through `tools/adoption-run.sh` from `hull-core` on WSL
or on the macOS Podman Machine; the checklist itself names `-k SessionEngineTests`
or the full default mode, and runs the shared cases against the wrapper's own
image.

After each wrapper's `hull-ref-23` adoption merges, a `hull-core` commit moves
that wrapper's Alpine sample locations in `tools/update-inputs.json` from
`tests/test_runtime.py` to `tests/engine_runtime_cases.py`, and adds the
wrapper's copies of the two systemd recipe locations. For `hull-opal`, which
has neither today, the commit adds both kinds of locations. Then
`python3 -I tools/update-check.py inventory` passes again for that wrapper.

### First adoption with the shared runtime cases

The release that shares the common runtime cases
(`share-common-runtime-tests`) adds `tests/common_runtime_cases.py` to the
shared set. The adoption edits the wrapper's own `tests/test_runtime.py`:

- add the shared import on its own line:
  `from common_runtime_cases import CommonRuntimeTests  # noqa: F401  (shared runtime cases)`;
- remove every `RuntimeTests` case whose row in
  `docs/launcher-test-map.md`, section "Runtime cases", says `dropped`, and
  the helpers that only those cases used;
- keep the `kept` cases and the kept parts of `split` cases, as the map lists
  them, including the wrapper's image and agent cases.

The plan prints a `migration:` line while the import is missing or the wrapper
defines its own `CommonRuntimeTests`. The checklist names the full default
runtime mode, so the shared cases run against the wrapper's own image.

## 3. Verify and record

Review `git diff` in the wrapper, and the `review:` lines of the plan.

Validate an adoption in the wrapper's working session. The copied files are
byte-identical to the tag, and the reference's record holds its runs (step 1).
The session runs only the checklist, which covers the wrapper's own image,
profile and tests; fixture-only shared tests are not rerun, because the
SHA-256 pin and the reference's record are their evidence.
In the session, run the commands the plan prints under `Run in the session:`,
after the ones under `Prepare in the session:` when it prints them. Host unit
tests use `HULL_TEST_TMPDIR` on a new private directory; in a session where
`$HOME` and `/tmp` are `noexec`, put it on the workspace mount. A command the
session cannot run, or one that fails because of the session's environment, is
recorded as unavailable in the session with its reason, and does not block the
adoption. When the adoption also changes the wrapper's own files, run the mode
that runs them, or its cases that exercise the change (`-k`), and record which.

Fill in the validation-record template in the wrapper's `docs/validation.md`.
Its table holds one row per session command. Under `Follow-up after closure:`,
list the manual steps and the pending `tools/adoption-run.sh` run for the next
product release on WSL or the macOS Podman Machine (step 5). List the shared
checks covered by the reference's record and cite that record. For a planned
adoption, also list the follow-up in `tasks.md` as plain bullets.

If a session command fails because of shared code, stop: fix it here (step 1)
under a new tag and adopt that tag instead. Discard the adoption branch first:

```bash
git -C ../hull-jade switch main
git -C ../hull-jade branch -D adopt-hull-ref-N
```

A failure caused by the wrapper itself, such as a literal message that a shared
test checks, is fixed in the wrapper on the same branch.

## 4. Commit, merge and update parity

Commit in each wrapper with the printed message and the co-author trailer,
including the main spec and unreleased changelog edits. Verify the packaging
dry-run on that commit. Commit the validation record and the adoption result
in the wrapper's "Real enforcement" cell in `docs/network-contract.md`.
Keep the earlier entries and their tags. The tool already moved the
"Contract adoption" cells of that wrapper's row and of the reference row.
Merge `adopt-hull-ref-N` into `main` with
`--no-ff`, then align the parity tables from `hull-core`
([Family alignment](#family-alignment)):

```bash
python3 -I tools/parity.py sync
python3 -I tools/parity.py check table
```

`sync` takes the reference row from `hull-core` and each wrapper's row from
that wrapper. The wrapper's new row therefore reaches `hull-core` and the other
wrappers, and the reference row reaches the wrapper. `check table` must print
`table: aligned`. Commit the family parity sync on `main` in each repository
that `sync` wrote. The user pushes the main branches and the reference tag.

## 5. Follow-up after closure

After the product release tags, run the adoption checklist once per wrapper
on WSL or the macOS Podman Machine where it is used. Use the previous product
release's reference as `hull-ref-M` and the current product release's
reference as `hull-ref-N`. Update the host's wrapper clone to the product
release and run this from its sibling `hull-core` checkout:

```bash
bash tools/adoption-run.sh ../hull-jade hull-ref-M hull-ref-N
```

On the Mac, use the [machine procedure](#macos-podman-machine) to start the
adoption inside the machine and copy the archive back to the Mac.

```bash
unit="hull-adopt-jade-$(date +%Y%m%d%H%M%S)"
podman machine ssh hull "cd '$reference' && systemd-run --user --same-dir --collect --unit='$unit' bash tools/adoption-run.sh ../hull-jade hull-ref-M hull-ref-N"
podman machine ssh hull "journalctl --user -f -u '$unit'"
```

The runner takes the commands from `tools/propagate.py --checklist`, which
refuses a checkout that has not adopted `hull-ref-N`. It:

- records the commit, the kernel, Podman, the cgroup manager and controllers,
  the OCI runtime and the free space;
- stops before any command when an image the commands need is missing, or
  when less than 1 GiB is free in the home or temporary directory;
- rebuilds the wrapper's engine image from the checkout when the tag changes
  its inputs, and records its ID and its `io.containers.capabilities` label;
- runs the host unit tests with `HULL_TEST_TMPDIR` on a new private
  directory: on the host's Python when it is 3.11 or later, otherwise in the
  wrapper's runtime image (the Rocky 9 lab host has Python 3.9);
- runs every entry to its own full log, also after a failure, and records the
  image tags around `--setup-runtime`;
- writes `summary.txt`: each entry's exit status and result line, then every
  skipped test with its reason. A skip that asks to prepare an image is marked
  `NOT PREPARED` and fails the run;
- packs everything into `~/sbx-logs-<wrapper>-<tag>-<host>-<time>.tar.gz`, a new
  archive for each run.

It never commits, switches branches, fetches, pushes or removes images. To rerun
only some entries, for example after a failure caused by the host, write them
into a new archive:

```bash
bash tools/adoption-run.sh --only unit,network-engine ../hull-jade hull-ref-M hull-ref-N
```

Record each runner result in the product release record and resolve the
adoption records' pending entries to it. Manual steps, such as the Windows
validation script, remain follow-up in the adoption's record. Fix failures
in the continuous cycle. A shared fix gets a new reference tag for wrappers
to adopt. A wrapper fix lands in that wrapper.

### macOS entry adoption

When the checklist includes macOS, copy the Darwin dispatch from the reference
Bash entry into the wrapper's Bash entry. The shared copy covers
`launcher/macos/`, the guest setup inputs and the synthetic macOS tests.
Use the [Apple Silicon checklist](../README.md#macos-with-podman-machine) as
follow-up on a running rootless `libkrun` machine. Record the guest and
the effective image and guard identities with the results.

### Dependency mirror end-to-end validation

To verify the `hull-ref-37` dependency mirror delta end to end against a
prepared installation of `hull-core` or any sibling wrapper (including
host Python 3.9 `--hull-mirror verify`, live HTTP `403`/`200` and `npm`
checks, optional nested `systemd` + DNF `gpgcheck=1`, `offline` regression, and
`provider` + `/mirror/` coexistence), use the two reference-only validators:

- On **native Linux (Rocky Linux 9)**, **WSL**, or **inside a Windows Podman
  Machine WSL distribution** (automatic `enter.sh` namespace re-entry, isolated
  `0700` `XDG_DATA_HOME` mirror library):

```bash
bash tools/mirror-validate.sh [../hull-jade]
bash tools/mirror-validate.sh --require-nested ../hull-amber
bash tools/mirror-validate.sh --no-live .
```

- On **Windows (PowerShell 5.1 or PowerShell 7)** against the real `<name>.ps1`
  entry (including Windows-drive `C:\...` profile import and overlap refusals,
  cleaning up only profiles and folders it created):

```powershell
.\tools\mirror-validate.ps1 -Checkout D:\Workspace\sandboxes\hull-jade
.\tools\mirror-validate.ps1 -Checkout D:\Workspace\sandboxes\hull-core -RequireNested
.\tools\mirror-validate.ps1 -Checkout D:\Workspace\sandboxes\hull-core -NoLive
```

## Keeping the tool in step

`tools/adoption-run.sh` reads only the tab-separated lines of
`tools/propagate.py --checklist` (`kind`, `name`, `command`); a new entry kind or
name is added to both, with `tests/test_adoption_run.py`.

`tools/parity.py` loads the parity table format (`row_cells`, `PARITY_HEADER`,
`REFERENCE_ROW` and `display_name`) from `tools/propagate.py`, so a change to
that format also runs `tests/test_parity.py`.

`tools/propagate.py` parses the wrappers' `tests/test_reference_copy.py` as text
(`REFERENCE_TAG`, `REFERENCE_COMMIT` and one `'path': 'sha256',` line per
`MANIFEST` entry). If that file's format changes, update the tool and
`tests/test_propagate.py` in the same change.

## Toolchain kits

The eleven toolchain kit repositories (`go-toolchain`, `node-toolchain`,
`python-toolchain`, `rust-toolchain`, `jvm-toolchain`, `openspec-toolchain`,
`powershell-toolchain`, `al2023-systemd-toolchain`,
`rocky9-systemd-toolchain`, `docgen-toolchain`, `bbrelay-toolchain`) share their release files
with each other, not with the wrappers. The source is `toolchain-kit/` in this
checkout:

- `toolchain-kit/.github/workflows/ci.yml`: the kit `verify` job;
- `toolchain-kit/.github/workflows/release.yml`: the tag-triggered release;
- `toolchain-kit/.github/scripts/package_kit.py`: the packager and the smoke
  record check. `tests/test_kit_packaging.py` covers it here.
- `toolchain-kit/.github/scripts/privacy.py`: the checker shared with the
  product workflows and packager.

A kit copies `toolchain-kit/.github/` unchanged into its own `.github/`. Its
`tests/test_reference_copy.py` pins an annotated tag of this repository named
`kit-ref-N`, the tag's commit and the SHA-256 of every copied file. The
`kit-ref-N` series is independent of `hull-ref-N`. To change a shared kit
file, change it here, tag the result `kit-ref-N+1`, and update each kit's copy
and manifest in the same kit commit. Never edit a kit's copy directly.

Each kit keeps two files of its own at its root:

- `release.json`: the archive name, extra `include`/`exclude` paths, the
  `unit` test files CI runs (default: every `tests/test_*.py`), and the
  required offline `smoke` tests. Mirror smoke tests are never required.
- `release-smoke.json`: the operator smoke record. For each of `x86_64` and
  `aarch64` it records the candidate `commit`, `date`, `operator`, `host` and
  a `tests` object that maps each required smoke test to `pass`.

Both packagers keep `AGENTS.md`, `CLAUDE.md`, `docs/validation.md` and
`release-smoke.json` in the repository. Links to the validation report are
pinned to the source commit and keep valid heading fragments. Kit
`release.json` can include a build helper such as `tools/bundle.py`. The
repository records stay excluded even if an include names a record or its
directory. A build script that needs data from a repository record must move
that input to a file eligible for the payload.

The dry-run checks the actual tar and ZIP members and generates the final
notes in memory. An untagged product build can use a development version
without a matching changelog section. Tagged releases require complete
notes. The smoke check prints the architecture and confirmed commit.

A kit release follows these steps:

1. Run every required smoke test in a Hull session on x86_64 and on aarch64,
   on the candidate commit. For `al2023-systemd` and `rocky9-systemd`, this
   includes the systemd smoke test, which the operator confirms.
2. Record both runs in `release-smoke.json` and commit only that file.
   `python3 -I -B .github/scripts/package_kit.py --check-smoke vX.Y.Z` must
   pass locally. A later change to any other file invalidates the record.
3. Push `main`, and confirm the `verify` job passed on that exact commit. Its
   `--report-smoke` line says whether the record confirms `VERSION`.
4. Create and push the annotated tag `vX.Y.Z`. The release workflow checks
   the tag, the changelog section and the smoke record again before it
   packages, attests and publishes.
5. Download the assets, run `sha256sum -c SHA256SUMS`, and verify the
   attestations with `gh attestation verify <file> --repo <owner>/<kit>`.

## Updating pinned upstream inputs

The family pins the third-party software it builds on. A pinned upstream input
is any version, digest, checksum or lock entry by which `hull-core`, a wrapper
or a kit selects such software:

- the agent CLI of each wrapper `Containerfile`;
- every base image, and the auxiliary images of `hull-core`: the proxy, the
  guard compiler, the session engine, ShellCheck, PowerShell and the test
  samples;
- the components and base images of each kit's recipes and `Containerfile`;
- locked packages, such as `docgen-toolchain/image/requirements.lock`;
- the GitHub Actions pinned by commit in every workflow.

`tools/update-inputs.json` in `hull-core` declares each of these inputs for
the 18 repositories. An entry gives the input's group (`products` or
`kits`), its sources, its release line or channel and its support window. It
also lists the locations that hold its pin: one owner and its copies. A change
that adds a pin, moves one to another file or adds a copy updates the
inventory in the same change. `python3 -I tools/update-check.py inventory`
reads every location offline and lists the copies that differ from their
owner. It also scans the tracked files of the checkouts for pin-shaped text
that no location reads, and exits 1 on such a gap or on a location whose
pattern no longer matches. `test_update_check` runs that scan on `hull-core`
whenever a file that holds a pin changes.

A pin changes only to a release that the update admission policy admits at an
update check (the `upstream-update-admission` spec). Stability and security
come before novelty. Keeping the current pin is always allowed, except when
the emergency path below or an expired support window forces a move. Runtime
sessions never change a pin.

### Order of the conditions

```
 releases after the current pin
        |
        v
 [stable channel] --no--> excluded (pre-release, faster channel)
        |                         |
        v                         +--> emergency path?
 [not withdrawn] --no--> excluded
        |
        v
 [>= 36 h public] --no--> pending: "candidate at <time>"
        |
        v
 [no younger fix] --no--> excluded: fall back to an earlier
        |                 release free of the defect, or hold
        v
 [review passed] --no--> excluded or held, with the reason
        |
        v
 newest such release = admitted (or hold the pin)

 every check also:  emergency scan  +  support report
```

The mechanical conditions come first, so the review reads only what can still
be admitted. The review still reads every release up to the newest one,
because hotfixes show up in the younger releases.

1. **General availability.** A candidate is a final release of the input's
   declared release line. Exclude anything the version, the registry or the
   vendor marks as not final: semantic-version pre-release identifiers (such as
   `-rc.1` or `-beta.2`), registry pre-release flags (a GitHub release flagged
   as a pre-release), and nightly, canary, alpha, beta, release candidate,
   preview, insiders, next, dev, test, snapshot or experimental builds,
   channels and tags. Never pin a floating tag such as `latest` or `edge`. A
   suffix that a vendor puts on every final build, such as ACLI's
   `1.3.42-stable`, does not exclude a release.
2. **Stability channel first.** When the vendor runs a stability or LTS
   channel, the candidate is the release that this channel designates at the
   check, and the declared release line follows that channel. Examples are
   the `stable` dist-tag of `@anthropic-ai/claude-code`, and the LTS lines of
   Node.js, PowerShell (7.6), Temurin (21) and Ubuntu (24.04). The vendor
   promotes to such a channel only after its own soak, which a check cannot
   rebuild. A faster channel is used only through the emergency path.
3. **Not withdrawn.** Exclude a release that its vendor deprecated (npm
   `deprecated`), unpublished, yanked (PyPI `yanked`), retracted (a Go
   `retract`), removed from its release page or update manifest, or told users
   to skip. A manifest that returns to an earlier version withdraws the newer
   one. When the current pin is withdrawn, handle the input through the
   emergency path.
4. **At least 36 hours public.** Count from the release's publication time on
   its source, as the table below lists. When sources disagree, the later time
   counts, because a re-upload or a late tag move restarts the clock. Record
   the source of each time. A release under 36 hours is pending: the record
   states when it reaches 36 hours.

   **Bounded exemption for bbrelay.** For the `bbrelay` input only, a release
   below `1.0.0` is not pending for its age: the 36-hour wait does not apply,
   every other condition still applies, and the record states that the
   exemption ends at `1.0.0`. From `1.0.0` on the wait applies again without
   another change. `tools/update-inputs.json` declares this with
   `wait_exempt_below`, which the tool honors and the guard test limits to
   `bbrelay`.
5. **No younger fix.** Exclude a candidate when a newer release, public for
   less than 36 hours, fixes a defect that meets three conditions: it affects
   the family's use, the candidate carries it, and it came in after the current
   pin. Exclude it also when the newer release presents itself as a hotfix of
   the candidate. Then fall back to the newest earlier release that is free of
   the defect and meets every condition, or keep the pin until the fix itself
   is admitted. A defect that the current pin already carries does not exclude
   a candidate: moving does not make it worse. A burst of releases is a
   signal: read every release in it as a possible hotfix.
6. **Review passed.** See "Reviewing changelogs and documentation" below.

| Source | Publication time |
| --- | --- |
| npm | `time[<version>]` of `https://registry.npmjs.org/<package>` |
| GitHub release | `published_at` of `https://api.github.com/repos/<owner>/<repo>/releases` |
| PyPI | `upload_time_iso_8601` of `https://pypi.org/pypi/<package>/json`, which also carries `yanked` |
| Direct download or vendor manifest | the artifact's `Last-Modified` header |
| Docker Hub image digest | `tag_last_pushed` of `https://hub.docker.com/v2/repositories/<namespace>/<repo>/tags/<tag>` |
| Quay image digest | `last_modified` of `https://quay.io/api/v1/repository/<namespace>/<repo>/tag/?specificTag=<tag>` |
| Other registries | the push time when the registry reports one, otherwise the image config's `created` |

### The family's use

The family's use is what a wrapper or a kit actually runs:

- the agent CLI and its terminal interface in a Linux container, including
  headless runs;
- the toolchain commands of a kit;
- the packages of an image.

It excludes desktop applications, browser extensions, IDE plugins and other
operating systems. A defect or an advisory outside the family's use excludes
nothing and triggers no emergency. The record then states why it does not
apply.

### Reviewing changelogs and documentation

Before a release is admitted, read the vendor's release notes or changelog for
every release after the current pin up to the newest one published, including
releases too young to be candidates. Also read the vendor's upgrade notes,
known issues and security advisories. Note:

- breaking changes;
- new or changed network endpoints;
- runtime requirements, such as `engines.node`;
- state or configuration paths;
- license changes.

The findings feed the obligations each input already has, in the same change
as the pin. Examples are a wrapper's endpoint inventory, `tested.cli` and
policy revision, or a kit's `CHANGELOG.md` and smoke record. When the vendor
publishes no notes, record it. Admit the release only after the comparison
that the input's own procedure provides, such as a static endpoint inventory,
or keep the pin.

| Input | Sources |
| --- | --- |
| Agent CLI | GitHub releases or `CHANGELOG.md`, the vendor's docs and known issues, security advisories (GHSA) |
| Image digest of the same tag | the distribution's security notices (Debian DSA/DLA, Ubuntu USN, Amazon Linux ALAS, Rocky RLSA, Alpine secdb) and the image's version labels for the period |
| Language toolchain | the release notes and security page of Go, Rust, Node.js, CPython or python-build-standalone, Temurin, Maven |
| Locked package | the package's changelog and advisories |
| GitHub Action | the release notes, and the `runs.using` runtime of its `action.yml` |
| Session engine, ShellCheck, PowerShell | the release notes and the vendor's security advisories |

### Emergency fixes

Every check looks for releases after the current pin that fix a security
vulnerability or a critical defect: a crash at startup, data loss, broken
authentication or a broken installation. When the defect affects the family's
use of the current pin, the fixing release is always evaluated, even when it
is under 36 hours old, has a younger fix of its own or lies outside the
stability channel. A withdrawn current pin enters the same path.

An emergency release is admitted only when all of these hold:

- it is a general-availability release and is not withdrawn;
- it passed the review;
- a vendor source other than the package registry confirms the fix: a
  security advisory, a CVE record, the vendor's security page or the release
  notes in the vendor's repository. An attacker who takes over a registry
  account can publish a release and its metadata, but rarely a matching
  advisory elsewhere.

The record names the defect, the confirming source and each condition it
waived. It also lists, as a pending follow-up, a recheck once the release is
36 hours old. If the recheck finds the release withdrawn, or superseded by a
fix of its own, a new emergency check runs for the input.

### Support windows

Every check reports, with the date, each pinned input whose release line has
lost security support or loses it within 180 days. Long-term support from the
vendor or the distribution counts as support: Debian 12 is supported until
2028-06-30 through Debian LTS. Take the dates from the vendor's own lifecycle
page. An aggregator such as endoflife.date may serve as an index, but the
record names the vendor page. An input past its end of support moves to a
supported line through its own change, under this policy.

### Examples from 2026-12-18

- **Claude Code.** Under an age-only rule, 2.1.351 was the newest release
  older than 36 hours. 2.1.352, 23 hours old, fixed regressions introduced in
  2.1.348 and 2.1.349, so the age-only choice was a release with known
  regressions. Under this policy the stability channel decides: the `stable`
  dist-tag designated 2.1.345.
- **OpenCode.** 2.6.0 reached 36 hours that evening, after 2.6.1, 2.6.3 and
  2.6.4 had shipped within 27 hours of it. Most of their fixes concern the
  desktop application and the Web UI, outside the family's use. But 2.6.4
  also fixes a core defect in the context limits that 2.6.0 added, so 2.6.0
  to 2.6.3 are excluded, and 2.5.1 stays the candidate until 2.6.4 is
  admitted.
- **Too young.** Codex 0.179.0 and Antigravity 1.6.0 were published on
  2026-12-17 and became candidates 36 hours later, on 2026-12-19.
- **No notes.** ACLI 1.3.43-stable was 36 hours old at the check, but
  Atlassian published no notes for it, so it waits for the comparison of
  `hull-opal`'s own procedure.
- **Support.** The guard compiler's Alpine 3.20 has been out of support since
  2026-04-01. Node.js 22 loses support on 2027-04-30, inside the 180-day
  window.

### Recording a check

Record each check in the `docs/validation.md` of the repository whose pins it
evaluates. A family-wide check goes in `hull-core`'s. Start the record from
the draft that `tools/update-check.py check` prints (see "Running a check").
Each record holds the check time in UTC, the SHA-256 of
`tools/update-inputs.json` and the `hull-core` commit that the draft names,
and one table per input group:

| Input | Current pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| `<input>` | `<version or digest>` | `<version> (<UTC time>, <source>)`, ... | `<version>`: `<condition>`, `<notes read>` | admit `<version>`, or hold | `<version>` at `<UTC time>` |

The draft fills the pins, the releases with their times and sources, the
exclusions by conditions 1 to 4 and the pending times. Its "Decision" cell
holds the tool's reading: `review: candidate <id>`, `keep: nothing newer`,
`keep: no candidate yet` or `unavailable: <reason>`. After the review, the
agent completes "Excluded" with the notes read and the younger fixes found,
and replaces each "Decision" cell with its decision: admit, or hold with the
reason. The record keeps the agent's decisions, never the draft's readings.

Below the tables, the record lists:

- the support windows that are past or within 180 days, with their dates and
  vendor pages;
- each emergency, with its defect, its confirming source, the waived
  conditions and its recheck;
- the follow-up work that the check calls for.

Each repository applies the admitted pins from the check on one branch with
one maintenance record. Name the held candidates and their recheck times
alongside the pins that moved. See [pin batches](release-cycles.md#pin-batches).

### Applying a pin in the reference

Batch admitted pins for the reference on one branch and in one record. When
a new pin changes behavior stated by a requirement, apply it through a
planned change. For updates that keep that behavior, edit any pinned or
measured version named by the requirement in the main spec in place and
identify the edited lines in the record. Use the maintenance procedure of
the `runtime-image` spec for image pins:

1. Admit the new version or digest under this policy, and record the check.
2. Edit the admitted pins. Capture a base digest with
   `podman pull <image>:<tag>` followed by
   `podman image inspect --format '{{index .RepoDigests 0}}' <image>:<tag>`,
   and check it against the registry index.
3. Run `python3 -m unittest discover -s tests -p test_image_pins.py`.
4. Rebuild with the exact maintenance opt-in:
   `HULL_CORE_NETWORK=unrestricted HULL_CORE_MAINTENANCE=1 ./hull-core.sh --hull-build`.
   On a TLS-intercepting network, also set `HULL_CORE_TRUST_HOST_CA=1`,
   with `HULL_CORE_CA_BUNDLE` when needed, so that the bundle reaches the
   build as the `build-ca` secret.
5. Rerun `--hull-setup`, or `--hull-qualify` for a manually prepared
   installation, because the runtime image identity changes.
6. Add one entry per input under `## [Unreleased]` in `CHANGELOG.md`, naming
   the old and new pins. Add one dated record to `docs/validation.md` for the
   batch with the versions, digests and results.

A wrapper or a kit applies a pin through its own procedure: its
"Updating pinned image inputs" section, or the kit release steps above.

### Running a check

Start every check from the tool's draft. Run it from `hull-core`, with the
sibling checkouts beside it, and keep its output under `.scratch/<topic>/` in
the workspace root:

```bash
python3 -I tools/update-check.py check --group products > ../.scratch/<topic>/products.md
python3 -I tools/update-check.py check --group kits > ../.scratch/<topic>/kits.md
```

`--repo`, `--group` and `--input` narrow a run, and `--json` prints the same
results as JSON. The tool first scans the checkouts in scope, as `inventory`
does. Then it queries the sources of each input and applies conditions 1 to
4 in order. It also marks the signals for the review: the releases after the
candidate, bursts of general-availability releases, OSV advisories against
the current pins, a withdrawn pin, a manifest rollback, and the candidate's
`runs.using` for an Action. The "no younger fix" condition and the review stay
with the agent, and the tool admits nothing. It exits 0 when every input in
scope is answered and covered, and 1 on an inventory gap, a stale location or
an unavailable input, each named in the draft. It exits 2 on an invalid
inventory or scope, a missing checkout or a missing Git.

The tool sends a generic user agent and reaches only the hosts that the
inventory declares for each source kind. It sends `GITHUB_TOKEN`, when set,
only to `api.github.com`. A query that fails makes its input unavailable,
with the reason, and the draft lists it under "Follow-up": the tool never
guesses an answer. Make that query by hand, with a script under
`.scratch/<topic>/`, and say so in the record. Distribution security feeds
(Debian, Alpine, Rocky Linux, Amazon Linux, Ubuntu) are read by the agent.

A check needs direct HTTPS access to the registries and the vendors' sites.
In an offline or mirror session it is unavailable. The dependency mirror
also refuses npm metadata larger than its 4 MiB index limit, such as that of
`@openai/codex` and `opencode-ai`. The unauthenticated GitHub API allows 60
requests an hour, and one run of each group takes about a dozen. Retry a
refused query later instead of guessing its answer. Remove the scratch
directory once the check is recorded.

## Family alignment

Four inputs must be aligned across the family. `tools/parity.py` checks them
in the checkouts beside this one, and copies each text from its source:

| Item | Text | Repositories | Source |
| --- | --- | --- | --- |
| `table` | the parity table of `docs/network-contract.md` | the seven Hull repositories of `setup/family-paths.json` | each row from its owner: the reference row from `hull-core`, a wrapper's row from that wrapper, found by the `display_name` of its `agent/profile.json` |
| `block` | the "Family workspace" block of `AGENTS.md`, from `<!-- family-workspace:start -->` to `<!-- family-workspace:end -->` | the seven, the eleven kits above and the workspace root | `hull-core` |
| `section` | the body of the "Change workflow and validation environments" section of `AGENTS.md` | the seven | `hull-core`; each repository keeps its own heading level |
| `specs` | each wrapper's product specs | the six wrappers, compared with `hull-core` | the reference's main specs and profile at the tag the wrapper pins in `tests/test_reference_copy.py`, with that tag's capability classes, or the running checkout's for a tag that has none |

The `specs` comparison builds the expected requirement manifest with the
reference module of the wrapper's pinned tag, or with the running checkout's
module for a tag that has none, and that tag's capability classes (the running
checkout's for a tag without them). It checks the wrapper's working tree with
its `openspec/reference-exceptions.json`. It reports a wrapper manifest that
differs from the computed one, and adds a word diff for each different
requirement. It writes nothing.

With the block, every `CLAUDE.md` of those repositories and of the root must
hold exactly `@AGENTS.md`. The tool reports one that does not, and never
writes it.

```bash
python3 -I tools/parity.py check                  # all four inputs
python3 -I tools/parity.py check block section    # the check the selector prints for AGENTS.md
python3 -I tools/parity.py check specs            # only the wrappers' specs against their pinned tags
python3 -I tools/parity.py sync                   # write each source into the copies that differ
python3 -I tools/parity.py sync --from hull-core  # take every parity row from one repository
```

`check` prints one line for each copy that differs, then `<item>: aligned` or
the number of copies that differ per item; `specs` prints one line per
departure naming the wrapper, capability, requirement and kind, and then the
number of wrappers that differ. It exits 1 when anything differs. `sync`
writes only the working tree for `table`, `block` and `section` and prints
each file it wrote; it never touches `openspec/`, stages, commits or switches
branches.

`check` reads and parses every required input first, and `sync` reads the
three copy texts. They exit 2 and write nothing when any of these is wrong:

- a checkout is missing;
- an `AGENTS.md` lacks the block markers, or a Hull `AGENTS.md` lacks the
  section;
- a contract has no parity table, or more than one;
- a row lacks a cell or has an extra one;
- a table lacks a repository's row, or has a row whose label belongs to no
  repository;
- a wrapper's pinned tag is absent from `hull-core`, the capability classes
  used for that tag do not class a capability of that tag, or a spec, class,
  manifest or exception file cannot be parsed.

To change the block or the section, edit it in `hull-core/AGENTS.md`, run
`sync`, and commit the same edit in every repository that it wrote, in the
same change.

Use `sync --from` only when one repository holds edits to rows that other
repositories own. An example is a release that updates every wrapper's row in
`hull-core`.

The selector never prints the table check: between a tag and the last
adoption the tables differ, and step 4 checks them when an adoption completes.
`check` with no item names includes `specs`; `check specs` stays red against `hull-ref-22` until each wrapper adopts `hull-ref-23`, whose `--apply` writes that wrapper's manifest. No automatic step runs `check specs`; until then the wrappers' dry-run plans are the measure. The selector maps `AGENTS.md` to `check block section`, and no automatic step runs `check` without names.
A new kit joins the list in [Toolchain kits](#toolchain-kits) and `KITS` in
`tools/parity.py` in the same change. `tests/test_parity.py` checks that the
two lists match.
