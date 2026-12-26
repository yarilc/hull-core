# upstream-update-check Specification

## Purpose

Give every update check of the Hull family the same starting point. A reference tool keeps the inventory of pinned upstream inputs, reads the current pins, applies the mechanical conditions of the update admission policy and drafts the record. The judgments of the review stay with the agent.

## Requirements

### Requirement: One inventory of pinned inputs
`tools/update-inputs.json` in `hull-core` SHALL declare every pinned upstream input of the 18 family repositories. An entry SHALL name its group, `products` or `kits`, and its source. It SHALL also name its release line or stability channel, and the locations that hold its pin. One location SHALL be the owner. The others SHALL be copies that hold the same pin. Each location SHALL give a repository, a path and a pattern that reads the pin.

#### Scenario: Runtime base of the seven products
- **WHEN** `hull-core` and the six wrappers pin the same `node:24-bookworm-slim` digest in their own `Containerfile`
- **THEN** the inventory holds one input with seven locations, and the owner is `hull-core`

#### Scenario: One release pinned in several forms
- **WHEN** `network/guard-build.Containerfile` pins the Alpine 3.25.1 index digest, and the shared `tests/engine_runtime_cases.py` pins its `amd64` and `arm64` children
- **THEN** the inventory holds one input with these three locations, each pattern naming the form it reads

#### Scenario: Shared file in the kits
- **WHEN** the kit workflows pin `actions/checkout` through their copy of `toolchain-kit/.github/workflows/ci.yml`
- **THEN** the owner location is that file in `hull-core`, and the kit copies are copies of it

#### Scenario: Release pinned by a kit recipe
- **WHEN** `bbrelay-toolchain/recipes/bbrelay.json` pins bbrelay `0.1.0` in its `version` and its archive URL, and the kit's `README.md` names that release and archive
- **THEN** the inventory holds one input `bbrelay`, whose owner is the recipe's `version`, and whose copies are the URL and the two README lines

### Requirement: Support windows are declared
Each input SHALL declare when its release line loses security support, with the vendor's lifecycle page. If the line has no dated end, the entry SHALL say so and give the reason. An example is an agent CLI that ships only its newest release.

#### Scenario: Dated line
- **WHEN** the runtime base follows the Node.js 24 line
- **THEN** its entry holds 2028-04-30 and the Node.js release schedule as its source

#### Scenario: No dated line
- **WHEN** an agent CLI publishes no support window for its releases
- **THEN** its entry states that the line has no dated end, with the reason

### Requirement: Current pins are read offline
`python3 -I tools/update-check.py inventory` SHALL read each declared location in the checkouts beside `hull-core`. It SHALL then print each input with its owner's pin. It SHALL need no network. It SHALL exit 2, and print the location, when the inventory cannot be read, or when a checkout that the scope needs is missing.

#### Scenario: Workspace with every checkout
- **WHEN** a maintainer runs `inventory` in a workspace that holds the 18 family checkouts
- **THEN** the tool prints every input with its group, its owner's pin and its locations, without any network access

#### Scenario: Scoped run with kits absent
- **WHEN** a maintainer runs `inventory --group products` in a workspace without the kit checkouts
- **THEN** the tool reads the seven products only and does not refuse the run

### Requirement: The inventory covers the repositories
`inventory` and `check` SHALL scan the tracked files of the checkouts in their scope for pin-shaped text: image digests, Actions pinned by commit, version build arguments, recipe versions and sources, and lock entries. They SHALL report each pin that no declared location reads, and each location whose pattern matches nothing, and exit 1. The inventory SHALL list the paths that the scan skips, each with its reason.

#### Scenario: New pin without an entry
- **WHEN** a change adds an image digest to a `hull-core` test, and the inventory has no location for it
- **THEN** `inventory` names the repository, the file and the line of the digest, and exits 1

#### Scenario: Stale location
- **WHEN** a `Containerfile` no longer holds the build argument that a location's pattern reads
- **THEN** `inventory` names the location and exits 1

#### Scenario: Gap found by a check
- **WHEN** `check` runs while a kit recipe holds an image digest that no location reads
- **THEN** the draft lists the digest under the inventory gaps, the other inputs keep their rows, and the command exits 1

#### Scenario: Records are skipped
- **WHEN** `docs/validation.md` quotes old digests
- **THEN** the scan skips the file, because the inventory lists it with its reason

### Requirement: Copies that differ are reported
When a copy holds another pin than its owner, `inventory` and `check` SHALL report the copy with both pins. `check` SHALL evaluate the owner's pin. Such a copy SHALL NOT fail the coverage.

#### Scenario: Wrapper before an adoption
- **WHEN** `hull-core` has moved the proxy base digest and a wrapper has not yet adopted the tag that carries it
- **THEN** `inventory` lists the wrapper's copy with its older pin, the owner's pin and the exit status of the coverage alone

### Requirement: The check queries each source
`python3 -I tools/update-check.py check` SHALL query the source of each input in its scope. It SHALL list every release after the owner's pin, with its publication time and the source of that time. When two sources give a release different times, the later time SHALL count, and both SHALL be shown.

#### Scenario: Agent CLI on npm
- **WHEN** an npm package has three versions published after the pinned one
- **THEN** the check lists the three with their npm `time` values

#### Scenario: Image tag moved
- **WHEN** the tag that an image input follows now points at a digest other than the pin
- **THEN** the check lists that digest with the registry's push time

#### Scenario: Release page later than the registry
- **WHEN** the GitHub release of a version was published after its artifact's `Last-Modified` time
- **THEN** the check counts the GitHub time and shows both

### Requirement: Mechanical conditions are applied
The check SHALL exclude, and name the condition for, each release that is not general availability, or lies outside the release line or the stability channel of the input. The same SHALL hold for each release that its vendor withdrew. A release public for less than 36 hours at the check SHALL be pending, unless a wait exemption of its input covers it. The check SHALL state when a pending release reaches 36 hours. The newest remaining release SHALL be the candidate.

#### Scenario: Pre-release and faster channel
- **WHEN** a version carries `-rc.1`, and the `stable` dist-tag designates an older version than `latest`
- **THEN** the release candidate is excluded as not general availability, and the newer versions as outside the stability channel

#### Scenario: Yanked package
- **WHEN** PyPI marks a release of a locked package as yanked
- **THEN** the check excludes it as withdrawn

#### Scenario: Release too young
- **WHEN** a release was published 20 hours before the check time
- **THEN** it is pending, and the draft states the time at which it reaches 36 hours

### Requirement: Locked npm packages follow their dependents' ranges
For a package of an npm lock, the release line SHALL be the ranges that its dependents in the lock declare. The dependencies of the lock root SHALL declare no line, because they are pins of the family.

#### Scenario: Locked package outside its dependents' ranges
- **WHEN** a package of an npm lock is pinned at 2.1.0, its only dependent requires `^2.1.0`, and the registry lists 2.2.0 and 3.0.0
- **THEN** 3.0.0 is excluded as outside the release line, naming the range and the dependent, and 2.2.0 is the candidate

### Requirement: Signals for the review are marked
The check SHALL mark for the review each release after the candidate, and each burst of general-availability releases within 36 hours. It SHALL mark each advisory that its sources hold against the current pin, and a current pin that its vendor withdrew. It SHALL list the release notes to read, from the pin up to the newest release.

#### Scenario: Younger release after a candidate
- **WHEN** release X.Y.0 is 40 hours old and X.Y.1 is 10 hours old
- **THEN** the draft names X.Y.0 as the candidate and marks X.Y.1 as a possible hotfix to read

#### Scenario: Pre-release builds form no burst
- **WHEN** a package publishes three alpha builds within two hours, after three final releases within one day
- **THEN** the draft marks one burst, of the three final releases

#### Scenario: Advisory against the pin
- **WHEN** OSV reports an advisory for the pinned version of a locked package
- **THEN** the draft lists the advisory under the emergencies to review

#### Scenario: Current pin withdrawn
- **WHEN** the npm metadata of the pinned version carries a `deprecated` message
- **THEN** the draft marks the input for the emergency path

### Requirement: The tool never admits
The tool SHALL NOT decide an admission. For each input whose sources answered, the "Decision" cell SHALL say one of three things:
- that the candidate waits for review;
- that nothing newer than the pin exists;
- that no release is a candidate yet.

The tool SHALL NOT edit, stage or commit a file of any family repository.

#### Scenario: Candidate found
- **WHEN** the check finds a candidate for an agent CLI
- **THEN** the "Decision" cell names it as waiting for review, and every file of the wrapper is unchanged

#### Scenario: Nothing newer
- **WHEN** the source lists no release after the pin
- **THEN** the "Decision" cell says that nothing newer exists

### Requirement: Support windows are reported
The check SHALL report each input whose declared end of support is past, or falls within 180 days of the check time. Each entry SHALL give the date and the vendor page. An input whose line has no dated end SHALL be named once, with the reason that its entry gives.

#### Scenario: Line ending soon
- **WHEN** an input's line ends 120 days after the check time
- **THEN** the draft lists it under the support windows, with its date and vendor page

### Requirement: The draft follows the record format
The check SHALL print a Markdown draft in the format of "Recording a check" in `docs/propagation.md`. That covers the check time in UTC, the time before which a release counts as 36 hours old, and one table per input group. Below the tables come the inventory gaps, the copies that differ, the support windows, the emergencies to review and the pending rechecks. With `--json`, it SHALL print the same data as JSON. `--now` SHALL set the check time.

#### Scenario: Draft for a release check
- **WHEN** a maintainer runs `check` for the whole family
- **THEN** the draft holds the check time, the tables with the columns of "Recording a check", the support windows, the emergencies to review and the pending rechecks

#### Scenario: Recheck at a later time
- **WHEN** a maintainer runs `check --input <id> --now <UTC time>`
- **THEN** every age and pending time in the draft counts from that time

### Requirement: Failed queries are never guessed
When a query fails, times out or is refused, the check SHALL mark the input as unavailable with the reason. It SHALL still print the draft for the other inputs and exit 1. The tool SHALL NOT fill an answer from an older answer or a default.

#### Scenario: Rate limit reached
- **WHEN** the GitHub API refuses a query with its rate limit
- **THEN** the input's row says unavailable with the HTTP status, the other inputs keep their rows, and the command exits 1

#### Scenario: Offline session
- **WHEN** `check` runs without network access
- **THEN** every input in the scope is unavailable, and the command exits 1

### Requirement: Runs can be narrowed
Both commands SHALL accept `--group products|kits`, `--repo <name>` and `--input <id>`. Each may repeat, and together they select the inputs that match all of them. An unknown name SHALL make the command exit 2 before any query.

#### Scenario: One wrapper's agent CLI
- **WHEN** a maintainer runs `check --input opencode`
- **THEN** only the OpenCode input is queried and drafted

#### Scenario: Unknown repository
- **WHEN** a maintainer runs `check --repo hull-onyx`
- **THEN** the command exits 2 and names the unknown repository, before any query

### Requirement: Requests carry no personal data
The tool SHALL identify itself with a generic user agent. It SHALL send no user, account, workspace or project details. It SHALL contact only the hosts that the inventory's sources declare. When `GITHUB_TOKEN` is set, the tool SHALL send it only to `api.github.com`, and SHALL NOT print it.

#### Scenario: Token set
- **WHEN** `GITHUB_TOKEN` is set and the check queries npm, Docker Hub and GitHub
- **THEN** only the GitHub API requests carry the token, and neither the draft nor the JSON contains it

### Requirement: Family update checks start from the tool
A family update check, and a check of one repository's inputs, SHALL start from the draft of `check` over the inputs it covers. The agent SHALL complete the review columns and decide each candidate. The record SHALL keep the tool's check time and the SHA-256 of the inventory. An input that the tool left unavailable SHALL be rechecked later, or checked by hand, and the record SHALL say which.

#### Scenario: Product release check
- **WHEN** the user asks for a product release and the family update check runs
- **THEN** the record in `hull-core` `docs/validation.md` starts from the tool's draft, names the inventory digest, and shows the agent's decisions

#### Scenario: Input checked by hand
- **WHEN** the tool reports a vendor manifest as unavailable and the agent reads the manifest by hand later
- **THEN** the record says so for that input, with the time of the manual query

### Requirement: Wait exemptions end at a declared version
The inventory SHALL accept an optional input field, `wait_exempt_below`, that holds a final semantic version. A release of that input whose version is below it SHALL NOT be pending for its age, and the draft SHALL mark it with a signal that the 36-hour condition does not apply below that version. A release at or above it SHALL follow the 36-hour condition. Every other condition and signal SHALL apply unchanged.

#### Scenario: Young release below the bound
- **WHEN** the bbrelay input declares `wait_exempt_below` `1.0.0`, and bbrelay `0.2.0` was published 3 hours before the check time
- **THEN** `0.2.0` is the candidate, and its signals state that the 36-hour condition does not apply below `1.0.0`

#### Scenario: Release at the bound
- **WHEN** the same input lists bbrelay `1.0.0`, published 3 hours before the check time
- **THEN** `1.0.0` is pending, and the draft states the time at which it reaches 36 hours

#### Scenario: Pre-release below the bound
- **WHEN** the same input lists bbrelay `0.3.0-rc.1`, published 3 hours before the check time
- **THEN** it is excluded as not general availability

### Requirement: Invalid wait exemptions are refused
`inventory` and `check` SHALL treat the inventory as invalid, exit 2 and name the input before any query, when `wait_exempt_below` is not a final semantic version, or when its input does not use the semantic version scheme or has no version pin.

#### Scenario: Invalid declaration
- **WHEN** an input with the `date` scheme, or with only digest pins, declares `wait_exempt_below`, or the value is not a final semantic version
- **THEN** `inventory` and `check` exit 2 and name the input, before any query

### Requirement: Only the policy's exemption is declared
`tools/update-inputs.json` SHALL declare `wait_exempt_below` only where the update admission policy exempts an input from the 36-hour wait: on the `bbrelay` input, with `1.0.0`. `test_update_check` SHALL fail when any other input declares the field, or when the `bbrelay` input declares another value.

#### Scenario: Exemption copied to another input
- **WHEN** a change adds `wait_exempt_below` to the OpenSpec input
- **THEN** `test_update_check` fails and names the input
