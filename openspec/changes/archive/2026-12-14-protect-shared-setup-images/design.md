# Design

## Context

See proposal.md, "Why", for the motivation. The relevant current state:

- **What a release records.** `setup.json` of each release names the runtime image by tag (`image`). It records the runtime, proxy, engine and toolchain images by immutable ID (`image_id`, `proxy_image`, `engine_image`, `toolchain_image`). Launches use the runtime tag and the proxy and engine IDs. The toolchain image is used only by setup, to compile the guard: when it is missing, the next setup builds it again.
- **Candidate tags in `prepare_artifacts()` (`setup/setup.py`).** Each candidate tags images `<profile image>:setup-<release>`, and the tags go into the `owned` list. `main()`'s `finally` passes that list to `release_owned_tags()` when the candidate is not activated (design D2 of `clean-up-setup-output-and-tags`). The candidate tags its images as follows:

  | Image | Built | Reused |
  |---|---|---|
  | runtime | tagged | tagged (`podman tag`) |
  | engine (`prepare_engine()`) | tagged | tagged (`podman tag`) |
  | proxy | tagged | **not tagged** |
  | toolchain, when the candidate compiles the guard | tagged | **not tagged** |
  | toolchain, when the guard binary is reused | not used | not used |

- **Identical inputs, one image.** The proxy (`network/Containerfile`) and engine (`launcher/engine/Containerfile`) build inputs are shared files, the same in every wrapper. The toolchain recipe (`network/guard-build.Containerfile`) is shared too. A later build with the same inputs takes every step from the layer cache and only adds its tag to the existing image. Observed on the `hull` machine:
  - one proxy image carried the tags of two hull-amber releases and one hull-core release;
  - `podman ps` lists a container created from an image ID under the tag most recently added to that image. A hull-amber session therefore showed hull-slate tags for its egress and engine containers.
- **The manual removal in `docs/setup.md`.** It follows design D3 of `clean-up-setup-output-and-tags`: it collects the `image` values of every release and untags the `setup-*` tags that none names. That design considered several installation roots of one wrapper, not images shared by IDs across wrappers.
- **Each wrapper owns its `docs/setup.md`.** `tools/propagate.py` updates only the reference tag in it, and `migration_notes()` prints a `migration:` line for each manual adoption step a wrapper has not done yet.

## Goals / Non-Goals

**Goals:**
- The `setup-<release>` tags of the active release name every image that release uses.
- Following the guide's manual removal can never strand an image that any release of any wrapper on the same engine records.
- Each wrapper's adoption of the next reference tag carries the corrected guide, and the adoption plan says so until it does.

**Non-Goals:**
- Changing image identity, launch selection or qualification. The extra tags are names only.
- Tooling that removes tags or images (see proposal.md, "Non-goals").

## Decisions

### D1. Tag reused proxy and toolchain images like the engine

In `prepare_artifacts()`:
- **Reused proxy image** (mirror and provider candidates): setup checks that it is native, appends `<proxy>:setup-<release>` to `owned`, and runs `podman tag <id> <tag>` with the maintenance environment. This is the order `prepare_engine()` already uses.
- **Existing toolchain image that compiles the guard:** setup does the same with `<toolchain>:setup-<release>`. The existing image can be the previous release's toolchain or the `:development` image.
- **Setup output:** setup reports "Prepared proxy image tag: <tag>" and "Prepared toolchain image tag: <tag>" whether it built or reused the image, as it already does for the runtime and engine. These lines end with the tag, so `release_owned_tags()` drops them when it removes the tag.
- **Reused guard binary:** setup does not tag the inherited `toolchain_image`. The candidate does not use it, and the image may no longer exist. Tagging it would make a missing setup-only image a setup failure. The ID rule of D2 still keeps its tags.

Alternatives considered:
- **Tag only the proxy, the only launch input among the two.** That would leave one kind of image with old tags only. A tag for every image the release used keeps the rule simple, and it keeps the image that compiled the current guard.
- **Make images distinct per wrapper with a profile label.** Rejected in the proposal. The shared image is correct, and distinct images would not protect a wrapper's own old tags.

### D2. Manual removal keeps tags by name and by image ID, across the family

A `setup-*` tag may be untagged only when both conditions hold:
- no release names it (`image`);
- its image ID is not one that a release records (`image_id`, `proxy_image`, `engine_image`, `toolchain_image`).

**Which releases count.** These are the releases of every installation root that uses the same Podman engine:
- on Linux, the user's installations;
- on macOS and Windows, the installations in the `hull` machine, where the commands also run (`podman machine ssh hull`).

The default roots are `~/.local/lib/<wrapper>`. Another root, chosen in advanced setup, appears in the `installation=` line of its managed command.

The guide gives read-only commands that print the tags matching the rule. The final `podman untag` stays a separate step for the operator. A sketch:

```bash
keep=$(mktemp)
grep -hoE '"(image|image_id|proxy_image|engine_image|toolchain_image)": "[^"]+"' \
    ~/.local/lib/hull-*/releases/*/setup.json | cut -d'"' -f4 | sed 's/^sha256://' | sort -u >"$keep"
podman images --format '{{.Repository}}:{{.Tag}}' | grep ':setup-' | while read -r tag; do
    id=$(podman image inspect --format '{{.Id}}' "$tag")
    grep -qxF -e "$tag" -e "${id#sha256:}" "$keep" || printf '%s\n' "$tag"
done
rm -f "$keep"
```

IDs are compared without a `sha256:` prefix: `setup.json` accepts both forms, and `podman image inspect` prints the bare hex. The guide also repeats two facts:
- `podman untag` removes only a name;
- an image left without names disappears only through `podman image rm` or a prune.

Alternatives considered:
- **Keep the tags of retained releases (by release ID in the tag).** Installations set up before D1 keep in-use proxy images under the tags of earlier releases, and a release directory says nothing about another wrapper's use of the same image.
- **A setup command that lists or removes unused tags.** Deferred (proposal.md, "Non-goals"). A wrapper does not know the non-default roots of other wrappers.

### D3. Explain the shared image in the same guide section

A short paragraph explains three things:
- identical build inputs make one image for several wrappers;
- setup records it by ID, so launches are unaffected;
- `podman ps` can show another wrapper's tag for the egress and engine containers.

It shows `podman ps --format '{{.Names}}  {{.ImageID}}'` and `podman image inspect --format '{{.RepoTags}}' <id>` to read a container's actual image and all its names.

### D4. Carry the guide to the wrappers through the adoption

- `docs/propagation.md` gains "First adoption after `protect-shared-setup-images`". The section says to replace the wrapper's manual removal steps and shared-image note with the reference's text, keeping the wrapper's name.
- `migration_notes()` adds a note while the wrapper's `docs/setup.md` still contains the old rule, `only for a tag that no setup.json names`. The note names the file and the reference section to copy.

The guides of hull-amber, hull-cobalt, hull-jade, hull-quartz and hull-slate carry the unsafe rule. hull-opal's short guide has no removal steps and links to the reference's guide, so it gets no note.

Alternative considered: **the section in `docs/propagation.md` only.** The existing pattern for manual adoption steps is a `migration:` line, which the adoption plan repeats until the step is done.

## Risks / Trade-offs

- [Every setup now adds a proxy and a toolchain tag even when nothing was built.] → One name per release and kind, as for the runtime and engine today. The guide's removal lists them once their release no longer records the image.
- [A failing `podman tag` on a reused image now fails a setup that used to succeed.] → It is the same call that the engine reuse already makes. A failure is a failed preparation stage: setup reports it and keeps the last working installation selected.
- [Installations set up before this change still have in-use proxy images named only by old tags.] → The ID rule of D2 keeps those tags. Their next setup adds the current tag. No migration is needed.
- [The guide's glob covers only default roots.] → The guide names the `installation=` line of each managed command for other roots. An omitted root can lead to an untag, which only removes names and never deletes an image.
- [Podman's choice of the displayed tag is engine behavior.] → The guide describes what was observed and shows how to read the ID. Nothing depends on it.

## Migration Plan

1. Release the change in the next reference tag.
2. Each wrapper adopts it with `tools/propagate.py`. The plan's `migration:` line stays until the wrapper's `docs/setup.md` carries the new steps.
3. Existing installations need no action. The next setup of each wrapper adds the missing tags.
4. Rollback is a revert. The extra tags are names only, and the old guide text can be restored.
