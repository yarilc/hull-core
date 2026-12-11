## 1. Kit fixes

- [x] 1.1 Native writers (go, node, python, rust, jvm, rocky9-systemd): add `-ReadOnly` to `Write-AtomicFile` and pass it for recipes
- [x] 1.2 Machine writers (al2023-systemd, powershell, docgen): clear, set and restore the attribute around the machine build
- [x] 1.3 Add the read-only rebuild test to the native writers' PowerShell tests
- [x] 1.4 Describe the behavior in each README and in CHANGELOG 1.0.0 under "Fixed"
- [x] 1.5 Run PSScriptAnalyzer and the PowerShell tests of the nine kits, and the kits' unit tests
- [x] 1.6 Commit the fix in each kit and record the validation in `docs/validation.md`

## 2. Operator verification

- [ ] 2.1 On Windows x86_64, build and register each of the nine kits with `--hull-toolchain add`, then run its smoke test
- [ ] 2.2 Repeat the aarch64 smoke tests on macOS for the nine changed commits
