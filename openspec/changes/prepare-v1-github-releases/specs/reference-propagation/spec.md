# Spec Delta

## ADDED Requirements

### Requirement: Propagate shared GitHub workflows and release packager
`SHARED_DIRECTORIES` in `tests/test_alignment.py` (and wrapper `CLOSED_DIRECTORIES` in `tests/test_reference_copy.py`) SHALL include `.github` so shared CI workflows and release packaging propagate byte-for-byte via `hull-ref-N` tags while `VERSION` and `CHANGELOG.md` remain per-repository.

#### Scenario: Reference tag propagates .github while keeping VERSION per-wrapper
- **WHEN** `tools/propagate.py --apply` adopts `hull-ref-6` into a wrapper repository
- **THEN** `.github/` files are copied byte-for-byte into the wrapper's manifest while `VERSION` and `CHANGELOG.md` stay independent per wrapper
