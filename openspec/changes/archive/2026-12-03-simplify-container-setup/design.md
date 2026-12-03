# Design

## Context

The setup script currently resolves defaults while prompting in `questionnaire()`, verifies or prepares the service in `prepare_service()`, and prompts again before calling the shared preparation and activation code. Provider and mirror acceptance currently lives only in the network selection loop. Windows forwards setup through `launcher/windows/enter.sh`. On macOS, both ends of the transport currently recognize a single setup argument and the guest substitutes it on entry.

## Goals / Non-Goals

**Goals**

- Keep one preparation, validation and activation path for both questionnaires.
- Keep acknowledgement durable across reruns, upgrades and switching commands within the same protected installation.
- Resolve machine details where they are used and make the execution context clear when a file path is required.

**Non-goals**

- Changes to runtime network enforcement, provider policies, host CA handling at launch, managed preference overrides or the qualification gate.
- Host package or service provisioning beyond the existing explicitly approved advanced service path.

## Decisions

1. **Dispatch the selected workflow explicitly.** Both setup flags enter the dedicated CLI branch, with help precedence and standalone interactive invocation checks. Pass the selected flag through the Windows shim and the macOS transport. In macOS payload validation, require staged files exactly for the two valid standalone setup invocations. Execute the validated flag in the guest and retain the current success condition for installing the Mac command. The Windows installation entry calls the basic flag by default. This keeps workflow selection independent of the ambient launch environment.
2. **Resolve defaults separately from asking questions.** Use the protected prior preferences and existing platform defaults for omitted settings. For basic setup, explicitly choose the profile network mode, take its applicable saved authentication method or first declared method, set YOLO from profile support and use the fixed budget and CA defaults. Keep the existing advanced questionnaire and its saved values. On Windows and macOS, resolve Linux paths inside the target machine and label advanced path prompts and the CA file prompt with that context. The Mac command and copy paths continue to come from the Mac entry.
3. **Verify the basic endpoint without provisioning it.** Check the applicable explicit, saved and default Unix endpoints with existing same-host rootless verification. Reject unsupported endpoint syntax through the existing validation. If no eligible candidate works, print platform-specific instructions for starting or selecting the service. Advanced setup retains the current interactive endpoint selection and persistent service confirmation, including the explicit unrestricted choice when no restricted launch service can be used.
4. **Record acceptance under the protected installation root.** Keep independent provider and mirror acknowledgements in a small setup-only record outside release directories. Validate it as owner-controlled data and update it atomically under the installation lock after an explicit yes. This preserves acceptance after a later build failure, cancellation or release rollback. Absence of the record in a legacy installation means the first acknowledgement is still due. Use existing protected-path checks and serialize updates so concurrent setup cannot lose an accepted mode. The managed launcher neither reads the record for admission nor treats it as an environment override.
5. **Use the shared apply path.** Basic setup sets refresh and apply for the displayed plan, including applicable image work, compilation and SELinux labeling. Render the plan from those effective decisions so existing valid artifacts are described as scheduled for refresh. Advanced setup retains the separate choices and existing defaults, including optional login and reuse of valid artifacts. Basic setup reuses available authentication or shows pending login instructions. The existing lock, candidate validation, exact maintenance scope, qualification, activation and failed-candidate cleanup govern both flows.

## Risks / Trade-offs

- Refresh increases build time and host network use, including when a previous release is ready. List the intended maintenance and use the current failed-candidate cleanup and rollback behavior.
- Existing installs can have saved offline or unrestricted networking. The basic command applies the requested profile default on rerun after its required first acknowledgement. Advanced setup continues to offer the saved network mode.
- A CA bundle readable on the Windows or Mac host may be unavailable inside its Linux machine. Identify the machine boundary at the prompt and report a missing or unreadable file before preparation.
- A transport may route the new flag as a session argument if only one layer recognizes it. Exercise checkout and installed entry points and verify argument and payload validation at both ends.

## Migration Plan

Ship from the reference repository and use the existing shared-file propagation process for downstream wrappers. Read existing managed preferences and preserve the active release during setup. Gather first-time mode acknowledgements through either command. The existing rollback restores the previous release and its launch preferences, while accepted notices remain attached to the installation.
