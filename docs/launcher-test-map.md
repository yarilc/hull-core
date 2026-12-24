# Launcher test map

Every `tests/test_wrapper.py` case of the six repositories on `hull-ref-21`,
mapped to a phase of `docs/launcher-contract.md` and to its destination when
the wrapper adopts the shared core:

- **shared** - becomes a shared launcher test (first occurrence, reference order S, C, X, A, O, P);
- **shared (rewrite)** - becomes a shared test, rewritten for the decision named in the note;
- **shared (duplicate)** - same behavior as an earlier shared test; merged into it, not kept;
- **hook** - tests an agent hook or agent data; stays in the wrapper;
- **obsolete** - behavior removed by a contract decision (U2, U4, phase 6);
- **fake engine** - tests the fake engine or the test harness; moves with the shared fake.

The classification is by test name and behavior. Duplicates are detected only
between tests with the same name; family B tests with other names (for example
`test_attached_signals_both_modes` and `test_term_forwarding`) often cover the
same behavior and are merged when the change that implements the core moves them.
The shared case `test_agent_profile_defaults_to_provider_and_needs_setup` covers U1.

The "Shared case" column names the shared case in `tests/test_launcher.py` that covers each
"shared" and "shared (rewrite)" case. The shared cases are grouped in one class per phase of
`docs/launcher-contract.md`, named after it, so `-k` selects a phase: `LauncherArgument` (1-2),
`LauncherHostState` (3-4, SELinux labels included), `LauncherMountImage` (5), `LauncherEngine`
(the session container engine), `LauncherCreation` (6, with the lifetime class that runs alone)
and `LauncherShutdown` (7). A case that spans phases is in the phase of its first assertion. Cases from the agent wrappers marked "to verify at
adoption" are matched by name only: each adoption runs its old `tests/test_wrapper.py`
against the new core, and every lost behavior becomes a shared case through the reference.

| Repository | Test | Phase | Destination | Note | Shared case |
| --- | --- | --- | --- | --- | --- |
| S | `test_help_without_podman_or_side_effects` | 1-2 | shared |  | `test_help_without_podman_or_side_effects` |
| S | `test_missing_mode_defaults_to_offline_and_needs_an_installation` | 1-2 | shared |  | `test_missing_mode_defaults_to_offline_and_needs_an_installation` |
| S | `test_missing_mode_precedes_options_prerequisites_and_other_configuration` | 1-2 | shared |  | `test_missing_mode_precedes_options_prerequisites_and_other_configuration` |
| S | `test_setup_diagnostic_quotes_invoked_symlink_and_runs_from_other_workspace` | 6 | shared |  | `test_setup_diagnostic_quotes_invoked_symlink_and_runs_from_other_workspace` |
| S | `test_network_preflight_rejections_precede_image_operations` | 5 | shared |  | `test_network_preflight_rejections_precede_image_operations` |
| S | `test_maintenance_is_separate_from_runtime_mode` | 5 | shared |  | `test_maintenance_is_separate_from_runtime_mode` |
| S | `test_restricted_unprotected_installation_fails_before_image_operations` | 7 | shared |  | `test_restricted_unprotected_installation_fails_before_image_operations` |
| S | `test_argument_forwarding_and_defaults` | 6 | shared |  | `test_argument_forwarding_and_defaults` |
| S | `test_delegation_only_follows_the_exact_opt_in` | 3-4 | shared |  | `test_leftover_delegation_opt_in_is_refused` |
| S | `test_boolean_forms_and_invalid_values` | 1-2 | shared |  | `test_boolean_forms_and_invalid_values` |
| S | `test_shell_option_is_equivalent` | 1-2 | shared |  | `test_shell_option_is_equivalent` |
| S | `test_workspace_worktree_and_symlink` | 3-4 | shared |  | `test_workspace_worktree_and_symlink` |
| S | `test_read_only_identity_and_no_extra_host_mounts` | 5 | shared |  | `test_read_only_identity_and_no_extra_host_mounts` |
| S | `test_toolchain_command_dispatch` | 5 | shared |  | `test_toolchain_command_dispatch` |
| S | `test_toolchain_library_created_private_and_mounted_read_only` | 6 | shared |  | `test_toolchain_library_created_private_and_mounted_read_only` |
| S | `test_unsafe_toolchain_library_stops_before_engine_operations` | 5 | shared |  | `test_unsafe_toolchain_library_stops_before_engine_operations` |
| S | `test_toolchain_mount_can_be_disabled` | 5 | shared |  | `test_toolchain_mount_can_be_disabled` |
| S | `test_default_toolchain_environment_is_appended` | 5 | shared |  | `test_default_toolchain_environment_is_appended` |
| S | `test_toolchain_variables_and_protected_session_variables` | 5 | shared |  | `test_toolchain_variables_and_protected_session_variables` |
| S | `test_restricted_sessions_declare_the_toolchain_mount` | 5 | shared |  | `test_restricted_sessions_declare_the_toolchain_mount` |
| S | `test_hardening_and_budgets_in_every_mode` | 5 | shared |  | `test_hardening_and_budgets_in_every_mode` |
| S | `test_budget_overrides_and_rejections_precede_engine` | 3-4 | shared |  | `test_budget_overrides_and_rejections_precede_engine` |
| S | `test_budget_rules_match_shared_python_module` | 1-2 | shared |  | `test_budget_rules_match_shared_python_module` |
| S | `test_budgets_follow_delegated_controllers` | 3-4 | shared |  | `test_budgets_follow_delegated_controllers` |
| S | `test_engine_default_secrets_are_masked_in_every_mode` | 5 | shared |  | `test_engine_default_secrets_are_masked_in_every_mode` |
| S | `test_agent_dev_layout_attaches_terminals_in_every_mode` | 6 | shared |  | `test_agent_dev_layout_attaches_terminals_in_every_mode` |
| S | `test_ignored_budgets_stop_before_start_and_remove_owned_container` | 6 | shared |  | `test_ignored_budgets_stop_before_start_and_remove_owned_container` |
| S | `test_lifetime_notice_preserves_status` | 6 | shared |  | `test_lifetime_notice_preserves_status` |
| S | `test_sensitive_workspaces_refused_before_engine` | 3-4 | shared |  | `test_sensitive_workspaces_refused_before_engine` |
| S | `test_wsl_drive_roots_refused_but_subdirectories_accepted` | 3-4 | shared |  | `test_wsl_drive_roots_refused_but_subdirectories_accepted` |
| S | `test_insecure_existing_state_rejected` | 3-4 | shared |  | `test_insecure_existing_state_rejected` |
| S | `test_tty_allocated_for_terminal` | 6 | shared |  | `test_tty_allocated_for_terminal` |
| S | `test_socket_only_required_when_enabled` | 3-4 | shared |  | removed: the variable is read nowhere since host Podman delegation was removed |
| S | `test_socket_engine_must_be_rootless` | 3-4 | shared |  | removed with host Podman delegation |
| S | `test_rootful_and_remote_rejected_local_unix_accepted` | 3-4 | shared |  | `test_rootful_and_remote_rejected_local_unix_accepted` |
| S | `test_build_location_refresh_and_missing_image` | 5 | shared (rewrite) | decision U3, U8 | `test_build_location_refresh_and_missing_image` |
| S | `test_runtime_build_receives_host_ca_only_when_trusted` | 5 | shared |  | `test_runtime_build_receives_host_ca_only_when_trusted` |
| S | `test_build_and_image_inspection_errors` | 5 | shared |  | `test_build_and_image_inspection_errors` |
| S | `test_exit_status_and_owned_cleanup` | 7 | shared |  | `test_exit_status_and_owned_cleanup` |
| S | `test_successful_restart_check_is_informational_and_real_errors_remain` | 6 | shared |  | `test_successful_restart_check_is_informational_and_real_errors_remain` |
| S | `test_cleanup_failure_or_stall_preserves_application_status` | 7 | shared |  | `test_cleanup_failure_or_stall_preserves_application_status` |
| S | `test_ignored_signals_force_owned_removal` | 7 | shared |  | `test_ignored_signals_force_owned_removal` |
| S | `test_stalled_controls_and_repeated_signal_are_bounded` | 7 | shared |  | `test_stalled_controls_and_repeated_signal_are_bounded` |
| S | `test_interrupted_creation_recovers_only_owned_identity` | 7 | shared |  | `test_interrupted_creation_recovers_only_owned_identity` |
| S | `test_interrupted_creation_rejects_foreign_recovery_result` | 7 | shared |  | `test_interrupted_creation_rejects_foreign_recovery_result` |
| S | `test_interrupted_creation_recovery_calls_are_bounded` | 7 | shared |  | `test_interrupted_creation_recovery_calls_are_bounded` |
| S | `test_collision_reconciliation_can_be_interrupted` | 7 | shared |  | `test_collision_reconciliation_can_be_interrupted` |
| S | `test_failed_create_after_id_publication_is_cleaned` | 6 | shared |  | `test_failed_create_after_id_publication_is_cleaned` |
| S | `test_failed_signal_delivery_still_removes_owned_container` | 7 | shared |  | `test_failed_signal_delivery_still_removes_owned_container` |
| S | `test_timeout_prerequisite_and_independent_help` | 3-4 | shared |  | `test_timeout_prerequisite_and_independent_help` |
| S | `test_healthy_build_and_session_outlive_shutdown_budget` | 7 | shared |  | `test_healthy_build_and_session_outlive_shutdown_budget` |
| S | `test_existing_names_and_collision_retry` | 6 | shared |  | `test_existing_names_and_collision_retry` |
| S | `test_create_failure_preserved_without_cleanup_of_other_containers` | 7 | shared |  | `test_create_failure_preserved_without_cleanup_of_other_containers` |
| S | `test_term_forwarding` | 7 | shared |  | `test_term_forwarding` |
| S | `test_launch_verification_fails_before_image_operations` | 5 | shared |  | `test_launch_verification_fails_before_image_operations` |
| S | `test_verification_preserves_exact_record_boundaries_and_status` | 6 | shared (rewrite) | decision U16, U17 | `test_verification_preserves_exact_record_boundaries_and_status` |
| S | `test_delegated_response_rejects_carriage_returns_before_image_operations` | 5 | shared |  | removed with host Podman delegation |
| S | `test_response_validation_composes_with_launch_modes` | 3-4 | shared |  | `test_response_validation_composes_with_launch_modes` |
| S | `test_delegated_cr_response_preserves_query_failure_and_disabled_access` | 3-4 | shared |  | removed with host Podman delegation |
| S | `test_pathless_or_relative_unix_launch_endpoint_rejected_before_query` | 3-4 | shared |  | `test_pathless_or_relative_unix_launch_endpoint_rejected_before_query` |
| S | `test_help_with_pathless_launch_endpoint` | 3-4 | shared |  | `test_help_with_pathless_launch_endpoint` |
| S | `test_shared_state_default_and_override` | 3-4 | shared |  | `test_shared_state_default_and_override` |
| S | `test_state_conflict_fails_without_engine` | 3-4 | shared |  | `test_state_conflict_fails_without_engine` |
| S | `test_state_overlapping_the_workspace_fails_without_engine` | 3-4 | shared |  | `test_state_overlapping_the_workspace_fails_without_engine` |
| S | `test_private_creation_does_not_change_host_command_umask` | 6 | shared |  | `test_private_creation_does_not_change_host_command_umask` |
| S | `test_shell_state_and_history_location` | 3-4 | shared |  | `test_shell_state_and_history_location` |
| S | `test_state_alias_and_configuration_escape` | 3-4 | shared |  | `test_state_alias_and_configuration_escape` |
| S | `test_private_existing_configuration_and_wrong_owner` | 3-4 | shared |  | `test_private_existing_configuration_and_wrong_owner` |
| S | `test_inaccessible_state_and_ignored_permissions` | 3-4 | shared |  | `test_inaccessible_state_and_ignored_permissions` |
| S | `test_socket_disabled_values_skip_delegation_checks` | 3-4 | shared |  | `test_leftover_delegation_opt_in_is_refused` |
| S | `test_socket_precedence_and_remapping` | 3-4 | shared |  | removed with host Podman delegation |
| S | `test_podman5_unix_url_host_socket_is_bound_as_path` | 3-4 | shared |  | removed with host Podman delegation |
| S | `test_socket_fallback_and_invalid_sources` | 3-4 | shared (rewrite) | decision U16 | removed with host Podman delegation |
| S | `test_invalid_delegation_results_gate_explicit_build` | 5 | shared (rewrite) | decision U16 | removed with host Podman delegation |
| S | `test_composition_and_independence_in_both_state_modes` | 3-4 | shared (rewrite) | decision U7 | `test_composition_and_independence_in_both_state_modes` |
| S | `test_disabled_delegation_preserves_host_launch_endpoint` | 3-4 | shared (rewrite) | decision U16, U17 | `test_host_launch_endpoint_is_not_forwarded` |
| S | `test_ca_mount_and_security_policy` | 5 | shared (rewrite) | decision U7 | `test_ca_mount_and_security_policy` |
| S | `test_symlink_invocation_and_native_permissions` | 3-4 | shared |  | `test_symlink_invocation_and_native_permissions` |
| S | `test_collision_exhaustion_and_diagnostic_cleanup` | 7 | shared |  | `test_collision_exhaustion_and_diagnostic_cleanup` |
| S | `test_int_and_hup_forwarding` | 7 | shared |  | `test_int_and_hup_forwarding` |
| C | `test_shipped_inventories_are_exact` | 1-2 | hook |  | - |
| C | `test_removed_account_hosts_require_a_separate_profile` | 1-2 | hook |  | - |
| C | `test_help_without_podman_or_side_effects` | 1-2 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_missing_network_mode_requires_setup_without_side_effects` | 1-2 | shared (rewrite) | decision U1 | `test_help_without_podman_or_side_effects` (to verify at adoption) |
| C | `test_missing_mode_precedes_options_prerequisites_and_other_configuration` | 1-2 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_setup_diagnostic_quotes_invoked_symlink_and_runs_from_other_workspace` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_network_preflight_rejections_precede_image_operations` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_maintenance_is_separate_from_runtime_mode` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_restricted_unprotected_installation_fails_before_image_operations` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_argument_forwarding_and_defaults` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_four_independent_permission_combinations` | 1-2 | hook |  | - |
| C | `test_boolean_forms_and_invalid_values` | 1-2 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_shell_does_not_receive_yolo_or_cli_arguments` | 1-2 | shared (rewrite) | decision U14 | `test_shell_mode_skips_the_agent_arguments_and_bypass` (to verify at adoption) |
| C | `test_workspace_worktree_and_symlink` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_read_only_identity_and_no_extra_host_mounts` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_toolchain_command_dispatch` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_toolchain_library_created_private_and_mounted_read_only` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_unsafe_toolchain_library_stops_before_engine_operations` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_toolchain_mount_can_be_disabled` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_default_toolchain_environment_is_appended` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_toolchain_cannot_set_claude_variables` | 5 | shared |  | `test_toolchain_variables_and_protected_session_variables` (to verify at adoption) |
| C | `test_restricted_sessions_declare_the_toolchain_mount` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_hardening_and_budgets_in_every_mode` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_budget_overrides_and_rejections_precede_engine` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_budget_rules_match_shared_python_module` | 1-2 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_budgets_follow_delegated_controllers` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_engine_default_secrets_are_masked_in_every_mode` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_agent_dev_layout_attaches_terminals_in_every_mode` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_ignored_budgets_stop_before_start_and_remove_owned_container` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_lifetime_notice_preserves_status` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_sensitive_workspaces_refused_before_engine` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_wsl_drive_roots_refused_but_subdirectories_accepted` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_proxy_hardening_failure_never_starts_agent` | 5 | shared |  | to verify at adoption |
| C | `test_proxy_probe_timeout_and_interruption_clean_only_proxy` | 7 | shared |  | to verify at adoption |
| C | `test_insecure_existing_state_rejected` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_tty_allocated_for_terminal` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_socket_only_required_when_enabled` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_socket_engine_must_be_rootless` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_rootful_and_remote_rejected_local_unix_accepted` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_build_location_refresh_and_missing_image` | 5 | shared (rewrite) | decision U3, U8 | `test_build_location_refresh_and_missing_image` |
| C | `test_runtime_build_receives_host_ca_only_when_trusted` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_build_and_image_inspection_errors` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_exit_status_and_owned_cleanup` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_successful_restart_check_is_informational_and_real_errors_remain` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_cleanup_failure_or_stall_preserves_application_status` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_ignored_signals_force_owned_removal` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_stalled_controls_and_repeated_signal_are_bounded` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_interrupted_creation_recovers_only_owned_identity` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_interrupted_creation_rejects_foreign_recovery_result` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_interrupted_creation_recovery_calls_are_bounded` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_collision_reconciliation_can_be_interrupted` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_failed_create_after_id_publication_is_cleaned` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_failed_signal_delivery_still_removes_owned_container` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_timeout_prerequisite_and_independent_help` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_healthy_build_and_session_outlive_shutdown_budget` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_existing_names_and_collision_retry` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_create_failure_preserved_without_cleanup_of_other_containers` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_term_forwarding` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_launch_verification_fails_before_image_operations` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_verification_preserves_exact_record_boundaries_and_status` | 6 | shared (rewrite) | decision U16, U17 | `test_verification_preserves_exact_record_boundaries_and_status` |
| C | `test_delegated_response_rejects_carriage_returns_before_image_operations` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_response_validation_composes_with_launch_modes` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_delegated_cr_response_preserves_query_failure_and_disabled_access` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_pathless_or_relative_unix_launch_endpoint_rejected_before_query` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_help_with_pathless_launch_endpoint` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_shared_state_default_and_override` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_state_conflict_fails_without_engine` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_state_overlapping_the_workspace_fails_without_engine` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_private_creation_does_not_change_host_command_umask` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_state_alias_and_configuration_escape` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_private_existing_claude_and_wrong_owner` | 3-4 | shared |  | `test_private_existing_configuration_and_wrong_owner` (to verify at adoption) |
| C | `test_inaccessible_state_and_ignored_permissions` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_socket_disabled_values_skip_delegation_checks` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_socket_precedence_and_remapping` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_podman5_unix_url_host_socket_is_bound_as_path` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_socket_fallback_and_invalid_sources` | 3-4 | shared (rewrite) | decision U16 | removed with host Podman delegation |
| C | `test_invalid_delegation_results_gate_explicit_build` | 5 | shared (rewrite) | decision U16 | removed with host Podman delegation |
| C | `test_composition_and_independence_in_both_state_modes` | 3-4 | shared (rewrite) | decision U7 | `test_composition_and_independence_in_both_state_modes` |
| C | `test_disabled_delegation_preserves_host_launch_endpoint` | 3-4 | shared (rewrite) | decision U16, U17 | `test_host_launch_endpoint_is_not_forwarded` |
| C | `test_ca_mount_and_security_policy` | 5 | shared (rewrite) | decision U7 | `test_ca_mount_and_security_policy` |
| C | `test_symlink_invocation_and_native_permissions` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_collision_exhaustion_and_diagnostic_cleanup` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| C | `test_int_and_hup_forwarding` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| X | `test_help_without_engine_or_state` | 3-4 | shared |  | `test_state_paths_are_checked_before_the_engine` (to verify at adoption) |
| X | `test_help_without_podman_installed` | 7 | shared |  | `test_help_without_podman_or_side_effects` (to verify at adoption) |
| X | `test_valid_launch_engine_without_delegation` | 3-4 | shared |  | `test_host_launch_endpoint_is_not_forwarded` (to verify at adoption) |
| X | `test_explicit_build_and_image_override` | 5 | shared (rewrite) | decision U3 | `test_image_freshness_and_build_arguments` (to verify at adoption) |
| X | `test_builds_receive_the_host_ca_only_when_trusted` | 5 | shared |  | `test_runtime_build_receives_host_ca_only_when_trusted` (to verify at adoption) |
| X | `test_engine_failure_matrix_before_image_operations` | 5 | shared |  | `test_launch_verification_fails_before_image_operations` (to verify at adoption) |
| X | `test_unsupported_contexts` | 3-4 | shared |  | to verify at adoption |
| X | `test_explicit_unix_launch_connection` | 3-4 | shared |  | `test_pathless_or_relative_unix_launch_endpoint_rejected_before_query` (to verify at adoption) |
| X | `test_slash_only_endpoints_rejected_before_podman` | 3-4 | shared |  | to verify at adoption |
| X | `test_verification_normal_terminators_and_socket_spaces` | 3-4 | shared |  | to verify at adoption |
| X | `test_extra_launch_records_are_not_trimmed` | 3-4 | shared |  | `test_engine_records_reject_carriage_returns_and_extra_records` (to verify at adoption) |
| X | `test_extra_delegation_records_are_not_trimmed` | 3-4 | shared |  | `test_engine_records_reject_carriage_returns_and_extra_records` (to verify at adoption) |
| X | `test_failed_queries_with_valid_looking_raw_output` | 1-2 | shared |  | to verify at adoption |
| X | `test_yolo_case_insensitive_and_delegation_independent` | 3-4 | hook |  | - |
| X | `test_all_names_decimal_bounds_and_listing_error` | 6 | shared |  | to verify at adoption |
| X | `test_root_prefix_and_numeric_upper_bound` | 6 | shared |  | to verify at adoption |
| X | `test_collision_retries_and_exhaustion` | 6 | shared |  | `test_collision_exhaustion_and_diagnostic_cleanup` (to verify at adoption) |
| X | `test_creation_and_collision_query_failures` | 6 | shared |  | to verify at adoption |
| X | `test_owned_name_is_not_a_collision` | 6 | shared |  | `test_owned_name_behind_a_failed_create_is_not_a_collision` (to verify at adoption) |
| X | `test_interrupted_creation_is_recovered_by_label` | 7 | shared |  | `test_interrupted_creation_recovery_calls_are_bounded` (to verify at adoption) |
| X | `test_application_status_and_cleanup_failure` | 7 | shared |  | `test_cleanup_failure_or_stall_preserves_application_status` (to verify at adoption) |
| X | `test_signals_during_creation` | 7 | shared (rewrite) | decision U9 | `test_creation_records_are_validated` (to verify at adoption) |
| X | `test_permanently_stalled_creation_signal_matrix` | 7 | shared (rewrite) | decision U9 | `test_signal_matrix_is_bounded_in_creation_and_attachment` (to verify at adoption) |
| X | `test_interrupted_creation_invalid_identity_and_control_failures` | 7 | shared |  | `test_interrupted_creation_recovers_only_owned_identity` (to verify at adoption) |
| X | `test_stopped_creation_client_is_cancelled` | 6 | shared |  | to verify at adoption |
| X | `test_unreapable_client_reports_without_waiting` | 7 | shared |  | to verify at adoption |
| X | `test_attached_signals_both_modes` | 7 | shared |  | `test_composition_and_independence_in_both_state_modes` (to verify at adoption) |
| X | `test_stubborn_application_and_stalled_cleanup_are_bounded` | 7 | shared (rewrite) | decision U9 | `test_stalled_read_only_query_is_bounded` (to verify at adoption) |
| X | `test_terminal_matrix` | 6 | shared |  | `test_tty_allocated_for_terminal` (to verify at adoption) |
| X | `test_pipe_and_file_input_reach_eof` | 6 | shared |  | to verify at adoption |
| X | `test_image_and_build_status_matrix` | 6 | shared |  | `test_image_freshness_and_build_arguments` (to verify at adoption) |
| X | `test_tmpfs_capacities_and_options` | 5 | shared (rewrite) | decision U7 | to verify at adoption |
| X | `test_state_overlapping_the_workspace_fails_without_engine` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| X | `test_private_state_creation_and_mask` | 6 | shared |  | `test_private_creation_does_not_change_host_command_umask` (to verify at adoption) |
| X | `test_existing_state_relative_symlink_and_spaces` | 3-4 | shared |  | `test_insecure_existing_state_rejected` (to verify at adoption) |
| X | `test_invalid_state_before_image_operations` | 5 | shared |  | `test_launch_verification_fails_before_image_operations` (to verify at adoption) |
| X | `test_inaccessible_state` | 3-4 | shared |  | `test_inaccessible_state_and_ignored_permissions` (extended in `fix-inaccessible-state-diagnostic`: every state directory, prefix and hint) |
| X | `test_wrong_owner_controlled_fixture` | 3-4 | shared |  | `test_private_existing_configuration_and_wrong_owner` (to verify at adoption) |
| X | `test_non_enforcing_modes_controlled_fixture` | 1-2 | shared |  | to verify at adoption |
| X | `test_default_state_and_help_with_invalid_state` | 3-4 | shared |  | `test_shared_state_default_and_override` (to verify at adoption) |
| X | `test_socket_override_and_remapped_source` | 3-4 | shared |  | to verify at adoption |
| X | `test_podman5_socket_url_is_reduced_to_its_path` | 3-4 | shared |  | removed with host Podman delegation |
| X | `test_socket_fallbacks_and_symlink` | 3-4 | shared |  | `test_workspace_worktree_and_symlink` (to verify at adoption) |
| X | `test_invalid_socket_paths` | 3-4 | shared |  | removed with host Podman delegation |
| X | `test_inaccessible_socket` | 3-4 | shared |  | removed with host Podman delegation |
| X | `test_service_failures_before_image_operations` | 5 | shared |  | `test_launch_verification_fails_before_image_operations` (to verify at adoption) |
| X | `test_permissions_independent_and_exact_opt_in` | 3-4 | hook |  | - |
| X | `test_workspace_parent_symlink_and_mount_boundary` | 5 | shared |  | `test_workspace_worktree_and_symlink` (to verify at adoption) |
| X | `test_device_and_secret_mounts_in_every_unrestricted_mode` | 5 | shared |  | to verify at adoption |
| X | `test_hardening_and_default_budgets_in_every_mode` | 5 | shared |  | `test_hardening_and_budgets_in_every_mode` (to verify at adoption) |
| X | `test_budget_overrides` | 1-2 | shared |  | `test_budget_overrides_and_rejections_precede_engine` (to verify at adoption) |
| X | `test_invalid_budgets_and_lifetime_rejected_before_engine` | 6 | shared |  | to verify at adoption |
| X | `test_budget_mismatch_and_inspection_failure_stop_before_start` | 6 | shared |  | to verify at adoption |
| X | `test_budgets_follow_delegated_controllers` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| X | `test_unverifiable_controller_list_stops_before_state` | 3-4 | shared |  | to verify at adoption |
| X | `test_unenforced_budget_present_or_enforced_budget_missing_stops` | 1-2 | shared |  | to verify at adoption |
| X | `test_short_failure_across_a_second_boundary_has_no_lifetime_notice` | 6 | shared |  | to verify at adoption |
| X | `test_lifetime_argument_and_notice` | 6 | shared |  | `test_lifetime_notice_preserves_status` (to verify at adoption) |
| X | `test_sensitive_workspaces_refused_before_engine` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| X | `test_wsl_drive_roots` | 3-4 | shared |  | `test_wsl_drive_roots_refused_but_subdirectories_accepted` (to verify at adoption) |
| X | `test_unsafe_workspace_override_is_exact` | 3-4 | shared |  | to verify at adoption |
| X | `test_help_documents_hardening` | 5 | shared |  | `test_hardening_and_budgets_in_every_mode` (to verify at adoption) |
| X | `test_toolchain_command_dispatch` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| X | `test_toolchain_library_created_private_and_mounted_read_only` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| X | `test_unsafe_toolchain_library_stops_before_engine_operations` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| X | `test_toolchain_mount_can_be_disabled` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| X | `test_default_toolchain_environment_is_appended` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| X | `test_toolchain_cannot_set_codex_variables` | 5 | shared (duplicate) | duplicate of C | as the duplicated case |
| X | `test_restricted_sessions_declare_the_toolchain_mount` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| X | `test_missing_mode_stops_before_engine_state_and_other_checks` | 3-4 | shared (rewrite) | decision U1 | `test_missing_mode_precedes_options_prerequisites_and_other_configuration` (to verify at adoption) |
| X | `test_mode_and_delegation_rejections_precede_engine` | 3-4 | shared |  | `test_budget_overrides_and_rejections_precede_engine` (to verify at adoption) |
| X | `test_help_documents_modes_migration_and_provider_limits` | 5 | shared |  | `test_help_composes_profile_provider_and_agent_parts` (to verify at adoption) |
| X | `test_maintenance_gates_every_build` | 5 | shared |  | to verify at adoption |
| X | `test_proxy_image_acquisition_requires_maintenance_and_digest` | 5 | shared |  | to verify at adoption |
| X | `test_isolated_home_mounts_and_privacy` | 5 | shared |  | to verify at adoption |
| X | `test_host_ca_trust_modes` | 5 | shared |  | `test_runtime_build_receives_host_ca_only_when_trusted` (to verify at adoption) |
| X | `test_offline_order_arguments_and_status` | 6 | shared |  | to verify at adoption |
| X | `test_provider_order_protected_overrides_and_api_key` | 5 | shared (rewrite) | decision U10 (protected overrides stay a hook test) | to verify at adoption |
| X | `test_api_key_follows_the_policy_authentication_method` | 1-2 | shared (rewrite) | decision U10 | to verify at adoption |
| X | `test_failed_qualification_stops_before_session_resources` | 1-2 | shared |  | `test_provider_session_starts_and_stops_the_proxy_with_the_selected_credential` (to verify at adoption) |
| X | `test_interrupted_restricted_helpers_are_bounded_and_clean_owned_proxy` | 7 | shared |  | `test_interrupted_creation_recovery_calls_are_bounded` (to verify at adoption) |
| X | `test_setup_entry_point_is_dedicated_and_help_takes_precedence` | 1-2 | shared |  | to verify at adoption |
| X | `test_client_stderr_passes_through_the_diagnostics_filter` | 6 | shared |  | to verify at adoption |
| X | `test_unrestricted_codex_keeps_its_own_sandbox` | 1-2 | hook |  | - |
| X | `test_qualification_entry_points` | 1-2 | shared |  | to verify at adoption |
| A | `test_help_without_podman_or_side_effects` | 1-2 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_argument_forwarding_and_defaults` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_four_independent_permission_combinations` | 1-2 | hook |  | - |
| A | `test_boolean_forms_and_invalid_values` | 1-2 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_shell_does_not_receive_yolo_or_cli_arguments` | 1-2 | shared (rewrite) | decision U14 | `test_shell_mode_skips_the_agent_arguments_and_bypass` (to verify at adoption) |
| A | `test_workspace_worktree_and_symlink` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_read_only_identity_and_no_extra_host_mounts` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_insecure_existing_state_rejected` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_state_preflight_failures_before_images` | 5 | shared |  | to verify at adoption |
| A | `test_private_state_symlink_and_scoped_umask` | 3-4 | shared |  | `test_private_creation_does_not_change_host_command_umask` (to verify at adoption) |
| A | `test_delegation_does_not_retarget_launch_connection` | 3-4 | shared |  | `test_host_launch_endpoint_is_not_forwarded` (to verify at adoption) |
| A | `test_explicit_temporary_mount_arguments` | 5 | shared |  | to verify at adoption |
| A | `test_device_and_secret_mounts_in_every_unrestricted_mode` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_tty_allocated_for_terminal` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_socket_only_required_when_enabled` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_socket_engine_must_be_rootless` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_rootful_and_remote_rejected_local_unix_accepted` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_exact_delegation_cli_and_shell` | 3-4 | shared |  | `test_leftover_delegation_opt_in_is_refused` (to verify at adoption) |
| A | `test_complete_socket_response_required` | 3-4 | shared | slash-only host path: lost behavior, fixed in `verify-delegated-socket-path` | removed with host Podman delegation; the variable is read nowhere |
| A | `test_inaccessible_socket_rejected` | 3-4 | shared |  | removed with host Podman delegation |
| A | `test_podman5_socket_url_is_reduced_to_its_path` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_socket_selection_canonicalization_and_host_remapping` | 3-4 | shared |  | removed with host Podman delegation |
| A | `test_relative_existing_and_missing_socket_rejected_before_delegation_query` | 3-4 | shared |  | `test_pathless_or_relative_unix_launch_endpoint_rejected_before_query` (to verify at adoption) |
| A | `test_complete_launch_response_required` | 3-4 | shared |  | `test_response_validation_composes_with_launch_modes` (to verify at adoption) |
| A | `test_launch_endpoint_rejected_before_query` | 3-4 | shared |  | `test_pathless_or_relative_unix_launch_endpoint_rejected_before_query` (to verify at adoption) |
| A | `test_build_location_refresh_and_missing_image` | 5 | shared (rewrite) | decision U3, U8 | `test_build_location_refresh_and_missing_image` |
| A | `test_every_build_requires_exact_maintenance` | 5 | shared |  | to verify at adoption |
| A | `test_build_and_image_inspection_errors` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_exit_status_and_owned_cleanup` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_existing_names_and_collision_retry` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_create_failure_preserved_without_cleanup_of_other_containers` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_diagnostic_cleanup_all_exit_paths` | 7 | shared |  | `test_exit_status_and_owned_cleanup` (to verify at adoption) |
| A | `test_diagnostic_cleanup_on_startup_signals` | 7 | shared |  | `test_collision_exhaustion_and_diagnostic_cleanup` (to verify at adoption) |
| A | `test_private_cid_ownership_and_collision_errors` | 6 | shared |  | to verify at adoption |
| A | `test_owned_name_is_not_a_collision` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_interrupted_creation_is_recovered_by_label` | 7 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_creation_signal_ownership_races` | 7 | shared |  | `test_signal_matrix_is_bounded_in_creation_and_attachment` (to verify at adoption) |
| A | `test_stalled_creation_cancellation_is_bounded` | 7 | shared |  | `test_stalled_read_only_query_is_bounded` (to verify at adoption) |
| A | `test_attached_signal_matrix` | 7 | shared |  | `test_signal_matrix_is_bounded_in_creation_and_attachment` (to verify at adoption) |
| A | `test_stubborn_sessions_and_control_failures_are_bounded` | 7 | shared (rewrite) | decision U9 | to verify at adoption |
| A | `test_application_status_survives_cleanup_failure` | 7 | shared |  | `test_cleanup_failure_or_stall_preserves_application_status` (to verify at adoption) |
| A | `test_timeout_prerequisite_without_help_side_effects` | 3-4 | shared |  | `test_timeout_prerequisite_and_independent_help` (to verify at adoption) |
| A | `test_key_forwarded_by_name_without_value_in_argv` | 5 | shared |  | to verify at adoption |
| A | `test_term_forwarding` | 7 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_hardening_and_default_budgets_in_every_mode` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_budget_overrides` | 1-2 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_invalid_budgets_and_lifetime_rejected_before_engine` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_builds_receive_the_host_ca_only_when_trusted` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_budgets_follow_delegated_controllers` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_unverifiable_controller_list_stops_before_state` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_unenforced_budget_present_or_enforced_budget_missing_stops` | 1-2 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_budget_mismatch_and_inspection_failure_stop_before_start` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_short_failure_across_a_second_boundary_has_no_lifetime_notice` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_lifetime_argument_and_notice` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_sensitive_workspaces_refused_before_engine` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_wsl_drive_roots` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_unsafe_workspace_override_is_exact` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_help_documents_hardening` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_missing_mode_stops_before_engine` | 3-4 | shared (rewrite) | decision U1 | `test_engine_default_secrets_are_masked_in_every_mode` (to verify at adoption) |
| A | `test_setup_entry_point_is_dedicated_and_help_takes_precedence` | 1-2 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_client_stderr_passes_through_the_diagnostics_filter` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_mode_state_and_delegation_rejections_precede_engine` | 3-4 | shared |  | `test_budget_overrides_and_rejections_precede_engine` (to verify at adoption) |
| A | `test_help_documents_modes_migration_and_provider_limits` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_proxy_image_acquisition_requires_maintenance_and_digest` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_state_choices_and_configuration_directory` | 3-4 | shared (rewrite) | decision U4 | `test_state_alias_and_configuration_escape` (to verify at adoption) |
| A | `test_host_ca_trust` | 5 | shared |  | `test_runtime_build_receives_host_ca_only_when_trusted` (to verify at adoption) |
| A | `test_offline_order_arguments_and_forwarding` | 7 | shared |  | `test_unrestricted_environment_order_forwarding_and_hooks` (to verify at adoption) |
| A | `test_provider_order_and_profile_credentials` | 5 | shared (rewrite) | decision U10 (agent settings stay a hook test) | `test_help_composes_profile_provider_and_agent_parts` (to verify at adoption) |
| A | `test_unrestricted_keeps_forwarding_without_bus` | 5 | shared (rewrite) | decision U10, U11 | `test_unrestricted_environment_order_forwarding_and_hooks` (to verify at adoption) |
| A | `test_failed_qualification_and_interrupted_helpers_clean_up` | 7 | shared |  | to verify at adoption |
| A | `test_qualification_entry_points` | 1-2 | shared (duplicate) | duplicate of X | as the duplicated case |
| A | `test_restricted_credentials_match_the_agent_profile` | 5 | shared |  | `test_help_composes_profile_provider_and_agent_parts` (to verify at adoption) |
| A | `test_toolchain_command_dispatch` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_toolchain_cannot_set_agent_variables` | 5 | shared (duplicate) | duplicate of C | as the duplicated case |
| A | `test_toolchain_library_created_private_and_mounted_read_only` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_unsafe_toolchain_library_stops_before_engine_operations` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_toolchain_mount_can_be_disabled` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_default_toolchain_environment_is_appended` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| A | `test_antigravity_settings_win_over_toolchain_variables` | 5 | hook |  | - |
| A | `test_restricted_sessions_declare_the_toolchain_mount` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| O | `test_baseline_fixture` | 1-2 | fake engine |  | - |
| O | `test_help_and_arguments` | 1-2 | shared |  | `test_timeout_prerequisite_and_independent_help` (to verify at adoption) |
| O | `test_modes` | 1-2 | shared |  | `test_response_validation_composes_with_launch_modes` (to verify at adoption) |
| O | `test_launch_validation` | 3-4 | shared |  | `test_response_validation_composes_with_launch_modes` (to verify at adoption) |
| O | `test_exact_delegation_and_remapping` | 3-4 | shared |  | `test_leftover_delegation_opt_in_is_refused` (to verify at adoption) |
| O | `test_podman5_socket_url_is_reduced_to_its_path` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_socket_validation_and_precedence` | 3-4 | shared |  | removed with host Podman delegation |
| O | `test_private_xdg_and_umask` | 5 | hook |  | - |
| O | `test_state_files_broken_links_and_resolution` | 3-4 | shared |  | to verify at adoption |
| O | `test_host_xdg_variables_do_not_relocate_state` | 5 | hook |  | - |
| O | `test_config_override_conflicts_with_isolated_state` | 3-4 | shared |  | `test_shared_state_default_and_override` (to verify at adoption) |
| O | `test_mount_paths_and_boundaries` | 5 | shared |  | to verify at adoption |
| O | `test_device_and_secret_mounts_in_every_unrestricted_mode` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_tmpfs_and_named_environment` | 5 | hook |  | - |
| O | `test_claude_state_is_never_mounted` | 5 | hook |  | - |
| O | `test_integrations_require_exact_opt_in` | 5 | hook |  | - |
| O | `test_missing_opted_in_integration_fails_early` | 5 | hook |  | - |
| O | `test_provider_profiles` | 5 | hook |  | - |
| O | `test_unsupported_provider_fails_early` | 5 | hook |  | - |
| O | `test_unselected_provider_forwards_nothing_and_notifies` | 5 | hook |  | - |
| O | `test_extra_environment_names` | 6 | shared (rewrite) | decision U5, U13 | `test_agent_environment_cannot_set_core_names` (to verify at adoption) |
| O | `test_home_layout` | 5 | shared |  | to verify at adoption |
| O | `test_deprecated_shim` | 1-2 | obsolete |  | - |
| O | `test_labels_use_common_namespace` | 6 | obsolete |  | - |
| O | `test_image_and_ignored_version_variables` | 5 | shared (rewrite) | decision IMAGE refusal kept, U2 notices removed | to verify at adoption |
| O | `test_isolated_state_directory` | 3-4 | shared |  | to verify at adoption |
| O | `test_budgets` | 1-2 | shared |  | `test_hardening_and_budgets_in_every_mode` (to verify at adoption) |
| O | `test_budget_inspection_failures` | 6 | shared |  | to verify at adoption |
| O | `test_budgets_follow_delegated_controllers` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| O | `test_unverifiable_controller_list_stops_before_state` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_unenforced_budget_present_or_enforced_budget_missing_stops` | 1-2 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_builds_receive_the_host_ca_only_when_trusted` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_short_failure_across_a_second_boundary_has_no_lifetime_notice` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_lifetime` | 6 | shared |  | `test_lifetime_notice_preserves_status` (to verify at adoption) |
| O | `test_sensitive_workspaces` | 3-4 | shared |  | `test_sensitive_workspaces_refused_before_engine` (to verify at adoption) |
| O | `test_yolo_switch` | 1-2 | hook |  | - |
| O | `test_image_inspection_and_build` | 5 | shared |  | `test_build_and_image_inspection_errors` (to verify at adoption) |
| O | `test_stalled_creation_cancellation_is_bounded` | 7 | shared (duplicate) | duplicate of A | as the duplicated case |
| O | `test_attached_signal_matrix` | 7 | shared (duplicate) | duplicate of A | as the duplicated case |
| O | `test_stubborn_sessions_and_control_failures_are_bounded` | 7 | shared (rewrite) | decision U9 | to verify at adoption |
| O | `test_application_status_survives_cleanup_failure` | 7 | shared (duplicate) | duplicate of A | as the duplicated case |
| O | `test_owned_name_is_not_a_collision` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_names_failures_and_owned_records` | 6 | shared |  | to verify at adoption |
| O | `test_creation_signals` | 7 | shared |  | `test_creation_records_are_validated` (to verify at adoption) |
| O | `test_tty_and_mixed_streams` | 6 | shared |  | `test_tty_allocated_for_terminal` (to verify at adoption) |
| O | `test_toolchain_command_dispatch` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| O | `test_toolchain_library_created_private_and_mounted_read_only` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| O | `test_unsafe_toolchain_library_stops_before_engine_operations` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| O | `test_toolchain_mount_can_be_disabled` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| O | `test_default_toolchain_environment_is_appended` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| O | `test_restricted_sessions_declare_the_toolchain_mount` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| O | `test_toolchain_cannot_override_protected_variables` | 5 | shared |  | `test_toolchain_variables_and_protected_session_variables` (to verify at adoption) |
| O | `test_toolchain_cannot_set_agent_variables` | 5 | shared (duplicate) | duplicate of C | as the duplicated case |
| O | `test_missing_mode_stops_before_engine_state_and_other_checks` | 3-4 | shared (rewrite) | decision U1 | `test_missing_mode_precedes_options_prerequisites_and_other_configuration` (to verify at adoption) |
| O | `test_mode_and_delegation_rejections_precede_engine` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_help_documents_modes_migration_and_provider_limits` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_maintenance_gates_every_build` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_proxy_image_acquisition_requires_maintenance_and_digest` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_host_ca_trust_modes` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_offline_order_arguments_and_status` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_provider_order_credentials_and_protected_values` | 5 | shared (rewrite) | decision U10 (OpenCode flags stay a hook test) | to verify at adoption |
| O | `test_restricted_modes_reserve_network_variables` | 1-2 | shared |  | to verify at adoption |
| O | `test_failed_qualification_stops_before_session_resources` | 1-2 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_interrupted_restricted_helpers_are_bounded_and_clean_owned_proxy` | 7 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_qualification_entry_points` | 1-2 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_restricted_credentials_match_the_agent_profile` | 5 | shared (duplicate) | duplicate of A | as the duplicated case |
| O | `test_setup_entry_point_is_dedicated_and_help_takes_precedence` | 1-2 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_client_stderr_passes_through_the_diagnostics_filter` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| O | `test_session_names_the_effective_configuration_directory` | 6 | shared |  | to verify at adoption |
| P | `test_fixture_rejects_unknown_and_preserves_records` | 3-4 | fake engine |  | - |
| P | `test_help_without_engine_or_state` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_help_without_podman_installed` | 7 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_valid_launch_engine_without_delegation` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_engine_failure_matrix_before_image_operations` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_unsupported_contexts` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_explicit_unix_launch_connection` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_slash_only_endpoints_rejected_before_podman` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_verification_normal_terminators_and_socket_spaces` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_extra_launch_records_are_not_trimmed` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_extra_delegation_records_are_not_trimmed` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_failed_queries_with_valid_looking_raw_output` | 1-2 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_all_names_decimal_bounds_and_listing_error` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_collision_retries_and_exhaustion` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_creation_and_collision_query_failures` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_owned_name_is_not_a_collision` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_interrupted_creation_is_recovered_by_label` | 7 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_application_status_and_cleanup_failure` | 7 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_signals_during_creation` | 7 | shared (rewrite) | decision U9 | `test_creation_records_are_validated` (to verify at adoption) |
| P | `test_permanently_stalled_creation_signal_matrix` | 7 | shared (rewrite) | decision U9 | `test_signal_matrix_is_bounded_in_creation_and_attachment` (to verify at adoption) |
| P | `test_interrupted_creation_invalid_identity_and_control_failures` | 7 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_stopped_creation_client_is_cancelled` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_unreapable_client_reports_without_waiting` | 7 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_attached_signals_both_modes` | 7 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_stubborn_application_and_stalled_cleanup_are_bounded` | 7 | shared (rewrite) | decision U9 | `test_stalled_read_only_query_is_bounded` (to verify at adoption) |
| P | `test_terminal_matrix` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_pipe_and_file_input_reach_eof` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_image_and_build_status_matrix` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_private_state_creation_and_mask` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_invalid_state_before_image_operations` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_inaccessible_state` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_wrong_owner_controlled_fixture` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_non_enforcing_modes_controlled_fixture` | 1-2 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_socket_override_and_remapped_source` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_podman5_socket_url_is_reduced_to_its_path` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_socket_fallbacks_and_symlink` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_invalid_socket_paths` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_inaccessible_socket` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_service_failures_before_image_operations` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_modes_image_override_and_native_help` | 5 | shared |  | to verify at adoption |
| P | `test_help_missing_version_and_runtime` | 1-2 | hook |  | - |
| P | `test_exact_delegation_and_connection_forwarding` | 7 | shared |  | `test_leftover_delegation_opt_in_is_refused` (to verify at adoption) |
| P | `test_physical_state_both_directories_and_readonly` | 3-4 | shared |  | `test_composition_and_independence_in_both_state_modes` (to verify at adoption) |
| P | `test_workspace_parent_identity_tmpfs_and_controls` | 5 | shared |  | to verify at adoption |
| P | `test_hash_inspection_build_inputs_and_failures` | 5 | shared |  | `test_agent_build_inputs_join_the_hash` (to verify at adoption) |
| P | `test_dedicated_home_layout` | 5 | shared |  | to verify at adoption |
| P | `test_isolated_state_directory` | 3-4 | shared (duplicate) | duplicate of O | as the duplicated case |
| P | `test_prefix_fallback_identity_records_and_attempt_environment` | 6 | shared |  | to verify at adoption |
| P | `test_build_cannot_consume_session_input` | 5 | shared |  | `test_healthy_build_and_session_outlive_shutdown_budget` (to verify at adoption) |
| P | `test_missing_successful_cid_reports_unresolved` | 6 | shared |  | to verify at adoption |
| P | `test_runtime_runner_prerequisites_and_smoke_image_guard` | 5 | fake engine |  | - |
| P | `test_retained_editors_gitconfig_and_secrets` | 5 | hook |  | - |
| P | `test_gitconfig_requires_exact_opt_in` | 5 | hook |  | - |
| P | `test_gitconfig_opt_in_without_regular_file` | 5 | hook |  | - |
| P | `test_gitconfig_deprecated_alias` | 5 | obsolete |  | - |
| P | `test_suite_leaves_no_scratch_directories` | 1-2 | fake engine |  | - |
| P | `test_common_names_and_deprecated_aliases` | 1-2 | obsolete |  | - |
| P | `test_yolo_has_no_effect` | 1-2 | hook |  | - |
| P | `test_budget_validation` | 1-2 | shared |  | to verify at adoption |
| P | `test_device_and_secret_mounts_in_every_unrestricted_mode` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_budgets_follow_delegated_controllers` | 3-4 | shared (duplicate) | duplicate of S | as the duplicated case |
| P | `test_unverifiable_controller_list_stops_before_state` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_unenforced_budget_present_or_enforced_budget_missing_stops` | 1-2 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_budget_inspection` | 6 | shared |  | `test_build_and_image_inspection_errors` (to verify at adoption) |
| P | `test_short_failure_across_a_second_boundary_has_no_lifetime_notice` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_lifetime_notice` | 6 | shared |  | `test_lifetime_notice_preserves_status` (to verify at adoption) |
| P | `test_sensitive_workspaces` | 3-4 | shared (duplicate) | duplicate of O | as the duplicated case |
| P | `test_toolchain_command_dispatch` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| P | `test_toolchain_cannot_set_agent_variables` | 5 | shared (duplicate) | duplicate of C | as the duplicated case |
| P | `test_toolchain_library_created_private_and_mounted_read_only` | 6 | shared (duplicate) | duplicate of S | as the duplicated case |
| P | `test_unsafe_toolchain_library_stops_before_engine_operations` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| P | `test_toolchain_mount_can_be_disabled` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| P | `test_default_toolchain_environment_is_appended` | 5 | shared (duplicate) | duplicate of S | as the duplicated case |
| P | `test_restricted_sessions_declare_the_toolchain_mount_and_keep_pi_settings` | 5 | hook |  | - |
| P | `test_setup_entry_point_is_dedicated_and_help_takes_precedence` | 1-2 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_client_stderr_passes_through_the_diagnostics_filter` | 6 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_missing_mode_and_removed_network_stop_before_engine` | 3-4 | obsolete |  | - |
| P | `test_mode_and_delegation_rejections_precede_engine` | 3-4 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_help_documents_modes_migration_and_provider_limits` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_maintenance_gates_every_build` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_builds_receive_the_host_ca_only_when_trusted` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_invalid_ca_bundle_stops_build_only_before_image_operations` | 5 | shared |  | `test_runtime_build_receives_host_ca_only_when_trusted` (to verify at adoption) |
| P | `test_build_only_refresh` | 5 | shared |  | `test_build_only_operation_builds_and_exits` (to verify at adoption) |
| P | `test_proxy_image_acquisition_requires_maintenance_and_digest` | 5 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_config_override_session_value_and_host_ca` | 5 | shared |  | to verify at adoption |
| P | `test_offline_order_arguments_and_forwarding` | 7 | shared (duplicate) | duplicate of A | as the duplicated case |
| P | `test_provider_order_and_profile_credentials` | 5 | shared (rewrite) | decision U10 (agent settings stay a hook test) | `test_help_composes_profile_provider_and_agent_parts` (to verify at adoption) |
| P | `test_unrestricted_keeps_forwarding` | 5 | shared (rewrite) | decision U10, U11 | `test_unrestricted_environment_order_forwarding_and_hooks` (to verify at adoption) |
| P | `test_failed_qualification_and_interrupted_helpers_clean_up` | 7 | shared (duplicate) | duplicate of A | as the duplicated case |
| P | `test_qualification_entry_points` | 1-2 | shared (duplicate) | duplicate of X | as the duplicated case |
| P | `test_restricted_credentials_match_the_agent_profile` | 5 | shared (duplicate) | duplicate of A | as the duplicated case |

## Other shared test files

These shared files change with the core; they are not wrapper tests and are not counted above.

| File | Change |
| --- | --- |
| `tests/test_alignment.py` | checks `agent/launcher.sh` and the thin entry script instead of profile values inside the wrapper; compares `agent/launcher.sh` with `agent/profile.json` and `AGENT_CREDENTIALS` with `agent/policies/default.json` |
| `tests/test_agent_profile.py` | `native.exec`, `native.exec_tmp`; `install.runtime_build` removed |
| `tests/test_setup.py` | setup builds through the wrapper only (`runtime_build` removed); setup and smoke drop `ENV_VARS` and `READONLY_STATE` |
| `tests/test_qualification.py` | a missing mode resolves to the profile default |

## Windows Podman machine support

Shared cases added for Windows support, with the requirement each one covers.

| File | Case | Requirement |
| --- | --- | --- |
| `tests/test_alignment.py` | `test_repository_text_files_have_no_carriage_return`, `test_carriage_return_is_detected` | Scripts keep LF line endings in every repository |
| `tests/test_setup.py` | `test_crlf_installation_input_is_refused_before_a_release_exists` | Installation inputs with carriage returns are refused |
| `tests/test_launcher.py` | `test_windows_system_and_profile_folders_refused_before_engine` | Sensitive workspace roots are refused (Windows folders) |
| `tests/test_setup.py` | `test_launch_service_checks_endpoints_then_the_user_manager`, `test_user_manager_needs_a_working_systemctl_user_session` | Setup without a launch service offers only unrestricted networking (probe) |
| `tests/test_setup.py` | `test_restricted_mode_proposes_a_service_endpoint_over_a_saved_local_engine` | Restricted modes propose a service endpoint |
| `tests/test_launcher.py` | `test_setup_guidance_from_the_windows_entry_names_the_windows_step`, `test_provider_setup_guidance_from_the_windows_entry` | Network modes from setup, without delegation (restricted mode without a prepared installation: the guidance names `<name>.ps1 --hull-setup` from Windows) |
| `tests/test_guard.py` (`--guard`) | `test_terminal_interrupt_reaches_an_application_without_a_handler`, `test_terminal_interrupt_is_delivered_once`, `test_term_sent_to_the_container_reaches_the_application`, `test_exit_status_does_not_wait_for_background_processes`, `test_waiting_guard_is_confined_and_keeps_only_standard_error`, `test_real_provider_preconnect_and_descriptor_contract` (the guard holds no FD 3). The last two assert that the application cannot list the non-dumpable guard's descriptors or open its memory, and read those descriptors through an observer outside the guard's confinement (`podman exec --privileged --user 0`) | Restricted sessions run the application under a confined init (`network-egress`) |
| `tests/test_guard.py` (`--guard`) | `test_relay_is_non_dumpable_and_not_a_child_of_the_application` checks that the guard is the relay worker's parent, the application cannot list the worker's descriptors or open its memory, and only the worker holds the data channel | Trusted bootstrap and descriptor hygiene (`network-egress`) |
| `tests/test_setup.py` | `test_without_a_launch_service_only_unrestricted_networking_is_offered`, `test_declined_unrestricted_networking_without_a_service_changes_nothing`, `test_saved_offline_mode_without_a_service_needs_explicit_confirmation` | Setup without a launch service offers only unrestricted networking (questionnaire) |
| `tests/test_setup_wrapper.py` | `test_setup_without_a_launch_service_offers_only_unrestricted_networking` | Setup without a launch service offers only unrestricted networking (real wrapper) |
| `tests/test_setup.py`, `tests/test_launcher.py` | `test_local_endpoint_leaves_container_host_unset`, `test_empty_engine_context_reaches_podman_unset` | Setup without a launch service offers only unrestricted networking (local endpoint leaves `CONTAINER_HOST` unset) |
| `tests/test_setup.py` | `test_writable_mounts_must_not_reach_the_windows_entry`, `test_windows_entry_comparison_ignores_case_only_on_drive_mounts`, `test_managed_launch_names_the_overlapping_windows_entry` | Entry directory stays outside writable mounts |
| `tests/test_windows_bootstrap.py` | `test_arguments_reach_the_managed_command_unchanged`, `test_no_arguments_and_one_empty_argument_differ`, `test_malformed_argument_transport_is_refused` | Arguments reach the session unchanged (distribution side) |
| `tests/test_windows_bootstrap.py` | `test_windows_paths_are_translated_or_refused_with_specific_messages`, `test_relative_invocation_from_the_home_directory` | Windows working directory translation |
| `tests/test_windows_bootstrap.py` | `test_missing_transport_or_installation_parts_stop_before_the_command` | Installation location and missing installation |
| `tests/test_windows_bootstrap.py` | `test_distribution_started_without_the_machine_stops_before_the_command` | Machine started by Podman (distribution started by WSL alone) |
| `tests/test_windows_bootstrap.py` | `test_saved_delegation_stops_before_the_command`, `test_saved_network_modes_run_the_command` | Saved delegation refused |
| `tests/test_windows_bootstrap.py` | `test_arguments_reach_the_managed_command_unchanged` (through the release's helper, with `XDG_RUNTIME_DIR=/run/user/<uid>`) | Sessions and setup in the machine's systemd namespaces (bootstrap) |
| `tests/test_windows_enter.py` | `test_command_runs_in_systemd_namespaces_with_environment_and_status`, `test_standard_streams_pass_through`, `test_direct_run_when_pid_1_is_systemd`, `test_lowest_root_systemd_of_a_child_namespace_is_the_target`, `test_missing_systemd_stops_before_sudo`, `test_password_required_stops_before_entering`, `test_transport_of_a_failed_start_is_removed_by_the_next_start`, `test_inner_part_accepts_only_its_own_transport_file`, `test_usage` | Sessions and setup in the machine's systemd namespaces (namespace helper) |
| `tests/test_setup.py` | `test_windows_entry_marker_replaces_linux_guidance` | Setup started by the Windows entry |
| `tests/test_setup.py` | `test_candidate_tags_are_recorded`, `test_abandoned_candidate_tags_are_removed_and_others_kept`, `test_main_removes_only_the_tags_of_a_candidate_it_did_not_activate` | Repeatable setup with owned recovery (abandoned candidate tags) |
| `tests/test_setup.py` | `test_manifest_mode_prints_the_installation_inputs` | Self-contained installed copy (payload list from setup's manifest) |
| `tests/test_setup.py` | `test_unreadable_socket_candidate_is_not_a_service`, `test_saved_delegation_is_migrated_by_setup_with_a_notice` | Setup without a launch service offers only unrestricted networking (probe errors); saved delegation migrated |
| `tests/test_setup.py` | `test_manifest_copies_complete_native_inputs_without_credentials` (bootstrap and namespace helper in the release) | Ordinary launches run the managed installation in the machine distribution |
| `tests/test_alignment.py` | `test_powershell_entry_is_the_fixed_thin_entry`, `test_powershell_files_are_ascii`, `test_scan_detects_an_injected_identifier` (shim, bootstrap, namespace helper, shim tests) | Thin PowerShell entry script; Shared Windows shim and bootstrap; Supported PowerShell versions |
| `tests/windows/shim_tests.ps1` | 62 cases, each named after its `windows-launcher` or `windows-installation` requirement and scenario: launches and selection, missing distribution, user and installation, stopped machine and a distribution started by WSL alone, arguments and their limit, forwarded, reserved, invalid and empty variables, the key variables of the authentication methods (forwarded when set, named in the help, none for a profile without methods), a Windows configuration path, restoration, location, modes, pipeline input and 5.1 redirected input, exit status, help, setup routing through the namespace helper and a checkout without it, the CRLF refusal, the user `PATH` strings, and install, update, interrupted and concurrent installs, install checks and uninstall | `windows-launcher` scenarios that need no Windows host |

## Session container engine

Shared and per-wrapper cases of the `session-container-engine` capability and of
the leftover delegation refusal (change `replace-podman-delegation-with-session-engine`).
The session engine runtime cases live once in the shared module
`tests/engine_runtime_cases.py`; each product's `tests/test_runtime.py` imports
`SessionEngineTests` from it (change `share-runtime-cases`).

| File | Cases | Requirement |
| --- | --- | --- |
| `tests/test_launcher.py` | `test_session_engine_owns_the_network_and_joins_the_session` | Engine in every session; Loopback endpoint; Engine mounts only the workspace and the image store; Engine lifecycle follows the session; the private `/etc/hosts` (design D1) |
| `tests/test_launcher.py` | `test_engine_without_images_and_without_the_library`, `test_engine_can_be_disabled_for_one_launch`, `test_old_format_store_gives_an_engine_without_the_store` | Engine in every session (no images, mount disabled, engine disabled, old-format store); Engine mounts only the workspace and the image store (engine without the library); Engine errors name the opt-out (restricted session without an engine) |
| `tests/test_launcher.py` | `test_session_without_an_engine_leaves_the_store_alone` | Empty image store at launch (unsafe store path, session without an engine) |
| `tests/test_launcher.py` | `test_engine_failures_stop_the_launch_before_the_session`, `test_engine_readiness_is_polled_every_quarter_second`, `test_signal_removes_the_engine_with_the_session`, `test_engines_of_launchers_that_no_longer_run_are_removed` | Engine lifecycle follows the session; Session-owned engine storage; Engine errors name the opt-out; the readiness polling (design D6 of `always-start-session-engine`) |
| `tests/test_launcher.py` | `test_engine_budgets_follow_the_agent_rules` | Engine budgets |
| `tests/test_launcher.py` | `test_leftover_delegation_opt_in_is_refused` | Leftover delegation opt-in is refused |
| `tests/test_engine.py` | `test_recipe_is_pinned_offline_and_replaces_base_defaults`, `test_configuration_keeps_private_namespaces`, `test_options_hold_exactly_the_documented_exceptions`, `test_mounts_are_storage_store_workspace_and_ca_only`, `test_options_without_a_store` | Fixed engine hardening exceptions; Engine carries no secrets; Engine mounts only the workspace and the image store |
| `tests/test_engine.py` | `EngineStoreTests` | Empty image store at launch (the store skeleton, design D3 of `always-start-session-engine`) |
| `tests/test_qualification.py` | `test_engine_launch_requires_a_qualified_engine` | Engine containment is qualified; Engine errors name the opt-out (qualification without engine checks) |
| `tests/test_toolchains.py` | `test_image_recipe_validation`, `test_image_recipe_pulls_into_the_store_through_an_engine_helper`, `test_local_image_is_copied_by_id_and_checked`, `test_shared_image_stays_until_its_last_toolchain_is_removed`, `test_image_removal_waits_for_idle_engines`, `test_engines_without_the_store_do_not_block_removal`, `test_image_check_runs_against_a_temporary_engine_without_network`, `test_images_are_listed_for_the_agent_and_reported_to_the_launcher` | toolchain-library image requirements |
| `tests/test_toolchains.py` | `test_launch_env_initializes_the_image_store`, `test_launch_env_without_an_engine_leaves_the_store_alone` | Empty image store at launch |
| `tests/engine_runtime_cases.py` (`run-runtime.sh`; imported by each product's `tests/test_runtime.py`) | `SessionEngineTests` | Engine in every session (no images, mount disabled, engine disabled, first image added during a session); Empty image store at launch (new library); Library images run offline from a read-only store; Nested containers have private process and host-name views; Two sessions; Image added during a session; Prompt cleanup of finished exec sessions; Nested containers have no default task limit |
| `tests/test_network_runtime.py` (`--network`) | `test_offline_session_engine_has_no_external_path` | Engine shares the session network boundary |

The wrapper copies of `SessionEngineTests` compared with the reference at the
change base (`67efe78`) differed as follows; design D4 resolved each
difference and the shared module carries the folded-in behavior:

- **Folded in:**
  - the `test ! -S /run/podman/podman.sock` session assertion in
    `test_session_engine_runs_library_images_inside_the_session_boundaries`
    (`hull-cobalt`, `hull-quartz`, `hull-slate`; shared `container-isolation`);
  - graceful `terminate`/`wait`/`kill`/`communicate` cleanup helpers and the
    `select` readiness wait in the concurrent and cgroup delegation cases
    (`hull-cobalt`, `hull-quartz`, `hull-slate`);
  - `bash <entry>` invocation, which does not depend on the entry mode bit
    (`hull-quartz`, and the module for every entry call);
  - `env=self.env` on the `podman ps` engine listing and the cgroup
    `podman exec` listing (`hull-quartz`);
  - resolved temporary base and native paths (`hull-quartz`, `hull-slate`);
  - the workspace root from `HULL_TEST_STATE_ROOT` with a
    `REAL_ROOT / '.test-state'` fallback and `parents=True, exist_ok=True`,
    removing the writable-checkout assumption (`hull-cobalt`, `hull-jade`,
    `hull-quartz`, `hull-slate`) without the agent-named root variables;
  - forwarding `XDG_RUNTIME_DIR` beside `CONTAINER_HOST` when set
    (`hull-quartz`, and design D3 for every product).
- **Dropped:**
  - the agent-named root variables `CODEX_TEST_ROOT` (`hull-jade`) and
    `PI_TEST_ROOT` (`hull-quartz`);
  - naming the project from `self.base.name` instead of `project-<token>`
    (`hull-cobalt`, `hull-quartz`, `hull-slate`);
  - older skip-message text and comment-only wording differences
    (`hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`);
  - the older `add_image()` signature without `image_id`
    (`hull-amber`, `hull-cobalt`, `hull-jade`);
  - the systemd case's skip-unless-override harness and direct
    `SYSTEMD_SAMPLE` reference (`hull-quartz`, `hull-slate`), replaced by the
    shared `systemd_sample()` recipe builder;
  - the cgroup delegation case's older text without the
    `NESTED_DEFAULT_PIDS` probe and `align-nested-task-limit` assertion
    (`hull-quartz`, `hull-slate`);
  - the agent-tied `start_crowd` name prefixes (`claude-`, `antigravity-`,
    `codex-`, `pi-`, `opencode-`), replaced by the neutral
    `hull-test-crowd-` name;
  - the missing cases supplied by the shared class (six in `hull-amber`,
    `hull-cobalt` and `hull-jade`; four in `hull-quartz` and `hull-slate`;
    all ten in `hull-opal`).

## Network runtime cases

Every case of the five wrappers' `tests/test_network_runtime.py` at their adopted
tag (`hull-ref-38`), and where it is covered since `cover-provider-lifecycle-in-reference`.
"reference" names the case of the reference's `tests/test_network_runtime.py`
that runs the same behavior with the fixture profile: provider sessions through
the fixture agent's own launcher and gate, offline sessions through the
reference wrapper. Wrappers use this table when their adoption perimeter changes;
until then they keep running every case.

| Case | Wrappers | Covered by |
| --- | --- | --- |
| `test_actual_agy_tool_with_synthetic_gemini_api` | A | agent-specific: the agent CLI against a synthetic provider API |
| `test_actual_claude_bash_tool_with_synthetic_messages_api` | C | agent-specific: the agent CLI against a synthetic provider API |
| `test_actual_codex_shell_tool_with_synthetic_responses_api` | X | agent-specific: the agent CLI against a synthetic provider API |
| `test_actual_opencode_bash_tool_with_synthetic_chat_api` | O | agent-specific: the agent CLI against a synthetic provider API |
| `test_actual_pi_bash_tool_with_synthetic_chat_api` | P | agent-specific: the agent CLI against a synthetic provider API |
| `test_agent_budgets_are_effective_and_lifetime_cleans_owned_proxy` | CXAOP | reference: `test_agent_budgets_are_effective_and_lifetime_is_enforced` |
| `test_agy_tui_starts_and_quits_under_the_guard` | A | agent-specific: the agent TUI under the guard |
| `test_bootstrap_failure_after_proxy_setup_cleans_owned_resources` | CXAOP | reference: `test_bootstrap_failure_after_proxy_setup_cleans_owned_resources` |
| `test_cli_credentials_and_optional_controls_both_state_modes` | AP | agent-specific: the agent CLI's credentials and optional controls |
| `test_cli_credentials_permission_and_optional_controls_both_state_modes` | O | agent-specific: the agent CLI's credentials and optional controls |
| `test_cli_permission_modes_and_optional_controls_both_state_modes` | C | agent-specific: the agent CLI's permission modes and optional controls |
| `test_cli_permission_modes_api_key_and_optional_controls_both_state_modes` | X | agent-specific: the agent CLI's permission modes and optional controls |
| `test_codex_native_sandbox_fails_closed_under_the_guard` | X | agent-specific: the agent's native sandbox under the guard |
| `test_concurrent_policies_and_signal_cleanup_are_owned` | CXAOP | reference: `test_concurrent_policies_and_signal_cleanup_are_owned` |
| `test_documentation_mcp_host_only_with_account_and_api_docs` | X | agent-specific: the agent's real policy profiles and hosts |
| `test_documented_toolchain_examples_in_an_offline_session` | C | obsolete from `hull-ref-49`: the bundled toolchain catalog it adds by name was removed |
| `test_guarded_arguments_stdin_status_and_tty_both_state_modes` | CXAOP | stays: an agent-mode launch through the agent's entry program; the reference case of the same name covers shell mode |
| `test_image_recipe_check_runs_without_network` | CXAOP | reference: `test_image_recipe_check_runs_without_network` |
| `test_interrupted_and_failed_creation_recovers_both_roles` | CXAOP | reference: `test_interrupted_and_failed_creation_recovers_both_roles` |
| `test_leftover_delegation_opt_in_and_other_values` | CXAOP | partly: the reference case of the same name covers offline mode; the refusal precedes every mode check (`test_launcher`), and the approval variable is profile data |
| `test_offline_defaults_and_leftover_delegation_refusal` | CXAOP | reference: `test_offline_defaults_and_leftover_delegation_refusal` |
| `test_offline_session_engine_has_no_external_path` | CXAOP | reference: `test_offline_session_engine_has_no_external_path` |
| `test_opentui_starts_and_quits_under_the_guard` | O | agent-specific: the agent TUI under the guard |
| `test_pi_tui_starts_and_quits_under_the_guard` | P | agent-specific: the agent TUI under the guard |
| `test_provider_uses_real_proxy_and_cleans_resources` | CXAOP | reference: `test_provider_uses_real_proxy_and_cleans_resources` |
| `test_proxy_budgets_at_maximum_streams_and_slow_inspection` | CXAOP | reference: `test_proxy_budgets_at_maximum_streams_and_slow_inspection` |
| `test_proxy_death_fails_closed_and_preserves_status` | CXAOP | reference: `test_proxy_death_fails_closed_and_preserves_status` |
| `test_proxy_resource_exhaustion_is_bounded_and_fails_closed` | CXAOP | reference: `test_proxy_resource_exhaustion_is_bounded_and_fails_closed` |
| `test_proxy_starts_beside_containers_holding_more_than_its_budget` | CXAOP | reference: `test_proxy_starts_beside_containers_holding_more_than_its_budget` |
| `test_readiness_binds_policy_guard_and_protocol` | CXAOP | reference: `test_readiness_binds_policy_guard_and_protocol` |
| `test_real_documentation_mcp_through_the_production_proxy` | X | agent-specific: a real external host (opt-in) |
| `test_restricted_hardening_identity_and_proxy_readiness` | CXAOP | reference: `test_restricted_hardening_identity_and_proxy_readiness` |
| `test_stalled_proxy_cleanup_keeps_exit_status_and_deadline` | CXAOP | reference: `test_stalled_proxy_cleanup_keeps_exit_status_and_deadline` |
| `test_tampered_bootstrap_fails_before_application` | CXAOP | reference: `test_tampered_bootstrap_fails_before_application` |
| `test_tls_destination_binding_controlled_profiles` | CXAOP | agent-specific: the agent's real policy profiles and hosts; the reference case of the same name binds the fixture's |
| `test_toolchain_added_during_offline_session_without_network` | CXAOP | reference: `test_toolchain_added_during_offline_session_without_network` |
| `test_unsafe_policy_and_missing_proxy_image_fail_before_agent` | CXAOP | reference: `test_unsafe_policy_and_missing_proxy_image_fail_before_agent` |
| `test_windows_workspace_ordinary_files_and_restricted_modes` | CXAOP | reference: `test_windows_workspace_ordinary_files_and_restricted_modes` |

## Runtime cases

Measured at the heads of 2026-12-24 (change `share-common-runtime-tests`):
`hull-core` `4951b49`; `hull-amber` `a10c33b`; `hull-jade` `857e4a2`;
`hull-cobalt` `ae3ae82`; `hull-slate` `d52a0f6`; `hull-quartz` `29ef2c3`;
`hull-opal` `d11c68e`. Repository letters: S `hull-core`, C `hull-amber`,
X `hull-jade`, A `hull-cobalt`, O `hull-slate`, P `hull-quartz`, R `hull-opal`.
Inventory: 74 distinct case names (S 22, C 19, X 17, A 21, O 23, P 19, R 8).

`tests/common_runtime_cases.py` defines `CommonRuntimeTests`; each product's
`tests/test_runtime.py` imports it on its own line, so the default runner mode
runs the shared cases against that product's image. `hull-core` keeps only the
three `image` cases in its own `RuntimeTests`:
`test_build_context_excludes_sensitive_and_unrelated_files`,
`test_image_smoke_both_state_modes` and
`test_bash_arguments_and_status_without_tty`. Classes are `shared`,
`shared (profile)`, `image` and `agent`; outcomes are `moved`, `dropped`,
`kept`, `split` and `folded in as a new case`.

| Case | Repositories | Class | Outcome | Shared case |
| --- | --- | --- | --- | --- |
| `test_account_session_has_no_bus_and_uses_file_tokens` | A | agent | kept | none |
| `test_acli_plugin_guest_cache_is_writable_executable_and_warm` | R | shared (profile) | dropped | `test_profile_cache_and_scratch_directories` |
| `test_antigravity_settings_win_over_toolchain_variables` | A | shared (profile) | split: the `AGY_CLI_DISABLE_AUTO_UPDATE=true` session value stays (agent) | `test_toolchain_cannot_set_agent_variables` |
| `test_bash_arguments_and_status_without_tty` | S | image | kept in `hull-core` | none |
| `test_both_state_modes` | R | agent | kept: it runs the ACLI login gate in both state modes | none |
| `test_bounded_signal_shutdown_preserves_other_session` | SC | shared | moved (S), dropped (C) | `test_bounded_signal_shutdown_preserves_other_session` |
| `test_build_context` | O | image | kept | none |
| `test_build_context_allows_only_required_inputs` | A | image | kept | none |
| `test_build_context_excludes_sensitive_and_unknown_inputs` | XP | image | kept | none |
| `test_build_context_excludes_sensitive_and_unrelated_files` | SC | image | kept | none |
| `test_ca_mount_and_environment` | SC | shared (profile) | moved (S), dropped (C) | `test_ca_mount_and_environment` |
| `test_concurrent_reservation_with_stopped_container` | XOP | shared | folded in as a new case, dropped | `test_concurrent_reservation_with_stopped_container` |
| `test_connection_defaults_are_cleared_without_an_engine` | A | shared | dropped, `DOCKER_HOST` folded in | `test_image_environment_defaults_are_cleared_and_delegation_is_refused` |
| `test_containerized_caller_and_leftover_delegation_refusal` | P | shared | dropped; the refusal is covered | `test_containerized_caller_with_remapped_socket`, `test_image_environment_defaults_are_cleared_and_delegation_is_refused` |
| `test_containerized_caller_with_remapped_socket` | XO | shared | folded in as a new case, dropped | `test_containerized_caller_with_remapped_socket` |
| `test_declared_runtime_limits_and_owned_id` | P | shared | dropped | `test_effective_hardening_and_budgets_in_every_unrestricted_variant` |
| `test_effective_hardening_and_budgets` | XAOP | shared | dropped | `test_effective_hardening_and_budgets_in_every_unrestricted_variant` |
| `test_effective_hardening_and_budgets_in_every_unrestricted_variant` | SC | shared (profile) | moved (S), dropped (C) | `test_effective_hardening_and_budgets_in_every_unrestricted_variant` |
| `test_exit_code_and_concurrent_sessions` | SCA | shared | moved (S), dropped (CA) | `test_exit_code_and_concurrent_sessions` |
| `test_explicit_temporary_mounts` | A | shared (profile) | dropped | `test_explicit_temporary_mounts_and_lifecycle` |
| `test_explicit_temporary_mounts_and_lifecycle` | SC | shared (profile) | moved (S), dropped (C) | `test_explicit_temporary_mounts_and_lifecycle` |
| `test_gitconfig_is_never_mounted_and_skills_are_an_opt_in` | P | shared (profile) | dropped, `.gitconfig` folded in | `test_mount_boundary_identity_and_persistence`, `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` |
| `test_global_skills_are_read_only_only_on_exact_opt_in` | R | shared (profile) | dropped | `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` |
| `test_home_layout_tools_and_isolated_state` | P | shared (profile) | split: the tool list and the `fd` search stay (image) | `test_shared_state_ephemeral_home_ignores_image_layer_leftovers`, `test_isolated_profiles_do_not_import_or_merge`, `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` |
| `test_identity_storage_hardening_and_ephemeral_lifetime` | P | shared (profile) | dropped | `test_mount_boundary_identity_and_persistence` |
| `test_image_and_mount_boundaries` | X | shared | dropped | `test_mount_boundary_identity_and_persistence` |
| `test_image_default_host_is_removed` | O | shared | dropped | `test_image_environment_defaults_are_cleared_and_delegation_is_refused` |
| `test_image_environment_defaults_are_cleared_and_delegation_is_refused` | SC | shared (profile) | moved (S), dropped (C) | `test_image_environment_defaults_are_cleared_and_delegation_is_refused` |
| `test_image_smoke` | A | image | kept | none |
| `test_image_smoke_both_state_modes` | SC | image | kept | none |
| `test_isolated_profiles_do_not_import_or_merge` | SC | shared (profile) | moved (S), dropped (C) | `test_isolated_profiles_do_not_import_or_merge` |
| `test_isolated_state_persists` | O | shared (profile) | dropped | `test_isolated_profiles_do_not_import_or_merge` |
| `test_lifetime_limit` | O | shared | dropped | `test_session_lifetime_limit_and_early_exit` |
| `test_mount_boundary_identity_and_persistence` | SC | shared (profile) | moved (S), dropped (C) | `test_mount_boundary_identity_and_persistence` |
| `test_mount_boundary_identity_and_state` | A | shared (profile) | dropped | `test_mount_boundary_identity_and_persistence` |
| `test_mounts_state_identity_and_entrypoint` | O | shared (profile) | split: the `.claude` refusal, provider forwarding, XDG bases and the versioned image smoke stay (agent, image) | `test_mount_boundary_identity_and_persistence`, `test_profile_cache_and_scratch_directories` |
| `test_native_help_and_api_missing_key_without_tty` | A | agent | kept | none |
| `test_native_help_and_version_without_tty` | C | agent | kept | none |
| `test_native_lifetime_timeout` | P | shared | dropped | `test_session_lifetime_limit_and_early_exit` |
| `test_native_pi_help_version_npm_git_and_no_bun` | P | agent | kept | none |
| `test_nonterminal_input_exit_status_and_pty` | XOP | shared | folded in as a new case, dropped | `test_nonterminal_input_exit_status_and_pty` |
| `test_openspec_is_not_bundled_in_the_image` | R | image | dropped | `test_effective_hardening_and_budgets_in_every_unrestricted_variant` |
| `test_opentui_renderer` | O | agent | kept | none |
| `test_owned_cleanup_leaves_no_session` | R | shared (profile) | dropped | `test_exit_code_and_concurrent_sessions` |
| `test_private_state_and_readonly_mode` | P | shared (profile) | dropped | `test_runtime_permissions_are_measured_separately`, `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` |
| `test_process_limit_enforced` | OP | shared | dropped | `test_effective_hardening_and_budgets_in_every_unrestricted_variant` |
| `test_process_rlimit_counts_per_container` | SCXAOP | shared | moved (S), dropped (CXAOP) | `test_process_rlimit_counts_per_container` |
| `test_pseudo_terminals_and_device_masks` | SCXAOP | shared | moved (S), dropped (CXAOP) | `test_pseudo_terminals_and_device_masks` |
| `test_read_only_state` | O | shared (profile) | dropped | `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` |
| `test_real_worktree_and_outside_metadata` | SCA | shared | moved (S), dropped (CA) | `test_real_worktree_and_outside_metadata` |
| `test_real_worktrees` | XO | shared | dropped | `test_real_worktree_and_outside_metadata` |
| `test_runtime_file_modes_by_execution_path` | A | shared (profile) | dropped | `test_runtime_permissions_are_measured_separately` |
| `test_runtime_permissions_are_measured_separately` | SC | shared (profile) | moved (S), dropped (C) | `test_runtime_permissions_are_measured_separately` |
| `test_sensitive_home_refused` | OP | shared | dropped | `test_sensitive_workspace_refused_before_engine` |
| `test_sensitive_workspace_refused_before_engine` | SCXA | shared | moved (S), dropped (CXA) | `test_sensitive_workspace_refused_before_engine` |
| `test_session_carries_only_the_ownership_label` | O | shared (profile) | folded in as a new case, dropped | `test_session_carries_only_the_ownership_label` |
| `test_session_lifetime_limit_and_early_exit` | SCXA | shared | moved (S), dropped (CXA) | `test_session_lifetime_limit_and_early_exit` |
| `test_shared_acli_config_is_writable_and_image_home_is_clean` | R | shared (profile) | dropped, folded in | `test_mount_boundary_identity_and_persistence`, `test_shared_state_ephemeral_home_ignores_image_layer_leftovers` |
| `test_shared_gemini_state_is_the_default` | A | shared (profile) | dropped | `test_isolated_profiles_do_not_import_or_merge` |
| `test_shared_state_ephemeral_home_ignores_image_layer_leftovers` | S | shared (profile) | moved | `test_shared_state_ephemeral_home_ignores_image_layer_leftovers` |
| `test_shell_mode_is_independent_of_the_application` | R | shared | dropped | `test_nonterminal_input_exit_status_and_pty` |
| `test_signal_delivery_owned_cleanup_and_stubborn_process` | XOP | shared | dropped, signal receipt folded in | `test_bounded_signal_shutdown_preserves_other_session`, `test_concurrent_reservation_with_stopped_container` |
| `test_state_and_all_ephemeral_locations` | X | shared (profile) | dropped | `test_mount_boundary_identity_and_persistence`, `test_explicit_temporary_mounts_and_lifecycle` |
| `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` | S | shared (profile) | moved | `test_storage_classes_cache_scratch_overlays_readonly_and_agents_dir` |
| `test_stubborn_shutdown_preserves_unrelated_container` | A | shared | dropped | `test_bounded_signal_shutdown_preserves_other_session` |
| `test_tmpfs_capacities_noexec_and_exhaustion` | X | shared (profile) | dropped, `ENOSPC` folded in | `test_explicit_temporary_mounts_and_lifecycle` |
| `test_toolchain_library_can_be_omitted` | SCXAOP | shared | moved (S), dropped (CXAOP) | `test_toolchain_library_can_be_omitted` |
| `test_toolchain_library_sources_environment_and_read_only_mount` | SCXAOP | shared | moved (S), dropped (CXAOP) | `test_toolchain_library_sources_environment_and_read_only_mount` |
| `test_toolchain_state_persists_between_shared_sessions` | S | shared | moved | `test_toolchain_state_persists_between_shared_sessions` |
| `test_tools_and_codex_sandbox_without_capabilities` | X | agent | kept | none |
| `test_tools_without_capabilities` | AO | image | kept | none |
| `test_unauthenticated_version_and_argument_boundaries` | R | agent | kept | none |
| `test_version` | O | agent | kept | none |
| `test_yolo_resolved_permission` | O | agent | kept | none |

### Differences and outcomes

**Folded in:**

- `test_image_environment_defaults_are_cleared_and_delegation_is_refused`:
  an image `DOCKER_HOST` default is cleared too (A).
- `test_explicit_temporary_mounts_and_lifecycle`: a full `/tmp` fails with
  `ENOSPC` (X); the shared-state `/hull-home` mount follows the profile's
  `exec_tmp` for execution, mode 0700, is not tmpfs and is ephemeral (C, X).
- `test_mount_boundary_identity_and_persistence`: `shared_dirs` entries
  persist across sessions (O, R); host `~/.gitconfig` is never mounted (P).
- `test_shared_state_ephemeral_home_ignores_image_layer_leftovers`: the
  image home stays clean around shared directories (R).
- `test_bounded_signal_shutdown_preserves_other_session`: the application
  receives the forwarded signal and writes a receipt (X, O, P).
- `test_nonterminal_input_exit_status_and_pty`: `--hull-shell -c` argument
  boundaries (R, S).
- `test_profile_cache_and_scratch_directories`: guest cache entries are warm,
  executable only with `exec`, and absent from host state; scratch entries
  are per-session and absent from host state (O, R).
- `test_containerized_caller_with_remapped_socket`: a remapped Unix launch
  socket gives the nested session no socket, no `CONTAINER_HOST` and no
  `DOCKER_HOST` while keeping file ownership; it skips without a Unix launch
  service (X, O, P).
- `test_concurrent_reservation_with_stopped_container`: a stopped `-08`
  container stays untouched while two sessions take `-9` and `-10` (X, O, P).
- `test_session_carries_only_the_ownership_label`: the session carries only
  `<namespace>.session` and no owned container remains after exit (O).
- `test_toolchain_cannot_set_agent_variables`: toolchain recipes cannot set
  `config_dir_env` or the first full `protected_env` name, and the session keeps
  the launcher's configuration value (A, generalized).

**Kept in the wrapper:**

- A: the `AGY_CLI_DISABLE_AUTO_UPDATE=true` fixed session value stays in the
  agent case; `Profile` does not expose the agent part's session environment.
- P: the tool list, `fd` version/search and versioned image smoke stay in the
  image case.
- O: the `.claude` refusal, provider forwarding, XDG bases and versioned image
  smoke stay in the agent/image case.
- Kept `agent` and `image` rows remain in the wrapper `RuntimeTests`.

**Dropped:**

- Harness and naming differences: agent-named state roots, project names,
  wrapper helper methods (`self.engine`, `self.pipe_shell`, `self.piped`,
  `self.start_shell`, `self.unique_project`, `self.owned_ids`, `self.launch_socket`),
  local temporary paths, alternate build/commit helpers, comments and wording.
- Duplicate assertions already covered by another shared case (hardening and
  budgets, identity/storage, isolated-state/cache, lifecycle/PTY, signal/cleanup,
  read-only/global skills and mount/temp-state checks).
- Agent-only smoke commands and image/agent assertions in dropped copies
  (agent CLI versions and capabilities); they stay covered by kept wrapper cases
  or image smoke scripts.
