## MODIFIED Requirements

### Requirement: Independent checks run in parallel on faster models
An agent that can start subagents SHALL run independent checks of a change in parallel on a faster model. Which model is the agent's own choice, named in its own instructions or memory; the guidelines and this spec name none. Independent checks include separate runner modes, unit runs in different images, and log summaries. The agent SHALL verify a subagent's report before recording it, and the record SHALL name the parallel load of checks that shared an engine.

#### Scenario: Two runtime modes in one change
- **WHEN** a change needs `--network` and `--qualification`
- **THEN** the agent starts one fast-model subagent per mode at the same time, reads their reports, and checks their key claims in the logs

#### Scenario: Collision between parallel suites
- **WHEN** a check fails because a parallel suite on the same engine took a resource it needed
- **THEN** the agent reruns that check alone, and the record names both the parallel failure and the result of the run alone

#### Scenario: Agent without subagents
- **WHEN** an agent cannot start subagents
- **THEN** it runs the checks itself, in parallel processes where the tools allow

#### Scenario: Agent with several fast models
- **WHEN** an agent can reach more than one faster model
- **THEN** it picks the model its own instructions or memory name, and the rule in `AGENTS.md` names no model to prefer
