# Design

## Context

`hull-ref-12` holds 103 shared files and its `tests/test_alignment.py` parses with the existing literal reader. The working tree adds the rendered help fixtures through a comprehension, which `ast.literal_eval` rejects. Opal's profile declares `.rovodev`, `.config/acli`, `.local/share/acli` and a conditional `.agents` mount; none appear in the family table.

## Decisions

- Keep `SHARED_TESTS` a literal tuple of paths. A static reader accepts the tagged file and the working tree without widening the parser; the twelve help paths are enumerated in both fixtures' order.
- Add the regression check to `tests/test_propagate.py`, loading the real propagation tool and calling `shared_set` on the old tag (103 files, no help fixtures) and on the working tree (all twelve help paths readable through the same function).
- Add Opal to the family table with the categories its profile and launcher declare. The alignment test also scans sibling directories whose profile names the directory, so an unlisted wrapper is a difference rather than a silent skip. A release copy whose profile name differs from its directory is not a sibling product.
- Scope Amber's `ADOPTION_PENDING` entry to a manifest pin of `hull-ref-12`. The stale-entry check in the reference uses the same predicate, so the exception survives the rollout and can be dropped in the release that Amber adopts.
- Add a check that runs the toolchain-state conflict reader against the table and verifies a Rovo Dev path is refused from any wrapper, plus tests for the unlisted-sibling, legacy-Amber and adopted-Amber cases.

## Risks / Trade-offs

- The table changes the owner returned for `.local/share/...` conflicts from OpenCode to Rovo Dev when a recipe overlaps both; conflict detection still fails and names an owner.
- While the family is mixed, a wrapper on an older tag keeps ignoring schema 3 recipes; the procedure already records that constraint.
