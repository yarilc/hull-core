# Design

## Context

The shared questionnaire preloads the current release or seeds defaults from portable desktop preferences. Fresh defaults already contain the first declared method, so the resulting `auth` value alone cannot identify a prior operator choice. Managed environments already resolve the saved `auth` through the protected wrapper profile.

## Goals / Non-Goals

**Goals**

- Provide one opt-in provider question in basic setup for Pi and OpenCode, with choices derived from their protected profiles.
- Preserve the existing method and protected policy mapping through activation, portable recovery and managed launch.

**Non-Goals**

- New provider destinations or authentication methods, changes to advanced setup, and preference schema migrations.

## Decisions

1. **Use an optional boolean in the protected profile.** Missing means disabled for existing profiles. The shared validator rejects invalid types. Basic setup asks only when the option is enabled and there are multiple methods, so wrapper names and choice lists stay out of shared setup code.
2. **Track the source of the suggested method.** Pass the compatible method from the loaded active release or validated portable preferences into the question. A fresh synthesized default does not count as a prior choice. Reuse the choice validator with a blank default for first setup. Ask after verifying the launch service and before preparation or acknowledgement writes.
3. **Reuse the existing transaction.** Feed the selected method through the current `auth` setting and existing protected policy mapping. Setup activates and persists it through the current release transaction. Existing pending-credential guidance uses the selected method.
4. **Roll out through the reference tag.** Adopt the supporting shared copy in Pi and OpenCode before adding the optional profile field, since older strict validators reject unknown fields. Verify the starting pin of each wrapper at adoption time. OpenCode currently needs to resolve its historical `sandbox-ref-38` baseline against the recorded commit if the tag is still absent.

## Risks / Trade-offs

- Treating a synthesized first method as saved could silently select a provider. Cover fresh and recovered installations separately.
- A failed candidate must preserve the previous method and release. Run the existing rollback checks with a changed provider selection.
