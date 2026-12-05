# Proposal

## Why

Pi and OpenCode each offer several provider profiles, but basic setup currently selects the first declared method or silently reuses a saved method. Operators need to select the provider that matches the credentials and model service they intend to use.

## What Changes

- Let a protected wrapper profile opt in to provider selection during basic setup. Enable the option for Pi and OpenCode when each adopts the supporting release.
- Ask for an explicit method on first setup and offer the compatible saved method as the default on reruns, including desktop recovery.
- Save the method using existing preferences and use its protected policy and credential guidance in setup and managed launches. Setup requests no API key.
- Pi offers Anthropic, OpenAI, Gemini and OpenRouter. OpenCode offers Anthropic, OpenAI, OpenRouter and OpenCode Zen.

## Capabilities

### New Capabilities

### Modified Capabilities

- `container-setup` covers profile-controlled provider selection in the basic questionnaire.

## Impact

Shared setup, protected profile validation, setup fixtures and setup documentation change. Pi and OpenCode will enable the option when adopting a tagged shared copy that supports it.
