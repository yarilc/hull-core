# wrapper-spec-alignment Specification

## Purpose

Keep each wrapper's product specs equal to the reference's main specs at the tag the wrapper pins, with the wrapper's names, so that a wrapper's specs state what its shared code does. Departures are declared, reasoned and tied to the reference text they were reviewed against.

## Requirements

### Requirement: Every reference capability has a class
`tools/spec-classes.json` in `hull-core` SHALL class each capability of `openspec/specs/` as `product` or `family`. Every wrapper SHALL carry each `product` capability. A `family` capability SHALL stay in `hull-core` only. A reference unit test SHALL fail when a capability has no class, has two, or when the list names a capability that `openspec/specs/` lacks.

#### Scenario: New capability without a class
- **WHEN** a change adds `openspec/specs/example-capability/spec.md` and does not add it to `tools/spec-classes.json`
- **THEN** the reference unit test fails and names `example-capability`

#### Scenario: Removed capability still listed
- **WHEN** `tools/spec-classes.json` names a capability that no longer has a main spec in `hull-core`
- **THEN** the reference unit test fails and names it

### Requirement: Requirements are compared as normalized blocks
A requirement SHALL be compared as its whole block: its heading, its text and its scenarios, up to the next requirement or section heading. Before comparing, the profile's product names SHALL become fixed placeholders, matched only where no letter or digit adjoins them. The generic prefix `<P>` SHALL become the prefix placeholder, and every run of whitespace one space. The digest SHALL be the SHA-256 of that text.

#### Scenario: Same rule under another product's names
- **WHEN** the reference states a rule with `HULL_CORE_NETWORK` and `hull-core`, and a wrapper states it with `HULL_JADE_NETWORK` and `hull-jade`
- **THEN** both blocks have the same digest

#### Scenario: Different line wrapping
- **WHEN** a wrapper wraps the reference's text at other columns
- **THEN** both blocks have the same digest

#### Scenario: Product name inside a longer word
- **WHEN** a profile's display name is `Pi` and the block contains the word `Pipeline`
- **THEN** `Pipeline` is kept as it is

#### Scenario: Changed scenario
- **WHEN** a wrapper keeps the reference's requirement text but changes one of its scenarios
- **THEN** the digests differ

### Requirement: Wrappers hold the reference's requirement manifest
Each wrapper SHALL hold `openspec/reference-requirements.json`, written only by `tools/propagate.py --apply`. It SHALL state:
- the pinned tag and commit, and the normalization version;
- the family capability names;
- for each product capability, each requirement's normalized title and digest.

All of these come from the reference's main specs at that tag. `hull-core` SHALL hold no manifest.

#### Scenario: Manifest after an adoption
- **WHEN** `tools/propagate.py ../hull-jade hull-ref-22 hull-ref-23 --apply` runs
- **THEN** `hull-jade/openspec/reference-requirements.json` names `hull-ref-23` and its commit, and holds one digest for each requirement of each product capability at `hull-ref-23`

#### Scenario: Reference checkout
- **WHEN** the shared checkout check runs in `hull-core`
- **THEN** it requires no manifest, and checks only that each product capability parses with unique requirement titles

### Requirement: Departures are declared with the reviewed digest
A wrapper SHALL declare each departure from its manifest in `openspec/reference-exceptions.json`. An entry SHALL name a product capability, a manifest requirement, a non-empty reason and a reference digest. Its kind SHALL be `variant`, where the wrapper keeps its own text under the reference title, or `omitted`, where the wrapper does not carry the requirement. An entry SHALL apply only while its digest equals the manifest's.

#### Scenario: Reviewed variant
- **WHEN** `hull-opal` declares a `variant` of `container-launcher` "Offline is the default runtime mode", because `provider` is its setup default, with the manifest's digest of that requirement
- **THEN** the check accepts the wrapper's own text of that requirement

#### Scenario: Reference text changed after the review
- **WHEN** a later tag modifies a requirement that a wrapper declared as a `variant`, and its adoption writes the new digest into the manifest
- **THEN** the check fails, names the entry as stale, and passes again only after the entry is reviewed and its digest updated

#### Scenario: Omitted requirement
- **WHEN** a wrapper declares a reference requirement as `omitted` with its reason and the manifest's digest, and its spec does not carry it
- **THEN** the check accepts its absence

### Requirement: The wrapper check reports every departure
The shared checkout check SHALL fail and name the capability and requirement when:
- a product capability has no main spec;
- a requirement is absent or its text differs, and no matching exception covers it;
- a product capability holds a requirement the manifest lacks;
- a family capability has a main spec;
- an exception is stale, unknown, unneeded, or `omitted` while the wrapper carries the requirement.

#### Scenario: Requirement missing
- **WHEN** the manifest lists `session-container-engine` "Nested containers have no default task limit", the wrapper's spec lacks it, and no exception names it
- **THEN** the check fails and names the capability and the requirement as missing

#### Scenario: Extra requirement in a product capability
- **WHEN** a wrapper's `network-egress` holds a requirement for its agent's endpoints that the manifest lacks
- **THEN** the check fails and names it, because rules of one agent belong in the wrapper's own capability

#### Scenario: Wrapper's own capability
- **WHEN** `hull-opal` holds `rovo-dev-wrapper`, which the manifest names neither as product nor as family
- **THEN** the check does not compare it

#### Scenario: Exception no longer needed
- **WHEN** a wrapper's `variant` entry names a requirement whose text now equals the reference's
- **THEN** the check fails and names the entry as unneeded

### Requirement: The wrapper check needs no sibling checkout
The checkout check SHALL read only the checkout's own specs, profile, manifest and exceptions, so that wrapper CI and the adoption checklist run it without `hull-core`. It SHALL fail when a wrapper checkout lacks the manifest, when a JSON file is malformed, or when the manifest's normalization version differs from the module's.

#### Scenario: Wrapper CI
- **WHEN** wrapper CI runs its host unit tests in a clone with no sibling checkouts
- **THEN** the specs check runs in `test_alignment` and gives the same result as in the workspace

#### Scenario: Manifest of an older normalization
- **WHEN** the manifest records normalization version 1 and the adopted module implements version 2
- **THEN** the check fails and names both versions

### Requirement: Comparison mechanics use the fixture profile
Shared tests of the comparison SHALL use the fixture profiles and synthetic specs, never the checkout's profile or specs. They SHALL show that the comparison detects a changed, a missing and an extra requirement, a stale and an unneeded exception, and a product name that is not normalized.

#### Scenario: Same result in every wrapper
- **WHEN** an adopting wrapper runs the shared comparison tests
- **THEN** they read no value of that wrapper's profile and no file of its `openspec/`

### Requirement: Reference product texts hold for every wrapper
A requirement of a product capability SHALL state behavior that holds for the reference and for every wrapper, so that each wrapper carries its text unchanged under its own names. It SHALL name the session's container, application and options by their role, not as the shell or Bash. A behavior that only the reference has SHALL be a requirement of its own, which each wrapper declares `omitted`. A shared behavior that a wrapper states SHALL be in the reference's text.

#### Scenario: Rule for every session container
- **WHEN** a product requirement states that the session's containers drop all capabilities
- **THEN** it calls them agent containers, as the reference's own guidelines do, and every wrapper carries its text with no exception

#### Scenario: Behavior only the reference has
- **WHEN** the reference states that its runtime image starts Bash and holds no agent CLI
- **THEN** that rule is a requirement of its own, each wrapper declares it `omitted` with its reason, and each wrapper states its own image's entrypoint in its own capability

#### Scenario: Shared behavior first stated by a wrapper
- **WHEN** a wrapper's product capability states a behavior of the shared code that the reference's specs lack
- **THEN** the reference adds the requirement, and the wrapper carries the reference's text

### Requirement: A wrapper's own capability holds only its agent's rules
A wrapper capability that `tools/spec-classes.json` does not name SHALL hold only the rules of the wrapper's own agent, such as its CLI, authentication, approvals and agent-specific state. It SHALL NOT restate a requirement of a product capability, whose text is the one that applies, under any title or wording. The wrapper check does not compare these capabilities, so each change or adoption that edits one keeps this rule by review.

#### Scenario: Copy of a product requirement
- **WHEN** `hull-jade`'s `container-session` restates `container-launcher` "Optional session lifetime limit"
- **THEN** the copy is removed, and `container-launcher` states the rule

#### Scenario: Restatement under another title
- **WHEN** `hull-jade`'s `container-session` "Session name and init process" states, under its own title, the `--init` and `CONTAINER_NAME` rule of `container-launcher` "Owned container lifecycle"
- **THEN** it is removed as a copy, and a part that only the agent has stays as a requirement of its own

#### Scenario: Same rule in several wrappers
- **WHEN** the own capabilities of two wrappers state the same rule
- **THEN** a product requirement states it, an existing reference requirement or one the reference adds, and the copies are removed, unless the wrapper's record names the agent fact that makes the rule its own

#### Scenario: Agent rule
- **WHEN** `hull-opal` states how its approval preference adds the native `--yolo` option
- **THEN** `rovo-dev-wrapper` holds that rule, and no product capability does

#### Scenario: Wrapper with no capability of its own
- **WHEN** `hull-amber` states its agent's approvals and authentication profiles, which no product capability covers
- **THEN** they are in `claude-wrapper`, its own capability
