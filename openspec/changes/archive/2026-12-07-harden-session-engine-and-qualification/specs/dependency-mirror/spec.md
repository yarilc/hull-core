# dependency-mirror Spec Delta

## ADDED Requirements

### Requirement: Bounded metadata rewrite concurrency and strict route/header parsing
`mirror.py` SHALL bound concurrent metadata index rewrites via a global semaphore (`MAX_CONCURRENT_REWRITES = 8`), combine duplicate `Cache-Control` response headers instead of dropping subsequent values, reject `.` and `..` module segments in `go_route()`, and require `/-/` in the path when classifying `.tgz` npm artifacts in `cache_key()`.

#### Scenario: Duplicate Cache-Control headers are preserved
- **WHEN** an upstream response sends two `Cache-Control` headers where the second carries `no-store`
- **THEN** `header_lines()` combines both values and `cacheable()` treats the response as non-cacheable

#### Scenario: Go sumdb lookup with dot-dot module segment is rejected
- **WHEN** a request targets `sumdb/sum.golang.org/lookup/..@v1.0.0`
- **THEN** `go_route()` rejects the request
