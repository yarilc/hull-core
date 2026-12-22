# Design

## Context

See proposal.md, "Why". The state that the design builds on:

- **The policy and its record.** `docs/propagation.md`, "Updating pinned
  upstream inputs", gives the order of the conditions and the publication
  time of each source. Its "Recording a check" section gives the six-column
  table. The `upstream-update-admission` spec binds both. The earlier
  checks also follow a convention: digests are shortened to 12 hexadecimal
  digits, except the admitted ones.
- **Sources the earlier checks queried anonymously.** The records "Family
  update check for product release v1.2.0 (2026-12-20)" and "Kit update
  check (2026-12-21)" name them:
  - registries: npm `time` and `dist-tags`, PyPI JSON, Docker Hub tags and
    `tag_last_pushed`, Quay `last_modified`, and Public ECR, MCR and GHCR
    manifests and image configs;
  - release pages: GitHub `published_at`, the Antigravity update manifests,
    the ACLI download headers and the PowerShell Gallery;
  - vendor indexes: `nodejs.org/dist/index.json`, `go.dev`,
    `static.rust-lang.org`, the Adoptium API, `cdn.amazonlinux.com`
    `mirror.list` and `repomd.xml`, and `snapshot.ubuntu.com`;
  - advisories: OSV.
- **Pin shapes in the 17 checkouts.** A survey on 2026-12-22 found these:
  - `FROM <image>@sha256:<64 hex>` (`ARG BASE_DIGEST=sha256:…` in two kits);
  - `ARG <NAME>_VERSION=<version>`, with checksums or URLs derived from the
    version;
  - shell assignments such as `pwsh_version=7.6.11` in `tools/powershell.sh`;
  - a `.version` file (`hull-quartz`);
  - recipe JSON with `version`, `image` or `url` (seven kits);
  - a mirror GUID in a URL (`al2023-systemd-toolchain/mirrors/*.json`);
  - an Ubuntu snapshot id (`docgen-toolchain`);
  - `uses: <owner>/<repo>@<40 hex> # vX.Y.Z` in every workflow;
  - two lock files: `docgen-toolchain/image/requirements.lock`, 23 PyPI
    packages, and `openspec-toolchain/bundle/package-lock.json`, the
    transitive npm tree of OpenSpec;
  - digests in test sources, such as the Alpine samples in
    `tests/test_runtime.py`, `tests/test_network_runtime.py` and
    `tools/windows-validate.ps1`, and the Rocky sample in
    `tests/mirror_rpm_runtime.py`.
- **Owners and copies.** Several files hold the same pin:
  - The wrappers' workflows, `launcher/engine/Containerfile`,
    `network/Containerfile`, `network/guard-build.Containerfile` and
    `tests/test_setup.py` are shared copies of `hull-core`, listed in each
    wrapper's `tests/test_reference_copy.py`.
  - The ten kits' workflows are copies of `hull-core`
    `toolchain-kit/.github/workflows/`, pinned through `kit-ref-N`.
  - Each product has its own `Containerfile` with the same runtime base.
  - Some inputs are pinned in more than one form. Alpine 3.25.1 is pinned
    by its index digest in `network/guard-build.Containerfile` and by its
    `amd64` and `arm64` children in tests. The Go and Temurin kit recipes
    pin one digest per architecture.
- **Tools in `hull-core`.** They follow these conventions:
  - Reference tools live in `tools/`, use the standard library and
    Python 3.9, and work on the sibling checkouts. `parity.py` takes
    `--workspace`.
  - `verify-published-release.py` is the one tool that reaches the
    network. Its tests replace `gh` with a fake.
  - `tools/` is excluded from the product archives (`FORBIDDEN_PREFIXES`
    of the packager) and from the shared inventory, so no tag is needed.
  - `tests/test_areas.py` fails until `tools/test-areas.json` maps every
    path.
- **Session limits.** The GitHub API allows 60 unauthenticated requests an
  hour. The dependency mirror refuses npm metadata over 4 MiB, for example
  that of `@openai/codex` and `opencode-ai`. Some sessions have no direct
  network at all.

## Goals / Non-Goals

**Goals:**
- An inventory complete enough that a missing input is a reported gap, not
  a silent omission.
- The same draft from the same sources and `--now`, whichever agent runs
  it.
- A failed or partial answer that is visible in the draft and in the exit
  status.
- Tests that need no network, no real metadata and no other checkout.

**Non-Goals:**
- Judging relevance, hotfixes or breaking changes, and summarizing notes.
- Parsing distribution security feeds (DSA/DLA, USN, ALAS, RLSA, Alpine
  secdb). The draft lists the feeds to read for the period.
- Editing pins, checksums, `tested` metadata, specs, changelogs or records.
- A run in hosted CI against live sources.

## Decisions

### D1. One JSON inventory in `hull-core`

The user chose a central inventory on 2026-12-22. `tools/update-inputs.json`
has four parts:

```json
{
  "schema": 1,
  "repositories": {"products": ["hull-core", "..."], "kits": ["go-toolchain", "..."]},
  "sources": {"npm": {"hosts": ["registry.npmjs.org"]}, "...": {}},
  "scan": {"patterns": [{"name": "image-digest", "regex": "..."}],
           "skip": [{"glob": "docs/validation.md", "reason": "..."}]},
  "inputs": [{
    "id": "claude-code", "name": "Claude Code", "group": "products", "table": "Agent CLIs",
    "sources": [{"kind": "npm", "package": "@anthropic-ai/claude-code", "channel": "stable"}],
    "line": "stable dist-tag",
    "notes": ["<changelog URL>"],
    "support": {"end": null, "reason": "ships only its newest release"},
    "locations": [{"repo": "hull-amber", "path": "Containerfile", "form": "version",
                   "pattern": "^ARG CLAUDE_CODE_VERSION=(?P<pin>\\S+)$", "owner": true}]
  }]
}
```

- JSON is read by the standard library, as `tools/test-areas.json` and
  `setup/family-paths.json` are. TOML needs Python 3.11 (`tomllib`) and was
  rejected.
- The repository lists must equal `setup/family-paths.json` (products) and
  `KITS` of `tools/parity.py`. A test checks both.
- Each input belongs to one group. An Action that both trees pin is two
  inputs: `products` (owner `.github/workflows/`) and `kits` (owner
  `toolchain-kit/.github/workflows/`). They move through different tags
  (`hull-ref-N`, `kit-ref-N`). The run queries the shared source once (D7).
- `table` names the draft's table, such as "Agent CLIs", "Base and reference
  images", "Kit components and base images" or "GitHub Actions", as the
  earlier records grouped them.
- `support` holds either `end` (ISO date), `page` (the vendor lifecycle page)
  and `read` (when the page was read), or `end: null` with a `reason`.

Alternative: one manifest per repository. The user did not choose it. It
would add a file to 16 repositories, and those files would move through
`hull-ref-N` and `kit-ref-N`.

### D2. Locations, forms and copies

A location is a repository, a path, a `form` and a regular expression with
one named group `pin`. The expression is compiled with `re.MULTILINE` and
must match exactly once in the file. The forms are:
- `version`;
- `index`, `amd64` and `arm64` for image digests;
- `commit` for an Action;
- `guid` and `snapshot`;
- `lock`.

A `lock` location names a parser (`requirements-lock` or `npm-lock`)
instead of a pattern. Each locked package is a sub-row of the input.

For each form, the location marked `owner` holds the pin that the check
evaluates. Every other location of that form is a copy, compared with the
owner offline. Forms are never compared with each other. Whether an
`amd64` child belongs to an index is a registry question. The check
answers it by matching every pinned form against the tag's index and its
per-architecture manifests (D3).

Alternative: one pin per input, with copies found by searching for the
same text. Rejected: the per-architecture children and the version build
arguments do not share text with the owner.

### D3. Source adapters by kind

Each adapter turns its answers into observations. An observation is a
release id (a version, normalized without a leading `v`, or a digest),
with zero or more of these:
- a publication time, with its source;
- a general-availability flag;
- a channel designation;
- a withdrawal flag;
- a notes URL;
- per-architecture digests.

An input may list several sources. Observations of one release id merge.
The later time counts, and every time is kept for the draft.

| Kind | Endpoint | Yields |
| --- | --- | --- |
| `npm` | `registry.npmjs.org/<package>` | versions, `time`, `dist-tags` (the input's `channel`), `deprecated` |
| `github-releases` | `api.github.com/repos/<o>/<r>/releases?per_page=100` (or the source's `per_page`), paged until the pin's tag | tag (by the input's `tag` pattern), `published_at`, `prerelease`, `draft`, `html_url` |
| `github-tag` | `api.github.com/repos/<o>/<r>/git/ref/tags/<tag>`, peeled | the commit of an Action's tag; `raw.githubusercontent.com/<o>/<r>/<commit>/action.yml` for `runs.using` |
| `pypi` | `pypi.org/pypi/<package>/json` | releases, `upload_time_iso_8601`, `yanked` when every file is yanked |
| `docker-hub` | `hub.docker.com/v2/repositories/<ns>/<repo>/tags/<tag>`, and `tags?name=` for a version line | the tag's digest, `tag_last_pushed`, per-architecture digests and `last_pushed` |
| `quay` | `quay.io/api/v1/repository/<ns>/<repo>/tag/` (`specificTag`, `filter_tag_name`) | `manifest_digest`, `last_modified` |
| `oci` | registry v2 with an anonymous bearer token (MCR, Public ECR, GHCR) | tags, `Docker-Content-Digest`, the config `created` time |
| `nodejs-dist` | `nodejs.org/dist/index.json`, then `HEAD` on the Linux archive | versions of the major line, `lts`, `Last-Modified` |
| `go-dl` | `go.dev/dl/?mode=json&include=all`, then `HEAD` on the archive | stable versions, `Last-Modified` |
| `rust-channel` | `static.rust-lang.org/dist/channel-rust-stable.toml` | the stable version and date, `Last-Modified` |
| `adoptium` | `api.adoptium.net/v3/assets/feature_releases/<n>/ga` | GA release names and timestamps |
| `powershell-gallery` | `www.powershellgallery.com/api/v2/FindPackagesById()?id='<id>'` (Atom) | `Version`, `Published`, `IsPrerelease` |
| `vendor-manifest` | a JSON manifest URL and the field that names the version | the version, and `Last-Modified` of the artifact it names |
| `http-download` | `HEAD` on the pinned URL and on the vendor's `latest` URL | `Last-Modified`, `Content-Length`, whether `latest` differs from the pin |
| `al2023-mirror` | `cdn.amazonlinux.com/al2023/core/mirrors/latest/<arch>/mirror.list`, then `repomd.xml` | the GUID and `Last-Modified` |
| `ubuntu-snapshot` | `HEAD` on `snapshot.ubuntu.com/ubuntu/<id>/dists/<suite>/InRelease` | whether the daily snapshot exists; its time is its id |
| `osv` | `POST api.osv.dev/v1/querybatch` | advisory ids for the current pins of npm, PyPI and Go packages, and of lock entries |

Notes on some sources:
- Image inputs follow a tag (`follow`), and may also have a version line
  (`line_tags`, a regular expression over tag names, such as
  `^3\.25\.\d+$`). A tag that points at a digest other than every pinned
  form is a release after the pin. A newer tag on the line is a release
  too, even when it still holds some pinned forms. One recipe may pin the
  index and another a child, and Docker Hub does not show the children of
  an older index. A signal then names the forms that the tag still holds,
  and the review decides. Temurin's `21-jdk` index changed when Windows
  images joined it, while both Linux children stayed. The children are the
  Linux images: Docker Hub lists Windows images under the same
  architecture.
- A repository whose releases carry hundreds of assets sets a smaller
  `per_page`: a page of 100 `python-build-standalone` releases times out
  with HTTP 504, while 10 take 17.8 MB.
- An `http-download` source cannot read a version from headers. When
  `latest` differs from the pinned artifact, the draft says that a newer
  build exists and names the vendor page to read. This is how ACLI was
  checked.
- When a manifest names an older version than the newest GitHub release,
  the draft marks a possible rollback for the review. It does not exclude
  the release: a manifest may lag a release published minutes earlier.

Alternative: shell out to `curl`, `skopeo` or `gh`. Rejected. The images
have no `gh`, `skopeo` is not installed, and `urllib` keeps the tool
self-contained and testable through one transport.

### D4. Conditions in the policy's order

For each input, the check orders the releases after the pin. A version
uses a numeric key with the input's scheme: `semver`, `date` for
`python-build-standalone`, or a `final_suffix`, such as `-stable` for
ACLI. A digest is ordered by time. The check then marks each release:

1. **Not general availability.** A semantic-version pre-release that is not
   the input's `final_suffix` fails. So does a registry pre-release flag,
   or a word of the policy's list (nightly, canary, alpha, beta, rc,
   preview, insiders, next, dev, test, snapshot, experimental) in the
   version, tag or channel. A release outside the input's declared line
   fails too. For a package of an npm lock, the line is the set of ranges
   that its dependents declare in the lock, resolved as npm resolves
   `node_modules`. The lock root's own dependencies are pins of the family,
   so they declare no line.
2. **Outside the stability channel.** With a `channel`, a release newer
   than the channel's designation is outside it.
3. **Withdrawn.** This covers `deprecated`, `yanked` and `draft`. For a
   source that lists every release, a release that has gone from it is
   withdrawn too.
4. **Under 36 hours.** The release is pending until its time plus 36
   hours.

The newest release left is the candidate. The draft also marks these
signals for the review (spec "Signals for the review are marked"):
- every release after the candidate;
- each burst, meaning three or more general-availability releases within
  36 hours: a pre-release is no hotfix of a candidate;
- each OSV advisory against the current pin;
- a withdrawn current pin;
- a manifest rollback;
- for an Action, the candidate's `runs.using`.

The "no younger fix" condition and the review stay with the agent. The
draft gives them the releases to read.

Alternative: exclude the candidate whenever a younger release exists.
Rejected. It would exclude almost every Claude Code candidate. The policy
excludes a candidate only for a defect that a reader confirms.

### D5. The draft and its JSON

The Markdown draft has these parts:
- a header with the check time, the 36-hour boundary, the scope, the
  inventory SHA-256, the `hull-core` commit and the sources queried;
- one table per `table` value, with the six columns of "Recording a check";
- "Inventory gaps", "Copies that differ", "Support windows past or within
  180 days" (and the inputs with no dated line), "Emergencies to review",
  "Notes to read" and "Follow-up" (each pending release with its recheck
  time).

A row works as follows:
- A run of consecutive releases with the same status is collapsed to
  "A to B (first time to last time, source)". The JSON keeps every release.
- Digests are shortened to 12 hexadecimal digits, except the candidate's.
- The "Decision" cell holds one of four texts: `review: candidate <id>`,
  `keep: nothing newer`, `keep: no candidate yet` or `unavailable:
  <reason>`.
- A lock input gets one row per package that has a newer release or an
  advisory. A last row covers the others, for example "21 other packages:
  nothing newer".

`--json` prints one object with these keys:
- `check_time`, `boundary`, `scope`, `inventory_sha256` and `commit`;
- `inputs`, each with its pins, releases (times, status, condition and
  signals), decision, pending time, notes and differing copies;
- `gaps`, `support`, `emergencies` and `follow_up`.

The draft is written to standard output, so the agent can redirect it under
`.scratch/<topic>/`.

### D6. Coverage scan

The files are the output of `git -C <repo> ls-files -z`. An untracked
scratch file never counts as a gap. The tool refuses with exit 2 when Git is
missing. The patterns come from the inventory's `scan.patterns`:
- an image digest (`@sha256:<64 hex>` and `sha256:<64 hex>` after `DIGEST=`);
- an Action pinned by commit;
- `ARG <NAME>_VERSION=` and `<name>_version=` assignments;
- recipe `version`, `image` and `url` fields under `recipes/`;
- a mirror GUID;
- a `.version` file.

A hit is covered when a declared location of the same file reads it, that
is, when the hit lies inside the location's match. A whole `lock` location
covers its file.

`scan.skip` lists glob patterns with their reason. Examples:
- every `*.md`: records keep old pins, and documentation that names a pin
  follows the apply procedure of its repository;
- `openspec/**`;
- `CHANGELOG.md`;
- `release-smoke.json`.

Checksums derived from a version (`ARG *_SHA256=`, recipe `sha256`) are not
pin shapes: their version is.

`inventory` exits 1 on any gap or stale location. `check` runs the same
scan first, lists its findings in the draft and exits 1. It still queries
every input. A test runs the scan on this checkout with `--repo hull-core`,
so hosted CI catches a new `hull-core` pin without a location. The
siblings are scanned in the session that runs a check.

### D7. Requests

- The tool uses `urllib.request`, with a 30-second timeout and one attempt
  per URL. Answers are cached by method and URL for the run, so a source
  shared by two inputs is queried once. GitHub release pages stop at the
  page that holds the pin. A full run makes about 25 GitHub API requests,
  well under the anonymous limit of 60 an hour.
- The user agent is `hull-update-check/1`. Only package names, versions,
  tags and digests are sent.
- Each host must appear in the inventory's `sources.<kind>.hosts`. That
  list includes the CDN hosts to which a registry redirects a blob or an
  archive. A redirect handler enforces the list on every hop. A redirect to
  an undeclared host makes the input unavailable, naming the host.
- `GITHUB_TOKEN`, when set, is added only to requests whose host is
  `api.github.com`, and it is dropped on any redirect. It never reaches the
  draft, the JSON or an error message.
- A response over 128 MiB is refused. Large npm documents, such as that of
  `@openai/codex`, fit well within that limit.
- A failure makes the input unavailable with its reason: HTTP status,
  timeout, DNS error, refused host or unparsable answer. The tool does not
  retry silently. The agent reruns the input with `--input <id>`.

### D8. Command line

```text
python3 -I tools/update-check.py inventory [scope] [--workspace DIR] [--inventory FILE]
python3 -I tools/update-check.py check [scope] [--now UTC] [--json] [--workspace DIR] [--inventory FILE]
scope: --group products|kits, --repo NAME, --input ID (each repeatable; all must match)
```

- `--workspace` defaults to the parent of this checkout, as in `parity.py`.
- `--inventory` exists for the tests.
- Exit codes are the following:
  - 0: complete and covered;
  - 1: gaps, stale locations or unavailable inputs;
  - 2: an unreadable inventory, a checkout the scope needs that is
    missing, an unknown scope name, a pattern that matches more than once,
    or missing Git.

### D9. The process around the draft

The guides change as follows:
- `docs/propagation.md`, "Running a check", says to start every check
  from the tool's draft. A query the tool cannot make is made by hand,
  with a script under `.scratch/<topic>/`, and the record says so.
- "Recording a check" adds the inventory SHA-256 and the tool's check time
  to the record, and says that the agent fills the "Excluded" and
  "Decision" cells after the review.
- `docs/release-cycles.md`, product release step 1 and "Pin batches",
  points to the tool.
- A change that adds or moves a pin updates the inventory in the same
  change. The coverage scan catches the omission.

### D10. Tests and validation in the session

`tests/test_update_check.py` uses only local data:
- **Inventory cases** build a fixture workspace of Git repositories under
  `test_setting('TEST_TMPDIR')`, as `test_parity.py` does, and run the tool
  as a subprocess with `--workspace` and `--inventory`.
- **Check cases** load the module with `importlib` and call its entry point
  with a fake transport. The fake serves hand-written answers from
  `tests/fixtures/update-check/` and fails the test on any URL it does not
  know. The fixtures are synthetic. They hold no copied registry metadata,
  which carries maintainer names and email addresses that the privacy
  check refuses.
- **Guard cases** check the real inventory: its schema, its repository
  lists, a `pin` group in every pattern, and the coverage of this checkout.

In the session, the apply runs `inventory` on the 17 checkouts. If the
session has direct network access, it also runs a trial `check` for each
group. The trial output stays in the scratch directory. The record compares
its pins and candidates with the latest records, and states that the trial
is not an update check and admits nothing. Without network access, the
trial is unavailable and moves to the follow-up.

## Risks / Trade-offs

- [A registry changes its API or answer shape] → The adapter fails to parse,
  and the input is unavailable, not wrong. The fixture tests cannot catch
  drift; the trial run and every real check can.
- [The scan patterns flag text that is not a pin, or miss a new shape] →
  Skips carry their reason in the inventory. A new shape is added as a
  pattern with a test. The first full scan in the apply tunes both.
- [An agent treats the draft as the decision] → The tool never writes
  "admit". The guides and the spec require the agent's decision in the
  record, and the "Decision" texts read as pending work.
- [The inventory adds work to every change that adds a pin] → The scan
  names the file and the line, and hosted CI catches `hull-core` gaps.
- [The GitHub rate limit in a long session] → The run uses about 25
  requests, with caching and paging that stop at the pin. `GITHUB_TOKEN`
  is optional, and scoped reruns use few requests.
- [A CDN host changes and a redirect is refused] → The input is unavailable,
  naming the host. Adding the host to the inventory is a reviewed edit.
- [Support dates go stale] → Each `support` entry keeps the date on which its
  vendor page was read. The policy's check still names the vendor page, and
  the agent rereads it during the review.

## Migration Plan

Nothing is migrated. The tool and the inventory are new files of `hull-core`,
outside the shared inventory and the product archives. The next family
update check, whether for a product release or for kits, is the first real
use. If the tool is withdrawn, the guides return to manual checks, and the
earlier records still hold.

## Open Questions

- The burst threshold (three releases within 36 hours) may need tuning after
  the first real checks. A change of threshold changes no requirement.
- OSV covers packages. A later change may add repository advisories (GHSA)
  for CLIs that ship only GitHub binaries, such as Antigravity. Until then,
  the draft lists their security pages to read.
