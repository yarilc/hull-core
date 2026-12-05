# Spec Delta

## ADDED Requirements

### Requirement: Provider selection in basic setup

Basic setup SHALL ask for a provider method when the protected wrapper profile opts in and declares multiple methods. The choices SHALL come from that profile. Setup SHALL persist the chosen method on successful activation and use its protected policy profile. Setup SHALL request no credentials.

#### Scenario: Explicit first selection
- **WHEN** basic setup has a verified launch service, no compatible saved method, and an opted-in profile with multiple methods
- **THEN** it lists the available methods and requires a valid explicit choice before preparing images
- **AND** a blank or invalid answer does not select a method

#### Scenario: Compatible preference on rerun or desktop recovery
- **WHEN** a valid saved installation or recovered portable preference declares a compatible method
- **THEN** the question offers that method as the default and lets the operator select another supported method

#### Scenario: The selected method determines the protected provider profile
- **WHEN** basic setup activates a release after the operator chooses a provider method
- **THEN** setup records the method in the existing preferences, uses its protected policy for qualification and managed launches, and gives credential guidance for that method when applicable

#### Scenario: Cancellation at the provider question
- **WHEN** the operator cancels while choosing a method
- **THEN** setup stops before preparing images or changing the active release or saved provider preference

#### Scenario: The profile does not request a choice
- **WHEN** the profile has not opted in or declares fewer than two methods
- **THEN** basic setup uses its existing method resolution without a provider question

## MODIFIED Requirements

### Requirement: Workflow questionnaire with explicit defaults
Basic setup SHALL select `provider` wherever the profile supports it and `mirror` otherwise. For choices omitted from the basic questionnaire, it SHALL resolve the defaults the advanced questionnaire would offer, including compatible saved settings (and host `preferences.json` on a fresh Podman Machine), subject to the basic overrides for networking, resources, CA trust and YOLO. When a host sandbox data directory is active, default shared configuration SHALL be `<host_root>/<wrapper>/config` and default isolated state SHALL be `<host_root>/<wrapper>/state`. Advanced setup SHALL offer the existing conditional choices and saved answers.

#### Scenario: First basic setup
- **WHEN** a profile is installed for the first time through basic setup
- **THEN** setup asks for an explicit method when profile-controlled provider selection applies, selects the first declared method for other `provider` profiles, or uses no authentication for `mirror`
- **AND** it uses shared state (`<host_root>/<wrapper>/config` when a host sandbox data directory is active, or `~/.config/<wrapper>` on native Linux), the current workspace and the default installation, command and runtime paths

#### Scenario: Basic rerun over advanced preferences
- **WHEN** basic setup reruns over an installation with a saved mode different from the basic selection
- **THEN** basic setup chooses the mode according to profile support
- **AND** it retains applicable defaults for the other omitted settings, including a supported saved provider method when provider selection does not apply. If the provider question applies, setup offers a compatible saved method as its default

#### Scenario: First setup choices
- **WHEN** advanced setup runs with a reachable or startable same-host service
- **THEN** it offers `offline`, `mirror` and `unrestricted`, and includes `provider` when authentication methods exist
- **AND** it retains the existing fresh network defaults of `provider` with the first declared method or `offline` without provider support, and offers saved choices on rerun
- **AND** it explains and collects the existing network, authentication, state, scope, paths, CA trust and authority choices where applicable

#### Scenario: Provider selected
- **WHEN** advanced setup selects provider mode for a profile with declared methods
- **THEN** it offers the applicable authentication methods and uses the selected method's protected policy profile without requiring an API key in setup

#### Scenario: Previously saved network mode
- **WHEN** advanced setup reruns with saved preferences and a reachable or startable service
- **THEN** its network question proposes the saved mode, including explicit offline
