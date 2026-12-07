# network-egress Spec Delta

## ADDED Requirements

### Requirement: Locked concurrent qualification checks and prompt retry teardown
`qualify.py` SHALL acquire `bootstrap_lock` before running the qualification gate or publishing a report for both `bootstrap` and `check` invocations. `platform_check.py` SHALL expose a `lsm_mode()` helper observing kernel SELinux/AppArmor enforcement state when readable. `proxy.py`'s `retry_gate()` SHALL cancel the upstream relay task on rejection or timeout even when not actively reading so teardown does not stall.

#### Scenario: Concurrent check on an LSM host serializes via bootstrap_lock
- **WHEN** two `qualify.py check` invocations run concurrently on a host where reports are non-reusable
- **THEN** both serialize on `bootstrap_lock` before running the gate or publishing the report

#### Scenario: Retried ClientHello timeout cancels upstream relay promptly
- **WHEN** `retry_gate()` times out or rejects a retried ClientHello while the upstream relay is blocked on flow control
- **THEN** `retry_gate()` cancels the relay task in `finally` instead of waiting for its read timeout
