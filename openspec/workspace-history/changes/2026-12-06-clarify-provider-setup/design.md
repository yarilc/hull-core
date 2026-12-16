# Design

## Context

Both questionnaires in `hull-core/setup/setup.py` call the same acknowledgement function. In advanced setup the call occurs before the authentication method is known. The shared setup plan already has the effective profile. The protected acknowledgement file stores a list containing provider, mirror or both.

## Goals / Non-Goals

Give the user the information needed to review their choice. Keep enforcement of allowed hosts, SNI binding, credential handling, authentication questions, final plan approval and unrestricted fallback consent outside this change. Local model installation and routing are separate product features.

## Decisions

1. Use the existing provider-only line in the common setup plan. Proposed text is “Remote inference uses the {profile} provider profile.” Resolve the placeholder from the selected profile, never from a credential. Printing the line in the plan avoids guessing during the advanced network menu and adding another prompt in basic setup. Revise the advanced menu description to summarize provider access in ordinary language.
2. Restrict explicit network acknowledgement to mirror selection. Accept historical provider entries when reading protected records for mirror, keep existing ownership, symlink, lock and atomic-write checks, and leave historical entries in place. Synthesizing a provider acceptance would misrepresent the operator's actions.
3. Put the allowlisted hosts in launcher help and the generated README. Keep the end-to-end TLS boundary in the technical network contract. Consolidate the existing “Remote inference and data confidentiality” introduction with the older warning sections. Preserve the mirror visibility information, including when a provider session also uses a configured dependency mirror.
4. Update requirements in their owning repositories during adoption. The current “Provider residual exfiltration acknowledgement” and “Residual exfiltration disclosure” requirements prescribe the old interaction. Check related launcher and Windows installation scenarios wherever they treat declining the provider prompt as an install failure. Keep the mirror decline and recovery cases.

## Risks / Trade-offs

- Scripted setup transcripts may send an obsolete yes/no response into the next field. Update fixtures and call out the removed answer in the setup guides.
- Generated guides and the five copied launchers can diverge. Change the reference renderer and common code first, then render and verify each wrapper against its adopted tag.
- An offline alternative could imply that a hosted-only harness works disconnected. Describe local inference only where the harness can use an available local model.

## Migration Plan

Release the shared launcher and setup through the reference propagation workflow, then adopt the tag in Amber, Jade, Cobalt, Quartz and Slate. Reconcile wrapper-specific text at adoption, including any independently updated Slate profile. Existing installations pick up the interaction on their next setup refresh. Rolling back uses the previous tagged inputs and the acknowledgement file it already understands.
