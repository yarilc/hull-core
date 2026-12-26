# Spec Delta

## MODIFIED Requirements

### Requirement: The block directs agents to the update admission policy
The family workspace block SHALL state that a pinned upstream input changes only to a release that the update admission policy admits. It SHALL name the section of `hull-core/docs/propagation.md` that describes the procedure.

#### Scenario: Agent asked to update a component
- **WHEN** an agent in a toolchain kit or a wrapper is asked to update a pinned upstream input
- **THEN** the block directs it to the policy's procedure before it chooses a version

#### Scenario: Same rule everywhere
- **WHEN** `tools/parity.py check` runs after the rule is added
- **THEN** the block, with the rule, is identical in all eighteen repositories and in the workspace root
