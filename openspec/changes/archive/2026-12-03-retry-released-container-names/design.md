# Design

## Context

See proposal.md for the motivation.

**How the launcher reserves a name** (`launcher/core.sh`):
- It lists every container (`engine ps --all`) and takes the next index after the highest `<prefix>-<N>` (`:1337-1347`).
- In a loop of at most 20 attempts (`:1824-1866`), it creates `<prefix>-<index>` with an ownership label holding the session token, a per-attempt cidfile, and per-attempt stdout and stderr files.
- When create fails without a cidfile or an ID on stdout, it runs `creation_lookup container exists <name>`, then `creation_lookup inspect` of the name's ownership label. Each lookup is bounded to 10 s and returns 124 on timeout; otherwise it returns Podman's status, and `container exists` exits 1 for an absent name.
- What it does after the lookups:
  - another token: the index advances;
  - this session's token: `owned_collision`;
  - anything else, including an absent name: the create stderr and status are reported.

**The fake engine** (`tests/fake_podman.py`):
- `FAKE_COLLISION` fails the first create with 125.
- `container exists` exits 0 when `FAKE_COLLISION` is set and 1 otherwise.
- `inspect` prints this session's token or `foreign-session`.
- `FAKE_CREATE_FAILURE` fails every create, with `create failed` on stderr.

The tests that use them are in `tests/test_launcher.py`: `test_existing_names_and_collision_retry`, `test_owned_name_behind_a_failed_create_is_not_a_collision`, `test_collision_exhaustion_and_diagnostic_cleanup`, `test_collision_reconciliation_can_be_interrupted`, and `test_create_failure_preserved_without_cleanup_of_other_containers`.

**The runtime suites' workspaces:**
- `tests/test_runtime.py:104` uses `project with spaces`, whose sessions are named `project-with-spaces-<N>`, and `:254` checks that no container keeps that name.
- `tests/test_runtime.py:657` (session engine cases) uses `project`, and `:701` lists the engines named `project-engine-*`.
- `tests/test_network_runtime.py:165` and `tests/test_qualification.py:1258` use `project`.

Every workspace lives in its own temporary directory, but the basename is fixed, so parallel runs share prefixes.

## Goals / Non-Goals

**Goals:**
- A name released between a failed create and the lookup is created once more, by the engine's state alone.
- An unrelated create failure still ends with its own message and status, at the cost of one more create.
- The reference's runtime modes can run at the same time on one engine.

**Non-Goals:**
- Reading Podman's error text.
- A new naming scheme, or a pre-check before create.
- The wrappers' own runtime suites, which their first adoption changes (D4).

## Decisions

### D1. One more create of a released name

The failure branch becomes, for a create without a published ID:

```
exists = lookup(container exists name)
if exists == 0 and lookup(inspect label) succeeds:
    foreign token -> index + 1, released = 0, next attempt   (as today)
    own token     -> owned_collision, report, exit           (as today)
elif exists == 0:                      # ownership lookup failed
    exists = lookup(container exists name)
if exists == 1 and released == 0:      # the engine says: absent
    released = 1, next attempt with the same name
report the create stderr and status, exit
```

**`released`** marks that the current index has already had its one extra create. It resets when the index advances. Each try is still an attempt of the loop, with its own cidfile and output files, so the 20-attempt bound and the recovery of an interrupted creation are unchanged. `creation_pending` is cleared before the next attempt, as for a foreign collision.

Only exit status 1 of `container exists` counts as absent. A timeout (124) or an engine error (125) leaves the name unconfirmed, and the failure is reported as today.

**Same name, not the next index.** Two failures of the same name with the name absent both times show that the failure is not about the name. With the next index, an unrelated failure would walk through new names and need its own stop rule.

Alternatives considered:
- **Matching "already in use" in the create stderr.** Rejected: the text differs between containers/storage and libpod, and across Podman 4.3 to 5.x. The launcher reads no error text elsewhere.
- **Retrying every absent-name failure up to the bound.** Rejected: an unrelated failure would end as "could not reserve a container name after 20 attempts", which hides its own message.

### D2. Fake engine cases

`tests/fake_podman.py` gains `FAKE_RELEASED`:
- `1`: the first create fails with 125 and an "already in use" message, and `container exists` exits 1, so the second create succeeds;
- `inspect`: as `1`, but the first existence lookup exits 0 and the ownership lookup fails, so the name is gone only at the second existence lookup;
- `always`: every create fails with 125 and `container exists` exits 1.

`FAKE_EXISTS_STATUS` sets the exit status of `container exists`, to model an engine error.

New cases in `tests/test_launcher.py`, phase 6:
- **released name:** two creates of `my-project-0`, exit 0;
- **removed between the lookups:** two existence lookups, then the second create of the same name;
- **released twice:** two creates, status 125, one copy of the second attempt's stderr;
- **lookup error:** one create, status 125, no retry.

`test_create_failure_preserved_without_cleanup_of_other_containers` now expects two creates and one `create failed` on stderr. `FAKE_CREATE_FAILURE` gives an absent name, which is the unrelated-failure case.

### D3. Unique workspace names in the reference's runtime suites

Each setup names the workspace with `secrets.token_hex(3)`:
- `project with spaces <token>` in the main runtime class, which keeps the sanitized-name case;
- `project-<token>` in the session engine class, `tests/test_network_runtime.py` and `tests/test_qualification.py`.

The checks follow the name:
- `test_runtime.py:254` compared the raw name, with its spaces, against the engine's listing, where the launcher writes them as dashes, so it could never match. It now looks for the sanitized prefix followed by `-`;
- `:701` matches `f'{prefix}-engine-'`, where the prefix is the sanitized workspace name.

**The qualification gate's sessions are not renamed.** `network/qualify.py:261` launches each phase from its own `phase/project`, so the gate's sessions are `project-<N>` in every run, including the real gate that `--network` runs. Two gates on one engine can still meet at create, and D1 resolves that. The gate removes its resources by its token's label (`cleanup_resources`), never by name, so a parallel gate cannot disturb its cleanup. Renaming the gate's workspace would change production code for no gain once D1 holds.

A suffix that is all digits does not matter: another run's prefix `project` reads `project-123456-0` as the non-numeric suffix `123456-0`, and skips it.

### D4. The wrappers

The launcher fix and the shared `tests/test_qualification.py` reach the wrappers with `sandbox-ref-54`. Their own `tests/test_runtime.py` and `tests/test_network_runtime.py` keep `project` until their first adoption. `docs/propagation.md` adds a migration item, "name each run's workspace uniquely, and match the checks to it", beside the existing ones.

### D5. Verification

**Selector.** `python3 -I tools/select-tests.py` prints the session checks: `test_launcher` and the modes the changed files select. The runtime modes are expected to be the default mode, `--network`, `--qualification` and `--wrapper`, and the selector's output decides.

**Parallel runs.** The runtime modes run at the same time on the session engine, each on a Haiku subagent. That is the evidence for D3, and it repeats the conditions that produced the race. A failure caused by the parallel load is rerun alone, and both results are recorded.

**Mutation checks** on a tmpfs copy:
- treating every absent name as a collision makes the "released twice" case fail;
- treating a lookup error as absent makes the "lookup error" case fail.

**Before the tag.** `python3 -I tools/select-tests.py --tag sandbox-ref-53`.

## Risks / Trade-offs

- **[An unrelated create failure costs a second create]** → Create fails fast on argument, image or storage errors. The message and status stay those of the failure.
- **[A session takes a released name a moment before another session's retry]** → The retry fails, the lookup finds a foreign token, and the index advances: the existing collision path.
- **[The race cannot be forced on a real engine]** → The fake engine covers each branch, and parallel runs on the session engine exercise the real collision path. A resolved collision prints nothing, so the parallel runs show only that no launch failed on a name.
- **[Wrappers keep fixed workspace names until their adoption]** → With the launcher fix, their parallel runs no longer fail at create. Only their name-based cleanup checks can still see another run's containers, which the migration item covers.
