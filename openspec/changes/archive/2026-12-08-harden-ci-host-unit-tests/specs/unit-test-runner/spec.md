# Spec Delta

## ADDED Requirements

### Requirement: Host unit test fixtures tolerate deep temporary paths and concurrent process reaping
Shared host unit test fixtures SHALL bind `AF_UNIX` sockets independently of the absolute length of `HULL_TEST_TMPDIR` or wrapper temporary directory prefixes so tests do not fail with Linux's 108-byte `sun_path` limit on CI runners or deep workspaces. Process-termination checks in host unit tests SHALL treat a vanishing `/proc/<pid>/stat` entry as an already-terminated process rather than failing with `FileNotFoundError`.

#### Scenario: Synthetic restricted launch under a deep `HULL_TEST_TMPDIR`
- **WHEN** host unit tests run with a temporary directory root whose full path to `transport/proxy.sock` exceeds 108 bytes
- **THEN** synthetic restricted-mode fixtures create the proxy socket without raising an `AF_UNIX` path-length `OSError`

#### Scenario: Process reaped between `/proc/<pid>` check and stat read
- **WHEN** a killed subprocess is reaped by the kernel after its `/proc/<pid>` directory is observed and before `/proc/<pid>/stat` is read
- **THEN** the termination check treats the process as exited and completes without raising `FileNotFoundError`
