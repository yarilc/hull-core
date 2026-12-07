# Proposal: Harden supply chain, agent profiles, and propagation

## Why

Wave 2 of the adversarial security and architecture review identified four cross-cutting weaknesses across `hull-core` and the five wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`):

1. **Rigid `agent_profile.py` caps and missing native env forwarding (`[H2, H7]`):** `agent_profile.py` caps `native.protected_env` at 32, `auth` methods at 8, and `auth.<method>.hosts` at 32 (while `policy.py` already allows 128), forcing wrappers like `hull-slate` to leave provider API keys unprotected and lacking a profile-declared forwarding mechanism for `OPENCODE_*` / provider credentials across macOS and Windows shims (causing `OPENCODE_CONFIG_CONTENT` to be silently dropped on macOS/Windows).
2. **`Containerfile` base digest skew and npm supply-chain / CA gaps (`[H3, H9, M10]`):** `hull-core/Containerfile` pins an older `node:22-bookworm-slim` digest (`sha256:5ec23b7c...`) than all five wrappers (`sha256:4b150b48...`), breaking default toolchain eligibility between `hull-core` and wrappers; `npm install` runs as `root` without `--ignore-scripts` and never receives the `build-ca` secret (`NODE_EXTRA_CA_CERTS`).
3. **`tools/propagate.py` lack of rollback and mode-only diff blind spot (`[H9]`):** A failed `--apply` leaves modified/untracked files and a dirty `adopt-*` branch in the target checkout, and `plan()` compares only blob hashes (`new_files[p][1] != old_files[p][1]`), silently dropping executable-bit changes (`100644` ↔ `100755`).

## What Changes

- **`network/agent_profile.py`:** Raise caps (`native.protected_env` 32→64, `auth` 8→16, `auth.<method>.hosts` 32→128) and add optional `native.forwarded_env` (list of exact env names or `PREFIX_` prefixes, max 64, rejecting neutral/reserved names).
- **`launcher/macos/entry.py` & `launcher/windows/core.ps1`:** Read `native.forwarded_env` from `agent/profile.json` and forward matching host variables (exact names and `PREFIX_` prefixes) while continuing to enforce the unified host/guest blocklist.
- **`Containerfile`:** Align the pinned `node:22-bookworm-slim` digest with all five wrappers (`sha256:4b150b48...`), align `OPENSPEC_VERSION=2.3.0`, wire `/run/secrets/build-ca` to `npm install` via `NODE_EXTRA_CA_CERTS`, and pass `--ignore-scripts` for `@fission-ai/openspec`.
- **`tools/propagate.py`:** Detect mode-only changes (`new_files[p] != old_files[p]`) in `plan()` and roll back target files and the temporary `adopt-<new>` branch if `apply()` fails.

## Capabilities

### Modified Capabilities
- `network-egress`: Expanded `agent/profile.json` limits and optional `native.forwarded_env` schema.
- `macos-launcher`: Forward `native.forwarded_env` entries while enforcing the unified blocklist.
- `windows-launcher`: Forward `native.forwarded_env` entries while enforcing the unified blocklist.
- `runtime-image`: Aligned base image digest, `NODE_EXTRA_CA_CERTS` for `npm install`, and `--ignore-scripts` for `@fission-ai/openspec`.
- `reference-propagation`: Transactional rollback on failed `propagate.py --apply` and propagation of mode-only changes.

## Impact

- Shared files in `hull-core` propagate to all five wrappers via `hull-ref-4`, unlocking wrapper-specific Wave 2 cleanups (`hull-slate` `forwarded_env` + `OVHCLOUD_API_KEY`/`STACKIT_API_KEY` protection, wrapper `Containerfile` `build-ca`/`--ignore-scripts` alignment, and `hull-quartz` `/workspace` creation).
- Fully compatible with `rocky9-systemd-toolchain` and `al2023-systemd-toolchain` (aligning `hull-core`'s base digest fixes default toolchain sharing with the wrappers).
