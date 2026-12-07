# reference-propagation Spec Delta

## ADDED Requirements

### Requirement: Propagation rollback and mode-only diff preservation
`tools/propagate.py` SHALL treat mode-only changes (`100644` ↔ `100755`) on adopted shared files as modifications to propagate, and `apply()` SHALL roll back modified/added files and remove the temporary `adopt-<new>` branch if an error occurs mid-propagation so the target checkout remains clean on its original branch.

#### Scenario: Mode-only change in reference tag
- **WHEN** a shared file changes only its Git mode from `100644` to `100755` between `<old>` and `<new>`
- **THEN** `propagate.py` includes it in `modified` and applies the new mode to the target

#### Scenario: Failure during apply rolls back target checkout
- **WHEN** an exception occurs after `propagate.py --apply` creates `adopt-<new>` and writes partial files
- **THEN** `apply()` restores tracked files, removes newly created files, switches back to the original branch, and deletes `adopt-<new>` before raising `PropagationError`
