## ADDED Requirements

### Requirement: Managed macOS bootstrap qualifies a new guest boot
The managed macOS launcher SHALL hold its machine session lease from guest startup through any required restricted qualification and application execution. Qualification SHALL use the verified guest engine and the active protected release.

#### Scenario: First cold launch after mirror setup
- **WHEN** mirror setup succeeds, the dedicated machine stops, and the next invocation starts it with a new boot ID
- **THEN** the launch qualifies the new boot and enters the mirror sandbox in that invocation
- **AND** the machine follows the existing last-session shutdown rule

#### Scenario: Qualification runs before application input is read
- **WHEN** a managed restricted launch needs new evidence and the caller supplies terminal or piped input
- **THEN** qualification uses its own fixed fixture input and the application receives the original input after the gate succeeds
