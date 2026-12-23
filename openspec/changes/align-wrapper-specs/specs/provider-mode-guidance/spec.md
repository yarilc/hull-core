## MODIFIED Requirements

### Requirement: Operator guidance for hosted inference

Wrapper documentation and help SHALL describe provider connectivity as required for hosted inference and identify the allowed hosts for each base profile.

#### Scenario: Operator chooses a mode

- **WHEN** an operator consults a wrapper README or help
- **THEN** it identifies the profile destinations and explains that offline and mirror modes provide no access to a hosted model
- **AND** any mention of local inference is conditional on a compatible harness and a configured local model

#### Scenario: Operator reviews data confidentiality

- **WHEN** the operator consults the network contract
- **THEN** it explains that prompts and selected workspace context can reach the authorized service and that filtering destinations does not enforce request content or account identity inside the TLS connection

#### Scenario: Profile without authentication methods

- **WHEN** an operator reads documentation for a profile without authentication methods
- **THEN** it identifies hosted inference as a wrapper feature and states that the profile has no provider profile
