# Design: Harden supply chain, agent profiles, and propagation

## Context

Wave 1 (`hull-ref-3`) hardened the host-to-guest env blocklists, relay isolation, IPv6 policy, toolchain recipe loader, and alignment/legacy checks. Wave 2 addresses the next layer: profile expressiveness (`native.forwarded_env` and symmetric caps), `Containerfile` supply-chain/CA hygiene and base-digest parity, and `propagate.py` safety.

## Decisions

### D1: Profile caps and `native.forwarded_env` (`network/agent_profile.py`)
- Raise `native.protected_env` limit from `32` to `64`, `auth` method limit from `8` to `16`, and `auth.<method>.hosts` limit from `32` to `128` (matching `network/policy.py`'s existing 128-destination cap).
- Add optional `native.forwarded_env` (list of 0..64 entries matching `AGENT_ENV`, where entries ending in `_` are prefixes of length >= 3 and others are exact variable names).
- Reject duplicates, `NEUTRAL_ENV` / `NEUTRAL_ENV_PREFIXES`, and reserved host/guest transport prefixes (`WRAPPER_`, `SSH_`, `PODMAN_`, `CONTAINER_`, `CONTAINERS_`, `WSL_`, `LD_`, `DYLD_`).
- Expose `Profile.forwarded_env` (tuple of exact names) and `Profile.forwarded_env_prefixes` (tuple of `PREFIX_` strings).

### D2: Forwarding `native.forwarded_env` on macOS and Windows (`entry.py`, `core.ps1`)
- In `launcher/macos/entry.py:host_overrides()`, allow host env vars matching `PROFILE.forwarded_env` or starting with `PROFILE.forwarded_env_prefixes`, evaluated **before** the existing unified blocklist (so blocked names/prefixes are always denied even if a prefix would match).
- In `launcher/windows/core.ps1`, read optional `native.forwarded_env` from `agent/profile.json` (validating each entry against `^[A-Z][A-Z0-9_]*\z` and prefix length >= 3), match current Windows environment variables against exact names and `PREFIX_` prefixes, and pass every candidate through `Test-ReservedName` before adding to `$forwarded`.

### D3: `Containerfile` digest alignment, `build-ca` for `npm`, and `--ignore-scripts`
- Pin `hull-core/Containerfile` to `docker.io/library/node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da` (matching all 5 wrappers) and `OPENSPEC_VERSION=2.3.0`.
- Inside the `RUN --mount=type=secret,id=build-ca,required=false` step, pass `NODE_EXTRA_CA_CERTS=/run/secrets/build-ca` when `/run/secrets/build-ca` is non-empty, and pass `--ignore-scripts` to `npm install --global --omit=dev --ignore-scripts "@fission-ai/openspec@${OPENSPEC_VERSION}"`.

### D4: `tools/propagate.py` rollback and mode-only diff tracking
- In `plan()`, change `new_files[p][1] != old_files[p][1]` to `new_files[p] != old_files[p]` so mode-only changes (`100644` ↔ `100755`) are propagated.
- In `apply()`, capture `original_branch` before `git switch -q -c <branch>`. On any `BaseException`, unlink newly added files (and any untracked newly rendered docs), run `git checkout -- .`, switch back to `original_branch`, and delete `<branch>` (`git branch -D`) before raising `PropagationError`.
