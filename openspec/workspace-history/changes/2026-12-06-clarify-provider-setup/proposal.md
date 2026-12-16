# Proposal

## Why

Remote inference needs a connection to the selected provider. Hull currently interrupts setup to ask whether the user accepts traffic to approved provider hosts, even after the profile has been selected. The wording makes ordinary use of the harness sound like an isolation failure.

## What Changes

- **BREAKING for scripted interactive setup** Remove the provider-specific acknowledgement and its yes/no input from basic and advanced setup. Show one informational line naming the effective provider profile after selection.
- Explain in the README and help what access the profile enables. Document the distinction between destination filtering and control over accounts or request content once in the network contract.
- Explain that offline and mirror modes cannot run remote inference. Fully local inference is an option only for a compatible harness and a locally available model.
- Carry existing installations forward, including protected mirror acknowledgements. Preserve independent choices for credentials, mirrors and unrestricted access.

## Capabilities

### New Capabilities

- `provider-mode-guidance` covers the family-wide setup interaction and the operator documentation for provider access.

### Modified Capabilities

The workspace owns the family contract. The core and wrapper repositories own the corresponding revisions to their existing setup, egress and launcher specifications.

## Impact

Shared setup and help originate in hull-core. The five wrappers adopt them from the reference release. The documentation renderer, agent-specific notes, setup guides, network contracts, local specifications and tests that drive interactive setup must agree on the new interaction.
