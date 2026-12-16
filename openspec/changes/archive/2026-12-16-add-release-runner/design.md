# Design

## Context

See proposal.md, "Why". The current state that shapes the runner:

- `tools/adoption-run.sh`, 231 lines, already does the host-side work for a
  wrapper:
  - it records the environment and checks the free space and the images;
  - it runs the unit tests on the host's Python 3.11 or later, otherwise in
    the runtime image;
  - it writes one log per entry, a summary with skips and `NOT PREPARED`
    marks, and one archive per run;
  - it supports reruns with `--only`.

  It reads `kind`, `name` and `command` lines from `tools/propagate.py
  --checklist`. `tests/test_adoption_run.py` covers it with stub `podman`,
  Python and runner scripts.
- `tools/select-tests.py --full` prints the release commands grouped as
  Images, Prepare, Unit tests, Lint, Checks, Runner modes and Manual, and
  `--json` gives them as `{"group", "command"}` objects without names.
  `tools/propagate.py` names entries this way:
  - modes are the mode without `--`, or `runtime` for the default;
  - images are `runtime` and `toolchain`;
  - the preparation is `engine`.
- The images come from `localhost/hull-core:latest` (built with
  `HULL_CORE_NETWORK=unrestricted HULL_CORE_MAINTENANCE=1 ./hull-core.sh
  --hull-build`, per `docs/linux.md`), the guard toolchain tag that
  `python3 -I network/agent_profile.py image toolchain development` prints
  (built from `network/guard-build.Containerfile`), and the engine's
  preparation command from `tools/test-areas.json`.
- The lab host runs Rocky 9 with Python 3.9. WSL has Python 3.12.
- Since `add-family-parity-tool` (merged as `65d9c1c`), the map's checks
  include `guidelines`, `python3 -I tools/parity.py check block section`, and
  `--full` prints it. It reads all seventeen checkouts beside `hull-core` and
  exits 2 when one is missing. The release hosts hold `hull-core` and the
  wrapper clones, but not necessarily the ten kits.

## Goals / Non-Goals

**Goals:**

- One command per host for a release's follow-up, with the same evidence
  format as an adoption run.
- No second copy of the adoption runner's host logic.

**Non-Goals:**

- Running the manual steps (macOS, Windows). They are listed, not run.
- Fetching, checking out the tag, or pushing. The operator puts the checkout
  on the tag.
- Writing `docs/validation.md`. The maintainer copies the summary into the
  release section.
- Changing what the full tier selects. The grouped output still prints the
  workspace check. Only `--checklist` tells it apart (D8).

## Decisions

### D1. The selector prints a checklist

`select-tests.py --checklist` prints one `kind<TAB>name<TAB>command` line per
entry. The kinds and names are:

| Kind | Name |
| --- | --- |
| `image` | `runtime` or `toolchain`; the command is the image reference |
| `prepare` | the map's key, such as `engine` |
| `unit` | `unit` |
| `lint` | the map's key, such as `shellcheck` |
| `check` | the map's key, such as `diff` or `legacy` |
| `check` | `openspec-<item>` for each OpenSpec validation, such as `openspec-change-add-x` |
| `workspace` | the map's key of a check listed in `workspace_checks`, such as `guidelines` (D8) |
| `mode` | the mode without `--`, or `runtime` for the default; a `-k` selection keeps the map's selection name |
| `manual` | the map's key, plus `py39` for the Python 3.9 compile description |

The `image` and `prepare` names name the three builds (D4): `runtime`,
`toolchain` and `engine`. They are unique among themselves, and the other
names, which `--only` takes, are unique among themselves. The image
`runtime` and the default mode `runtime` share a name, as they do in
`propagate.py --checklist`.

The runner parses these lines exactly as `adoption-run.sh` parses
`propagate.py --checklist`. `--checklist` and `--json` exclude each other.
An OpenSpec item is named `openspec-change-<name>` or `openspec-spec-<name>`,
so a change and a spec of the same name stay apart.

Alternative considered: parsing `--json` in Bash through an inline Python
call. It was rejected because the JSON has no names for `--only`, and a
second parser would derive them.

### D2. Common runner file

`tools/run-common.sh` holds the functions that both runners need:

- the log directory and archive naming, and `note`;
- `finish`, with the image list after the run;
- the environment record and the free-space check;
- the unit run, on the host's Python 3.11 or later or in the runtime image
  with a private tmpfs;
- the generic entry loop, which writes the log, the exit status and the
  result line, parses the skips and marks `NOT PREPARED`;
- the tag snapshot around `setup-runtime`.

Each runner sources it from its own directory, sets its own variables and
calls the functions:

- `adoption-run.sh` keeps its arguments, its preflight image checks, its
  engine rebuild and its rewrite of check commands to the reference's own
  tools;
- `release-run.sh` adds the tag gate and the builds.

The test-only variables stay per runner: `HULL_ADOPTION_*` as today, and
`HULL_RELEASE_CHECKOUT`, `HULL_RELEASE_HOST_PYTHON` and
`HULL_RELEASE_MIN_FREE_KIB`.

`tests/test_adoption_run.py` stays unchanged and must pass before and after
the refactor. It is the guard that `adoption-run.sh` behaves as before.

Alternative considered: a self-contained `release-run.sh` that copies about
80 lines. It was rejected because the two summaries would drift, and
operators read both.

### D3. Tag gate

The checkout is the parent of the runner's `tools/`, or
`HULL_RELEASE_CHECKOUT` in tests. The runner checks three things:

- the argument matches `hull-ref-[1-9][0-9]*`, and `git cat-file -t` names an
  annotated `tag`;
- `git rev-parse HEAD` equals `git rev-parse <tag>^{commit}`;
- `git status --porcelain` is empty, untracked files included, because an
  untracked change directory would add a check to the full tier.

Any failure exits 2 before the log directory exists. Unlike a preflight
failure, there is nothing to archive: no host state was read. The usage line
tells the operator to run `git switch --detach <tag>` when `main` is ahead.

### D4. Builds

They run after the preflight and before the entries:

1. **runtime:**
   `HULL_CORE_NETWORK=unrestricted HULL_CORE_MAINTENANCE=1 ./hull-core.sh --hull-build`;
2. **toolchain:** `podman build --pull=never --tag <toolchain image>
   --file network/guard-build.Containerfile network`, with the tag taken from
   the checklist's `toolchain` image line;
3. **engine:** the checklist's `prepare` command.

Each build writes `build-<name>.log`, a `build <name> exit=N` line and an
`image <name>: <ID>` line. If any build fails, the summary says
`builds failed: no entry run` and the runner finishes as failed.

Image names come from the checklist, so the runner names no tag of its own
except the build recipes. `--pull=never` matches the engine's preparation
command. The runtime build follows `--hull-build`'s own pinned inputs.

Alternative considered: requiring prebuilt images, as `adoption-run.sh`
does. It was rejected because a release run must test images built from the
tag. A stale `latest` image from an earlier checkout would pass the image
check.

### D5. Entries

The runner runs the entries in checklist order:

- **unit:** through the common unit function, with the printed command
  (`python3 -B tools/parallel_tests.py`) and no `-v`, which the parallel
  runner does not take. Its last line is `OK` or `FAILED`, as unittest's is.
  It prints skips as `skip '<reason>'  <test id>  (<seconds>s)` rather than
  unittest's `<test> ... skipped '<reason>'`. The common skip parser reads
  both forms, so `NOT PREPARED` works for both runners.
- **lint, check, mode:** run from the checkout's root through
  `bash -c "<command>"`, because the actionlint check quotes `$PWD`. The
  commands come from the checkout's own map at the release tag, so they are
  the release's own commands. `adoption-run.sh` keeps its `read -ra` path and
  its rewrite of check commands.
- **manual:** a `manual: <text> (not run)` line.
- **workspace:** a `workspace: <name>: <command> (not run)` line.

`setup-runtime` gets the tag snapshot. The result follows the
`adoption-runner` rules, with failed builds added.

### D6. Names and archive

The archive is `~/sbx-logs-hull-core-<tag>-<host>-<YYYYmmdd-HHMMSS>[-N]`, as
`adoption-run.sh` names it with the checkout's basename. `checklist.txt`,
`env.txt`, `images-before.txt` and `images-after.txt` sit beside the entry
logs.

### D7. Selection and docs

`tools/test-areas.json` gains `"workspace_checks": ["guidelines"]` (D8) and
the area `release-runner`, with paths `["tools/release-run.sh"]` and unit
`["test_release_run"]`.
`tools/run-common.sh` joins the `propagation` area, and `test_release_run`
joins its unit list, so a change to the common file runs both runner tests.
`tools/select-tests.py` is already in `test-selection`.

`docs/propagation.md` "Releases" covers:

- the checkout on the tag;
- `bash tools/release-run.sh hull-ref-N` on each host;
- `--only` for reruns;
- copying `summary.txt` into the release section.

The template line for the release follow-up names the runner.

### D8. Workspace checks

`workspace_checks` is an optional top-level list of the map, like
`wrapper_modes`. `tools/areas.py` validates it: it must be a list of strings,
and each must be a key of `checks`. `select-tests.py` prints those checks
under "Checks" as before, since a session has the whole workspace. Only
`--checklist` gives them the kind `workspace`. Both runners list a
`workspace` entry without running it, and it does not count toward the
result. The adoption checklist from `propagate.py` never prints area checks
other than `legacy`, so it is unaffected.

The family's alignment is a property of the change that edits a shared text.
The session verifies it when the change is made, and the guideline check
gives no new information on a host that runs the same tag.

Alternatives considered:

- **Running it on every host.** Every release host would then need all
  seventeen checkouts, or the run would fail for a reason unrelated to the
  host.
- **Running it only when the checkouts are present.** The runner would need
  its own list of the family's repositories, duplicating `parity.py`. A
  silent skip would also make the summary depend on the host's layout.

## Risks / Trade-offs

- **Refactor regression in `adoption-run.sh`.**
  → `tests/test_adoption_run.py` runs unchanged before and after. The
  record compares the two runs.
- **The full unit discovery in the runtime image on Python 3.9 hosts.** It
  has not run there before, and tests that need tools absent from the image
  may skip or fail.
  → The summary records every skip with its reason. A failure caused by the
  image becomes a follow-up change, not a silent pass.
- **The 1 GiB free-space floor is low for three image builds.**
  → It matches the adoption runner. A failed build is recorded and stops
  the entries. A different floor can come later from real host data.
- **The runtime build needs network access to fetch pinned inputs.** →
  `--hull-build`'s own behavior. Failures are recorded and stop the run.
- **No host in the session.** WSL and the native Linux host are not
  reachable here.
  → The stubbed unit tests cover the control flow. The first real run is
  follow-up after closure, for the next release.
