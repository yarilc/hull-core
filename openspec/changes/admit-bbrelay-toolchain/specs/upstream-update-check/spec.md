# Spec Delta

## MODIFIED Requirements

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

### Requirement: Current pins are read offline
`python3 -I tools/update-check.py inventory` SHALL read each declared location in the checkouts beside `hull-core`. It SHALL then print each input with its owner's pin. It SHALL need no network. It SHALL exit 2, and print the location, when the inventory cannot be read, or when a checkout that the scope needs is missing.

#### Scenario: Workspace with every checkout
- **WHEN** a maintainer runs `inventory` in a workspace that holds the 18 family checkouts
- **THEN** the tool prints every input with its group, its owner's pin and its locations, without any network access

#### Scenario: Scoped run with kits absent
- **WHEN** a maintainer runs `inventory --group products` in a workspace without the kit checkouts
- **THEN** the tool reads the seven products only and does not refuse the run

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

## ADDED Requirements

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
