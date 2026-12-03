# Tasks

## 1. Shared setup workflows

- [x] 1.1 Resolve basic defaults and keep the current questionnaire available as advanced setup. Extend setup unit and PTY tests to check the exact prompt sequence on first run and rerun, fixed resource and CA defaults, conditional CA path and validation, omitted defaults, supported YOLO, and advanced choices.
- [x] 1.2 Record provider and mirror acknowledgements in protected setup state under the installation lock. Test first use, decline, independent acceptance, reuse across commands, existing installs without a record, and persistence across a failed refresh.
- [x] 1.3 Reuse a verified service in basic setup and retain explicit service activation and unrestricted fallback in advanced setup. Test unusable endpoints, actionable guidance, absence of basic service mutation, and continued advanced consent.
- [x] 1.4 Route both plans through existing preparation and activation. Test forced basic refresh and setup-scoped authorization, advanced reuse and refusal, no basic login prompt, and preservation of the last working release on failure. Update the setup guide with the default matrix, first-run notices and host maintenance behavior.

## 2. Entry points

- [x] 2.1 Update Linux dispatch, managed entry handling and help. Run the wrapper tests for both standalone setup flags, terminal requirements, invalid combinations, help precedence and first-run guidance. Update the README examples.
- [x] 2.2 Pass the selected flag through the Windows shim and use basic setup after installation. Extend the shim tests for direct and installed entry points, Windows-local help, validation before WSL, and propagation to the selected distribution. Document which paths and CA files are read in the machine.
- [x] 2.3 Recognize both flags in macOS host and guest setup dispatch, keeping the validated flag and staged-input contract. Extend the macOS transport tests for both commands, refusal of conflicting flags and malformed setup payloads, and preservation of the Mac install on failure. Update the macOS setup guide with path context and both invocations.

## 3. Integration validation

- [x] 3.1 Run the applicable checks from `python3 -I tools/select-tests.py` and record its output, map hash and session results in `docs/validation.md`. Use the repository's parallel unit runner and run independent suites concurrently. When available, delegate independent test work to fast, economical models such as Luna, Haiku or Hydrogen. Coordinate suites sharing a Podman engine or machine and rerun any interference failure alone. Record unsupported environments with their specific blockers.

## Follow-up after closure

- Run reference release verification on native Linux and WSL, Windows launcher validation on supported PowerShell versions, and both setup commands on a real Apple Silicon Podman Machine. Record platform evidence separately from session simulations.
- Propagate the shared implementation from the reference release through the normal wrapper adoption process and run each wrapper's adoption checklist.
