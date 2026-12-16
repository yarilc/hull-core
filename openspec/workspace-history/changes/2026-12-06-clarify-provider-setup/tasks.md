# Tasks

## 1. Reference setup

- [x] 1.1 Revise the core container-setup and windows-installation scenarios affected by first-use acknowledgement. Update docs/setup.md and the basic and advanced PTY transcripts. Verify their question order for provider, mirror and a reference shell without provider support.
- [x] 1.2 Update setup/setup.py to bypass acknowledgement storage for provider, retain mirror handling and show the effective provider in the shared plan. Verify tests/test_setup.py covers a fresh provider selection, a saved profile, and reruns with each historical record combination. Check that unrestricted fallback still requires its own consent.
- [x] 1.3 Update tests/test_setup_wrapper.py and any platform-specific setup fixtures that supply the removed answer. Verify the following input reaches its intended question and existing authentication, cancellation, mirror decline and final plan review cases still pass.

## 2. Help and documentation

- [x] 2.1 Update launcher/core.sh help, docs/launcher-contract.md and the network-egress requirements. Verify fixture help lists hosts from the default policy, explains remote inference and contains no provider risk prompt.
- [x] 2.2 Update tools/render_docs.py and tests/test_render_docs.py. Render the core README and preview all five wrappers. Verify mode descriptions and host lists agree with each profile and the reference shell advertises only its supported modes.
- [x] 2.3 Consolidate the explanation of authorized provider traffic and TLS scope in docs/network-contract.md. Check links to renamed sections and verify the current guides distinguish local inference requirements, offline execution and dependency mirrors.

## 3. Reference release and wrapper adoption

- [x] 3.1 Run the reference tag checklist selected for the changed launcher, setup and tests. Record results in the validation log and verify the new reference tag resolves to the reviewed inputs.
- [x] 3.2 Adopt the tag in hull-amber, hull-jade, hull-cobalt, hull-quartz and hull-slate using the reference propagation tooling. Verify each manifest against the reference and update each wrapper's local specification deltas for setup, egress and any launcher or install scenarios that require provider acknowledgement.
- [x] 3.3 In each wrapper reconcile agent/readme-notes.md, setup and network guides and wrapper-specific PTY tests with its actual profile. Render the guides, verify host lists and setup transcripts against the adopted release, and check current operator-facing text for obsolete acknowledgement instructions.
- [x] 3.4 Run each wrapper's selected adoption checks and strict validation of affected OpenSpec changes. Record the results per wrapper and verify that the family change's provider, mirror and upgrade scenarios are accounted for.
