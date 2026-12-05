# Tasks

## 1. Add profile-controlled provider selection

- [x] 1.1 Add an optional Boolean to the protected profile parser. Verify that missing and false values preserve the current behavior, true enables eligibility for the question, and invalid types fail profile validation. Update the profile contract documentation.
- [x] 1.2 Add the provider question to eligible basic setup using the declared authentication methods. Distinguish an active or recovered saved choice from a synthesized default. Use synthetic setup tests for explicit first selection, invalid and blank input, saved method reuse and change, portable preference recovery, and cancellation before preparation or preference writes.
- [x] 1.3 Verify that the selected method controls setup and managed launch policy, credential guidance, and the saved method on successful activation. Verify that a failed candidate with a changed method preserves the prior active release and preferences. Update the shared setup guidance and run the test selection relevant to the changed files, recording results and limits in the validation log.

## Follow-up after closure

- In Pi, adopt the supporting tag and enable the profile option. Verify Anthropic, OpenAI, Gemini and OpenRouter are the offered methods and that rerun and portable recovery use the saved method as the default.
- In OpenCode, adopt the supporting tag and enable the profile option. Resolve the old manifest baseline against its recorded commit if the historical tag is still absent. Verify Anthropic, OpenAI, OpenRouter and OpenCode Zen are offered and that activation selects the matching protected profile.
- In both wrappers, update the wrapper-specific setup fixtures and guides on their adoption branches. Verify the wrapper-profile and setup checklist with synthetic credentials and record any live checks still pending.
