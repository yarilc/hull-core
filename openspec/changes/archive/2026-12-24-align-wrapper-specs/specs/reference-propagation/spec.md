## ADDED Requirements

### Requirement: A new tag leaves the wrappers no older requirement work
Before a new `hull-ref-N` tag is created, the dry-run plan of each wrapper, from the tag it pins to the commit to tag, SHALL list no requirement work marked `before`. Each such item SHALL be resolved in the wrapper, by its text or by a reviewed exception, before the tag. Items marked `range` SHALL stay for the adoption, which transcribes them with the code they describe.

#### Scenario: Older departure found before the tag
- **WHEN** `hull-jade`'s plan to the candidate commit lists `container-setup` "Release tags on reused images" as different, marked `before`
- **THEN** the tag waits until `hull-jade` carries the reference's text or declares a reviewed `variant`

#### Scenario: Only range work
- **WHEN** every wrapper's plan to the candidate commit lists only `range` items, such as `session-container-engine` "Nested containers have no default task limit"
- **THEN** the tag can be created, and each adoption transcribes those items with the shared code that implements them

#### Scenario: Procedure states the step
- **WHEN** a maintainer reads the steps that prepare a new tag in `docs/propagation.md`
- **THEN** they name the dry run for each wrapper against the commit to tag, and the rule for `before` and `range` items
