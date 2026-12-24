## ADDED Requirements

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
