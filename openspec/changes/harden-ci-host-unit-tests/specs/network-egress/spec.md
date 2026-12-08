# Spec Delta

## ADDED Requirements

### Requirement: Late Unix positive-control socket is listening before publication
The qualification gate SHALL publish the late Unix positive-control socket (`late.sock`) at its final path only after the socket has bound and entered the listening state. Any observer polling for `late.sock` SHALL never observe a bound socket that still rejects connections with `ECONNREFUSED`. If binding, listening, or publishing fails, the gate SHALL leave no temporary sibling socket behind.

#### Scenario: Positive-control connection immediately after `late.sock` appears
- **WHEN** the qualification probe signals readiness and `late.sock` appears in the qualification project directory
- **THEN** an immediate unconfined `AF_UNIX` stream connection to `late.sock` succeeds without `ConnectionRefusedError`

#### Scenario: Failed late socket setup cleans up staging path
- **WHEN** creating or listening on the late Unix positive-control socket fails before publication
- **THEN** no temporary staging socket remains in the qualification project directory and `late.sock` is not published
